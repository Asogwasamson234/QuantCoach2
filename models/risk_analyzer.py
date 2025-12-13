"""Trading Journal AI - Risk Analysis Module

Computes trade-level and portfolio-level risk metrics used by QuantCoach.
Enhanced to support different trader risk profiles and provide a clear assessment.
"""

import logging
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum
import pandas as pd
import numpy as np
import json  # Used for structured printing in the demo block
from scipy.stats import skew, kurtosis, norm

# Configure logging
logger = logging.getLogger(__name__)


# --- CONFIGURATION / PROFILES ---


class TraderRiskProfile(Enum):
    """
    Defines target risk thresholds for different trader types.
    Tuple: (Max Risk per Trade %, Max Account Risk % in a Day, Max Drawdown Target %)
    """

    CONSERVATIVE = (0.005, 0.015, 0.10)  # 0.5% per trade, 1.5% daily, 10% DD
    MODERATE = (0.01, 0.03, 0.15)  # 1% per trade, 3% daily, 15% DD
    AGGRESSIVE = (0.02, 0.06, 0.25)  # 2% per trade, 6% daily, 25% DD
    SPECULATOR = (0.05, 0.10, 0.35)  # 5% per trade, 10% daily, 35% DD

    def __init__(self, max_per_trade_pct, max_daily_pct, max_dd_pct):
        self.max_per_trade_pct = max_per_trade_pct
        self.max_daily_pct = max_daily_pct
        self.max_dd_pct = max_dd_pct


# --- DATA STRUCTURES ---


@dataclass
class RiskMetrics:
    """Calculated risk metrics for a trading journal."""

    # Position Sizing
    avg_position_pct: float = 0.0
    median_position_pct: float = 0.0
    max_position_pct: float = 0.0
    pct_over_risk_threshold: float = 0.0

    # Loss & Drawdown
    worst_trade_pct: float = 0.0  # Worst PNL as % of account
    max_drawdown_pct: float = 0.0
    max_consecutive_losses: int = 0

    # Statistical Risk (Tail Risk)
    skewness: float = 0.0
    kurtosis: float = 0.0

    # Value at Risk (VaR)
    var_95_pct: float = 0.0  # 95% worst-case loss as % of account
    cvar_95_pct: float = 0.0  # Conditional VaR (Expected shortfall)

    # Strategy Risk
    kelly_criterion_f: float = 0.0  # Optimal fraction to bet (f)

    # Behavioral Risk (requires 'date' column)
    avg_daily_risk_pct: float = 0.0
    pct_days_exceed_daily_risk: float = 0.0


@dataclass
class RiskAssessment:
    """Structured assessment against a specific profile."""

    profile: str = "N/A"
    risk_score: int = 0  # 0 (Low) to 100 (Extreme)
    overall_status: str = "N/A"
    flags: List[Dict[str, Any]] = field(default_factory=list)


# --- CORE CLASS ---


