"""Trading Journal AI - Universal Journal Parsing Utilities

This module provides robust helpers to load trader journal files (Excel or CSV)
and convert them into a canonical pandas.DataFrame for downstream processing.
The parser uses a forgiving approach to map common and highly-varied user-defined
column names to the canonical schema.
"""

import os
from typing import List, Dict, Any, Union
import logging

import pandas as pd

logger = logging.getLogger(__name__)


# --- CANONICAL SCHEMA DEFINITION ---

# Define the standard columns used across all analysis modules (performance, risk, psychology).
CANONICAL_COLUMNS = [
    # Metadata / Temporal
    "trade_id",
    "date",  # Primary trade date or entry date (datetime object)
    "year",
    "month",
    "time_entry",
    "time_exit",
    "trade_duration_seconds",
    # Instrument / Market
    "symbol",
    "instrument",
    "currency",
    "asset",
    # Trade Specifics
    "action",  # General action (e.g., OPEN, CLOSE)
    "side",  # Normalized direction (long/short)
    "direction",  # User-defined direction
    "chart_timeframe",
    "entry_price",
    "exit_price",
    "position_size",  # Absolute size (e.g., lot size, shares)
    "quantity",
    # PnL / Risk
    "pip_size",
    "profit",  # User's positive PnL column
    "loss",  # User's negative PnL column
    "gross_pnl",
    "net_pnl",
    "total",
    "pnl",  # **CRITICAL**: Final net PnL (profit - loss)
    "risk_amount",  # Dollar amount risked on the trade
    "max_adverse_excursion",  # MAE
    # Strategy / Pattern
    "pattern",
    "strategy",
    "setup",
    # Psychology / Notes
    "reason_entry",
    "reason_exit",
    "emotion_entry",
    "emotion_exit",
    "pre_trade_emotion",
    "in_trade_emotion",
    "journal_notes",
    "description",
    "notes",
    # Scoring / Compliance
    "adherence_to_plan",
    "trade_quality_score",
    "grade",
    "screenshot_link",
    "setup_image",
    "next_step",
]


