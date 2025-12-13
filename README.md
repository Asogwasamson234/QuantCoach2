<<<<<<< HEAD
QuantCoach - CLI Usage

Quickstart

- Analyze a journal file and show pattern summary:

```powershell
python interface/cli.py "C:\path\to\your\journal.csv" --show-patterns
```

- Save processed canonical CSV:

```powershell
python interface/cli.py "C:\path\to\your\journal.xlsx" -o output/processed.csv
```

Auto-discovery

If you don't pass a journal path, or the provided path doesn't exist, the CLI will try to auto-discover common sample files in `data/`, `Trading/`, and your `Documents/Trading` folders.

Files:

- `interface/cli.py` - simple CLI entrypoint
- `data/journal_parser.py` - journal parsing & mapping utilities
- `data/data_processor.py` - numeric normalization & PnL/return computation

Next steps

- Add a small web UI (Flask or Streamlit)
- Add unit tests for parser/processor with multiple journal formats

# QuantCoach - AI Trading Assistant

An intelligent AI-powered trading journal analysis platform that helps traders improve their performance by analyzing trading behavior, detecting patterns, providing psychology insights, and backtesting strategies using historical market data from yfinance.

## What QuantCoach Does for Traders

### Core Features

1. **Journal Management & Data Import**
   - Import trading journals from Excel/CSV files
   - Parse structured trade data: entry/exit dates, prices, emotions, trade types
   - Store all trader data locally as Excel files (complete privacy)

2. **Emotion & Sentiment Analysis**
   - Analyze emotional tone in trader's written notes using DistilBERT NLP
   - Extract emotions: confidence, fear, regret, greed, overconfidence
   - Identify how emotions impact trading decisions and outcomes

3. **Pattern Recognition**
   - Detect recurring successful and losing trade setups
   - Identify trader-specific strengths and weaknesses
   - Cluster similar trades to find repeatable patterns
   - Suggest which setups have highest win rates

4. **Risk Assessment & Metrics**
   - Calculate: Sharpe ratio, max drawdown, win rate, profit factor
   - Analyze position sizing vs account risk
   - Flag overleverage, revenge trading, and impulsive trades
   - Track risk exposure per trade

5. **Performance Tracking Dashboard**
   - Aggregate P&L, win rate, average win/loss ratios
   - Track performance trends (daily, weekly, monthly)
   - Compare against benchmarks (S&P 500, etc.)
   - Identify best/worst performing periods and strategies

6. **Trading Psychology Insights**
   - Correlate emotional state with trade profitability
   - Identify behavioral issues (revenge trading, overtrading)
   - Suggest mental discipline improvements
   - Track trader progress on behavioral goals

7. **Strategy Advisor**
   - Provide personalized recommendations based on trader strengths/weaknesses
   - Suggest portfolio adjustments and risk reduction strategies
   - Recommend focus areas for improvement
   - Validate trader's trading rules

8. **Backtesting Engine**
   - Test trader's identified patterns on historical price data
   - Download free historical data from yfinance
   - Support manual CSV uploads of price data
   - Show projected returns if strategy is executed consistently
   - Validate strategy viability before live trading

9. **Web Dashboard & Reports**
   - Interactive dashboard showing key metrics and insights
   - Charts for performance visualization
   - Export performance reports (PDF/Excel)
   - Settings for uploading journals and managing data

10. **Currency Pair Support**
    - Currency pairs supported: QuantCoach supports both equities (tickers like `AAPL`) and
    currency pairs (e.g., `EUR/USD`, `EURUSD`, `USD-JPY`). The parser normalizes common
    pair formats into uppercase identifiers (e.g., `EUR/USD` -> `EURUSD`).

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Running QuantCoach

```bash
python main.py --mode analyze
```

### Execution Modes

```bash
python main.py --mode analyze    # Analyze trader journals and generate insights
python main.py --mode backtest   # Backtest identified patterns on historical data
python main.py --mode advise     # Get personalized trading recommendations
```

## Project Architecture

### Data Flow

