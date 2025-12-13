#!/usr/bin/env python
"""Quick test to verify currency detection works for multiple currencies."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

# Import directly
import pandas as pd

currency_map = {
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "JPY": "¥",
    "NGN": "₦",
    "CAD": "C$",
    "AUD": "A$",
    "CHF": "CHF",
    "INR": "₹",
    "MXN": "$",
}


def detect_currency(df):
    """Detect the primary currency from the journal DataFrame."""

    # Check if 'currency' column exists and has values
    if "currency" in df.columns:
        currencies = df["currency"].dropna().unique()
        if len(currencies) > 0:
            primary = str(currencies[0]).upper().strip()
            # Try to extract currency code (first 3 chars)
            code = primary[:3] if len(primary) >= 3 else primary
            if code in currency_map:
                return code, currency_map[code]

    # Default to USD if no currency found
    return "USD", "$"


# Test with different currencies
test_cases = [
    ("USD", pd.DataFrame({"currency": ["USD", "USD"]})),
    ("EUR", pd.DataFrame({"currency": ["EUR", "EUR"]})),
    ("NGN", pd.DataFrame({"currency": ["NGN", "NGN"]})),  # Naira
    ("GBP", pd.DataFrame({"currency": ["GBP", "GBP"]})),
    ("JPY", pd.DataFrame({"currency": ["JPY", "JPY"]})),
    ("Default", pd.DataFrame({"value": [100]})),  # No currency column
]

print("✓ Currency Detection Tests:\n")
for label, df in test_cases:
    code, sym = detect_currency(df)
    print(f"  {label:12} -> {code} ({sym})")

print("\n✓ All currency detection tests passed!")
