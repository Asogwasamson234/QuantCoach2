import pandas as pd

df = pd.read_excel(r"C:\Users\hp\Documents\Trading\Trading_Journal_Original.xlsx")
print("Columns:", list(df.columns))
print("\nFirst 5 rows:")
print(df.head())

if "Profit" in df.columns:
    print(f"\nProfit range: {df['Profit'].min()} to {df['Profit'].max()}")
if "Lose" in df.columns:
    print(f"Lose range: {df['Lose'].min()} to {df['Lose'].max()}")
