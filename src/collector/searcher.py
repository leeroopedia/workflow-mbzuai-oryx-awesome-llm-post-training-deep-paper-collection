"""Seed search against the Semantic Scholar Graph API.

Submits a keyword query and returns an initial batch of papers
that serve as starting points for recursive crawling.
"""

import logging
import time
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger(__name__)


class PaperSearcher:
    """Searches Semantic Scholar for seed papers matching a query.

    Args:
        base_url: Semantic Scholar Graph API base URL.
        fields: Comma-separated API fields to request.
        rate_limit_wait: Seconds to wait when rate-limited (HTTP 429).
        max_retries: Number of retry attempts on rate-limit responses.
    """

    def __init__(
        self,
        base_url: str = "https://api.semanticscholar.org/graph/v1",
        fields: str = "title,authors,abstract,url,tldr,year,venue,references,citations",
        rate_limit_wait: int = 10,
        max_retries: int = 3,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.fields = fields
        self.rate_limit_wait = rate_limit_wait
        self.max_retries = max_retries

    def search(self, query: str, limit: int = 5) -> Optional[List[Dict[str, Any]]]:
        """Search for papers matching *query*.

        Args:
            query: Free-text search query.
            limit: Maximum number of papers to return.

        Returns:
            A list of paper metadata dicts, or ``None`` on failure.
        """
        url = f"{self.base_url}/paper/search"
        params = {"query": query, "limit": limit, "fields": self.fields}

        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(url, params=params, timeout=30)
            except requests.RequestException as exc:
                logger.error("Request failed: %s", exc)
                return None

            if response.status_code == 200:
                data = response.json().get("data", [])
                logger.info("Seed search returned %d papers.", len(data))
                return data

            if response.status_code == 429:
                logger.warning(
                    "Rate-limited (attempt %d/%d). Waiting %ds...",
                    attempt,
                    self.max_retries,
                    self.rate_limit_wait,
                )
                time.sleep(self.rate_limit_wait)
            else:
                logger.error("API error %d: %s", response.status_code, response.text[:200])
                return None

        logger.error("All %d retries exhausted for seed search.", self.max_retries)
        return None
