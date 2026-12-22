"""Entry point of the worker container: starts every background job as a separate process.

The real storm check (forecast for followed trails, Redis cache, circuit breaker,
WebSocket notification) is added in the weather part of the project.
"""

import logging
import time
from multiprocessing import Process, current_process

from app import create_app
from app.workers.email_worker import run_email_worker

logger = logging.getLogger("worker")


def run_storm_check() -> None:
    """One storm check cycle. Placeholder until the weather part is done."""
    logger.info("Storm check cycle (not implemented yet)")


def run_storm_checker() -> None:
    """Target of the storm process: runs the check in a loop with a pause."""
    app = create_app()
    interval = app.config["STORM_CHECK_INTERVAL_SECONDS"]
    process = current_process()
    logger.info(
        "Process %s started (pid %s), check every %s s", process.name, process.pid, interval
    )

    while True:
        try:
            with app.app_context():
                run_storm_check()
        except Exception as e:
            # One failed cycle must not stop the worker; the next cycle tries again.
            logger.exception("Storm check failed: %s", e)
        time.sleep(interval)


def main() -> None:
    """Starts the processes and waits for them (they work until the container stops)."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    processes = [
        Process(target=run_email_worker, name="email_worker"),
        Process(target=run_storm_checker, name="storm_checker"),
    ]
    for process in processes:
        process.start()
    for process in processes:
        process.join()


if __name__ == "__main__":
    main()
