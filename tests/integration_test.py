"""Integration test: full pipeline with strategy advice and backtesting."""

import os
import sys
import pprint

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from data.journal_parser import parse_journal
from data.data_processor import process_data
from insights.performance_tracker import track_performance
from models.risk_analyzer import analyze_risk
from insights.psychology_analyzer import analyze_psychology
from models.pattern_detector import detect_patterns
from insights.strategy_advisor import get_strategy_advice
from evaluation.backtest_simulator import run_backtest

ROOT = os.path.dirname(os.path.dirname(__file__))
SAMPLE = os.path.join(ROOT, "data", "sample_journals", "sample_journal.csv")

pp = pprint.PrettyPrinter(indent=2)


def run_full_pipeline():
    """Run full analysis pipeline including advice and backtesting."""
    print("=" * 70)
    print("QuantCoach - Full Integration Test")
    print("=" * 70)

    # Load and process
    print("\n[1] Loading journal...")
    df = parse_journal(SAMPLE)
    df = process_data(df)
    print(f"Loaded {len(df)} trades")

    # Analysis
    print("\n[2] Running analyses...")
    perf = track_performance(df)
    risk = analyze_risk(df, account_balance=10000.0)
    psycho = analyze_psychology(df)
    patterns = detect_patterns(df)

    # Strategy Advice
    print("\n[3] Generating strategy advice...")
    advice = get_strategy_advice(
        performance_metrics=perf["metrics"],
        risk_metrics=risk["metrics"],
        psychology_metrics=psycho,
        patterns=patterns.to_dict(orient="records")
        if hasattr(patterns, "to_dict")
        else [],
    )

    print("\nStrategy Recommendations:")
    pp.pprint(advice)

    # Backtesting (note: skipped if no symbol/price columns available)
    print("\n[4] Backtesting (if symbol/price data available)...")
    if "symbol" in df.columns:
        aapl_trades = df[df["symbol"].str.contains("AAPL", case=False, na=False)]
        if not aapl_trades.empty:
            backtest_results = run_backtest(
                trades_df=aapl_trades,
                symbol="AAPL",
                start_date="2025-12-01",
                end_date="2025-12-10",
                initial_capital=10000.0,
            )
            print(f"Backtest Status: {backtest_results.get('status')}")
            if backtest_results.get("status") == "success":
                print(f"  Final Equity: ${backtest_results.get('final_equity', 0):.2f}")
                print(f"  Total Return: {backtest_results.get('total_return_pct')}")
                print(f"  Max Drawdown: {backtest_results.get('max_drawdown', 0):.2%}")
                print(f"  Trades Simulated: {backtest_results.get('trades_simulated')}")
            else:
                print(f"  Error: {backtest_results.get('error')}")
    else:
        print("  Skipped - journal does not contain symbol/price data for backtesting")

    print("\n" + "=" * 70)
    print("Integration test complete!")
    print("=" * 70)


if __name__ == "__main__":
    run_full_pipeline()