class RiskAnalyzer:
    """
    Analyzes trade data to quantify risk exposure and performance consistency.
    """

    def __init__(self, account_balance: float = 10000.0, risk_threshold: float = 0.02):
        """
        :param account_balance: Nominal account capital used to compute position sizing.
        :param risk_threshold: Position size threshold (fraction of account) considered high risk (default 2%).
        """
        self.account_balance = account_balance
        self.risk_threshold = risk_threshold

    def analyze_risk(self, trades: pd.DataFrame) -> RiskMetrics:
        """
        Calculates all comprehensive risk metrics from the trade data.

        :param trades: DataFrame with at least columns: `pnl`, `date` (optional), `max_loss` or equivalent.
        :return: RiskMetrics object containing all calculated risk statistics.
        """
        if trades is None or trades.empty:
            logger.warning("Empty or None DataFrame provided for risk analysis.")
            return RiskMetrics()

        df = trades.copy()

        # Input Data Validation and Preparation
        try:
            # Ensure PnL is available and numeric
            if "pnl" not in df.columns or not pd.api.types.is_numeric_dtype(df["pnl"]):
                raise ValueError("Required 'pnl' column is missing or not numeric.")

            # --- Robust way to get position size/risk as % of account ---
            # 1. Use existing 'max_loss' or 'risk_amount' column if available (ideal)
            if "max_loss" in df.columns and pd.api.types.is_numeric_dtype(
                df["max_loss"]
            ):
                df["trade_risk_abs"] = (
                    pd.to_numeric(df["max_loss"], errors="coerce").fillna(0).abs()
                )
            # 2. Fallback: Use the absolute value of PNL for losing trades
            else:
                df["trade_risk_abs"] = df["pnl"].apply(lambda x: abs(x) if x < 0 else 0)

            # Calculate risk taken as a percentage of the account
            df["position_pct"] = df["trade_risk_abs"] / self.account_balance

            # Daily returns for time series metrics
            df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
            daily_returns = df.groupby("date")["pnl"].sum() / self.account_balance
            cumulative_returns = daily_returns.cumsum().fillna(0.0)

        except Exception as e:
            logger.error(f"Data preparation error in risk analysis: {e}")
            # Reraise or return a base RiskMetrics to prevent application crash
            raise

        metrics = RiskMetrics()

        # --- 1. Position Sizing ---
        if not df["position_pct"].empty and df["position_pct"].sum() > 0:
            metrics.avg_position_pct = df["position_pct"].mean()
            metrics.median_position_pct = df["position_pct"].median()
            metrics.max_position_pct = df["position_pct"].max()
            metrics.pct_over_risk_threshold = (
                df["position_pct"] > self.risk_threshold
            ).sum() / len(df)

        # --- 2. Loss & Drawdown ---
        metrics.worst_trade_pct = (
            df["pnl"].min() / self.account_balance if not df["pnl"].empty else 0.0
        )
        metrics.max_drawdown_pct = self._calculate_maximum_drawdown(cumulative_returns)
        metrics.max_consecutive_losses, _ = self._calculate_consecutive_results(
            df["pnl"]
        )

        # --- 3. Statistical Risk (PNL Series) ---
        # Need at least 5 data points for meaningful stats
        if len(df["pnl"]) >= 5 and df["pnl"].std() > 0:
            metrics.skewness = skew(df["pnl"])
            metrics.kurtosis = kurtosis(df["pnl"])

        # --- 4. Value at Risk (VaR) ---
        if not daily_returns.empty and len(daily_returns) >= 5:
            metrics.var_95_pct = self._calculate_var(daily_returns, level=0.05)
            metrics.cvar_95_pct = self._calculate_cvar(daily_returns, level=0.05)

        # --- 5. Strategy Risk: Kelly Criterion ---
        metrics.kelly_criterion_f = self._calculate_kelly_criterion(df["pnl"])

        # --- 6. Behavioral Risk (Daily Aggregation) ---
        if not daily_returns.empty:
            metrics.avg_daily_risk_pct = daily_returns.abs().mean()
            daily_max_pnl_change = daily_returns.abs()

            # Assuming target daily risk is 2x the per-trade threshold for flagging
            daily_risk_threshold = 2 * self.risk_threshold

            metrics.pct_days_exceed_daily_risk = (
                daily_max_pnl_change > daily_risk_threshold
            ).sum() / len(daily_max_pnl_change)

        return metrics

    # --- HELPER METHODS ---

    def _calculate_maximum_drawdown(self, cumulative_returns: pd.Series) -> float:
        """Calculate Maximum Drawdown Percentage from cumulative returns (equity curve)."""
        if cumulative_returns.empty:
            return 0.0

        # Start the equity curve from 1.0 (100% of the account)
        equity_curve = 1.0 + cumulative_returns
        running_max = equity_curve.cummax()
        drawdown = running_max - equity_curve
        # Avoid division by zero
        drawdown_pct = (drawdown / running_max).replace([np.inf, -np.inf], 0)

        # Return max drawdown as a positive fraction
        return drawdown_pct.max()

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

        # The risk focus is on losses, return max_losses first
        return max_losses, max_wins

    def _calculate_var(self, daily_returns: pd.Series, level: float) -> float:
        """Calculate Historical Value at Risk (VaR) at a given percentile."""
        if daily_returns.empty:
            return 0.0
        # VaR is the negative of the quantile, representing the worst loss
        return -daily_returns.quantile(level)

    def _calculate_cvar(self, daily_returns: pd.Series, level: float) -> float:
        """Calculate Conditional Value at Risk (CVaR) or Expected Shortfall."""
        if daily_returns.empty:
            return 0.0
        # VaR is the value at the specified quantile
        var_value = daily_returns.quantile(level)
        # CVaR is the average loss of all returns worse than VaR
        cvar = daily_returns[daily_returns <= var_value].mean()

        # Return as a positive fraction
        return -cvar if not np.isnan(cvar) else 0.0

    def _calculate_kelly_criterion(self, pnl_series: pd.Series) -> float:
        """Calculate optimal fraction (f) to bet using the Kelly Criterion."""

        # Filter out break-even trades
        clean_pnl = pnl_series[pnl_series != 0]
        if clean_pnl.empty:
            return 0.0

        num_trades = len(clean_pnl)

        # Win Rate (P)
        P = (clean_pnl > 0).sum() / num_trades

        # Loss Rate (Q)
        Q = 1 - P

        if Q == 0 or P == 0:
            return 0.0

        # Win/Loss Ratio (B) - Average Win / Average Loss Magnitude
        avg_win = clean_pnl[clean_pnl > 0].mean()
        avg_loss = abs(clean_pnl[clean_pnl < 0].mean())

        if avg_loss == 0 or avg_win == 0:
            return 0.0

        B = avg_win / avg_loss

        # Kelly f = (P*B - Q) / B
        kelly_f = (P * B - Q) / B

        # Cap between 0 and 100%
        return np.clip(kelly_f, 0.0, 1.0)

    # --- ASSESSMENT METHOD (Addresses Trader Profiles) ---

    def assess_risk(
        self,
        metrics: RiskMetrics,
        profile_type: TraderRiskProfile = TraderRiskProfile.MODERATE,
    ) -> RiskAssessment:
        """
        Assesses the calculated risk metrics against a specific TraderRiskProfile.

        :param metrics: The calculated RiskMetrics object.
        :param profile_type: The target TraderRiskProfile (Enum).
        :return: RiskAssessment object with score and flags.
        """
        assessment = RiskAssessment(profile=profile_type.name)
        score = 0
        max_score = 400

        # Risk Flags (100 points for each main category)

        # 1. Position Sizing Flag (Max 100 points)
        if metrics.max_position_pct > profile_type.max_per_trade_pct * 2:
            score += 100
            assessment.flags.append(
                {
                    "metric": "Max Position Size",
                    "status": "CRITICAL",
                    "value": f"{metrics.max_position_pct * 100:.1f}%",
                    "threshold": f"{profile_type.max_per_trade_pct * 100:.1f}%",
                    "message": "Max risk per trade is more than double the profile limit.",
                }
            )
        elif metrics.max_position_pct > profile_type.max_per_trade_pct:
            score += 50
            assessment.flags.append(
                {
                    "metric": "Max Position Size",
                    "status": "HIGH",
                    "value": f"{metrics.max_position_pct * 100:.1f}%",
                    "threshold": f"{profile_type.max_per_trade_pct * 100:.1f}%",
                    "message": "Max risk per trade exceeds the profile limit.",
                }
            )

        # 2. Drawdown Flag (Max 100 points)
        if metrics.max_drawdown_pct > profile_type.max_dd_pct * 1.5:
            score += 100
            assessment.flags.append(
                {
                    "metric": "Max Drawdown",
                    "status": "CRITICAL",
                    "value": f"{metrics.max_drawdown_pct * 100:.1f}%",
                    "threshold": f"{profile_type.max_dd_pct * 100:.1f}%",
                    "message": "Max Drawdown significantly exceeds the profile limit.",
                }
            )
        elif metrics.max_drawdown_pct > profile_type.max_dd_pct:
            score += 50
            assessment.flags.append(
                {
                    "metric": "Max Drawdown",
                    "status": "HIGH",
                    "value": f"{metrics.max_drawdown_pct * 100:.1f}%",
                    "threshold": f"{profile_type.max_dd_pct * 100:.1f}%",
                    "message": "Max Drawdown exceeds the profile limit.",
                }
            )

        # 3. Tail Risk Flag (Max 100 points) - VaR
        # Check if 95% worst daily loss exceeds half the max daily risk
        if metrics.var_95_pct > profile_type.max_daily_pct * 0.5:
            score += 50
            assessment.flags.append(
                {
                    "metric": "Value at Risk (VaR)",
                    "status": "MEDIUM",
                    "value": f"{metrics.var_95_pct * 100:.2f}%",
                    "threshold": f"50% of max daily risk ({profile_type.max_daily_pct * 50:.2f}%)",
                    "message": "95% VaR indicates higher daily tail risk than desired for this profile.",
                }
            )

        # 4. Behavioral Risk Flag (Max 100 points) - Daily Risk Exceeded
        if (
            metrics.pct_days_exceed_daily_risk > 0.10
        ):  # More than 10% of days had too much risk
            score += 100
            assessment.flags.append(
                {
                    "metric": "Daily Risk Consistency",
                    "status": "CRITICAL",
                    "value": f"{metrics.pct_days_exceed_daily_risk * 100:.1f}% of days",
                    "threshold": "10%",
                    "message": "Excessive risk taken on multiple trading days (behavioral issue).",
                }
            )
        elif metrics.pct_days_exceed_daily_risk > 0.05:
            score += 50
            assessment.flags.append(
                {
                    "metric": "Daily Risk Consistency",
                    "status": "HIGH",
                    "value": f"{metrics.pct_days_exceed_daily_risk * 100:.1f}% of days",
                    "threshold": "5%",
                    "message": "Risk limits were exceeded on a noticeable number of days.",
                }
            )

        # Normalize score and determine overall status
        normalized_score = min(100, int(score / max_score * 100))
        assessment.risk_score = normalized_score

        if normalized_score >= 80:
            assessment.overall_status = "EXTREME RISK"
        elif normalized_score >= 50:
            assessment.overall_status = "HIGH RISK"
        elif normalized_score >= 20:
            assessment.overall_status = "MODERATE RISK"
        else:
            assessment.overall_status = "LOW RISK"

        return assessment