```
1. Trader uploads journal (Excel/CSV)
   ↓
2. Data Processing: journal_parser.py extracts structured trade data
   ↓
3. Local Storage: Save to Excel file in data/sample_journals/
   ↓
4. Analysis Pipeline:
   - NLP: Sentiment analysis of trader notes
   - Pattern Detection: Find recurring setups
   - Risk Analysis: Calculate performance metrics
   - Psychology: Emotional correlation with outcomes
   ↓
5. Price Data: Download historical data from yfinance or upload CSV
   ↓
6. Backtesting: Test identified patterns against price data
   ↓
7. Insights Generation: Generate personalized recommendations
   ↓
8. Web Dashboard: Display results and metrics to trader
```

### Module Breakdown

| Module | Purpose |
|--------|---------|
| `journal_parser.py` | Parse Excel/CSV journal files → extract structured trade data |
| `data_processor.py` | Clean, validate, and store trade data locally |
| `nlp_analyzer.py` | Sentiment analysis of trader notes using DistilBERT |
| `pattern_detector.py` | Find recurring, profitable trade setups |
| `risk_analyzer.py` | Calculate risk metrics: Sharpe, drawdown, win rate |
| `performance_tracker.py` | Aggregate and track P&L and performance trends |
| `psychology_analyzer.py` | Correlate emotions with trade outcomes |
| `strategy_advisor.py` | Generate personalized trading recommendations |
| `backtest_simulator.py` | Test strategies on yfinance historical data |
| `api.py` | REST API for all analysis operations |
| `web_app.py` | Flask web dashboard for visualization |

## Technology Stack

- **Data Storage**: Excel files (openpyxl, pandas) - Local storage only
- **NLP**: DistilBERT via transformers library
- **Historical Price Data**: yfinance for free OHLCV data + CSV uploads
- **Data Analysis**: pandas, numpy, scikit-learn
- **Backtesting**: Custom simulator using numpy
- **Visualization**: matplotlib, seaborn, plotly
- **Backend API**: Flask
- **Frontend**: Flask templates with HTML/CSS/JavaScript

## Key Features

✅ **Privacy First**: All trader data stored locally as Excel files (no cloud, no server)
✅ **No Real-time Trading**: Historical analysis only, no broker integration
✅ **Free Price Data**: yfinance integration for unlimited historical market data
✅ **Multiple Data Sources**: Support for Excel, CSV, and yfinance data imports
✅ **Comprehensive Analytics**: Emotion tracking, pattern detection, risk metrics
✅ **AI-Powered Insights**: DistilBERT sentiment analysis + custom ML models
✅ **Backtesting**: Validate trading strategies on historical data
✅ **REST API**: Programmatic access to all analysis functions
✅ **Web Dashboard**: Interactive visualization of metrics and insights

## Data Flow Architecture

1. Trader uploads journal (Excel/CSV)
   ↓
2. Data Processing: journal_parser.py extracts structured trade data
   ↓
3. Local Storage: Save to Excel file in data/sample_journals/
   ↓
4. Analysis Pipeline:
   - NLP: Sentiment analysis of notes
   - Pattern Detection: Find recurring setups
   - Risk Analysis: Calculate metrics
   - Psychology: Emotional correlation
   ↓
5. yfinance Integration: Download historical price data
   ↓
6. Backtesting: Test identified patterns against price data
   ↓
7. Insights Generation: Generate recommendations
   ↓
8. Web Dashboard: Display results and metrics to trader



# Interactive mode (discover and select files)

python quantcoach_cli.py --interactive

# Comprehensive analysis with rich output

python quantcoach_cli.py trades.csv --mode comprehensive --format rich

# Export detailed JSON report

python quantcoach_cli.py journal.xlsx --format json --output report.json

# Professional benchmark comparison

python quantcoach_cli.py --mode advanced --benchmark professional

# Export processed data

python quantcoach_cli.py --export-data processed.parquet --export-format parquet

# Quick analysis for scripting

python quantcoach_cli.py --mode quick --format csv --quiet > metrics.csv
=======
# QunatCoach
>>>>>>> cf6ff5879e96dda376ec28e758194ec42dccd6db
