"""Tests for the checkpoint manager."""

import json
import tempfile
from pathlib import Path

from src.utils.checkpoint import CheckpointManager


def test_checkpoint_saves_at_interval():
    """Checkpoint file is created when the interval is reached."""
    with tempfile.TemporaryDirectory() as tmpdir:
        mgr = CheckpointManager(output_dir=tmpdir, temp_file="ckpt.json", interval=2)

        data = [{"Title": "Paper A"}]
        mgr.maybe_save(data)
        assert not (Path(tmpdir) / "ckpt.json").exists()

        data.append({"Title": "Paper B"})
        mgr.maybe_save(data)
        assert (Path(tmpdir) / "ckpt.json").exists()

        saved = json.loads((Path(tmpdir) / "ckpt.json").read_text())
        assert len(saved) == 2


def test_checkpoint_force_save():
    """force_save writes regardless of interval counter."""
    with tempfile.TemporaryDirectory() as tmpdir:
        mgr = CheckpointManager(output_dir=tmpdir, temp_file="ckpt.json", interval=100)

        data = [{"Title": "Paper A"}]
        mgr.force_save(data)
        assert (Path(tmpdir) / "ckpt.json").exists()


def test_checkpoint_disabled():
    """No file is created when checkpointing is disabled."""
    with tempfile.TemporaryDirectory() as tmpdir:
        mgr = CheckpointManager(output_dir=tmpdir, temp_file="ckpt.json", interval=1, enabled=False)

        mgr.maybe_save([{"Title": "Paper A"}])
        assert not (Path(tmpdir) / "ckpt.json").exists()
