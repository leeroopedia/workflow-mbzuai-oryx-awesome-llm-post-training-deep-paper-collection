"""Checkpoint manager for crash-recovery during paper collection.

Writes intermediate results to a temporary JSON file at regular
intervals so that progress is not lost on interruption.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class CheckpointManager:
    """Manages periodic saving of collected paper data.

    Args:
        output_dir: Directory where the checkpoint file is written.
        temp_file: Name of the checkpoint file.
        interval: Save a checkpoint every *interval* papers.
        enabled: Whether checkpointing is active.
    """

    def __init__(
        self,
        output_dir: str = "output",
        temp_file: str = "papers_temp.json",
        interval: int = 3,
        enabled: bool = True,
    ) -> None:
        self.output_dir = Path(output_dir)
        self.temp_file = self.output_dir / temp_file
        self.interval = interval
        self.enabled = enabled
        self._papers_since_last: int = 0

    def maybe_save(self, data: List[Dict[str, Any]]) -> None:
        """Save a checkpoint if the interval threshold has been reached.

        Args:
            data: The current list of collected paper records.
        """
        if not self.enabled:
            return

        self._papers_since_last += 1
        if self._papers_since_last >= self.interval:
            self._write(data)
            self._papers_since_last = 0

    def force_save(self, data: List[Dict[str, Any]]) -> None:
        """Unconditionally write a checkpoint.

        Args:
            data: The current list of collected paper records.
        """
        if self.enabled:
            self._write(data)

    def _write(self, data: List[Dict[str, Any]]) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        with open(self.temp_file, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=4)
        logger.info("Checkpoint saved: %d papers -> %s", len(data), self.temp_file)
