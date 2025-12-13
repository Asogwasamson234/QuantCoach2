"""
Trading Journal AI - Advanced Strategy Advisor Module

Generates personalized, actionable trading recommendations based on comprehensive
analysis of trader's performance, risk profile, behavioral patterns, and market context.
"""

import logging
from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class PriorityLevel(Enum):
    """Priority levels for recommendations."""

    CRITICAL = ("CRITICAL", 5, "🔴", "Immediate action required")
    HIGH = ("HIGH", 4, "🟠", "Address soon to prevent losses")
    MEDIUM = ("MEDIUM", 3, "🟡", "Improvement opportunity")
    LOW = ("LOW", 2, "🟢", "Fine-tuning for optimization")
    INFO = ("INFO", 1, "🔵", "Informational insight")


class TraderProfile(Enum):
    """Trader profile classifications."""

    CONSERVATIVE = ("Conservative", 0.02, 0.1, 0.15)
    MODERATE = ("Moderate", 0.05, 0.2, 0.25)
    AGGRESSIVE = ("Aggressive", 0.10, 0.3, 0.35)
    PRO_DAY_TRADER = ("Professional Day Trader", 0.03, 0.15, 0.20)
    SWING_TRADER = ("Swing Trader", 0.05, 0.25, 0.30)

    def __init__(
        self, label, max_position_size, max_drawdown_tolerance, risk_per_trade
    ):
        self.label = label
        self.max_position_size = max_position_size
        self.max_drawdown_tolerance = max_drawdown_tolerance
        self.risk_per_trade = risk_per_trade


@dataclass
class StrategyAdvice:
    """Data class for individual advice items."""

    area: str
    finding: str
    advice: str
    priority: PriorityLevel
    confidence: float  # 0-1 confidence in the recommendation
    expected_impact: str  # "HIGH", "MEDIUM", "LOW"
    action_steps: List[str] = field(default_factory=list)
    timeframe: str = "Immediate"  # Immediate, Short-term, Long-term
    metrics_affected: List[str] = field(default_factory=list)


@dataclass
class AdvisorConfig:
    """Configuration for strategy advisor."""

    trader_profile: TraderProfile = TraderProfile.MODERATE
    account_size: float = 10000.0
    trading_experience_years: int = 2
    primary_market: str = "US Equities"
    trading_style: str = "Day Trading"
    risk_tolerance: str = "Medium"
    performance_benchmark: Dict[str, float] = field(
        default_factory=lambda: {
            "win_rate": 0.55,
            "profit_factor": 1.8,
            "sharpe_ratio": 1.2,
            "max_drawdown": -0.15,
            "avg_risk_reward": 1.5,
        }
    )
    custom_rules: Dict[str, Any] = field(default_factory=dict)


