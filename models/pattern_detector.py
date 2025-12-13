"""Trading Journal AI - Pattern Detection Module

Analyzes trading data to detect performance patterns and generates a summary
of key metrics grouped by specified categorical columns (e.g., pattern, strategy, symbol).
Designed for high adaptability to any journal format that has been processed
into the canonical QuantCoach schema.
"""

import logging
from typing import Optional, List, Dict, Any, Union
import pandas as pd
import numpy as np
from dataclasses import dataclass

logger = logging.getLogger(__name__)


# --- Data Structure for Output ---


@dataclass
class PatternMetrics:
    """A data structure to hold the calculated metrics for a single pattern/group."""

    group_value: str
    total_trades: int
    total_pnl: float
    win_rate: float
    profit_factor: float
    expectancy: float
    average_r_multiple: float
    avg_win: float
    avg_loss: float
    best_trade: float
    worst_trade: float


# --- Core Analyzer Class ---


class PatternDetector:
    """
    Analyzes trade performance metrics grouped by one or more categorical features.
    """

    def __init__(self, min_trades_for_significance: int = 5):
        """
        Initializes the PatternDetector.

        :param min_trades_for_significance: Minimum number of trades required for a group
                                            to be included in the final analysis summary.
        """
        self.min_trades = min_trades_for_significance

    def _calculate_profit_factor(self, pnl_series: pd.Series) -> Optional[float]:
        """Calculates the Profit Factor (Gross Profit / Gross Loss)."""
        gross_profit = pnl_series[pnl_series > 0].sum()
        # Gross loss is calculated as the sum of absolute values of negative PnL
        gross_loss = abs(pnl_series[pnl_series < 0].sum())

        if gross_loss == 0:
            # Avoid division by zero. If there's profit but no loss, Profit Factor is high (e.g., infinity)
            return gross_profit if gross_profit > 0 else np.nan

        return gross_profit / gross_loss

    def _calculate_expectancy(self, pnl_series: pd.Series) -> float:
        """Calculates the mathematical expectancy (Average PnL per trade)."""
        if pnl_series.empty or pnl_series.count() == 0:
            return 0.0
        return pnl_series.mean()

    def _calculate_avg_r_multiple(self, pnl_series: pd.Series, risk_col: str) -> float:
        """
        Calculates the Average R-Multiple (PnL / Risk Amount) if risk_amount is available.
        This provides a risk-adjusted view of performance.
        """
        if pnl_series.empty or risk_col not in pnl_series.index.names:
            return np.nan

        df_group = pnl_series.reset_index().set_index(pnl_series.index.names[:-1])
        # Find the PnL and Risk Amount columns
        pnl_col = df_group.columns[-2]
        risk_amount_col = df_group.columns[-1]

        df_r = df_group[[pnl_col, risk_amount_col]].copy()

        # Only consider trades where risk_amount is positive
        df_r = df_r[df_r[risk_amount_col] > 0]

        if df_r.empty:
            return 0.0

        r_multiples = df_r[pnl_col] / df_r[risk_amount_col]
        return r_multiples.mean()

    def analyze_patterns(
        self,
        data: Optional[pd.DataFrame],
        group_by_cols: Optional[Union[str, List[str]]] = None,
    ) -> pd.DataFrame:
        """
        Analyzes trade performance grouped by specified columns.

        Args:
            data: A pandas DataFrame of trades (from data_processor.py) with at least
                  'pnl' and relevant grouping columns (e.g., 'pattern', 'symbol').
            group_by_cols: A column name or list of column names to group the analysis by.
                           If None, it defaults to checking ['pattern', 'strategy', 'setup'].

        Returns:
            A pandas DataFrame summarizing performance by group, or an empty DataFrame
            if no valid data or grouping columns are found.
        """
        # 1. Input and Dependency Validation
        if data is None or data.empty:
            logger.warning("Input data is None or empty.")
            return pd.DataFrame()

        # Ensure 'pnl' is present and numeric
        if "pnl" not in data.columns:
            logger.error("Data must contain a 'pnl' column.")
            return pd.DataFrame()

        # Convert grouping columns to a list for unified handling
        if group_by_cols is None:
            # Fallback to the canonical grouping columns
            group_by_cols = [
                col for col in ["pattern", "strategy", "setup"] if col in data.columns
            ]

            # If still empty, try more common non-strategy groupings
            if not group_by_cols:
                group_by_cols = [
                    col for col in ["symbol", "instrument"] if col in data.columns
                ]

            # Combine symbol/instrument with side for deeper insight
            if "side" in data.columns and (
                "symbol" in data.columns or "instrument" in data.columns
            ):
                # Prioritize 'symbol' then fall back to 'instrument'
                group_by_cols = [data.columns[data.columns.get_loc("symbol")]]
                group_by_cols.append("side")

        elif isinstance(group_by_cols, str):
            group_by_cols = [group_by_cols]

        # Final check for valid grouping columns
        group_by_cols = [col for col in group_by_cols if col in data.columns]
        if not group_by_cols:
            logger.warning("No valid grouping columns found in the data.")
            return pd.DataFrame()

        # 2. Data Cleaning and Filtering
        # Ensure grouping columns are not null/empty and PNL is valid
        df_valid = data.copy()

        # Coerce PNL one last time
        df_valid["pnl"] = pd.to_numeric(df_valid["pnl"], errors="coerce")
        df_valid = df_valid.dropna(subset=["pnl"])

        # Remove rows where any grouping column is null or an empty string
        for col in group_by_cols:
            df_valid = df_valid[
                df_valid[col].notna()
                & (df_valid[col].astype(str).str.strip() != "")
                & (df_valid[col].astype(str).str.lower() != "nan")
            ]

        if df_valid.empty:
            logger.warning(
                f"No valid trades remaining after cleaning for groups: {group_by_cols}."
            )
            return pd.DataFrame()

        # 3. Aggregation and Summary Calculation
        # Define aggregation functions
        def calculate_win_rate(s: pd.Series) -> float:
            """Calculates win rate: (count of trades > 0) / (total trades)"""
            if s.empty or s.count() == 0:
                return 0.0
            return np.sum(np.where(s > 0, 1, 0)) / s.count()

        def calculate_avg_win(s: pd.Series) -> float:
            """Calculates average PnL for winning trades."""
            wins = s[s > 0]
            return wins.mean() if not wins.empty else 0.0

        def calculate_avg_loss(s: pd.Series) -> float:
            """Calculates average PnL for losing trades (returned as a negative number)."""
            losses = s[s < 0]
            return losses.mean() if not losses.empty else 0.0

        # Perform the main grouping and aggregation
        summary = df_valid.groupby(group_by_cols).agg(
            total_trades=("pnl", "count"),
            total_pnl=("pnl", "sum"),
            win_rate=("pnl", calculate_win_rate),
            avg_win=("pnl", calculate_avg_win),
            avg_loss=("pnl", calculate_avg_loss),
            best_trade=("pnl", "max"),
            worst_trade=("pnl", "min"),
        )

        # 4. Post-Aggregation Metrics

        # Calculate Expectancy and Profit Factor
        summary["expectancy"] = summary["total_pnl"] / summary["total_trades"]
        summary["profit_factor"] = df_valid.groupby(group_by_cols)["pnl"].apply(
            self._calculate_profit_factor
        )

        # Calculate Average R-Multiple (requires 'risk_amount' and 'pnl')
        # This requires the original dataframe for the calculation logic
        if "risk_amount" in df_valid.columns:
            # We must group by the grouping columns, keeping PnL and Risk Amount
            r_calc_df = df_valid[group_by_cols + ["pnl", "risk_amount"]]

            # The calculation is complex to vectorize across groups, so we use a transform/apply
            def apply_r_multiple_calc(group: pd.DataFrame) -> float:
                """Calculate average R-multiple for a single group."""
                valid_trades = group[group["risk_amount"] > 0]
                if valid_trades.empty:
                    return np.nan
                r_multiples = valid_trades["pnl"] / valid_trades["risk_amount"]
                return r_multiples.mean()

            summary["average_r_multiple"] = r_calc_df.groupby(group_by_cols).apply(
                apply_r_multiple_calc
            )
        else:
            summary["average_r_multiple"] = np.nan
            logger.info(
                "Cannot calculate 'average_r_multiple' as 'risk_amount' column is missing."
            )

        # 5. Filtering and Final Formatting

        # Filter out groups with insufficient trade count
        summary = summary[summary["total_trades"] >= self.min_trades]

        if summary.empty:
            logger.warning(
                f"All groups filtered out (less than minimum of {self.min_trades} trades)."
            )
            return pd.DataFrame()

        # Re-format percentages and round to 2 decimal places
        summary["win_rate"] = (summary["win_rate"] * 100).round(2)
        for col in [
            "total_pnl",
            "expectancy",
            "avg_win",
            "avg_loss",
            "best_trade",
            "worst_trade",
        ]:
            summary[col] = summary[col].round(2)

        # Clean up column names for readability
        summary = summary.rename_axis(
            f"Grouped By: {', '.join(group_by_cols)}"
        ).reset_index()

        return summary.sort_values(by="total_pnl", ascending=False)


