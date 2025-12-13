import sys

sys.path.insert(0, ".")

import pandas as pd
from interface.app import detect_currency
from data.journal_parser import _map_columns
from data.data_processor import process_data

# Test 1: Trading_Journal_Original.xlsx
print("Test 1: Trading_Journal_Original.xlsx")
df1 = pd.read_excel(r"C:\Users\hp\Documents\Trading\Trading_Journal_Original.xlsx")
df1_mapped = _map_columns(df1)
df1_processed = process_data(df1_mapped)
code1, sym1 = detect_currency(df1_processed)
print(f"  Detected: {code1} ({sym1})")
print(
    f"  Max P&L: {df1_processed['pnl'].abs().max() if 'pnl' in df1_processed.columns else 'N/A'}"
)

# Test 2: Naira sample
print("\nTest 2: sample_naira_journal.csv")
df2 = pd.read_csv("data/sample_naira_journal.csv")
df2_mapped = _map_columns(df2)
df2_processed = process_data(df2_mapped)
code2, sym2 = detect_currency(df2_processed)
print(f"  Detected: {code2} ({sym2})")
print(
    f"  Max P&L: {df2_processed['pnl'].abs().max() if 'pnl' in df2_processed.columns else 'N/A'}"
)

# Test 3: USD sample (small values)
print("\nTest 3: sample_journal.csv (USD)")
df3 = pd.read_csv("data/sample_journals/sample_journal.csv")
df3_mapped = _map_columns(df3)
df3_processed = process_data(df3_mapped)
code3, sym3 = detect_currency(df3_processed)
print(f"  Detected: {code3} ({sym3})")
print(
    f"  Max P&L: {df3_processed['pnl'].abs().max() if 'pnl' in df3_processed.columns else 'N/A'}"
)

print("\n✓ All tests completed!")
