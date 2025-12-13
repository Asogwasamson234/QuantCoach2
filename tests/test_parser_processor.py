import os
import unittest
from pathlib import Path
import sys
import json

# Ensure project imports work
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data.journal_parser import parse_journal
from data.data_processor import process_data


class TestParserProcessor(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = Path("tests/test_data")
        self.tmp_dir.mkdir(parents=True, exist_ok=True)

        # Format A: profit/loss/total style
        self.a_path = self.tmp_dir / "journal_format_a.csv"
        self.a_path.write_text(
            "Date,Action,Profit,Lose,Total,Pattern\n"
            "2025-01-01,Buy,100,0,100,Breakout\n"
            "2025-01-02,Sell,0,50,-50,Reversal\n"
        )

        # Format B: entry/exit/quantity style
        self.b_path = self.tmp_dir / "journal_format_b.csv"
        self.b_path.write_text(
            "date,entry price,exit price,quantity,side,pattern\n"
            "2025-01-03,10,12,2,long,Trend\n"
            "2025-01-04,20,18,1,short,MeanRevert\n"
        )

    def test_format_a_pnl_and_return(self):
        df = parse_journal(str(self.a_path))
        df = process_data(df)
        # Expect pnl equal to total column
        self.assertIn("pnl", df.columns)
        self.assertEqual(df.loc[0, "pnl"], 100.0)
        self.assertEqual(df.loc[1, "pnl"], -50.0)

    def test_format_b_pnl_and_return(self):
        df = parse_journal(str(self.b_path))
        df = process_data(df)
        # First: (12-10)*2 = 4
        self.assertAlmostEqual(df.loc[0, "pnl"], 4.0)
        # Second: short -> base = (18-20)*1 = -2 -> short invert -> 2
        self.assertAlmostEqual(df.loc[1, "pnl"], 2.0)

    def tearDown(self):
        # cleanup
        for f in self.tmp_dir.glob("journal_format_*.csv"):
            try:
                f.unlink()
            except Exception:
                pass


if __name__ == "__main__":
    unittest.main()