class StrategyAdvisor:
    """Advanced strategy advisor with personalized recommendations."""

    def __init__(self, config: Optional[AdvisorConfig] = None):
        """Initialize strategy advisor with configuration."""
        self.config = config or AdvisorConfig()
        self._setup_benchmarks()
        self._setup_pattern_library()

    def _setup_benchmarks(self):
        """Setup performance benchmarks based on trader profile."""
        self.benchmarks = {
            TraderProfile.CONSERVATIVE: {
                "win_rate": 0.60,
                "profit_factor": 2.0,
                "sharpe_ratio": 1.5,
                "max_drawdown": -0.10,
                "avg_risk_reward": 2.0,
                "max_positions_per_day": 3,
            },
            TraderProfile.MODERATE: {
                "win_rate": 0.55,
                "profit_factor": 1.8,
                "sharpe_ratio": 1.2,
                "max_drawdown": -0.15,
                "avg_risk_reward": 1.5,
                "max_positions_per_day": 5,
            },
            TraderProfile.AGGRESSIVE: {
                "win_rate": 0.50,
                "profit_factor": 1.5,
                "sharpe_ratio": 0.8,
                "max_drawdown": -0.25,
                "avg_risk_reward": 1.0,
                "max_positions_per_day": 10,
            },
        }

    def _setup_pattern_library(self):
        """Setup library of trading patterns and their characteristics."""
        self.pattern_library = {
            "breakout": {
                "expected_win_rate": 0.45,
                "expected_rr": 2.0,
                "holding_period": "minutes_to_hours",
                "risk_level": "Medium",
                "market_condition": "Trending",
            },
            "pullback": {
                "expected_win_rate": 0.55,
                "expected_rr": 1.5,
                "holding_period": "hours_to_days",
                "risk_level": "Low",
                "market_condition": "Trending",
            },
            "reversal": {
                "expected_win_rate": 0.40,
                "expected_rr": 3.0,
                "holding_period": "days",
                "risk_level": "High",
                "market_condition": "Range-bound",
            },
            "range_trade": {
                "expected_win_rate": 0.60,
                "expected_rr": 1.0,
                "holding_period": "minutes_to_hours",
                "risk_level": "Low",
                "market_condition": "Range-bound",
            },
            "news_trade": {
                "expected_win_rate": 0.35,
                "expected_rr": 2.5,
                "holding_period": "seconds_to_minutes",
                "risk_level": "High",
                "market_condition": "Volatile",
            },
        }

    def get_comprehensive_advice(
        self,
        performance_metrics: Dict[str, Any],
        risk_metrics: Dict[str, Any],
        psychology_metrics: Dict[str, Any],
        pattern_analysis: Dict[str, Any],
        trade_history: Optional[List[Dict]] = None,
        market_conditions: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate comprehensive personalized strategy recommendations.

        Args:
            performance_metrics: From performance tracker
            risk_metrics: From risk analyzer
            psychology_metrics: From psychology analyzer
            pattern_analysis: From pattern detector
            trade_history: Optional raw trade history for deeper analysis
            market_conditions: Current market conditions (volatility, trend, etc.)

        Returns:
            Dictionary with structured recommendations and action plan
        """
        # Initialize results structure
        advice = {
            "meta": {
                "generated_at": datetime.now().isoformat(),
                "trader_profile": self.config.trader_profile.label,
                "analysis_period": self._get_analysis_period(performance_metrics),
                "confidence_score": 0.0,
            },
            "performance_assessment": {},
            "recommendations": {
                "critical": [],
                "high_priority": [],
                "medium_priority": [],
                "low_priority": [],
                "informational": [],
            },
            "action_plan": {
                "immediate_actions": [],
                "short_term_goals": [],
                "long_term_improvements": [],
            },
            "risk_alerts": [],
            "strengths_to_maintain": [],
            "opportunities": [],
            "personalized_rules": [],
            "backtest_suggestions": [],
        }

        try:
            # Validate and process inputs
            processed_metrics = self._validate_and_process_metrics(
                performance_metrics, risk_metrics, psychology_metrics
            )

            # Comprehensive analysis
            self._analyze_performance(advice, processed_metrics, pattern_analysis)
            self._analyze_risk_profile(advice, processed_metrics)
            self._analyze_psychology_and_discipline(advice, processed_metrics)
            self._analyze_patterns_and_setups(advice, pattern_analysis)
            self._analyze_market_context(advice, market_conditions)

            # Generate personalized recommendations
            self._generate_position_sizing_advice(advice, processed_metrics)
            self._generate_entry_exit_advice(
                advice, processed_metrics, pattern_analysis
            )
            self._generate_risk_management_advice(advice, processed_metrics)
            self._generate_psychology_advice(advice, processed_metrics)

            # Create action plan
            self._create_action_plan(advice)

            # Calculate confidence score
            advice["meta"]["confidence_score"] = self._calculate_confidence_score(
                advice
            )

            # Generate summary
            advice["summary"] = self._generate_summary(advice)

        except Exception as e:
            logger.error(f"Error generating advice: {e}")
            advice["error"] = str(e)
            advice["recommendations"]["critical"].append(
                {
                    "area": "System Error",
                    "finding": "Error in analysis process",
                    "advice": "Please check input data and try again",
                    "priority": "CRITICAL",
                }
            )

        return advice


# Backward-compatible wrapper expected by the UI
def get_strategy_advice(
    performance_metrics: Dict[str, Any],
    risk_metrics: Optional[Dict[str, Any]] = None,
    psychology_metrics: Optional[Dict[str, Any]] = None,
    pattern_analysis: Optional[Dict[str, Any]] = None,
    trade_history: Optional[list] = None,
    market_conditions: Optional[Dict[str, Any]] = None,
    config: Optional[AdvisorConfig] = None,
):
    """Wrapper to maintain previous function-level API used by the Streamlit UI."""
    advisor = StrategyAdvisor(config)
    comprehensive_advice = advisor.get_comprehensive_advice(
        performance_metrics=performance_metrics,
        risk_metrics=risk_metrics or {},
        psychology_metrics=psychology_metrics or {},
        pattern_analysis=pattern_analysis or {},
        trade_history=trade_history,
        market_conditions=market_conditions,
    )

    # Transform comprehensive advice to simple format expected by UI
    simple_advice = {
        "priority_areas": list(
            set(
                rec["area"]
                for rec_list in comprehensive_advice["recommendations"].values()
                for rec in rec_list
            )
        ),
        "recommendations": [],
        "action_items": comprehensive_advice["action_plan"]["immediate_actions"],
        "risk_alerts": comprehensive_advice.get("risk_alerts", []),
        "summary": {
            "total_recommendations": comprehensive_advice["summary"][
                "total_recommendations"
            ],
            "high_priority_count": comprehensive_advice["summary"][
                "high_priority_recommendations"
            ],
            "success_probability": comprehensive_advice["meta"]["confidence_score"]
            / 100.0,
        },
    }

    # Flatten recommendations from all priority levels
    for priority_level, recs in comprehensive_advice["recommendations"].items():
        for rec in recs:
            simple_rec = {
                "priority": rec["priority"],
                "area": rec["area"],
                "finding": rec["finding"],
                "advice": rec["advice"],
                "expected_impact": rec.get("expected_impact", "MEDIUM"),
            }
            simple_advice["recommendations"].append(simple_rec)

    return simple_advice


class StrategyAdvisor:
    """Advanced strategy advisor with personalized recommendations."""

    def __init__(self, config: Optional[AdvisorConfig] = None):
        """Initialize strategy advisor with configuration."""
        self.config = config or AdvisorConfig()
        self._setup_benchmarks()
        self._setup_pattern_library()

    def _setup_benchmarks(self):
        """Setup performance benchmarks based on trader profile."""
        self.benchmarks = {
            TraderProfile.CONSERVATIVE: {
                "win_rate": 0.60,
                "profit_factor": 2.0,
                "sharpe_ratio": 1.5,
                "max_drawdown": -0.10,
                "avg_risk_reward": 2.0,
                "max_positions_per_day": 3,
            },
            TraderProfile.MODERATE: {
                "win_rate": 0.55,
                "profit_factor": 1.8,
                "sharpe_ratio": 1.2,
                "max_drawdown": -0.15,
                "avg_risk_reward": 1.5,
                "max_positions_per_day": 5,
            },
            TraderProfile.AGGRESSIVE: {
                "win_rate": 0.50,
                "profit_factor": 1.5,
                "sharpe_ratio": 0.8,
                "max_drawdown": -0.25,
                "avg_risk_reward": 1.0,
                "max_positions_per_day": 10,
            },
        }

    def _setup_pattern_library(self):
        """Setup library of trading patterns and their characteristics."""
        self.pattern_library = {
            "breakout": {
                "expected_win_rate": 0.45,
                "expected_rr": 2.0,
                "holding_period": "minutes_to_hours",
                "risk_level": "Medium",
                "market_condition": "Trending",
            },
            "pullback": {
                "expected_win_rate": 0.55,
                "expected_rr": 1.5,
                "holding_period": "hours_to_days",
                "risk_level": "Low",
                "market_condition": "Trending",
            },
            "reversal": {
                "expected_win_rate": 0.40,
                "expected_rr": 3.0,
                "holding_period": "days",
                "risk_level": "High",
                "market_condition": "Range-bound",
            },
            "range_trade": {
                "expected_win_rate": 0.60,
                "expected_rr": 1.0,
                "holding_period": "minutes_to_hours",
                "risk_level": "Low",
                "market_condition": "Range-bound",
            },
            "news_trade": {
                "expected_win_rate": 0.35,
                "expected_rr": 2.5,
                "holding_period": "seconds_to_minutes",
                "risk_level": "High",
                "market_condition": "Volatile",
            },
        }

    def get_comprehensive_advice(
        self,
        performance_metrics: Dict[str, Any],
        risk_metrics: Dict[str, Any],
        psychology_metrics: Dict[str, Any],
        pattern_analysis: Dict[str, Any],
        trade_history: Optional[List[Dict]] = None,
        market_conditions: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate comprehensive personalized strategy recommendations.

        Args:
            performance_metrics: From performance tracker
            risk_metrics: From risk analyzer
            psychology_metrics: From psychology analyzer
            pattern_analysis: From pattern detector
            trade_history: Optional raw trade history for deeper analysis
            market_conditions: Current market conditions (volatility, trend, etc.)

        Returns:
            Dictionary with structured recommendations and action plan
        """
        # Initialize results structure
        advice = {
            "meta": {
                "generated_at": datetime.now().isoformat(),
                "trader_profile": self.config.trader_profile.label,
                "analysis_period": self._get_analysis_period(performance_metrics),
                "confidence_score": 0.0,
            },
            "performance_assessment": {},
            "recommendations": {
                "critical": [],
                "high_priority": [],
                "medium_priority": [],
                "low_priority": [],
                "informational": [],
            },
            "action_plan": {
                "immediate_actions": [],
                "short_term_goals": [],
                "long_term_improvements": [],
            },
            "risk_alerts": [],
            "strengths_to_maintain": [],
            "opportunities": [],
            "personalized_rules": [],
            "backtest_suggestions": [],
        }

        try:
            # Validate and process inputs
            processed_metrics = self._validate_and_process_metrics(
                performance_metrics, risk_metrics, psychology_metrics
            )

            # Comprehensive analysis
            self._analyze_performance(advice, processed_metrics, pattern_analysis)
            self._analyze_risk_profile(advice, processed_metrics)
            self._analyze_psychology_and_discipline(advice, processed_metrics)
            self._analyze_patterns_and_setups(advice, pattern_analysis)
            self._analyze_market_context(advice, market_conditions)

            # Generate personalized recommendations
            self._generate_position_sizing_advice(advice, processed_metrics)
            self._generate_entry_exit_advice(
                advice, processed_metrics, pattern_analysis
            )
            self._generate_risk_management_advice(advice, processed_metrics)
            self._generate_psychology_advice(advice, processed_metrics)

            # Create action plan
            self._create_action_plan(advice)

            # Calculate confidence score
            advice["meta"]["confidence_score"] = self._calculate_confidence_score(
                advice
            )

            # Generate summary
            advice["summary"] = self._generate_summary(advice)

        except Exception as e:
            logger.error(f"Error generating advice: {e}")
            advice["error"] = str(e)
            advice["recommendations"]["critical"].append(
                {
                    "area": "System Error",
                    "finding": "Error in analysis process",
                    "advice": "Please check input data and try again",
                    "priority": "CRITICAL",
                }
            )

        return advice

    def _validate_and_process_metrics(
        self,
        performance_metrics: Dict[str, Any],
        risk_metrics: Dict[str, Any],
        psychology_metrics: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Validate and process input metrics."""
        processed = {
            "performance": performance_metrics or {},
            "risk": risk_metrics or {},
            "psychology": psychology_metrics or {},
        }

        # Set defaults for missing metrics
        defaults = {
            "performance": {
                "win_rate": 0.0,
                "profit_factor": 1.0,
                "sharpe_ratio": 0.0,
                "avg_risk_reward": 1.0,
                "total_trades": 0,
                "total_pnl": 0.0,
                "avg_win": 0.0,
                "avg_loss": 0.0,
                "largest_win": 0.0,
                "largest_loss": 0.0,
                "expectancy": 0.0,
            },
            "risk": {
                "avg_position_pct": 0.02,
                "max_drawdown": 0.0,
                "max_consecutive_losses": 0,
                "var_95": 0.0,
                "volatility": 0.0,
                "risk_of_ruin": 0.0,
            },
            "psychology": {
                "overtrade_days_count": 0,
                "revenge_trades_count": 0,
                "fomo_trades_count": 0,
                "discipline_score": 100,
                "emotional_bias_score": 50,
            },
        }

        for category in processed:
            for key, default in defaults[category].items():
                if key not in processed[category]:
                    processed[category][key] = default

        return processed

    def _analyze_performance(
        self,
        advice: Dict[str, Any],
        metrics: Dict[str, Any],
        pattern_analysis: Dict[str, Any],
    ):
        """Analyze performance metrics against benchmarks."""
        perf = metrics["performance"]
        benchmarks = self.benchmarks[self.config.trader_profile]

        # Win Rate Analysis
        win_rate = perf.get("win_rate", 0)
        benchmark_win_rate = benchmarks["win_rate"]
        win_rate_deviation = win_rate - benchmark_win_rate

        if win_rate_deviation < -0.15:
            self._add_recommendation(
                advice,
                "Win Rate",
                f"Win rate of {win_rate:.1%} is significantly below benchmark ({benchmark_win_rate:.1%})",
                "Focus on improving entry quality. Review losing trades for common entry mistakes. "
                "Consider waiting for higher probability setups.",
                PriorityLevel.HIGH,
                expected_impact="HIGH",
                action_steps=[
                    "Review last 20 losing trades for entry pattern",
                    "Implement stricter entry criteria checklist",
                    "Reduce trade frequency by 50% for 1 week",
                ],
            )
        elif win_rate_deviation < -0.05:
            self._add_recommendation(
                advice,
                "Win Rate",
                f"Win rate of {win_rate:.1%} is slightly below benchmark",
                "Your win rate needs modest improvement. Focus on better timing and setup selection.",
                PriorityLevel.MEDIUM,
            )
        elif win_rate > benchmark_win_rate + 0.1:
            advice["strengths_to_maintain"].append(
                f"Strong win rate of {win_rate:.1%} (above benchmark)"
            )

        # Profit Factor Analysis
        profit_factor = perf.get("profit_factor", 1.0)
        if profit_factor < 1.0:
            self._add_recommendation(
                advice,
                "Profitability",
                f"Profit factor is {profit_factor:.2f} (losing strategy)",
                "Your strategy is currently unprofitable. Stop trading and conduct thorough review. "
                "Consider paper trading until profit factor > 1.2.",
                PriorityLevel.CRITICAL,
                expected_impact="HIGH",
                action_steps=[
                    "Immediately stop live trading",
                    "Analyze last 50 trades for systematic issues",
                    "Implement strict stop-loss rules",
                ],
            )
        elif profit_factor < benchmarks["profit_factor"]:
            self._add_recommendation(
                advice,
                "Profitability",
                f"Profit factor of {profit_factor:.2f} could be improved",
                "Focus on letting winners run and cutting losers quickly. "
                "Consider trailing stops to capture more profit.",
                PriorityLevel.MEDIUM,
            )

        # Risk-Reward Ratio Analysis
        avg_rr = perf.get("avg_risk_reward", 1.0)
        benchmark_rr = benchmarks["avg_risk_reward"]

        if avg_rr < 1.0:
            self._add_recommendation(
                advice,
                "Risk-Reward",
                f"Average risk-reward ratio is {avg_rr:.2f} (risk > reward)",
                "You're risking more than you're aiming to gain. Set minimum 1:1.5 RR targets. "
                "Move stop-loss to breakeven after 1R profit.",
                PriorityLevel.HIGH,
            )
        elif avg_rr < benchmark_rr:
            advice["opportunities"].append(
                f"Improve average risk-reward from {avg_rr:.2f} to {benchmark_rr:.2f}+"
            )

        # Expectancy Analysis
        if "expectancy" in perf:
            expectancy = perf["expectancy"]
            if expectancy < 0:
                self._add_recommendation(
                    advice,
                    "Strategy Expectancy",
                    f"Negative expectancy of ${expectancy:.2f} per trade",
                    "Each trade loses money on average. Revise strategy or improve execution.",
                    PriorityLevel.CRITICAL,
                )

        # Consistency Analysis
        self._analyze_performance_consistency(advice, metrics, pattern_analysis)

    def _analyze_performance_consistency(
        self,
        advice: Dict[str, Any],
        metrics: Dict[str, Any],
        pattern_analysis: Dict[str, Any],
    ):
        """Analyze consistency of performance."""
        perf = metrics["performance"]

        # Check for performance degradation
        if "performance_trend" in perf:
            trend = perf["performance_trend"]
            if trend == "declining":
                self._add_recommendation(
                    advice,
                    "Performance Trend",
                    "Performance showing declining trend",
                    "Recent results are worse than historical. Review changes in market conditions or strategy.",
                    PriorityLevel.HIGH,
                )

        # Check for large variations in trade results
        if "pnl_std_dev" in perf:
            pnl_std = perf["pnl_std_dev"]
            avg_pnl = perf.get("avg_win", 0) - perf.get("avg_loss", 0)
            if avg_pnl > 0 and pnl_std > avg_pnl * 3:
                self._add_recommendation(
                    advice,
                    "Consistency",
                    f"High PnL variability (Std Dev: ${pnl_std:.2f})",
                    "Results are inconsistent. Focus on more predictable setups and consistent position sizing.",
                    PriorityLevel.MEDIUM,
                )

    def _analyze_risk_profile(self, advice: Dict[str, Any], metrics: Dict[str, Any]):
        """Analyze risk metrics and position sizing."""
        risk = metrics["risk"]

        # Position Sizing Analysis
        avg_position_pct = risk.get("avg_position_pct", 0.02)
        max_position_allowed = self.config.trader_profile.max_position_size

        if avg_position_pct > max_position_allowed:
            self._add_recommendation(
                advice,
                "Position Sizing",
                f"Average position size ({avg_position_pct:.1%}) exceeds profile limit ({max_position_allowed:.1%})",
                f"Reduce position sizes to {max_position_allowed:.1%} per trade maximum. "
                "This will lower drawdowns and improve risk-adjusted returns.",
                PriorityLevel.HIGH,
                action_steps=[
                    f"Set maximum position size to {max_position_allowed:.1%}",
                    "Use position size calculator for each trade",
                    "Review oversized positions from history",
                ],
            )
            advice["risk_alerts"].append(
                f"Position sizes exceed {self.config.trader_profile.label} profile limits"
            )

        # Drawdown Analysis
        max_dd = abs(risk.get("max_drawdown", 0))
        dd_tolerance = self.config.trader_profile.max_drawdown_tolerance

        if max_dd > dd_tolerance:
            self._add_recommendation(
                advice,
                "Drawdown Management",
                f"Max drawdown of {max_dd:.1%} exceeds tolerance of {dd_tolerance:.1%}",
                "Implement tighter risk controls: 1) Reduce position sizes 2) Use tighter stops "
                "3) Take breaks after 3 consecutive losses",
                PriorityLevel.CRITICAL,
                action_steps=[
                    "Reduce position sizes by 50% immediately",
                    "Implement daily loss limit of 2%",
                    "Stop trading for 1 day after 5% daily loss",
                ],
            )

        # Consecutive Losses
        max_consecutive = risk.get("max_consecutive_losses", 0)
        if max_consecutive >= 5:
            self._add_recommendation(
                advice,
                "Loss Streaks",
                f"Experienced {max_consecutive} consecutive losses",
                "After 3 consecutive losses, take a break. Review strategy after 5 losses.",
                PriorityLevel.MEDIUM,
                action_steps=[
                    "Implement mandatory 30-minute break after 3 consecutive losses",
                    "Review strategy after 5 consecutive losses",
                    "Reduce position size during losing streaks",
                ],
            )

        # Risk of Ruin
        risk_of_ruin = risk.get("risk_of_ruin", 0)
        if risk_of_ruin > 0.05:  # 5% risk of ruin is high
            self._add_recommendation(
                advice,
                "Risk of Ruin",
                f"Risk of ruin is {risk_of_ruin:.1%} (high)",
                "Immediately reduce position sizes and improve win rate or risk-reward ratio.",
                PriorityLevel.CRITICAL,
            )

    def _analyze_psychology_and_discipline(
        self, advice: Dict[str, Any], metrics: Dict[str, Any]
    ):
        """Analyze psychological metrics and trading discipline."""
        psych = metrics["psychology"]

        # Overtrading
        overtrade_count = psych.get("overtrade_days_count", 0)
        if overtrade_count > 0:
            self._add_recommendation(
                advice,
                "Overtrading",
                f"Detected {overtrade_count} day(s) with excessive trades",
                "Set strict daily trade limits based on your profile. Quality over quantity.",
                PriorityLevel.MEDIUM,
                action_steps=[
                    f"Set daily trade limit: {self.benchmarks[self.config.trader_profile]['max_positions_per_day']} trades",
                    "Log reason for each trade before execution",
                    "Implement mandatory 1-hour break after hitting daily limit",
                ],
            )

        # Revenge Trading
        revenge_count = psych.get("revenge_trades_count", 0)
        if revenge_count > 0:
            self._add_recommendation(
                advice,
                "Revenge Trading",
                f"Detected {revenge_count} revenge trade(s)",
                "Revenge trades have low success rates. Implement cooling-off periods after losses.",
                PriorityLevel.HIGH,
                action_steps=[
                    "Take 30-minute break after 2 consecutive losses",
                    "Review losing trades objectively before next trade",
                    "Set maximum daily loss limit",
                ],
            )

        # FOMO Trading
        fomo_count = psych.get("fomo_trades_count", 0)
        if fomo_count > 0:
            self._add_recommendation(
                advice,
                "FOMO Trading",
                f"Detected {fomo_count} FOMO trade(s)",
                "FOMO trades often enter at worst prices. Wait for pullbacks or next setup.",
                PriorityLevel.MEDIUM,
            )

        # Discipline Score
        discipline_score = psych.get("discipline_score", 100)
        if discipline_score < 70:
            self._add_recommendation(
                advice,
                "Trading Discipline",
                f"Discipline score is {discipline_score}/100",
                "Focus on following your trading plan strictly. Document every deviation.",
                PriorityLevel.MEDIUM,
            )

    def _analyze_patterns_and_setups(
        self, advice: Dict[str, Any], pattern_analysis: Dict[str, Any]
    ):
        """Analyze trading patterns and setup performance."""
        if not pattern_analysis:
            return

        # Identify best and worst setups
        if "pattern_performance" in pattern_analysis:
            patterns = pattern_analysis["pattern_performance"]

            # Find profitable vs unprofitable patterns
            profitable_patterns = []
            unprofitable_patterns = []

            for pattern_name, stats in patterns.items():
                if (
                    stats.get("profit_factor", 0) > 1.5
                    and stats.get("win_rate", 0) > 0.5
                ):
                    profitable_patterns.append((pattern_name, stats))
                elif stats.get("profit_factor", 0) < 1.0:
                    unprofitable_patterns.append((pattern_name, stats))

            # Recommend focusing on best patterns
            if profitable_patterns:
                top_pattern = max(
                    profitable_patterns, key=lambda x: x[1].get("profit_factor", 0)
                )
                advice["strengths_to_maintain"].append(
                    f"Strong performance with {top_pattern[0]} pattern "
                    f"(PF: {top_pattern[1].get('profit_factor', 0):.2f}, "
                    f"WR: {top_pattern[1].get('win_rate', 0):.1%})"
                )

                self._add_recommendation(
                    advice,
                    "Setup Optimization",
                    f"Found {len(profitable_patterns)} highly profitable pattern(s)",
                    f"Focus on your best setups. Consider allocating more capital to {top_pattern[0]} trades.",
                    PriorityLevel.LOW,
                )

            # Recommend avoiding worst patterns
            if unprofitable_patterns:
                worst_pattern = min(
                    unprofitable_patterns, key=lambda x: x[1].get("profit_factor", 0)
                )
                self._add_recommendation(
                    advice,
                    "Setup Avoidance",
                    f"Found {len(unprofitable_patterns)} unprofitable pattern(s)",
                    f"Avoid or revise {worst_pattern[0]} setup. It has PF: {worst_pattern[1].get('profit_factor', 0):.2f}.",
                    PriorityLevel.MEDIUM,
                )

        # Time-of-day patterns
        if "time_analysis" in pattern_analysis:
            time_stats = pattern_analysis["time_analysis"]
            if "best_time" in time_stats and "worst_time" in time_stats:
                advice["personalized_rules"].append(
                    f"Trade more during {time_stats['best_time']}, "
                    f"less during {time_stats['worst_time']}"
                )

    def _analyze_market_context(
        self, advice: Dict[str, Any], market_conditions: Optional[Dict[str, Any]]
    ):
        """Analyze market conditions and adjust recommendations."""
        if not market_conditions:
            return

        # Adjust recommendations based on market regime
        volatility = market_conditions.get("volatility", "normal")
        trend = market_conditions.get("trend", "neutral")

        if volatility == "high":
            advice["recommendations"]["medium_priority"].append(
                {
                    "area": "Market Conditions",
                    "finding": "High volatility environment detected",
                    "advice": "Reduce position sizes by 30-50% in high volatility. Use wider stops.",
                    "priority": "MEDIUM",
                }
            )

        if (
            trend == "strong_downtrend"
            and self.config.trading_style == "Trend Following"
        ):
            advice["recommendations"]["informational"].append(
                {
                    "area": "Market Regime",
                    "finding": "Strong downtrend, challenging for trend followers",
                    "advice": "Consider reducing trade frequency or switching to range/mean-reversion strategies.",
                    "priority": "INFO",
                }
            )

    def _generate_position_sizing_advice(
        self, advice: Dict[str, Any], metrics: Dict[str, Any]
    ):
        """Generate personalized position sizing advice."""
        perf = metrics["performance"]

        # Calculate optimal position size using Kelly Criterion (simplified)
        win_rate = perf.get("win_rate", 0.5)
        avg_win = perf.get("avg_win", 0)
        avg_loss = abs(perf.get("avg_loss", 0))

        if avg_loss > 0:
            win_loss_ratio = avg_win / avg_loss
            # Simplified fractional Kelly
            kelly_fraction = (
                win_rate * win_loss_ratio - (1 - win_rate)
            ) / win_loss_ratio
            optimal_fraction = max(
                0.01, min(0.25, kelly_fraction * 0.5)
            )  # Half-Kelly, capped

            if optimal_fraction > 0:
                advice["personalized_rules"].append(
                    f"Optimal position size: {optimal_fraction:.1%} per trade "
                    f"(based on {win_rate:.1%} win rate, {win_loss_ratio:.2f} win:loss ratio)"
                )

    def _generate_entry_exit_advice(
        self,
        advice: Dict[str, Any],
        metrics: Dict[str, Any],
        pattern_analysis: Dict[str, Any],
    ):
        """Generate advice on entry and exit optimization."""
        perf = metrics["performance"]

        # Entry timing analysis
        if "avg_entry_slippage" in perf:
            slippage = perf["avg_entry_slippage"]
            if slippage > 0.001:  # More than 0.1% slippage
                self._add_recommendation(
                    advice,
                    "Execution Quality",
                    f"Average entry slippage of {slippage:.3%}",
                    "Use limit orders instead of market orders. Enter on pullbacks to key levels.",
                    PriorityLevel.LOW,
                )

        # Exit optimization
        avg_rr = perf.get("avg_risk_reward", 1.0)
        if avg_rr < 1.5:
            advice["action_plan"]["short_term_goals"].append(
                f"Increase average risk-reward ratio from {avg_rr:.2f} to 1.5+ "
                "by letting winners run 25% longer"
            )

    def _generate_risk_management_advice(
        self, advice: Dict[str, Any], metrics: Dict[str, Any]
    ):
        """Generate advanced risk management advice."""
        risk = metrics["risk"]

        # Stop-loss placement
        if "avg_stop_distance" in risk:
            avg_stop = risk["avg_stop_distance"]
            # Suggest tighter stops if volatility allows
            advice["personalized_rules"].append(
                f"Average stop distance: {avg_stop:.2%}. "
                "Consider 1.5x ATR for dynamic stop placement."
            )

        # Correlation risk
        if "portfolio_correlation" in risk:
            correlation = risk["portfolio_correlation"]
            if correlation > 0.7:
                self._add_recommendation(
                    advice,
                    "Portfolio Diversification",
                    f"High portfolio correlation ({correlation:.2f})",
                    "Diversify across uncorrelated instruments to reduce portfolio risk.",
                    PriorityLevel.MEDIUM,
                )

    def _generate_psychology_advice(
        self, advice: Dict[str, Any], metrics: Dict[str, Any]
    ):
        """Generate psychology and mindset advice."""
        psych = metrics["psychology"]

        # Emotional bias
        bias_score = psych.get("emotional_bias_score", 50)
        if bias_score < 40:
            advice["action_plan"]["long_term_improvements"].append(
                "Work on emotional discipline through mindfulness and pre-trade routines"
            )

        # Stress management
        if "stress_level" in psych and psych["stress_level"] == "high":
            self._add_recommendation(
                advice,
                "Mental Health",
                "High trading stress detected",
                "Take regular breaks. Consider reducing position sizes or trading frequency.",
                PriorityLevel.MEDIUM,
            )

    def _create_action_plan(self, advice: Dict[str, Any]):
        """Create structured action plan from recommendations."""
        # Extract action items from recommendations
        for priority_level in ["critical", "high_priority", "medium_priority"]:
            for rec in advice["recommendations"][priority_level]:
                if "action_steps" in rec:
                    for step in rec["action_steps"]:
                        advice["action_plan"]["immediate_actions"].append(step)

        # Add structured goals
        self._add_structured_goals(advice)

    def _add_structured_goals(self, advice: Dict[str, Any]):
        """Add structured SMART goals to action plan."""
        # Short-term goals (1-2 weeks)
        advice["action_plan"]["short_term_goals"].extend(
            [
                "Achieve 3 consecutive days following all trading rules",
                "Reduce average position size to profile limit",
                "Implement and test new stop-loss strategy on 5 trades",
            ]
        )

        # Long-term improvements (1-3 months)
        advice["action_plan"]["long_term_improvements"].extend(
            [
                "Increase win rate by 5% through better setup selection",
                "Improve profit factor to 2.0+",
                "Develop and backtest 2 new trading strategies",
            ]
        )

    def _add_recommendation(
        self,
        advice: Dict[str, Any],
        area: str,
        finding: str,
        advice_text: str,
        priority: PriorityLevel,
        confidence: float = 0.8,
        expected_impact: str = "MEDIUM",
        action_steps: Optional[List[str]] = None,
        timeframe: str = "Immediate",
        metrics_affected: Optional[List[str]] = None,
    ):
        """Add a structured recommendation to advice."""
        recommendation = {
            "area": area,
            "finding": finding,
            "advice": advice_text,
            "priority": priority.value[0],
            "priority_icon": priority.value[2],
            "confidence": confidence,
            "expected_impact": expected_impact,
            "timeframe": timeframe,
        }

        if action_steps:
            recommendation["action_steps"] = action_steps

        if metrics_affected:
            recommendation["metrics_affected"] = metrics_affected

        # Add to appropriate priority list
        priority_key = {
            PriorityLevel.CRITICAL: "critical",
            PriorityLevel.HIGH: "high_priority",
            PriorityLevel.MEDIUM: "medium_priority",
            PriorityLevel.LOW: "low_priority",
            PriorityLevel.INFO: "informational",
        }[priority]

        advice["recommendations"][priority_key].append(recommendation)

    def _calculate_confidence_score(self, advice: Dict[str, Any]) -> float:
        """Calculate confidence score for the analysis (0-100)."""
        # Simple heuristic based on data quality and recommendation specificity
        score = 80.0  # Base confidence

        # Adjust based on recommendation count and priority
        critical_count = len(advice["recommendations"]["critical"])
        if critical_count > 0:
            score -= min(
                30, critical_count * 5
            )  # Reduce confidence for critical issues

        # Increase confidence if we have specific action items
        action_count = len(advice["action_plan"]["immediate_actions"])
        if action_count > 3:
            score += min(10, action_count)

        return max(0, min(100, score))

    def _generate_summary(self, advice: Dict[str, Any]) -> Dict[str, Any]:
        """Generate executive summary of advice."""
        total_recs = sum(len(recs) for recs in advice["recommendations"].values())
        critical_recs = len(advice["recommendations"]["critical"])
        high_recs = len(advice["recommendations"]["high_priority"])

        # Determine overall status
        if critical_recs > 0:
            status = "CRITICAL_NEED_ATTENTION"
        elif high_recs > 2:
            status = "NEEDS_IMPROVEMENT"
        elif total_recs > 5:
            status = "OPTIMIZATION_NEEDED"
        else:
            status = "HEALTHY"

        return {
            "overall_status": status,
            "total_recommendations": total_recs,
            "critical_recommendations": critical_recs,
            "high_priority_recommendations": high_recs,
            "immediate_actions_count": len(advice["action_plan"]["immediate_actions"]),
            "key_focus_areas": list(
                set(
                    rec["area"]
                    for rec_list in advice["recommendations"].values()
                    for rec in rec_list[:3]  # Top 3 from each category
                )
            )[:3],
            "estimated_time_to_implement": self._estimate_implementation_time(advice),
        }

    def _estimate_implementation_time(self, advice: Dict[str, Any]) -> str:
        """Estimate time required to implement recommendations."""
        critical_count = len(advice["recommendations"]["critical"])
        high_count = len(advice["recommendations"]["high_priority"])

        if critical_count > 0:
            return "Immediate (1-3 days)"
        elif high_count > 3:
            return "1-2 weeks"
        else:
            return "2-4 weeks"

    def _get_analysis_period(self, performance_metrics: Dict[str, Any]) -> str:
        """Extract analysis period from metrics."""
        if "analysis_period" in performance_metrics:
            return performance_metrics["analysis_period"]

        # Try to infer from other fields
        if "start_date" in performance_metrics and "end_date" in performance_metrics:
            return f"{performance_metrics['start_date']} to {performance_metrics['end_date']}"

        return "Recent period"

    def export_advice_report(self, advice: Dict[str, Any], format: str = "json") -> str:
        """Export advice in specified format."""
        if format.lower() == "json":
            return json.dumps(advice, indent=2, default=str)
        elif format.lower() == "text":
            return self._generate_text_report(advice)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _generate_text_report(self, advice: Dict[str, Any]) -> str:
        """Generate human-readable text report."""
        lines = [
            "=" * 60,
            "TRADING STRATEGY ADVISOR REPORT",
            "=" * 60,
            f"Generated: {advice['meta']['generated_at']}",
            f"Trader Profile: {advice['meta']['trader_profile']}",
            f"Confidence Score: {advice['meta']['confidence_score']:.1f}/100",
            f"Analysis Period: {advice['meta']['analysis_period']}",
            "",
            "EXECUTIVE SUMMARY",
            "-" * 40,
        ]

        summary = advice.get("summary", {})
        lines.extend(
            [
                f"Overall Status: {summary.get('overall_status', 'UNKNOWN')}",
                f"Total Recommendations: {summary.get('total_recommendations', 0)}",
                f"Critical Items: {summary.get('critical_recommendations', 0)}",
                f"High Priority: {summary.get('high_priority_recommendations', 0)}",
                f"Key Focus Areas: {', '.join(summary.get('key_focus_areas', []))}",
                "",
                "CRITICAL RECOMMENDATIONS",
                "-" * 40,
            ]
        )

        for rec in advice["recommendations"]["critical"]:
            lines.extend(
                [
                    f"🔴 {rec['area']}: {rec['finding']}",
                    f"   Advice: {rec['advice']}",
                    f"   Impact: {rec.get('expected_impact', 'MEDIUM')}",
                    "",
                ]
            )

        lines.extend(
            [
                "IMMEDIATE ACTION ITEMS",
                "-" * 40,
            ]
        )

        for i, action in enumerate(advice["action_plan"]["immediate_actions"][:5], 1):
            lines.append(f"{i}. {action}")

        if len(advice["action_plan"]["immediate_actions"]) > 5:
            lines.append(
                f"... and {len(advice['action_plan']['immediate_actions']) - 5} more"
            )

        lines.extend(
            [
                "",
                "STRENGTHS TO MAINTAIN",
                "-" * 40,
            ]
        )

        for strength in advice["strengths_to_maintain"][:3]:
            lines.append(f"✓ {strength}")

        return "\n".join(lines)


# Example usage
if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)

    # Create advisor with custom config
    config = AdvisorConfig(
        trader_profile=TraderProfile.MODERATE,
        account_size=25000.0,
        trading_experience_years=3,
        primary_market="US Equities",
        trading_style="Swing Trading",
        risk_tolerance="Medium",
    )

    advisor = StrategyAdvisor(config)

    # Sample input data
    sample_metrics = {
        "performance": {
            "win_rate": 0.48,
            "profit_factor": 1.65,
            "sharpe_ratio": 0.9,
            "avg_risk_reward": 1.3,
            "total_trades": 127,
            "total_pnl": 4235.50,
            "avg_win": 325.75,
            "avg_loss": -275.20,
            "expectancy": 33.35,
            "pnl_std_dev": 450.25,
            "performance_trend": "stable",
        },
        "risk": {
            "avg_position_pct": 0.08,
            "max_drawdown": -0.18,
            "max_consecutive_losses": 4,
            "var_95": -1250.0,
            "volatility": 0.045,
            "risk_of_ruin": 0.03,
            "avg_stop_distance": 0.023,
        },
        "psychology": {
            "overtrade_days_count": 2,
            "revenge_trades_count": 1,
            "fomo_trades_count": 3,
            "discipline_score": 72,
            "emotional_bias_score": 45,
            "stress_level": "medium",
        },
    }

    sample_patterns = {
        "pattern_performance": {
            "breakout": {"win_rate": 0.42, "profit_factor": 1.8, "total_trades": 45},
            "pullback": {"win_rate": 0.58, "profit_factor": 2.2, "total_trades": 32},
            "reversal": {"win_rate": 0.35, "profit_factor": 0.8, "total_trades": 28},
        },
        "time_analysis": {"best_time": "10:00-12:00", "worst_time": "14:00-16:00"},
    }

    # Generate advice
    print("Generating comprehensive strategy advice...")
    advice = advisor.get_comprehensive_advice(
        performance_metrics=sample_metrics["performance"],
        risk_metrics=sample_metrics["risk"],
        psychology_metrics=sample_metrics["psychology"],
        pattern_analysis=sample_patterns,
    )

    # Export and display
    print("\n" + advisor.export_advice_report(advice, format="text"))
