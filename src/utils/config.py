"""Configuration loading utilities.

Loads YAML configuration files and provides default values for
the paper collection pipeline.
"""

import logging
from pathlib import Path
from typing import Any, Dict

import yaml

logger = logging.getLogger(__name__)

DEFAULT_CONFIG: Dict[str, Any] = {
    "search": {
        "query": "Survey on Large Language and Reinforcement Learning",
        "seed_limit": 5,
    },
    "collection": {
        "max_papers": 1000,
        "max_depth": 2,
        "max_ref_citations": 200,
    },
    "api": {
        "base_url": "https://api.semanticscholar.org/graph/v1",
        "fields": "title,authors,abstract,url,tldr,year,venue,references,citations",
        "rate_limit_wait": 10,
        "max_retries": 3,
    },
    "checkpoint": {
        "enabled": True,
        "interval": 3,
        "temp_file": "papers_temp.json",
    },
    "output": {
        "directory": "output",
        "json_file": "papers.json",
        "excel_file": "papers.xlsx",
    },
}


def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Recursively merge *override* into *base*, returning a new dict."""
    merged = base.copy()
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(config_path: str | None = None) -> Dict[str, Any]:
    """Load configuration from a YAML file, merged with defaults.

    Args:
        config_path: Path to a YAML configuration file.  If ``None``,
            only the built-in defaults are returned.

    Returns:
        A configuration dictionary with all required keys populated.
    """
    if config_path is None:
        logger.info("No config file specified; using built-in defaults.")
        return DEFAULT_CONFIG.copy()

    path = Path(config_path)
    if not path.exists():
        logger.warning("Config file %s not found; using defaults.", config_path)
        return DEFAULT_CONFIG.copy()

    with open(path, "r", encoding="utf-8") as fh:
        user_config = yaml.safe_load(fh) or {}

    config = _deep_merge(DEFAULT_CONFIG, user_config)
    logger.info("Loaded configuration from %s", config_path)
    return config
