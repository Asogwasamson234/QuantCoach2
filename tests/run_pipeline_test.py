"""Small test runner to validate parsing, processing, risk and psychology analysis."""

import os
import pprint

from data.journal_parser import parse_journal
from data.data_processor import process_data
from insights.performance_tracker import track_performance
from models.risk_analyzer import analyze_risk
from insights.psychology_analyzer import analyze_psychology
from models.nlp_analyzer import analyze_sentiment_batch

ROOT = os.path.dirname(os.path.dirname(__file__))
SAMPLE = os.path.join(ROOT, "data", "sample_journals", "sample_journal.csv")
USER_JOURNAL = os.path.join(
    os.path.expanduser("~"), "Documents", "Trading", "Trading_Journal_Original"
)

pp = pprint.PrettyPrinter(indent=2)


def try_load(path):
    if os.path.exists(path):
        print(f"Loading journal: {path}")
        df = parse_journal(path)
        df = process_data(df)
        return df
    else:
        print(f"Journal not found: {path}")
        return None


def main():
    print("=== Running QuantCoach pipeline smoke test ===")
    df = try_load(SAMPLE)
    user_df = try_load(USER_JOURNAL)

    if df is not None:
        print("\n-- Performance Tracking --")
        perf = track_performance(df)
        pp.pprint(perf["metrics"])

        print("\n-- Risk Analysis --")
        risk = analyze_risk(df, account_balance=10000.0)
        pp.pprint(risk["metrics"])

        print("\n-- Psychology Analysis --")
        # run simple sentiment on notes
        texts = df["notes"].fillna("").tolist()
        sentiment = analyze_sentiment_batch(texts)
        psycho = analyze_psychology(df, sentiment_results=sentiment)
        pp.pprint(psycho)

    if user_df is not None:
        print("\nUser journal loaded; running same analyses on user file...")
        # For demo, only run basic counts
        print(user_df.head())


if __name__ == "__main__":
    main()
