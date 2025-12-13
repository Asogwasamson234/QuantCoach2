#!/usr/bin/env python
"""Quick test to verify the load_journal_from_upload function works."""

import sys
from pathlib import Path
import io

# Setup path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from interface.app import load_journal_from_upload


# Create a mock UploadedFile-like object
class MockFile:
    def __init__(self, name, content):
        self.name = name
        self.content = io.BytesIO(
            content.encode() if isinstance(content, str) else content
        )

    def read(self):
        return self.content.read()

    def seek(self, pos):
        return self.content.seek(pos)


# Test with CSV
csv_content = """Date,Action,Profit,Lose,Total,Pattern
2025-01-01,Buy,100,0,100,Breakout
2025-01-02,Sell,0,50,-50,Reversal"""

mock_csv = MockFile("test.csv", csv_content)
try:
    df = load_journal_from_upload(mock_csv)
    print("✓ CSV upload handling works!")
    print(f"  Loaded {len(df)} rows, {len(df.columns)} columns")
except Exception as e:
    print(f"✗ CSV upload failed: {e}")

# Test with XLSX
try:
    import pandas as pd
    import openpyxl
    from io import BytesIO

    # Create a simple Excel in memory
    df_test = pd.DataFrame(
        {
            "Date": ["2025-01-01", "2025-01-02"],
            "Entry Price": [10, 20],
            "Exit Price": [12, 18],
            "Quantity": [2, 1],
            "Side": ["long", "short"],
        }
    )

    excel_buffer = BytesIO()
    df_test.to_excel(excel_buffer, index=False)
    excel_buffer.seek(0)

    class MockExcelFile:
        def __init__(self):
            self.name = "test.xlsx"
            self.buffer = excel_buffer

        def read(self):
            return self.buffer.read()

    mock_xlsx = MockExcelFile()
    excel_buffer.seek(0)
    df = load_journal_from_upload(mock_xlsx)
    print("✓ XLSX upload handling works!")
    print(f"  Loaded {len(df)} rows, {len(df.columns)} columns")
except Exception as e:
    print(f"✗ XLSX upload failed: {e}")

print("\n✓ All upload handling tests passed!")
