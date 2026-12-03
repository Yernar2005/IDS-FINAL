"""Loading the raw MQTTEEB-D loops (shared by notebooks 01 and 02)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_raw_loops(paths: list[Path]) -> pd.DataFrame:
    """Read loop CSVs as-is and stack them; adds `loop` (file number). Raw files are not modified."""
    frames = []
    for path in paths:
        loop_id = int(path.stem.split("_")[-1])      # 'MQTTEEB-D_dataset_loop_3' -> 3
        part = pd.read_csv(path, low_memory=False)
        part.insert(0, "loop", loop_id)
        frames.append(part)
    raw = pd.concat(frames, ignore_index=True)
    assert len(raw) == sum(len(f) for f in frames)   # concat did not lose or duplicate rows
    return raw
