"""Entry point of the worker container (storm warning check).

The real check (forecast for followed trails, Redis cache, circuit breaker,
WebSocket notification) is added in the weather part of the project.
"""

import logging
import time

from app import create_app

logger = logging.getLogger("worker")


def run_storm_check() -> None:
    """One storm check cycle. Placeholder until the weather part is done."""
    logger.info("Storm check cycle (not implemented yet)")


def main() -> None:
    """Runs the storm check in a loop with a pause from the configuration."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    app = create_app()
    interval = app.config["STORM_CHECK_INTERVAL_SECONDS"]
    logger.info("Worker started, check every %s s", interval)

    while True:
        try:
            with app.app_context():
                run_storm_check()
        except Exception as e:
            # One failed cycle must not stop the worker; the next cycle tries again.
            logger.exception("Storm check failed: %s", e)
        time.sleep(interval)


if __name__ == "__main__":
    main()