# Example Usage Block (can be removed for production use)
if __name__ == "__main__":
    # Create Simulated Canonical Data
    np.random.seed(42)
    sample_size = 100
    df_data = pd.DataFrame(
        {
            "date": pd.to_datetime(pd.date_range("2024-01-01", periods=sample_size)),
            "pnl": np.random.normal(50, 100, sample_size),
            "symbol": np.random.choice(["EUR/USD", "AAPL", "BTC/USD"], sample_size),
            "side": np.random.choice(["long", "short"], sample_size),
            "pattern": np.random.choice(
                ["Breakout", "Ranging Pattern", "Double Top", np.nan],
                sample_size,
                p=[0.3, 0.3, 0.3, 0.1],
            ),
            "strategy": np.random.choice(["Scalping", "Swing", "Day"], sample_size),
            "risk_amount": np.random.uniform(50, 150, sample_size),
        }
    )

    # Ensure a few trades are below the min_trades threshold for testing the filter
    df_data.loc[95:99, "pattern"] = "Test_Rare_Pattern"
    df_data.loc[90:91, "pattern"] = "Test_Rare_Pattern"

    # Initialize and analyze
    detector = PatternDetector(min_trades_for_significance=10)

    print("=" * 60)
    print("Pattern Analysis (Default: ['pattern', 'strategy', 'setup'])")
    print("=" * 60)
    pattern_summary = detector.analyze_patterns(df_data)
    print(pattern_summary.to_markdown(index=False))

    print("\n" + "=" * 60)
    print("Instrument/Side Analysis (Custom Grouping: ['symbol', 'side'])")
    print("=" * 60)
    instrument_summary = detector.analyze_patterns(
        df_data, group_by_cols=["symbol", "side"]
    )
    print(instrument_summary.to_markdown(index=False))
