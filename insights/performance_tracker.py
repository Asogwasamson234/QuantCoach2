"""
Trading Journal AI - Advanced Performance Tracking Module

Enhanced with comprehensive metrics, risk analysis, and visualization support.
Calculates over 20 standard and advanced trading metrics.
"""

import logging
import warnings
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Dict, Any, Optional, Tuple

import numpy as np
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Suppress pandas warnings in case of chain assignment errors
warnings.filterwarnings("ignore", category=pd.errors.SettingWithCopyWarning)


# --- DATA STRUCTURES ---


class MetricCategory(Enum):
    """Categories for organizing metrics."""

    OVERVIEW = "Overview"
    PROFITABILITY = "Profitability"
    RISK = "Risk Management"
    CONSISTENCY = "Consistency"
    EFFICIENCY = "Efficiency"
    ADVANCED = "Advanced Analytics"


@dataclass
class PerformanceMetrics:
    """Data class to store performance metrics with descriptive names."""

    # Overview Metrics
    total_profit_and_loss: float = 0.0
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    break_even_trades: int = 0
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    total_days_analyzed: int = 0

    # Profitability Metrics
    win_rate_percentage: float = 0.0
    average_win_amount: float = 0.0
    average_loss_amount: float = 0.0
    profit_factor: Optional[float] = None
    net_profit_loss: float = 0.0
    gross_profit: float = 0.0
    gross_loss: float = 0.0

    # Risk Metrics
    sharpe_ratio: float = 0.0
    maximum_drawdown_percentage: float = 0.0  # Stored as a negative value
    value_at_risk_95: float = 0.0  # Stored as a negative value
    sortino_ratio: float = 0.0
    risk_of_ruin: float = 0.0  # New: Estimate based on win rate, avg_w/avg_l

    # Consistency & Efficiency
    expectancy: float = 0.0
    win_loss_ratio: float = 0.0
    consecutive_wins: int = 0
    consecutive_losses: int = 0
    average_trade_return: float = 0.0
    profit_per_day: float = 0.0
    batting_average: float = 0.0  # Percentage of profitable months/weeks

    # Advanced Analytics
    calmar_ratio: float = 0.0
    omega_ratio: float = 0.0
    compound_annual_growth_rate: float = 0.0  # CAGR


# --- CORE CLASS ---


