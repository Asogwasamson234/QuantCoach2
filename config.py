"""Configuration settings for QuantCoach - AI Trading Assistant"""

import os

# Project paths
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
JOURNAL_DIR = os.path.join(DATA_DIR, "sample_journals")
MODELS_DIR = os.path.join(PROJECT_ROOT, "models/trained_models")

# Ensure directories exist
os.makedirs(JOURNAL_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# Logging
LOG_LEVEL = "INFO"

# NLP Configuration
NLP_MODEL = "distilbert-base-uncased"
SENTIMENT_EMOTIONS = ["confidence", "fear", "regret", "greed", "overconfidence"]

# Data Processing
EXCEL_FILE_FORMAT = ".xlsx"
CSV_FILE_FORMAT = ".csv"

# Backtesting Configuration
BACKTEST_INITIAL_CAPITAL = 10000
BACKTEST_COMMISSION = 0.001  # 0.1%
BACKTEST_SLIPPAGE = 0.0001  # Price impact

# Price Data Sources
YFINANCE_ENABLED = True
DEFAULT_TIMEFRAME = "1d"  # Daily data
MAX_HISTORY_DAYS = 2520  # ~10 years

# Risk Management
SHARPE_RATIO_TARGET = 1.0
MAX_DRAWDOWN_THRESHOLD = 0.20  # 20%
MIN_WIN_RATE = 0.50  # 50%

# Psychology Analysis
TRACK_EMOTIONS = True
EMOTION_CORRELATION_THRESHOLD = 0.3

# API Configuration
API_HOST = "127.0.0.1"
API_PORT = 5000
API_DEBUG = False

# Web App Configuration
WEB_THEME = "light"  # light or dark
CHARTS_THEME = "plotly_white"