# Example usage
if __name__ == "__main__":
    # Example usage for testing and demonstration (requires pandas, numpy, and scipy)

    try:
        # 1. Create Sample Data
        np.random.seed(42)
        days = 100
        # Ensure the date range creation is robust
        dates = pd.to_datetime(pd.date_range("2024-01-01", periods=days, freq="D"))

        # Simulate a trader with generally positive expectancy but poor risk control
        pnl_values = np.random.normal(50, 150, 300)
        # Inject one very high-risk loss
        pnl_values[5] = -4000

        # Ensure trade data generation is robust against date/pnl mismatch
        num_trades = min(
            len(pnl_values), len(dates.repeat(np.random.randint(2, 4, days)))
        )

        trade_data = pd.DataFrame(
            {
                "date": dates.repeat(np.random.randint(2, 4, days))[:num_trades],
                "pnl": pnl_values[:num_trades],
                # max_loss for a trade of $10,000 account. 1.5% max risk per trade ($150)
                "max_loss": np.random.uniform(50, 150, num_trades),
            }
        )

        # Inject the $4000 loss and set its max_loss proxy high (40% risk)
        if 5 < len(trade_data):
            trade_data.loc[trade_data.index[5], "pnl"] = -4000
            trade_data.loc[trade_data.index[5], "max_loss"] = 4000

        # 2. Initialize Analyzer and Profiles
        ACCOUNT_CAPITAL = 10000.0
        analyzer = RiskAnalyzer(account_balance=ACCOUNT_CAPITAL)

        # 3. Analyze Risk
        risk_metrics = analyzer.analyze_risk(trade_data)

        # 4. Assess Risk against Profiles
        assessment_moderate = analyzer.assess_risk(
            risk_metrics, TraderRiskProfile.MODERATE
        )
        assessment_aggressive = analyzer.assess_risk(
            risk_metrics, TraderRiskProfile.AGGRESSIVE
        )

        # 5. Print Results
        print("\n" + "=" * 60)
        print("      QUANTCOACH RISK ANALYSIS REPORT (DEMO)")
        print("=" * 60)

        print("\n🔬 CALCULATED METRICS:")
        print(f"  Max Drawdown: {risk_metrics.max_drawdown_pct * 100:.2f}%")
        print(f"  Max Pos. Size: {risk_metrics.max_position_pct * 100:.2f}%")
        print(f"  95% VaR (Daily): {risk_metrics.var_95_pct * 100:.2f}%")
        print(
            f"  Skewness/Kurtosis: {risk_metrics.skewness:.2f} / {risk_metrics.kurtosis:.2f}"
        )
        print(
            f"  Kelly Criterion f: {risk_metrics.kelly_criterion_f * 100:.1f}% (Optimal bet size)"
        )

        print("\n" + "=" * 60)
        print("      RISK ASSESSMENT (vs MODERATE Profile)")
        print("=" * 60)
        print(
            f"  Profile Max Per-Trade Risk: {TraderRiskProfile.MODERATE.max_per_trade_pct * 100:.1f}%"
        )
        print(
            f"  Overall Status: {assessment_moderate.overall_status} (Score: {assessment_moderate.risk_score})"
        )
        print(json.dumps(assessment_moderate.flags, indent=2))

        print("\n" + "=" * 60)
        print("      RISK ASSESSMENT (vs AGGRESSIVE Profile)")
        print("=" * 60)
        print(
            f"  Profile Max Per-Trade Risk: {TraderRiskProfile.AGGRESSIVE.max_per_trade_pct * 100:.1f}%"
        )
        print(
            f"  Overall Status: {assessment_aggressive.overall_status} (Score: {assessment_aggressive.risk_score})"
        )
        print(json.dumps(assessment_aggressive.flags, indent=2))

    except Exception as e:
        print("\n" + "=" * 60)
        print("      DEMO EXECUTION ERROR")
        print("=" * 60)
        print(
            f"An error occurred during the demonstration run: {type(e).__name__}: {e}"
        )
        print("Please ensure pandas, numpy, and scipy are installed and up-to-date.")