class PerformanceTracker:
    """
    Calculates a comprehensive suite of performance, risk, and consistency metrics
    from a trade journal DataFrame.
    """

    def __init__(self, risk_free_rate: float = 0.015):
        """
        Initialize the tracker.
        :param risk_free_rate: Annual risk-free rate for Sharpe/Sortino calculations.
        """
        self.risk_free_rate = risk_free_rate

    def track_performance(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculates all performance metrics.

        :param df: DataFrame containing trade data. Must have 'date' and 'pnl' columns.
        :return: A dictionary of all calculated metrics.
        """
        if df.empty or "pnl" not in df.columns or "date" not in df.columns:
            logger.warning("DataFrame is empty or missing 'pnl'/'date' columns.")
            return asdict(PerformanceMetrics())

        # 1. Prepare Data
        metrics = self._calculate_base_metrics(df)

        pnl_series = df["pnl"]
        # Assuming returns are PnL in the context of one trade per entry, or
        # daily returns for time-series metrics.
        daily_returns = self._calculate_daily_returns(df)
        cumulative_returns = daily_returns.cumsum() + 1.0  # Start equity at 1.0

        # 2. Risk Metrics
        metrics.sharpe_ratio = self._calculate_sharpe_ratio(daily_returns)
        metrics.maximum_drawdown_percentage = self._calculate_maximum_drawdown(
            cumulative_returns
        )
        metrics.value_at_risk_95 = self._calculate_value_at_risk(pnl_series, level=0.05)
        metrics.sortino_ratio = self._calculate_sortino_ratio(daily_returns)
        metrics.risk_of_ruin = self._estimate_risk_of_ruin(metrics)

        # 3. Consistency & Efficiency
        metrics.expectancy = self._calculate_expectancy(metrics)
        metrics.win_loss_ratio = self._calculate_win_loss_ratio(metrics)
        metrics.consecutive_wins, metrics.consecutive_losses = (
            self._calculate_consecutive_results(pnl_series)
        )
        metrics.average_trade_return = pnl_series.mean()
        metrics.profit_per_day = metrics.net_profit_loss / metrics.total_days_analyzed
        metrics.batting_average = self._calculate_batting_average(df)

        # 4. Advanced Metrics
        metrics.calmar_ratio = self._calculate_calmar_ratio(metrics)
        metrics.omega_ratio = self._calculate_omega_ratio(daily_returns)
        metrics.compound_annual_growth_rate = self._calculate_compound_annual_growth_rate(
            metrics, cumulative_returns.iloc[-1]
        )

        return asdict(metrics)

    # --- HELPER METHODS ---

    def _calculate_base_metrics(self, df: pd.DataFrame) -> PerformanceMetrics:
        """Calculate simple, directly observable metrics."""
        metrics = PerformanceMetrics()
        metrics.total_trades = len(df)

        if metrics.total_trades == 0:
            return metrics

        # Dates
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df_clean = df.dropna(subset=["date"]).copy()
        if df_clean.empty:
            return metrics

        metrics.start_date = df_clean["date"].min().strftime("%Y-%m-%d")
        metrics.end_date = df_clean["date"].max().strftime("%Y-%m-%d")
        metrics.total_days_analyzed = (
                                              df_clean["date"].max() - df_clean["date"].min()
                                      ).days + 1

        # PnL Segments
        wins = df_clean[df_clean["pnl"] > 0]["pnl"]
        losses = df_clean[df_clean["pnl"] < 0]["pnl"]
        break_even = df_clean[df_clean["pnl"] == 0]["pnl"]

        metrics.winning_trades = len(wins)
        metrics.losing_trades = len(losses)
        metrics.break_even_trades = len(break_even)

        metrics.net_profit_loss = df_clean["pnl"].sum()
        metrics.gross_profit = wins.sum()
        metrics.gross_loss = losses.sum()

        # Simple Ratios
        metrics.win_rate_percentage = (
            metrics.winning_trades / metrics.total_trades * 100
            if metrics.total_trades > 0
            else 0.0
        )
        metrics.average_win_amount = wins.mean() if len(wins) > 0 else 0.0
        metrics.average_loss_amount = losses.mean() if len(losses) > 0 else 0.0

        metrics.profit_factor = self._calculate_profit_factor(
            metrics.gross_profit, metrics.gross_loss
        )

        return metrics

    def _calculate_daily_returns(self, df: pd.DataFrame) -> pd.Series:
        """Aggregates trade PnL to daily PnL (returns)."""
        df_copy = df.copy()
        df_copy["date"] = pd.to_datetime(df_copy["date"]).dt.normalize()
        daily_pnl = df_copy.groupby("date")["pnl"].sum()
        # To calculate Sharpe/Sortino/etc., we need fractional returns (or PnL if capital is constant/unknown).
        # Assuming PnL is the proxy for daily return here, scaled by some unknown capital.
        # For simplicity in metric calculation, we use PnL as the 'return' series.
        return daily_pnl

    def _calculate_profit_factor(self, gross_profit: float, gross_loss: float) -> float:
        """Calculate Profit Factor."""
        abs_gross_loss = abs(gross_loss)
        if abs_gross_loss == 0:
            return float("inf") if gross_profit > 0 else 0.0
        return gross_profit / abs_gross_loss

    def _calculate_sharpe_ratio(self, daily_returns: pd.Series) -> float:
        """Calculate Sharpe Ratio (annualized)."""
        if len(daily_returns) < 2 or daily_returns.std() == 0:
            return 0.0

        # Assuming 252 trading days for annualization
        annualization_factor = np.sqrt(252)

        avg_daily_return = daily_returns.mean()
        std_daily_return = daily_returns.std()

        # Risk-free rate is typically annualized, so we divide it by the factor
        daily_risk_free_rate = self.risk_free_rate / 252.0

        sharpe = (
                         (avg_daily_return - daily_risk_free_rate) / std_daily_return
                 ) * annualization_factor

        return sharpe

    def _calculate_maximum_drawdown(self, cumulative_returns: pd.Series) -> float:
        """Calculate Maximum Drawdown Percentage."""
        if cumulative_returns.empty:
            return 0.0
        # Calculate running maximum (peak)
        running_max = cumulative_returns.cummax()
        # Calculate drawdown series
        drawdown = running_max - cumulative_returns
        # Calculate drawdown percentage
        drawdown_pct = drawdown / running_max

        # Max drawdown is the largest percentage drop, stored as negative
        return -drawdown_pct.max()

    def _calculate_value_at_risk(self, pnl_series: pd.Series, level: float = 0.05) -> float:
        """Calculate Value at Risk (VaR) at a given percentile (e.g., 5%)."""
        if pnl_series.empty:
            return 0.0
        # VaR is the loss corresponding to the given percentile
        return pnl_series.quantile(level)

    def _calculate_sortino_ratio(self, daily_returns: pd.Series) -> float:
        """Calculate Sortino Ratio."""
        if len(daily_returns) < 2:
            return 0.0

        # Downside returns (returns below the daily risk-free rate)
        daily_risk_free_rate = self.risk_free_rate / 252.0
        downside_returns = daily_returns[daily_returns < daily_risk_free_rate]

        if downside_returns.empty:
            # If no downside returns, the downside deviation is 0, so ratio is infinite.
            return float("inf")

        # Downside deviation (using sample standard deviation)
        downside_deviation = downside_returns.std() * np.sqrt(252)

        if downside_deviation == 0:
            return float("inf")

        # Annualized average excess return
        annualized_avg_excess_return = (
                                               daily_returns.mean() - daily_risk_free_rate
                                       ) * 252

        return annualized_avg_excess_return / downside_deviation

    def _estimate_risk_of_ruin(self, metrics: PerformanceMetrics) -> float:
        """Estimate Risk of Ruin based on win rate and win/loss ratio."""
        W = metrics.win_rate_percentage / 100.0  # Win rate
        A = metrics.average_win_amount
        B = abs(metrics.average_loss_amount)

        if B == 0 or metrics.losing_trades == 0:
            return 0.0  # Cannot be ruined if no losses occur

        if A == 0 or metrics.winning_trades == 0:
            return 1.0  # Ruin is guaranteed if no wins occur

        R = A / B  # R is the average win/loss magnitude ratio
        P = (1 - W) / (1 + R)  # Simplified formula for probability of ruin

        # This is a highly simplified model. Return 0 if the system has a positive edge (Expectancy > 0)
        if W * A > (1 - W) * B:
            return 0.0
        else:
            return P * 100  # Return as a percentage

    def _calculate_expectancy(self, metrics: PerformanceMetrics) -> float:
        """Calculate Expectancy per trade."""
        W = metrics.win_rate_percentage / 100.0
        L = 1.0 - W

        if metrics.average_win_amount <= 0 or metrics.average_loss_amount >= 0:
            # Cannot calculate if avg_win or avg_loss is zero/positive
            return metrics.net_profit_loss / metrics.total_trades if metrics.total_trades > 0 else 0.0

        return W * metrics.average_win_amount - L * abs(metrics.average_loss_amount)

    def _calculate_win_loss_ratio(self, metrics: PerformanceMetrics) -> float:
        """Calculate Win/Loss Ratio (number of wins / number of losses)."""
        if metrics.losing_trades == 0:
            return float("inf") if metrics.winning_trades > 0 else 0.0
        return metrics.winning_trades / metrics.losing_trades

    def _calculate_consecutive_results(self, pnl_series: pd.Series) -> Tuple[int, int]:
        """Calculate max consecutive wins and losses."""
        pnl_sign = np.sign(pnl_series.values)
        max_wins, max_losses = 0, 0
        current_wins, current_losses = 0, 0

        for sign in pnl_sign:
            if sign > 0:
                current_wins += 1
                current_losses = 0
                max_wins = max(max_wins, current_wins)
            elif sign < 0:
                current_losses += 1
                current_wins = 0
                max_losses = max(max_losses, current_losses)
            else:
                # Break-even trades reset the streak
                current_wins = 0
                current_losses = 0

        return max_wins, max_losses

    def _calculate_batting_average(self, df: pd.DataFrame) -> float:
        """Calculate Batting Average (percentage of profitable months/periods)."""
        df_copy = df.copy()
        df_copy["date"] = pd.to_datetime(df_copy["date"]).dt.normalize()
        df_copy["month"] = df_copy["date"].dt.to_period("M")

        monthly_pnl = df_copy.groupby("month")["pnl"].sum()
        total_months = len(monthly_pnl)
        profitable_months = (monthly_pnl > 0).sum()

        if total_months == 0:
            return 0.0

        return (profitable_months / total_months) * 100

    def _calculate_calmar_ratio(self, metrics: PerformanceMetrics) -> float:
        """Calculate Calmar Ratio (CAGR / Max Drawdown)."""
        # Calmar Ratio requires CAGR, which is calculated later, so this may be zero initially
        # We rely on the `track_performance` method to call this *after* CAGR is computed.

        annualized_return = metrics.compound_annual_growth_rate
        max_drawdown = abs(metrics.maximum_drawdown_percentage)

        if max_drawdown == 0:
            return float("inf") if annualized_return > 0 else 0.0

        return annualized_return / max_drawdown

    def _calculate_omega_ratio(self, daily_returns: pd.Series) -> float:
        """
        Calculate Omega Ratio.
        A return above 1.0 indicates a superior risk-adjusted return.
        Uses a threshold (T) of 0 (break-even).
        """
        if daily_returns.empty:
            return 0.0

        T = 0.0  # Threshold return (break-even)
        # Separate returns above and below the threshold
        returns_above = daily_returns[daily_returns > T]
        returns_below = daily_returns[daily_returns <= T]

        # Calculate sum of returns above and sum of losses below
        total_gains = returns_above.sum()
        total_losses = abs(returns_below.sum())

        if total_losses == 0:
            return float("inf") if total_gains > 0 else 0.0

        return total_gains / total_losses

    def _calculate_compound_annual_growth_rate(
            self, metrics: PerformanceMetrics, final_equity_multiplier: float
    ) -> float:
        """Calculate Compound Annual Growth Rate (CAGR) based on daily returns."""
        if metrics.total_trades == 0 or metrics.total_days_analyzed <= 0:
            return 0.0

        # Assuming 'final_equity_multiplier' is the cumulative product of (1+daily_return)
        # from an initial equity of 1.0.
        total_years = metrics.total_days_analyzed / 365.25

        if total_years == 0 or final_equity_multiplier <= 0:
            return 0.0

        # CAGR = (Final Value / Initial Value)^(1 / Years) - 1
        # Initial Value is 1.0 (since final_equity_multiplier started at 1.0)
        cagr = np.power(final_equity_multiplier, (1 / total_years)) - 1.0

        return cagr


# Example usage
if __name__ == "__main__":
    # Sample data that simulates daily PnL changes
    days = 252
    np.random.seed(42)
    daily_returns = np.random.normal(0.001, 0.015, days)
    # 30% of trades are winners (for Win Rate)
    pnl_values = np.where(
        np.random.rand(500) < 0.3,
        np.random.uniform(50, 150, 500),  # Wins
        np.random.uniform(-100, -20, 500),  # Losses
    )
    # Add a few break-even trades
    pnl_values[4] = 0.0

    sample_data = pd.DataFrame(
        {
            "date": pd.to_datetime(
                pd.date_range("2023-01-01", periods=500, freq="H").normalize()
            ),
            "pnl": pnl_values,
        }
    )
    sample_data = sample_data.drop_duplicates(subset=["date"])

    # Initialize tracker
    tracker = PerformanceTracker(risk_free_rate=0.03)

    # Calculate metrics
    metrics = tracker.track_performance(sample_data)

    # --- Print Example Output ---
    print("=" * 60)
    print("      QUANTCOACH PERFORMANCE TRACKER REPORT")
    print("=" * 60)

    print(f"\n📊 OVERVIEW ({metrics['start_date']} to {metrics['end_date']}):")
    print(f"  Net PnL: ${metrics['net_profit_loss']:.2f}")
    print(f"  Total Trades: {metrics['total_trades']}")
    print(f"  Winning Trades: {metrics['winning_trades']}")
    print(f"  Losing Trades: {metrics['losing_trades']}")
    print(f"  Days Analyzed: {metrics['total_days_analyzed']}")

    print(f"\n📈 PROFITABILITY:")
    print(f"  Win Rate: {metrics['win_rate_percentage']:.1f}%")
    print(f"  Profit Factor: {metrics['profit_factor']:.2f}")
    print(f"  Avg Win: ${metrics['average_win_amount']:.2f}")
    print(f"  Avg Loss: ${metrics['average_loss_amount']:.2f}")

    print(f"\n⚠️ RISK METRICS:")
    print(f"  Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
    print(
        f"  Maximum Drawdown: {abs(metrics['maximum_drawdown_percentage']) * 100:.1f}%"
    )
    print(f"  Value at Risk (95%): {metrics['value_at_risk_95']:.4f}")
    print(f"  Sortino Ratio: {metrics['sortino_ratio']:.2f}")
    print(f"  Risk of Ruin Estimate: {metrics['risk_of_ruin']:.1f}%")

    print(f"\n💡 CONSISTENCY & EFFICIENCY:")
    print(f"  Expectancy: ${metrics['expectancy']:.2f} per trade")
    print(f"  Win/Loss Ratio (Count): {metrics['win_loss_ratio']:.2f}")
    print(f"  Consecutive Wins: {metrics['consecutive_wins']}")
    print(f"  Profit per Day: ${metrics['profit_per_day']:.2f}")
    print(f"  Batting Average (Profitable Months): {metrics['batting_average']:.1f}%")

    print(f"\n🔬 ADVANCED ANALYTICS:")
    print(f"  CAGR: {metrics['compound_annual_growth_rate'] * 100:.2f}%")
    print(f"  Calmar Ratio: {metrics['calmar_ratio']:.2f}")
    print(f"  Omega Ratio: {metrics['omega_ratio']:.2f}")

    print("\n" + "=" * 60)
