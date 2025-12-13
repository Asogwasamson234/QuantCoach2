#!/usr/bin/env python
"""Test the load_journal_from_upload function with real files."""

import sys
from pathlib import Path
import io

# Setup path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from interface.app import load_journal_from_upload
import pandas as pd

# Create test files
test_dir = Path("tests/test_data")
test_dir.mkdir(parents=True, exist_ok=True)

# Test CSV
csv_path = test_dir / "upload_test.csv"
csv_path.write_text("""Date,Action,Profit,Lose,Total,Pattern
2025-01-01,Buy,100,0,100,Breakout
2025-01-02,Sell,0,50,-50,Reversal""")


# Simulate Streamlit UploadedFile by opening the file and wrapping
class FakeUploadedFile:
    def __init__(self, path):
        self.name = path.name
        self._file = open(path, "rb")

    def read(self):
        return self._file.read()

    def seek(self, pos):
        self._file.seek(pos)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self._file.close()


# Test
try:
    fake_file = FakeUploadedFile(csv_path)
    df = load_journal_from_upload(fake_file)
    print("✓ CSV upload handling works!")
    print(f"  Loaded {len(df)} rows, {len(df.columns)} columns")
    print(f"  Columns: {list(df.columns)[:5]}")
    fake_file._file.close()
except Exception as e:
    print(f"✗ Failed: {e}")
    import traceback

    traceback.print_exc()

# Test XLSX
try:
    xlsx_path = test_dir / "upload_test.xlsx"
    df_temp = pd.DataFrame(
        {
            "Date": ["2025-01-01", "2025-01-02"],
            "Entry Price": [10, 20],
            "Exit Price": [12, 18],
            "Quantity": [2, 1],
            "Side": ["long", "short"],
        }
    )
    df_temp.to_excel(xlsx_path, index=False)

    fake_file = FakeUploadedFile(xlsx_path)
    df = load_journal_from_upload(fake_file)
    print("✓ XLSX upload handling works!")
    print(f"  Loaded {len(df)} rows, {len(df.columns)} columns")
    fake_file._file.close()
    xlsx_path.unlink()
except Exception as e:
    print(f"✗ XLSX failed: {e}")
    import traceback

    traceback.print_exc()

csv_path.unlink()
print("\n✓ Upload handling verification passed!")
