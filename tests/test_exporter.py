"""Tests for JSON and Excel exporters."""

import json
import tempfile
from pathlib import Path

from src.exporter.json_exporter import JSONExporter
from src.exporter.excel_exporter import ExcelExporter


SAMPLE_DATA = [
    {
        "Title": "Test Paper",
        "Authors": "Alice, Bob",
        "Abstract": "A test abstract.",
        "TL;DR": "A test.",
        "Publication Year": 2024,
        "Venue (Conference/Journal)": "NeurIPS",
        "Link": "https://example.com",
        "References": [],
        "Citations": [],
    }
]


def test_json_export():
    """JSON exporter writes valid JSON."""
    with tempfile.TemporaryDirectory() as tmpdir:
        exporter = JSONExporter(output_dir=tmpdir, filename="out.json")
        path = exporter.export(SAMPLE_DATA)

        assert path.exists()
        loaded = json.loads(path.read_text())
        assert len(loaded) == 1
        assert loaded[0]["Title"] == "Test Paper"


def test_excel_export():
    """Excel exporter writes a readable .xlsx file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        exporter = ExcelExporter(output_dir=tmpdir, filename="out.xlsx")
        path = exporter.export(SAMPLE_DATA)
        assert path.exists()
        assert path.stat().st_size > 0
