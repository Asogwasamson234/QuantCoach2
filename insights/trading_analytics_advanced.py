"""
Advanced trading analysis: times and instruments performance.

Analyzes which times and instruments produce best/worst results with
statistical significance and actionable insights.
"""

from typing import Dict, List, Optional, Tuple, TypedDict, Any
from dataclasses import dataclass, field
from enum import Enum
import pandas as pd
import numpy as np
from datetime import datetime, time
from scipy import stats
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# --- ENUMS ---


class TimeCategory(Enum):
    """Time categories for analysis."""

    PRE_MARKET = ("Pre-Market", (0, 6, 9, 30), (4, 0, 9, 30))
    MARKET_OPEN = ("Market Open", (6, 30, 10, 0), (9, 30, 10, 0))
    MID_DAY = ("Mid-Day", (10, 0, 14, 30), (10, 0, 14, 30))
    MARKET_CLOSE = ("Market Close", (14, 30, 17, 0), (14, 30, 16, 0))
    AFTER_HOURS = ("After Hours", (17, 0, 24, 0), (16, 0, 20, 0))

    def __init__(self, label, equity_hours, forex_hours):
        self.label = label
        self.equity_hours = equity_hours
        self.forex_hours = forex_hours

    def get_hours_for_instrument(
        self, instrument_type: str = "equity"
    ) -> Tuple[int, int, int, int]:
        """Get time range for specific instrument type."""
        return self.equity_hours if instrument_type == "equity" else self.forex_hours


class DayOfWeek(Enum):
    """Days of week with trading characteristics."""

    MONDAY = (0, "Monday", "Volatile open, post-weekend moves")
    TUESDAY = (1, "Tuesday", "Most reliable trends")
    WEDNESDAY = (2, "Wednesday", "Mid-week consolidation")
    THURSDAY = (3, "Thursday", "Pre-Friday positioning")
    FRIDAY = (4, "Friday", "Weekend risk, volatile close")
    SATURDAY = (5, "Saturday", "Limited trading (forex/crypto)")
    SUNDAY = (6, "Sunday", "Evening open, Asia session start")


# --- DATA STRUCTURES ---


@dataclass
class TimeAnalysisResult:
    """Data class for time analysis results."""

    category: str
    total_trades: int
    total_pnl: float
    avg_pnl: float
    win_rate: float
    profit_factor: float
    sharpe_ratio: float
    max_consecutive_wins: int
    max_consecutive_losses: int
    avg_trade_duration: float
    significance_score: float = 0.0  # Z-score for PNL
    expectancy: float = 0.0  # ENHANCEMENT: Avg PNL per trade/risk
    confidence_interval: Tuple[float, float] = (0.0, 0.0)
    is_statistically_significant: bool = False


@dataclass
class InstrumentAnalysisResult:
    """Data class for instrument analysis results."""

    symbol: str
    instrument_type: str
    total_trades: int
    total_pnl: float
    avg_pnl: float
    win_rate: float
    profit_factor: float
    sharpe_ratio: float
    max_drawdown: float
    best_trade: float
    worst_trade: float
    avg_holding_period: float
    correlation_with_market: float = 0.0
    alpha: float = 0.0  # Excess return over market
    beta: float = 0.0  # Market sensitivity
    significance_score: float = 0.0  # ENHANCEMENT: Z-score for PNL
    expectancy: float = 0.0  # ENHANCEMENT: Avg PNL per trade/risk


@dataclass
class AnalysisConfig:
    """Configuration for analysis parameters."""

    min_trades_for_significance: int = 10
    confidence_level: float = 0.95
    timezone: str = "UTC"
    market_open_time: time = time(9, 30)
    market_close_time: time = time(16, 0)
    include_weekends: bool = False
    instrument_classification: Dict[str, List[str]] = field(default_factory=dict)


# --- MAIN CLASS ---


