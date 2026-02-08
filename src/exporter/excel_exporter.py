"""Excel export for collected paper data.

Flattens the nested paper metadata into a tabular format
using pandas and writes it to an Excel spreadsheet.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

logger = logging.getLogger(__name__)


class ExcelExporter:
    """Exports collected papers to an Excel spreadsheet.

    The nested references/citations structure is flattened
    via ``pd.json_normalize`` for tabular readability.

    Args:
        output_dir: Directory to write the output file.
        filename: Name of the Excel output file.
    """

    def __init__(self, output_dir: str = "output", filename: str = "papers.xlsx") -> None:
        self.output_dir = Path(output_dir)
        self.filename = filename

    def export(self, data: List[Dict[str, Any]]) -> Path:
        """Write *data* to an Excel file.

        Args:
            data: List of paper metadata dicts.

        Returns:
            Path to the written file.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / self.filename

        df = pd.json_normalize(data)
        df.to_excel(str(output_path), index=False)

        logger.info("Exported %d papers to %s", len(data), output_path)
        return output_path
