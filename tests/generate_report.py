"""Enhanced test runner that loads user journal and generates JSON report."""

import os
import json
import sys
import pprint

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from data.journal_parser import parse_journal
from data.data_processor import process_data
from insights.performance_tracker import track_performance
from models.risk_analyzer import analyze_risk
from insights.psychology_analyzer import analyze_psychology
from models.nlp_analyzer import analyze_sentiment_batch
from models.pattern_detector import detect_patterns

ROOT = os.path.dirname(os.path.dirname(__file__))
SAMPLE = os.path.join(ROOT, "data", "sample_journals", "sample_journal.csv")
USER_JOURNAL = os.path.join(
    os.path.expanduser("~"), "Documents", "Trading", "Trading_Journal_Original.xlsx"
)
RESULTS_DIR = os.path.join(ROOT, "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

pp = pprint.PrettyPrinter(indent=2)


def analyze_journal(path, label="Journal"):
    """Load and analyze a journal file, return structured results."""
    if not os.path.exists(path):
        print(f"[SKIP] {label} not found: {path}")
        return None

    print(f"\n=== Analyzing {label} ===")
    print(f"File: {path}")

    try:
        df = parse_journal(path)
        print(f"Loaded {len(df)} trades")

        df = process_data(df)
        print(f"Data processed successfully")

        # Performance
        perf = track_performance(df)
        print("\nPerformance Metrics:")
        pp.pprint(perf["metrics"])

        # Risk
        risk = analyze_risk(df, account_balance=10000.0)
        print("\nRisk Analysis:")
        pp.pprint(risk["metrics"])

        # Sentiment
        texts = df["notes"].fillna("").tolist()
        sentiment = analyze_sentiment_batch(texts)

        # Psychology
        psycho = analyze_psychology(df, sentiment_results=sentiment)
        print("\nPsychology Analysis:")
        pp.pprint(psycho)

        # Patterns
        patterns = detect_patterns(df)
        print("\nPattern Detection (top setups):")
        print(patterns.to_string() if hasattr(patterns, "to_string") else str(patterns))

        # Aggregate report
        report = {
            "label": label,
            "file": path,
            "trade_count": int(len(df)),
            "date_range": {
                "start": str(df["date"].min()) if "date" in df.columns else None,
                "end": str(df["date"].max()) if "date" in df.columns else None,
            },
            "performance": perf["metrics"],
            "risk": risk["metrics"],
            "psychology": psycho,
            "patterns": patterns.to_dict(orient="records")
            if hasattr(patterns, "to_dict")
            else [],
        }

        return report

    except Exception as e:
        print(f"[ERROR] Failed to analyze {label}: {e}")
        import traceback

        traceback.print_exc()
        return None


def main():
    print("=" * 70)
    print("QuantCoach - Trading Journal Analysis Pipeline")
    print("=" * 70)

    # Analyze sample
    sample_report = analyze_journal(SAMPLE, "Sample Journal")

    # Analyze user journal
    user_report = analyze_journal(USER_JOURNAL, "User Trading Journal")

    # Save reports
    combined = {
        "timestamp": str(__import__("datetime").datetime.now()),
        "sample": sample_report,
        "user": user_report,
    }

    report_path = os.path.join(RESULTS_DIR, "quantcoach_analysis_report.json")
    with open(report_path, "w") as f:
        json.dump(combined, f, indent=2, default=str)

    print(f"\n✓ Report saved to: {report_path}")


if __name__ == "__main__":
    main()