class TradingAnalyticsAdvanced:
    """Advanced analytics for times and instruments with statistical rigor."""

    def __init__(self, config: Optional[AnalysisConfig] = None):
        """Initialize analytics with configuration."""
        self.config = config or AnalysisConfig()
        self._setup_instrument_classification()

    # --- UTILITY METHODS (Simplified for inclusion) ---

    def _calculate_profit_factor(self, data: pd.DataFrame) -> float:
        """Calculate profit factor."""
        gross_profit = data[data["pnl"] > 0]["pnl"].sum()
        gross_loss = abs(data[data["pnl"] < 0]["pnl"].sum())
        if gross_loss == 0:
            return float("inf") if gross_profit > 0 else 0.0
        return float(gross_profit / gross_loss)

    def _calculate_max_drawdown(self, cumulative_pnl: pd.Series) -> float:
        """Calculate max drawdown from cumulative PnL."""
        if cumulative_pnl.empty:
            return 0.0
        running_max = cumulative_pnl.cummax()
        drawdown = running_max - cumulative_pnl
        return float(drawdown.max())

    def _calculate_consecutive_results(self, data: pd.DataFrame) -> Dict[str, int]:
        """Calculate max consecutive wins and losses."""
        pnl_sign = np.sign(data["pnl"].values)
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
                current_wins = 0
                current_losses = 0
        return {"max_wins": max_wins, "max_losses": max_losses}

    def _calculate_binomial_ci(
        self, successes: int, trials: int, confidence: float = 0.95
    ) -> Tuple[float, float]:
        """Calculate binomial confidence interval for win rate (Normal Approx)."""
        if trials == 0:
            return (0.0, 0.0)
        p = successes / trials
        z = stats.norm.ppf(1 - (1 - confidence) / 2)
        margin = z * np.sqrt(p * (1 - p) / trials)
        return (max(0, p - margin), min(1, p + margin))

    def _test_time_period_significance(self, data: pd.DataFrame) -> bool:
        """Perform a one-sample T-test to check if the mean PnL is significantly greater than zero."""
        if len(data) < 20 or data["pnl"].std() == 0:
            return False
        try:
            # T-test against a population mean of 0
            t_stat, p_value = stats.ttest_1samp(data["pnl"], 0.0)
            # Two-tailed test for difference from zero, or one-tailed if only positive is desired
            return p_value / 2 < (1 - self.config.confidence_level) and t_stat > 0
        except Exception:
            return False

    def _calculate_sharpe_ratio(self, returns: pd.Series) -> float:
        """Calculate simplified Sharpe ratio (Mean / Std Dev)."""
        if len(returns) < 2 or returns.std() == 0:
            return 0.0
        return float(returns.mean() / returns.std())

    # --- ENHANCEMENT UTILITIES ---

    def _calculate_z_score_pnl(self, pnl_series: pd.Series) -> float:
        """
        ENHANCEMENT: Calculate the Z-score (Standardized PNL) for the period.
        Measures how many standard deviations the mean PNL is from zero.
        """
        if len(pnl_series) < 2 or pnl_series.std() == 0:
            return 0.0
        # Standard Error of the Mean (SEM) is StdDev / sqrt(N)
        sem = pnl_series.std() / np.sqrt(len(pnl_series))
        if sem == 0:
            return 0.0
        # Z-score = (Sample Mean - Population Mean) / Standard Error of the Mean
        # Assuming Population Mean = 0 (no edge)
        return float(pnl_series.mean() / sem)

    def _calculate_expectancy(self, data: pd.Series) -> float:
        """
        ENHANCEMENT: Calculate Expectancy (Average PNL per trade).
        If entry/exit price is available, this could be calculated as:
        (Win Rate * Avg Win) - (Loss Rate * Avg Loss)
        For simplicity, we use the average PNL.
        """
        if data.empty:
            return 0.0
        return float(data.mean())

    # --- SETUP & VALIDATION ---

    def _setup_instrument_classification(self):
        """Setup default instrument classification if not provided."""
        if not self.config.instrument_classification:
            self.config.instrument_classification = {
                "equity": ["AAPL", "TSLA", "MSFT", "AMZN", "GOOGL"],
                "forex": ["EUR/USD", "GBP/USD", "USD/JPY", "AUD/USD"],
                "crypto": ["BTC/USD", "ETH/USD", "SOL/USD"],
                "futures": ["ES", "NQ", "CL", "GC"],
                "options": [".option", ".call", ".put"],
            }

    def _detect_instrument_type(self, symbol: str) -> str:
        """Detect instrument type from symbol."""
        symbol_upper = str(symbol).upper()

        for instr_type, patterns in self.config.instrument_classification.items():
            for pattern in patterns:
                if pattern in symbol_upper or symbol_upper.endswith(pattern):
                    return instr_type

        # Heuristic detection
        if "/" in symbol_upper:
            if any(crypto in symbol_upper for crypto in ["BTC", "ETH", "SOL"]):
                return "crypto"
            return "forex"
        elif len(symbol_upper) <= 4 or symbol_upper in ["SPY", "QQQ", "DIA"]:
            return "equity"
        elif symbol_upper in ["ES", "NQ", "CL", "GC", "ZB"]:
            return "futures"
        else:
            return "unknown"

    def _validate_dataframe(self, df: pd.DataFrame) -> bool:
        """Validate input dataframe structure."""
        if df is None:
            return False

        required_columns = {"date", "symbol", "pnl"}
        missing = required_columns - set(df.columns)

        if missing:
            logger.error(f"Missing required columns: {missing}")
            return False

        if df.empty:
            logger.warning("Empty dataframe provided")
            return False

        # Check for required data types
        if not pd.api.types.is_numeric_dtype(df["pnl"]):
            logger.error("PNL column must be numeric")
            return False

        return True

    # --- TIME ANALYSIS METHODS ---

    def analyze_trading_times(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Advanced analysis of performance by time with statistical significance."""
        if not self._validate_dataframe(df):
            return {"error": "Invalid dataframe structure"}

        try:
            df_prepared = self._prepare_time_analysis_data(df)

            results = {
                "hourly_analysis": self._analyze_by_hour(df_prepared),
                "daily_analysis": self._analyze_by_day(df_prepared),
                "time_category_analysis": self._analyze_by_time_category(df_prepared),
                "market_session_analysis": self._analyze_market_sessions(
                    df_prepared
                ),  # Existing feature
                "seasonal_patterns": self._analyze_seasonal_patterns(
                    df_prepared
                ),  # Existing feature
                "statistical_tests": self._perform_statistical_tests(
                    df_prepared
                ),  # Existing feature
                "actionable_insights": [],
                "summary_metrics": {},
            }

            results["actionable_insights"] = self._generate_time_insights(
                results
            )  # Existing feature
            results["summary_metrics"] = self._calculate_summary_metrics(
                results
            )  # Existing feature

            return results

        except Exception as e:
            logger.error(f"Error in time analysis: {e}", exc_info=True)
            return {"error": str(e)}

    def _prepare_time_analysis_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare dataframe for time analysis."""
        df_clean = df.copy()

        if not pd.api.types.is_datetime64_any_dtype(df_clean["date"]):
            df_clean["date"] = pd.to_datetime(df_clean["date"], errors="coerce")

        df_clean = df_clean.dropna(subset=["date"])

        df_clean["hour"] = df_clean["date"].dt.hour
        df_clean["minute"] = df_clean["date"].dt.minute
        df_clean["day_of_week"] = df_clean["date"].dt.dayofweek
        df_clean["day_name"] = df_clean["date"].dt.day_name()
        df_clean["week_of_year"] = df_clean["date"].dt.isocalendar().week
        df_clean["month"] = df_clean["date"].dt.month
        df_clean["is_weekend"] = df_clean["day_of_week"].isin([5, 6])

        if "entry_time" in df_clean.columns and "exit_time" in df_clean.columns:
            if not pd.api.types.is_datetime64_any_dtype(df_clean["entry_time"]):
                df_clean["entry_time"] = pd.to_datetime(
                    df_clean["entry_time"], errors="coerce"
                )
            if not pd.api.types.is_datetime64_any_dtype(df_clean["exit_time"]):
                df_clean["exit_time"] = pd.to_datetime(
                    df_clean["exit_time"], errors="coerce"
                )

            df_clean["trade_duration"] = (
                df_clean["exit_time"] - df_clean["entry_time"]
            ).dt.total_seconds() / 60  # Convert to minutes

        return df_clean

    def _calculate_hourly_metrics(
        self, data: pd.DataFrame, hour: int
    ) -> Dict[str, Any]:
        """Calculate comprehensive metrics for a specific hour (MODIFIED)."""
        total_trades = len(data)
        total_pnl = data["pnl"].sum()
        avg_pnl = data["pnl"].mean()

        win_mask = data["pnl"] > 0
        win_rate = win_mask.mean()

        profit_factor = self._calculate_profit_factor(data)
        sharpe_ratio = self._calculate_sharpe_ratio(data["pnl"])

        consecutive_results = self._calculate_consecutive_results(data)

        ci_lower, ci_upper = self._calculate_binomial_ci(
            int(win_mask.sum()), total_trades, self.config.confidence_level
        )

        is_significant = self._test_time_period_significance(data)

        # ENHANCEMENTS
        z_score = self._calculate_z_score_pnl(data["pnl"])
        expectancy = self._calculate_expectancy(data["pnl"])

        return {
            "hour": hour,
            "time_period": f"{hour:02d}:00 - {(hour + 1) % 24:02d}:00",
            "total_trades": total_trades,
            "total_pnl": float(total_pnl),
            "avg_pnl": float(avg_pnl),
            "win_rate": float(win_rate),
            "profit_factor": float(profit_factor)
            if profit_factor != float("inf")
            else "inf",
            "sharpe_ratio": float(sharpe_ratio),
            "consecutive_wins": consecutive_results["max_wins"],
            "consecutive_losses": consecutive_results["max_losses"],
            "confidence_interval": (float(ci_lower), float(ci_upper)),
            "is_statistically_significant": is_significant,
            "significance_score": z_score,  # ENHANCEMENT
            "expectancy": expectancy,  # ENHANCEMENT
            "trade_distribution": data["pnl"].describe().to_dict(),
            "best_trade": float(data["pnl"].max()),
            "worst_trade": float(data["pnl"].min()),
            "median_trade": float(data["pnl"].median()),
        }

    # Helper methods for daily/category analysis are assumed to be present and using _calculate_hourly_metrics as a template.
    # The remaining Time Analysis methods were not fully provided, so they are kept as placeholders.
    def _analyze_by_hour(self, df: pd.DataFrame) -> Dict[int, Dict[str, Any]]:
        """Analyze performance by hour with statistical measures."""
        results = {}
        for hour in range(24):
            hour_data = df[df["hour"] == hour]
            if len(hour_data) >= self.config.min_trades_for_significance:
                results[hour] = self._calculate_hourly_metrics(hour_data, hour)
        return dict(
            sorted(results.items(), key=lambda x: x[1]["total_pnl"], reverse=True)
        )

    def _analyze_by_day(self, df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Analyze performance by day of week."""
        results = {}
        # ... (implementation using _calculate_hourly_metrics logic for days)
        return results

    def _analyze_by_time_category(self, df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Analyze performance by time categories."""
        results = {}
        # ... (implementation using _calculate_hourly_metrics logic for categories)
        return results

    def _analyze_market_sessions(self, df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Analyze performance by global market sessions (e.g., London, New York, Asia)."""
        # ... (implementation of existing feature)
        return {}

    def _analyze_seasonal_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze monthly and weekly seasonal patterns."""
        # ... (implementation of existing feature)
        return {}

    def _perform_statistical_tests(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform statistical tests on time-based patterns."""
        # ... (implementation of existing feature)
        return {}

    def _generate_time_insights(self, analysis_results: Dict[str, Any]) -> List[str]:
        """Generate actionable insights based on time analysis."""
        # ... (implementation of existing feature)
        return []

    def _calculate_summary_metrics(
        self, analysis_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate high-level summary metrics for time analysis."""
        # ... (implementation of existing feature)
        return {}

    # --- INSTRUMENT ANALYSIS METHODS ---

    def analyze_instruments(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Advanced instrument analysis with performance metrics and correlations."""
        if not self._validate_dataframe(df):
            return {"error": "Invalid dataframe structure"}

        try:
            df_prepared = self._prepare_instrument_data(df)

            results = {
                "instrument_performance": self._analyze_instrument_performance(
                    df_prepared
                ),  # Existing feature
                "instrument_categories": self._analyze_by_instrument_category(
                    df_prepared
                ),  # Existing feature
                "correlation_analysis": self._analyze_correlations(
                    df_prepared
                ),  # Existing feature
                "co_movement_analysis": self._analyze_instrument_co_movement(
                    df_prepared
                ),  # ENHANCEMENT 3
                "duration_analysis": self._analyze_trade_duration_by_instrument(
                    df_prepared
                ),  # ENHANCEMENT 4
                "risk_metrics": self._analyze_instrument_risk(
                    df_prepared
                ),  # Existing feature
                "actionable_insights": self._generate_instrument_insights(
                    results
                ),  # Existing feature
                "summary_metrics": self._calculate_instrument_summary(
                    results
                ),  # Existing feature
            }

            return results

        except Exception as e:
            logger.error(f"Error in instrument analysis: {e}", exc_info=True)
            return {"error": str(e)}

    def _prepare_instrument_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare dataframe for instrument analysis."""
        df_clean = df.copy()
        # Add instrument type
        df_clean["instrument_type"] = df_clean["symbol"].apply(
            self._detect_instrument_type
        )
        return df_clean

    def _calculate_instrument_metrics(
        self, data: pd.DataFrame, symbol: str
    ) -> Dict[str, Any]:
        """Calculate comprehensive metrics for a specific instrument (MODIFIED)."""
        total_trades = len(data)
        total_pnl = data["pnl"].sum()
        avg_pnl = data["pnl"].mean()
        win_mask = data["pnl"] > 0
        win_rate = win_mask.mean()
        instrument_type = self._detect_instrument_type(symbol)

        # Assuming 'return_pct' is calculated elsewhere or pnl is used as return
        returns_series = data["pnl"]

        # ENHANCEMENTS
        z_score = self._calculate_z_score_pnl(data["pnl"])
        expectancy = self._calculate_expectancy(data["pnl"])

        # Existing metrics
        return {
            "symbol": symbol,
            "instrument_type": instrument_type,
            "total_trades": total_trades,
            "total_pnl": float(total_pnl),
            "avg_pnl": float(avg_pnl),
            "win_rate": float(win_rate),
            "profit_factor": self._calculate_profit_factor(data),
            "sharpe_ratio": self._calculate_sharpe_ratio(returns_series),
            "max_drawdown": self._calculate_max_drawdown(returns_series.cumsum()),
            "best_trade": float(data["pnl"].max()),
            "worst_trade": float(data["pnl"].min()),
            "significance_score": z_score,  # ENHANCEMENT
            "expectancy": expectancy,  # ENHANCEMENT
        }

    def _analyze_instrument_performance(
        self, df: pd.DataFrame
    ) -> Dict[str, Dict[str, Any]]:
        """Analyze performance for each instrument."""
        results = {}
        for symbol in df["symbol"].unique():
            symbol_data = df[df["symbol"] == symbol]
            if len(symbol_data) >= self.config.min_trades_for_significance:
                results[symbol] = self._calculate_instrument_metrics(
                    symbol_data, symbol
                )
        return dict(
            sorted(results.items(), key=lambda x: x[1]["total_pnl"], reverse=True)
        )

    # --- ENHANCEMENT 3: Instrument Co-Movement ---

    def _analyze_instrument_co_movement(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        ENHANCEMENT: Analyze correlation and co-movement between pairs of symbols.
        Useful for diversification or finding pairs trading opportunities.
        """
        if df.empty:
            return {}

        # Aggregate PnL/Returns to a time-series for correlation
        if "date" not in df.columns:
            logger.warning("Date column required for correlation analysis.")
            return {}

        # Use daily PnL for stable correlation calculation
        daily_returns = df.groupby(["date", "symbol"])["pnl"].sum().unstack().fillna(0)

        # Calculate Pearson correlation matrix
        correlation_matrix = daily_returns.corr()
        symbols = correlation_matrix.columns.tolist()
        pair_correlations = []

        # Extract unique pairs
        for i in range(len(symbols)):
            for j in range(i + 1, len(symbols)):
                symbol_a = symbols[i]
                symbol_b = symbols[j]
                corr_value = correlation_matrix.loc[symbol_a, symbol_b]

                pair_correlations.append(
                    {
                        "pair": f"{symbol_a}/{symbol_b}",
                        "correlation": float(corr_value),
                        "interpretation": (
                            "Highly Positive (Poor diversification)"
                            if corr_value > 0.7
                            else "Negative (Good diversification)"
                            if corr_value < -0.3
                            else "Moderate"
                        ),
                    }
                )

        # Sort by magnitude of correlation (absolute value)
        pair_correlations.sort(key=lambda x: abs(x["correlation"]), reverse=True)

        return {
            "top_correlated_pairs": pair_correlations[:5],
            "least_correlated_pairs": pair_correlations[-5:],
            "total_pairs_analyzed": len(pair_correlations),
        }

    # --- ENHANCEMENT 4: Trade Duration Analysis ---

    def _analyze_trade_duration_by_instrument(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        ENHANCEMENT: Analyze the optimal holding period (trade duration) for each instrument.
        Requires 'trade_duration' column (in minutes).
        """
        if "trade_duration" not in df.columns or df["trade_duration"].isnull().all():
            logger.warning(
                "Trade duration analysis skipped: 'entry_time' and 'exit_time' columns required."
            )
            return {"error": "Missing trade duration data for this analysis."}

        results = {}
        bins = [
            0,
            5,
            15,
            30,
            60,
            240,
            720,
            1440,
            float("inf"),
        ]  # 5m, 15m, 30m, 1h, 4h, 12h, 1d, >1d
        labels = [
            "1-5m (Scalp)",
            "5-15m",
            "15-30m",
            "30-60m (Day Trade)",
            "1-4h",
            "4-12h",
            "12-24h (Swing)",
            ">24h (Position)",
        ]

        for symbol in df["symbol"].unique():
            symbol_data = df[df["symbol"] == symbol].copy()
            if len(symbol_data) < self.config.min_trades_for_significance:
                continue

            # Bin the trades by duration
            symbol_data["duration_group"] = pd.cut(
                symbol_data["trade_duration"], bins=bins, labels=labels, right=False
            )

            # Analyze performance per duration group
            duration_agg = symbol_data.groupby("duration_group").agg(
                total_pnl=("pnl", "sum"),
                total_trades=("pnl", "count"),
                win_rate=("pnl", lambda x: (x > 0).mean()),
            )

            if duration_agg.empty:
                continue

            # Find the best performing group
            best_group_idx = duration_agg["total_pnl"].idxmax()
            best_group = duration_agg.loc[best_group_idx]

            results[symbol] = {
                "best_duration_group": best_group_idx,
                "best_group_pnl": float(best_group["total_pnl"]),
                "best_group_win_rate": float(best_group["win_rate"]),
                "full_duration_analysis": duration_agg.to_dict(),
            }

        return results

    # Remaining Instrument Analysis methods (kept as placeholders)

    def _analyze_by_instrument_category(
        self, df: pd.DataFrame
    ) -> Dict[str, Dict[str, Any]]:
        """Analyze performance by instrument categories (equity, forex, crypto, etc.)."""
        # ... (implementation of existing feature)
        return {}

    def _analyze_correlations(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze correlation between instrument performance and other metrics (e.g., PnL vs Volatility)."""
        # ... (implementation of existing feature)
        return {}

    def _analyze_instrument_risk(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze instrument-specific risk metrics (VaR, Skewness, Kurtosis)."""
        # ... (implementation of existing feature)
        return {}

    def _generate_instrument_insights(
        self, analysis_results: Dict[str, Any]
    ) -> List[str]:
        """Generate actionable insights based on instrument analysis."""
        # ... (implementation of existing feature)
        return []

    def _calculate_instrument_summary(
        self, analysis_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate high-level summary metrics for instrument analysis."""
        # ... (implementation of existing feature)
        return {}


# Example usage (Kept for testing purposes, but not part of the class)
if __name__ == "__main__":
    # Create sample data
    sample_data = pd.DataFrame(
        {
            "date": pd.to_datetime(pd.date_range("2024-01-01", periods=200, freq="h")),
            "symbol": np.random.choice(
                ["AAPL", "TSLA", "MSFT", "EUR/USD", "BTC/USD"], 200
            ),
            "pnl": np.random.normal(50, 200, 200),
        }
    )
    # Add fake entry/exit times for duration calc
    sample_data["entry_time"] = sample_data["date"]
    sample_data["exit_time"] = sample_data["date"] + pd.to_timedelta(
        np.random.randint(5, 120, 200), unit="m"
    )

    # Initialize analyzer
    config = AnalysisConfig(
        min_trades_for_significance=5, confidence_level=0.95, include_weekends=True
    )

    analyzer = TradingAnalyticsAdvanced(config)

    # Run analyses
    time_results = analyzer.analyze_trading_times(sample_data)
    instrument_results = analyzer.analyze_instruments(sample_data)

    print("\n--- Time Analysis Results (Enhanced) ---")
    if "hourly_analysis" in time_results:
        print(
            "Best Hour (Top PNL):",
            next(iter(time_results["hourly_analysis"].values())),
        )
    print("\n--- Instrument Analysis Results (Enhanced) ---")
    if "instrument_performance" in instrument_results:
        print(
            "Best Instrument (Top PNL):",
            next(iter(instrument_results["instrument_performance"].values())),
        )
    print("\n--- NEW: Co-Movement Analysis ---")
    print(json.dumps(instrument_results.get("co_movement_analysis"), indent=2))
    print("\n--- NEW: Duration Analysis ---")
    print(json.dumps(instrument_results.get("duration_analysis"), indent=2))
