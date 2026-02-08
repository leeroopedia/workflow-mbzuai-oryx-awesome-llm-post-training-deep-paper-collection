"""End-to-end paper collection pipeline.

Orchestrates the full workflow: seed search, recursive fetching,
checkpointing, and export.
"""

import logging
from typing import Any, Dict, List

from tqdm import tqdm

from src.collector.searcher import PaperSearcher
from src.collector.fetcher import PaperFetcher
from src.exporter.json_exporter import JSONExporter
from src.exporter.excel_exporter import ExcelExporter
from src.utils.checkpoint import CheckpointManager

logger = logging.getLogger(__name__)


class CollectionPipeline:
    """Runs the complete paper collection workflow.

    Args:
        config: Full configuration dictionary (see ``config/default.yaml``).
    """

    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config

        api_cfg = config["api"]
        coll_cfg = config["collection"]
        ckpt_cfg = config["checkpoint"]
        out_cfg = config["output"]

        self.searcher = PaperSearcher(
            base_url=api_cfg["base_url"],
            fields=api_cfg["fields"],
            rate_limit_wait=api_cfg["rate_limit_wait"],
            max_retries=api_cfg["max_retries"],
        )

        self.fetcher = PaperFetcher(
            base_url=api_cfg["base_url"],
            fields=api_cfg["fields"],
            max_papers=coll_cfg["max_papers"],
            max_depth=coll_cfg["max_depth"],
            max_ref_citations=coll_cfg["max_ref_citations"],
            rate_limit_wait=api_cfg["rate_limit_wait"],
        )

        self.checkpoint = CheckpointManager(
            output_dir=out_cfg["directory"],
            temp_file=ckpt_cfg["temp_file"],
            interval=ckpt_cfg["interval"],
            enabled=ckpt_cfg["enabled"],
        )

        self.json_exporter = JSONExporter(
            output_dir=out_cfg["directory"],
            filename=out_cfg["json_file"],
        )

        self.excel_exporter = ExcelExporter(
            output_dir=out_cfg["directory"],
            filename=out_cfg["excel_file"],
        )

    def run(self) -> List[Dict[str, Any]]:
        """Execute the full collection pipeline.

        Returns:
            List of collected paper records.
        """
        search_cfg = self.config["search"]
        query = search_cfg["query"]
        seed_limit = search_cfg["seed_limit"]

        # Step 1: Seed search
        logger.info("Searching for seed papers: query=%r, limit=%d", query, seed_limit)
        papers = self.searcher.search(query, limit=seed_limit)

        if not papers:
            logger.error("No papers found for query %r. Aborting.", query)
            return []

        logger.info("Found %d seed papers. Beginning recursive collection...", len(papers))

        # Steps 2-4: Fetch details recursively with checkpointing
        data: List[Dict[str, Any]] = []

        for paper in tqdm(papers, desc="Processing seed papers"):
            paper_id = paper.get("paperId")
            if not paper_id:
                continue

            details = self.fetcher.fetch(paper_id)
            if details:
                data.append(details)
                self.checkpoint.maybe_save(data)

            if self.fetcher.is_at_limit:
                logger.info("Paper collection limit reached.")
                break

        # Final checkpoint
        self.checkpoint.force_save(data)

        # Step 5: Export
        json_path = self.json_exporter.export(data)
        excel_path = self.excel_exporter.export(data)

        logger.info("--- Collection Summary ---")
        logger.info("Seed papers found:    %d", len(papers))
        logger.info("Total papers collected: %d", self.fetcher.paper_count)
        logger.info("Papers in output:     %d", len(data))
        logger.info("JSON output:          %s", json_path)
        logger.info("Excel output:         %s", excel_path)

        return data
