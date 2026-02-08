"""JSON export for collected paper data.

Writes the full nested paper corpus to a JSON file,
preserving the hierarchical reference/citation structure.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class JSONExporter:
    """Exports collected papers to a JSON file.

    Args:
        output_dir: Directory to write the output file.
        filename: Name of the JSON output file.
    """

    def __init__(self, output_dir: str = "output", filename: str = "papers.json") -> None:
        self.output_dir = Path(output_dir)
        self.filename = filename

    def export(self, data: List[Dict[str, Any]]) -> Path:
        """Write *data* to a JSON file.

        Args:
            data: List of paper metadata dicts.

        Returns:
            Path to the written file.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / self.filename

        with open(output_path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=4)

        logger.info("Exported %d papers to %s", len(data), output_path)
        return output_path
