"""Shared label order and checkpoint location for both local demos."""

import os
from pathlib import Path
from string import ascii_uppercase

# ASLDataset builds the training indices by sorting the 28 folder names.
CLASS_NAMES = sorted([*ascii_uppercase, "DEL", "SPACE"])
ROOT = Path(__file__).resolve().parent
MODEL_PATH = Path(os.getenv("ASL_MODEL_PATH") or ROOT / "checkpoints/stage3_FINAL.pth")
