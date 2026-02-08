"""Tests for configuration loading."""

import tempfile
from pathlib import Path

import yaml

from src.utils.config import DEFAULT_CONFIG, load_config


def test_load_config_defaults():
    """Loading without a file returns the default configuration."""
    config = load_config(None)
    assert config["search"]["query"] == DEFAULT_CONFIG["search"]["query"]
    assert config["collection"]["max_papers"] == 1000


def test_load_config_missing_file():
    """A missing config path falls back to defaults."""
    config = load_config("/nonexistent/path.yaml")
    assert config == DEFAULT_CONFIG


def test_load_config_override():
    """User values override defaults while preserving unset keys."""
    override = {"search": {"query": "custom query"}}

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as fh:
        yaml.dump(override, fh)
        tmp_path = fh.name

    config = load_config(tmp_path)
    assert config["search"]["query"] == "custom query"
    assert config["search"]["seed_limit"] == DEFAULT_CONFIG["search"]["seed_limit"]
    Path(tmp_path).unlink()
