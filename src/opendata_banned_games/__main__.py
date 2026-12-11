"""Convert $DATA_ROOT/input.csv to $DATA_ROOT/output.csv (python -m opendata_banned_games)."""

import os
import sys
from pathlib import Path

from opendata_banned_games.converter import ConversionError, convert

DATA_DIR = Path(os.environ.get("DATA_ROOT", "/data"))
INPUT_FILE = DATA_DIR / "input.csv"
OUTPUT_FILE = DATA_DIR / "output.csv"

if __name__ == "__main__":
    print(f"Reading: {INPUT_FILE}")
    try:
        convert(INPUT_FILE, OUTPUT_FILE)
    except ConversionError as exc:
        print(f"Conversion failed: {exc}", file=sys.stderr)
        sys.exit(1)
    print(f"Output written to: {OUTPUT_FILE}")
