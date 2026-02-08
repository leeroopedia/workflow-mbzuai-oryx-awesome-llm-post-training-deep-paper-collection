"""Recursive paper fetcher using the Semantic Scholar Graph API.

Starting from a seed paper, this module fetches full details and
recursively follows references and citations up to a configurable
depth, building a comprehensive paper corpus.
"""

import logging
import time
from typing import Any, Dict, List, Optional

import requests
from tqdm import tqdm

logger = logging.getLogger(__name__)


class PaperFetcher:
    """Fetches paper details and recursively crawls references/citations.

    Args:
        base_url: Semantic Scholar Graph API base URL.
        fields: Comma-separated API fields to request.
        max_papers: Maximum total papers to collect.
        max_depth: Maximum recursion depth (0 = seed only).
        max_ref_citations: Maximum references/citations per paper.
        rate_limit_wait: Seconds to wait on HTTP 429 responses.
    """

    def __init__(
        self,
        base_url: str = "https://api.semanticscholar.org/graph/v1",
        fields: str = "title,authors,abstract,url,tldr,year,venue,references,citations",
        max_papers: int = 1000,
        max_depth: int = 2,
        max_ref_citations: int = 200,
        rate_limit_wait: int = 10,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.fields = fields
        self.max_papers = max_papers
        self.max_depth = max_depth
        self.max_ref_citations = max_ref_citations
        self.rate_limit_wait = rate_limit_wait

        self.processed_papers: Dict[str, Dict[str, Any]] = {}
        self.paper_count: int = 0

    @property
    def is_at_limit(self) -> bool:
        """Return True when the collection cap has been reached."""
        return self.paper_count >= self.max_papers

    def fetch(self, paper_id: str, depth: int = 1) -> Optional[Dict[str, Any]]:
        """Fetch full details for a single paper and recurse into its graph.

        Args:
            paper_id: Semantic Scholar paper identifier.
            depth: Current recursion depth (starts at 1).

        Returns:
            A dict of paper metadata including nested references and
            citations, or ``None`` if the paper was skipped or an
            error occurred.
        """
        if self.is_at_limit:
            return None

        if paper_id in self.processed_papers:
            return self.processed_papers[paper_id]

        paper = self._api_get(paper_id)
        if paper is None:
            return None

        title = paper.get("title", "No title available")
        logger.info("Fetched paper: %s", title)

        authors = ", ".join(
            author["name"] for author in paper.get("authors", [])
        )
        abstract = paper.get("abstract") or "No abstract available"
        tldr_obj = paper.get("tldr")
        tldr = tldr_obj.get("text", "No summary available") if tldr_obj else "No summary available"
        year = paper.get("year") or "Unknown Year"
        venue = paper.get("venue", "Unknown")
        link = paper.get("url", "No URL available")

        references: List[Dict[str, Any]] = []
        citations: List[Dict[str, Any]] = []

        if depth <= self.max_depth:
            ref_ids = [
                ref["paperId"]
                for ref in paper.get("references", [])
                if ref.get("paperId")
            ][: self.max_ref_citations]

            cite_ids = [
                cite["paperId"]
                for cite in paper.get("citations", [])
                if cite.get("paperId")
            ][: self.max_ref_citations]

            for ref_id in tqdm(ref_ids, desc="Fetching references", leave=False):
                ref_detail = self.fetch(ref_id, depth + 1)
                if ref_detail:
                    references.append(ref_detail)

            for cite_id in tqdm(cite_ids, desc="Fetching citations", leave=False):
                cite_detail = self.fetch(cite_id, depth + 1)
                if cite_detail:
                    citations.append(cite_detail)

        record = {
            "Title": title,
            "Authors": authors,
            "Abstract": abstract,
            "TL;DR": tldr,
            "Publication Year": year,
            "Venue (Conference/Journal)": venue,
            "Link": link,
            "References": references,
            "Citations": citations,
        }

        self.processed_papers[paper_id] = record
        self.paper_count += 1
        return record

    def _api_get(self, paper_id: str) -> Optional[Dict[str, Any]]:
        """Perform a single API call with rate-limit retry.

        Args:
            paper_id: Semantic Scholar paper identifier.

        Returns:
            Parsed JSON response dict, or ``None`` on failure.
        """
        url = f"{self.base_url}/paper/{paper_id}"
        params = {"fields": self.fields}

        try:
            response = requests.get(url, params=params, timeout=30)
        except requests.RequestException as exc:
            logger.error("Request failed for %s: %s", paper_id, exc)
            return None

        if response.status_code == 429:
            logger.warning("Rate-limited. Waiting %ds...", self.rate_limit_wait)
            time.sleep(self.rate_limit_wait)
            return self._api_get(paper_id)  # Retry

        if response.status_code != 200:
            logger.debug("API error %d for paper %s", response.status_code, paper_id)
            return None

        return response.json()
