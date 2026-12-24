"""Administrator's report: the top authors (cached) and the PDF, built in a separate process."""

import logging
from datetime import datetime
from multiprocessing import get_context
from queue import Empty
from typing import Any, Dict, List, Tuple
from zoneinfo import ZoneInfo

from sqlalchemy import func

from app.cache import keys
from app.cache.trail_cache import get_cached_list
from app.errors import ApiError
from app.extensions import db
from app.models.rating import Rating
from app.models.trail import Trail
from app.models.user import User
from app.workers.report_worker import build_report_pdf

logger = logging.getLogger(__name__)

TOP_AUTHORS_LIMIT = 5
# The server works in UTC, the report shows local time.
REPORT_TIME_ZONE = ZoneInfo("Europe/Belgrade")


class ReportService:
    """Statistics about the whole platform."""

    def __init__(self, top_authors_cache_seconds: int, report_timeout_seconds: int) -> None:
        """Receives how long the top authors stay in the cache and how long to wait for the PDF."""
        self.top_authors_cache_seconds = top_authors_cache_seconds
        self.report_timeout_seconds = report_timeout_seconds

    def top_authors(self) -> Tuple[List[Dict[str, Any]], bool]:
        """Five best authors by average rating; the second value tells if they are from the cache."""
        return get_cached_list(
            keys.TOP_AUTHORS, self.top_authors_cache_seconds, self._load_top_authors
        )

    def create_report(self) -> bytes:
        """Collects the data, starts a process that builds the PDF and waits for the result."""
        authors, _ = self.top_authors()
        data = {
            "generated_at": datetime.now(REPORT_TIME_ZONE).strftime("%d.%m.%Y. %H:%M"),
            "top_authors": authors,
        }
        # "spawn" starts a clean Python process. The default "fork" would copy the open
        # database, Redis and WebSocket connections of the Engine, which is not safe with threads.
        context = get_context("spawn")
        result_queue = context.Queue()
        process = context.Process(
            target=build_report_pdf, args=(data, result_queue), name="report_worker"
        )
        process.start()
        try:
            # First get(), then join(): the process ends only after its result is taken.
            pdf = result_queue.get(timeout=self.report_timeout_seconds)
        except Empty:
            logger.error("The PDF report was not ready in %s s", self.report_timeout_seconds)
            process.terminate()
            pdf = None
        finally:
            process.join()
            result_queue.close()

        if pdf is None:
            raise ApiError("Izveštaj trenutno ne može da se napravi, pokušajte ponovo", 503)
        return pdf

    @staticmethod
    def _load_top_authors() -> List[Dict[str, Any]]:
        """Reads the authors from the database, with one SQL query.

        The average is taken over all ratings of all trails of the author. Authors
        without ratings are left out (inner join). With the same average, the author
        with more ratings is first.
        """
        average = func.avg(Rating.value)
        count = func.count(Rating.id)
        rows = (
            db.session.query(User.id, User.first_name, User.last_name, average, count)
            .join(Trail, Trail.author_id == User.id)
            .join(Rating, Rating.trail_id == Trail.id)
            .group_by(User.id, User.first_name, User.last_name)
            .order_by(average.desc(), count.desc(), User.id)
            .limit(TOP_AUTHORS_LIMIT)
            .all()
        )
        return [
            {
                "id": user_id,
                "first_name": first_name,
                "last_name": last_name,
                "avg_rating": round(float(avg_rating), 2),
                "ratings_count": ratings_count,
            }
            for user_id, first_name, last_name, avg_rating, ratings_count in rows
        ]
