"""Email worker: a separate process that takes emails from the queue and sends them."""

import json
import logging
import smtplib
import ssl
import time
from email.message import EmailMessage
from multiprocessing import current_process
from typing import Any, Dict

import redis
from redis.exceptions import RedisError

from app import create_app
from app.cache import keys
from app.extensions import redis_client

logger = logging.getLogger(__name__)

# Must be shorter than socket_timeout of the Redis client (3 s, extensions.py).
QUEUE_WAIT_SECONDS = 2
REDIS_RETRY_SECONDS = 3


class EmailSender:
    """Sends one email over SMTP, or only logs it (MAIL_BACKEND=console)."""

    def __init__(self, config: Dict[str, Any]) -> None:
        """Receives the application configuration with the MAIL_ settings."""
        self.config = config

    def send(self, to: str, subject: str, body: str) -> None:
        """Sends the email; an SMTP or network error goes to the caller."""
        if self.config["MAIL_BACKEND"] == "console":
            logger.info("Email (console) to %s: %s\n%s", to, subject, body)
            return

        message = EmailMessage()
        message["From"] = self.config["MAIL_FROM"]
        message["To"] = to
        message["Subject"] = subject
        message.set_content(body)

        with smtplib.SMTP(
            self.config["MAIL_HOST"],
            self.config["MAIL_PORT"],
            timeout=self.config["MAIL_TIMEOUT_SECONDS"],
        ) as server:
            # From here the connection is encrypted, so the password is not sent as plain text.
            server.starttls(context=ssl.create_default_context())
            server.login(self.config["MAIL_USERNAME"], self.config["MAIL_PASSWORD"])
            server.send_message(message)
        logger.info("Email sent to %s: %s", to, subject)


class EmailWorker:
    """Takes emails from the Redis queue; a failed email is tried again a few times."""

    def __init__(
        self, conn: redis.Redis, sender: EmailSender, max_attempts: int, retry_seconds: int
    ) -> None:
        """Receives the Redis connection, the sender and the retry settings."""
        self.conn = conn
        self.sender = sender
        self.max_attempts = max_attempts
        self.retry_seconds = retry_seconds

    def run(self) -> None:
        """Works forever: waits for an email, sends it, then waits for the next one."""
        while True:
            try:
                # BLPOP waits for an email without using the CPU; None means the queue is empty.
                item = self.conn.blpop(keys.EMAIL_QUEUE, timeout=QUEUE_WAIT_SECONDS)
                if item is not None:
                    self._process(item[1])
            except RedisError as e:
                logger.error("Email worker lost Redis: %s", e)
                time.sleep(REDIS_RETRY_SECONDS)
            except Exception as e:
                # One bad email must not stop the worker.
                logger.exception("Unexpected error in the email worker: %s", e)

    def _process(self, raw_job: str) -> None:
        """Sends one email from the queue."""
        try:
            job = json.loads(raw_job)
            to, subject, body = job["to"], job["subject"], job["body"]
            attempts = job["attempts"] + 1
        except (KeyError, TypeError, ValueError) as e:
            logger.error("Damaged email job moved to %s: %s", keys.EMAIL_QUEUE_FAILED, e)
            self.conn.rpush(keys.EMAIL_QUEUE_FAILED, raw_job)
            return

        try:
            self.sender.send(to, subject, body)
        except (smtplib.SMTPException, OSError) as e:
            logger.error("Email to %s failed (attempt %s): %s", to, attempts, e)
            self._retry_or_fail(job, attempts)
        except Exception as e:
            logger.exception("Email to %s failed (attempt %s): %s", to, attempts, e)
            self._retry_or_fail(job, attempts)

    def _retry_or_fail(self, job: Dict[str, Any], attempts: int) -> None:
        """Returns the email to the queue, or moves it aside after the last attempt."""
        job["attempts"] = attempts
        if attempts >= self.max_attempts:
            self.conn.rpush(keys.EMAIL_QUEUE_FAILED, json.dumps(job))
            logger.error("Email to %s moved to %s", job["to"], keys.EMAIL_QUEUE_FAILED)
            return
        # First back to the queue, then the pause: the email is safe if the worker stops.
        self.conn.rpush(keys.EMAIL_QUEUE, json.dumps(job))
        time.sleep(self.retry_seconds)


def run_email_worker() -> None:
    """Target of the email process; it makes its own app (processes do not share memory)."""
    app = create_app()
    process = current_process()
    logger.info("Process %s started (pid %s)", process.name, process.pid)
    worker = EmailWorker(
        conn=redis_client.conn,
        sender=EmailSender(app.config),
        max_attempts=app.config["MAIL_MAX_ATTEMPTS"],
        retry_seconds=app.config["MAIL_RETRY_SECONDS"],
    )
    worker.run()
