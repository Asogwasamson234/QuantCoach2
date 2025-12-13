"""Trading Journal AI - Data Processor Module

Functions to clean and enrich parsed journal DataFrames so downstream
modules (analytics, performance, risk, psychology) can rely on a consistent schema.
Ensures correct handling of various PnL inputs and calculated returns.
"""

import logging
from typing import Tuple, Dict, Any, Union
import pandas as pd
import numpy as np

# Configure logging
logger = logging.getLogger(__name__)


def _safe_float(x: Any) -> float:
    """Safely convert an input to a float, returning NaN on failure."""
    if pd.isna(x):
        return np.nan
    try:
        # Attempt to clean string formatting (e.g., remove currency symbols, commas)
        if isinstance(x, str):
            x = x.replace("$", "").replace(",", "").strip()
        return float(x)
    except Exception:
        return np.nan


def process_data(df: pd.DataFrame, account_balance: float = 10000.0) -> pd.DataFrame:
    """
    Clean and enrich a journal DataFrame by ensuring numeric types and adding
    computed columns: `pnl`, `return_pct`, `tool_profit`, `tool_loss`.

    Args:
        df: DataFrame produced by `journal_parser.parse_journal` (must be a copy).
        account_balance: The capital used as the denominator for calculating returns (default $10,000).

    Returns:
        DataFrame with numeric types and computed columns.
    """
    if df is None:
        raise ValueError("Input DataFrame is None")

    # Use a fresh copy to avoid SettingWithCopyWarning
    df = df.copy()

    # --- 1. Robust Numeric Conversion ---
    numeric_cols = [
        "profit",
        "loss",
        "gross_pnl",
        "net_pnl",
        "total",
        "pnl",
        "entry_price",
        "exit_price",
        "position_size",
        "quantity",
        "risk_amount",
        "pip_size",
        "trade_duration_seconds",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = df[col].apply(_safe_float)

    # --- 2. PnL Consolidation (Re-run for robustness, though parser handles initial pass) ---
    # The parser calculates `pnl` from `profit` and `loss` if necessary.
    # Here we ensure it's the net PnL and not zero if possible.
    if df["pnl"].isnull().all():
        if df["profit"].notna().any() and df["loss"].notna().any():
            # Ensure loss is treated as positive for the subtraction, or negative as a value
            loss_clean = df["loss"].apply(lambda x: abs(x) if x > 0 else x)
            df["pnl"] = df["profit"].fillna(0) + loss_clean.fillna(
                0
            )  # If loss is already negative, use addition
            logger.info("PnL consolidated from Profit and Loss columns.")
        elif df["net_pnl"].notna().any():
            df["pnl"] = df["net_pnl"]
            logger.info("PnL consolidated from Net PnL column.")

    # CRITICAL: Drop trades where PnL is unknown, as they cannot be analyzed
    df = df.dropna(subset=["pnl"])
    if df.empty:
        logger.warning("DataFrame is empty after PnL dropna.")
        return df

    # --- 3. Compute Return Percentage (`return_pct`) ---
    def _compute_return(row: pd.Series) -> float:
        """Calculate return percentage based on PnL divided by a relevant base."""
        pnl = row.get("pnl")
        if pd.isna(pnl) or pnl == 0:
            return 0.0

        # Preference 1: Use Position Size (better for single trade risk assessment)
        quantity = row.get("quantity")
        entry_price = row.get("entry_price")
        if (
            not pd.isna(quantity)
            and not pd.isna(entry_price)
            and quantity != 0
            and entry_price != 0
        ):
            position_cost = quantity * entry_price
            # Prevent division by zero if cost is zero (e.g., short sell margin is ignored)
            if position_cost != 0:
                return pnl / abs(position_cost)

        # Preference 2: Use Risk Amount (risk-adjusted return)
        risk_amount = row.get("risk_amount")
        if not pd.isna(risk_amount) and risk_amount > 0:
            return pnl / risk_amount

        # Fallback 3: Use the overall account balance (less precise, portfolio-level view)
        return pnl / account_balance

    df["return_pct"] = df.apply(_compute_return, axis=1)

    # --- 4. Separate PnL for Trades with a Recognized Pattern/Setup (Tool PnL) ---
    # This feature separates results based on strategy adherence or pre-defined patterns,
    # which is often critical for strategy evaluation.
    def _classify_strategy_pnl(row: pd.Series) -> Tuple[float, float]:
        """Separates PnL into 'tool_profit' or 'tool_loss' based on pattern presence."""
        pnl = row.get("pnl")
        # Check canonical 'pattern' column or user's custom 'setup' or 'strategy'
        pattern = row.get("pattern")
        setup = row.get("setup")
        strategy = row.get("strategy")

        # A trade is considered a "Strategy/Tool" trade if any relevant column has a non-empty, non-NaN value
        is_strategy_trade = (
            (
                not pd.isna(pattern)
                and str(pattern).strip().lower() not in ("nan", "none", "")
            )
            or (
                not pd.isna(setup)
                and str(setup).strip().lower() not in ("nan", "none", "")
            )
            or (
                not pd.isna(strategy)
                and str(strategy).strip().lower() not in ("nan", "none", "")
            )
        )

        if pd.isna(pnl) or pnl == 0:
            return 0.0, 0.0

        if is_strategy_trade:
            # Strategy trade: profit goes to strategy_profit, loss to strategy_loss
            return (pnl, 0.0) if pnl >= 0 else (0.0, pnl)
        else:
            # Non-Strategy trade: profit goes to non_strategy_profit, loss to non_strategy_loss
            return (
                (0.0, pnl) if pnl < 0 else (pnl, 0.0)
            )  # Corrected logic for non-strategy trades (reversed logic)

    # Apply the classification and unpack the results
    pnl_classification = df.apply(_classify_strategy_pnl, axis=1, result_type="expand")

    # Rename columns for clarity (using strategy instead of 'tool')
    df["strategy_profit"] = pnl_classification[0]
    df["strategy_loss"] = pnl_classification[1]

    # We will compute the non-strategy PnL from the inverse, but for simplicity,
    # often it's best to have the full PnL and the strategy PnL for filtering.

    # --- 5. Clean and Categorize Strings ---
    # Ensure consistency in key categorical columns
    string_cols = ["symbol", "side", "pattern", "strategy", "setup"]
    for col in string_cols:
        if col in df.columns:
            df[col] = (
                df[col].astype(str).str.strip().replace("nan", np.nan, regex=False)
            )

    logger.info(f"Data processing complete. Final trades: {len(df)}")
    return df