def _map_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Attempts to map diverse user column names to the canonical schema.

    The mapping is case-insensitive and checks for common variations and typos.
    """
    mapping: Dict[str, str] = {}
    # Convert all columns to lowercase for case-insensitive matching,
    # mapping lowercase name back to the original column name.
    lower_cols: Dict[str, str] = {c.lower().strip(): c for c in df.columns}

    # Define robust candidates list for mapping
    candidates = {
        # Temporal
        "trade_id": ["trade id", "id", "trade_id", "transaction_id", "order id"],
        "date": [
            "date",
            "entry date",
            "trade_date",
            "timestamp",
            "trade date",
            "date (entry)",
        ],
        "year": ["year", "yr"],
        "month": ["month", "mon"],
        "chart_timeframe": ["chart timeframe", "timeframe", "time frame", "tf"],
        "time_entry": ["time (entry)", "entry_time", "entry time"],
        "time_exit": ["time (exit)", "exit_time", "exit time"],
        # Instrument / Market
        "symbol": ["symbol", "asset", "instrument", "ticker", "pair", "currency pair"],
        "currency": ["currency", "forex_pair", "pair"],
        # Trade Specifics
        "side": [
            "side",
            "direction",
            "buy/sell",
            "action",
            "position_type",
            "buy/long",
            "sell/short",
        ],
        "entry_price": ["entry price", "entry_price", "entry", "entry_level"],
        "exit_price": ["exit price", "exit_price", "exit", "exit_level"],
        "position_size": ["position size", "position_size", "position", "size"],
        "quantity": ["quantity", "qty", "shares", "lots"],
        "pip_size": ["pip size", "pip_size", "pip", "point value"],
        "risk_amount": ["risk amount", "max loss", "max_loss", "stop loss size"],
        "max_adverse_excursion": ["max adverse excursion", "mae", "worst excursion"],
        # PnL (Prioritizing specific PnL components)
        "profit": ["profit", "gain", "gross pnl (positive)", "pnl_plus"],
        "loss": [
            "loss",
            "lose",
            "gross loss (negative)",
            "pnl_minus",
            "loss ($)",
        ],  # Explicitly includes 'Lose' from user journal
        "gross_pnl": ["gross pnl", "gross_pnl"],
        "net_pnl": ["net pnl", "net_pnl", "net", "net p&l"],
        "pnl": ["pnl", "total", "total_pnl", "result", "p&l"],  # Primary PnL target
        # Strategy / Pattern
        "pattern": [
            "pattern",
            "parttern",
            "setup",
            "setup name",
            "setup_type",
        ],  # Explicitly includes user's 'Parttern' typo
        "strategy": ["strategy", "strategy/setup", "strategy setup"],
        "setup": ["setup", "setup type"],
        # Psychology / Notes
        "reason_entry": ["reason for entry", "entry reason", "trade thesis"],
        "reason_exit": ["reason for exit", "exit reason"],
        "emotion_entry": [
            "emotion at entry",
            "emotion_entry",
            "entry_emotion",
            "pre-trade emotion",
        ],
        "emotion_exit": [
            "emotion at exit",
            "emotion_exit",
            "exit_emotion",
            "post-trade emotion",
        ],
        "journal_notes": ["journal notes", "notes", "comments"],
        "description": ["description", "trade description"],
        # Scoring
        "adherence_to_plan": ["adherence to plan", "adherence", "plan adherence"],
        "trade_quality_score": ["trade quality score", "trade_quality"],
        "grade": ["grade", "setup grade"],
    }

    # Execute mapping
    for canon, options in candidates.items():
        for opt in options:
            normalized_opt = opt.lower().strip()
            if normalized_opt in lower_cols:
                mapping[lower_cols[normalized_opt]] = canon
                break

    if mapping:
        df = df.rename(columns=mapping)
        logger.info(f"Successfully mapped {len(mapping)} columns to canonical schema.")

    # Add any missing canonical columns with None/NaN values
    for col in CANONICAL_COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA

    # Select and reorder to canonical columns
    return df[CANONICAL_COLUMNS]


def parse_journal(
    journal_path: str, sheet_name: Union[str, int, None] = 0
) -> pd.DataFrame:
    """
    Loads a trading journal from an Excel or CSV file, performs column mapping,
    data cleaning, and PnL consolidation.

    Args:
        journal_path: Path to an Excel (.xls/.xlsx) or CSV file.
        sheet_name: Sheet name or number (0-indexed) for Excel files.

    Returns:
        pandas.DataFrame with canonical columns and normalized data.
    """
    if not os.path.exists(journal_path):
        raise FileNotFoundError(f"Journal file not found: {journal_path}")

    ext = os.path.splitext(journal_path)[1].lower()
    if ext in (".xls", ".xlsx"):
        df = pd.read_excel(journal_path, sheet_name=sheet_name)
    elif ext == ".csv":
        df = pd.read_csv(journal_path)
    else:
        raise ValueError("Unsupported journal file type - use .csv or .xlsx")

    # 1. Apply robust column mapping
    df = _map_columns(df)

    # 2. Critical PnL Consolidation
    # If the primary 'pnl' column is empty, attempt to calculate it from 'profit' and 'loss'.
    if "pnl" not in df.columns or df["pnl"].isnull().all():
        if "profit" in df.columns and "loss" in df.columns:
            # Ensure profit and loss are numeric for calculation
            profit = pd.to_numeric(df["profit"], errors="coerce").fillna(0)
            loss = pd.to_numeric(df["loss"], errors="coerce").fillna(0).abs()

            # PnL = Profit - Absolute Loss
            df["pnl"] = profit - loss
            logger.info(
                "Successfully calculated 'pnl' from 'profit' and 'loss' columns."
            )
        elif "net_pnl" in df.columns and df["net_pnl"].notna().any():
            # If PnL still missing, fall back to net_pnl
            df["pnl"] = pd.to_numeric(df["net_pnl"], errors="coerce")
            logger.info("Used 'net_pnl' as the primary 'pnl' column.")

    # Ensure PnL is numeric
    df["pnl"] = pd.to_numeric(df["pnl"], errors="coerce")

    # 3. Attempt to parse dates (Crucial for time-based analysis)
    try:
        # Use a list of potential date/time columns for maximum parsing success
        date_cols = ["date", "time_entry", "time_exit"]
        for col in date_cols:
            if col in df.columns and df[col].notna().any():
                df[col] = pd.to_datetime(df[col], errors="coerce")
        logger.info("Date columns successfully parsed.")
    except Exception:
        logger.warning(
            "Failed to parse dates in journal; continuing with existing types."
        )

    # 4. Normalize side values to 'long'/'short' (Crucial for strategy analysis)
    if "side" in df.columns and df["side"].notna().any():
        df["side"] = df["side"].astype(str).str.lower().str.strip()
        df.loc[df["side"].isin(["buy", "long", "l", "buy/long"]), "side"] = "long"
        df.loc[df["side"].isin(["sell", "short", "s", "sell/short"]), "side"] = "short"
        # The user's journal had 'Buy/Long' and 'Sell/Short', now explicitly handled.

    # 5. Compute Trade Duration (if entry/exit times are available)
    if df["time_entry"].notna().any() and df["time_exit"].notna().any():
        df["trade_duration_seconds"] = (
            (df["time_exit"] - df["time_entry"]).dt.total_seconds().fillna(0)
        )
        logger.info("Calculated 'trade_duration_seconds'.")

    # Remove rows where the critical 'date' or 'pnl' column could not be determined
    df = df.dropna(subset=["date", "pnl"])

    logger.info(f"Finished parsing. Final DataFrame contains {len(df)} valid trades.")

    return df
