#!/usr/bin/env python3
"""Collect academic papers from Semantic Scholar.

Runs the full deep paper collection pipeline: seed search,
recursive reference/citation crawling, checkpointing, and export.

Usage:
    python scripts/collect_papers.py
    python scripts/collect_papers.py --config config/default.yaml
    python scripts/collect_papers.py --query "Reinforcement Learning from Human Feedback"
    python scripts/collect_papers.py --max-papers 500 --max-depth 1
"""

import argparse
import logging
import sys
from pathlib import Path

# Ensure the project root is on sys.path so that ``src`` is importable.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.config import load_config
from src.collector.pipeline import CollectionPipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to a YAML config file (default: built-in defaults).",
    )
    parser.add_argument(
        "--query",
        type=str,
        default=None,
        help="Override the seed search query.",
    )
    parser.add_argument(
        "--seed-limit",
        type=int,
        default=None,
        help="Override the number of seed papers to retrieve.",
    )
    parser.add_argument(
        "--max-papers",
        type=int,
        default=None,
        help="Override the maximum number of papers to collect.",
    )
    parser.add_argument(
        "--max-depth",
        type=int,
        default=None,
        help="Override the maximum recursion depth.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Override the output directory.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    config = load_config(args.config)

    # Apply CLI overrides
    if args.query is not None:
        config["search"]["query"] = args.query
    if args.seed_limit is not None:
        config["search"]["seed_limit"] = args.seed_limit
    if args.max_papers is not None:
        config["collection"]["max_papers"] = args.max_papers
    if args.max_depth is not None:
        config["collection"]["max_depth"] = args.max_depth
    if args.output_dir is not None:
        config["output"]["directory"] = args.output_dir

    pipeline = CollectionPipeline(config)
    data = pipeline.run()

    if not data:
        logger.warning("No papers were collected.")
        sys.exit(1)

    logger.info("Done. Collected %d papers.", len(data))


if __name__ == "__main__":
    main()
