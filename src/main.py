
from pathlib import Path
from converter import convert_csv

DATA_DIR = Path("/data")
INPUT_FILE = DATA_DIR / "input.csv"
OUTPUT_FILE = DATA_DIR / "output.csv"

if __name__ == "__main__":
    print(f"Reading: {INPUT_FILE}")

    convert_csv(INPUT_FILE, OUTPUT_FILE)

    print(f"Output written to: {OUTPUT_FILE}")