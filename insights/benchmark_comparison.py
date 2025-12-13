"""Benchmark comparison and performance tracking.

Compares trader performance against industry benchmarks and historical trends.
Improved version with better architecture, validation, and statistical methods.
"""

from typing import Dict, List, Optional, Any, TypedDict, Literal, Union
import pandas as pd
import numpy as np
from dataclasses import dataclass
import yaml
import json
import logging
from datetime import datetime
from enum import Enum

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PerformanceRating(Enum):
    """Performance rating levels."""

    ELITE = ("Elite", 90, "🏆", "Top 5% of traders")
    EXCELLENT = ("Excellent", 80, "⭐", "Top 20% of traders")
    GOOD = ("Good", 70, "✓", "Above average")
    AVERAGE = ("Average", 60, "○", "Average performance")
    BELOW_AVERAGE = ("Below Average", 50, "✗", "Needs improvement")
    POOR = ("Poor", 0, "⚠️", "Below expectations")

    def __init__(self, label, min_score, icon, description):
        self.label = label
        self.min_score = min_score
        self.icon = icon
        self.description = description

    @classmethod
    def from_score(cls, score: float) -> "PerformanceRating":
        for rating in reversed(cls):
            if score >= rating.min_score:
                return rating
        return cls.POOR


@dataclass
class BenchmarkMetrics:
    """Data class for benchmark metrics."""

    win_rate: float
    profit_factor: float
    sharpe_ratio: float
    max_drawdown: float
    avg_trade_duration: float
    description: str = ""
    weight: float = 1.0  # Weight in composite calculations


@dataclass
class ComparisonResult:
    """Data class for comparison results."""

    metric: str
    trader_value: float
    benchmark_value: float
    difference_pct: float
    performance: Literal["better", "worse", "equal"]
    significance: bool
    percentile: Optional[int] = None


class BenchmarkComparison:
    """Compares trading performance against benchmarks with improved architecture."""

    def __init__(self, config_path: Optional[str] = None):
        """Initialize benchmark comparison.

        Args:
            config_path: Path to YAML/JSON config file with benchmarks.
                        If None, uses default benchmarks.
        """
        self.benchmarks = self._load_benchmarks(config_path)
        self._validate_benchmarks()

        # Define metric importance weights (sum to 1.0)
        self.metric_weights = {
            "profit_factor": 0.35,  # Most important for profitability
            "max_drawdown": 0.30,  # Critical for risk management
            "sharpe_ratio": 0.25,  # Risk-adjusted returns
            "win_rate": 0.10,  # Less important alone
        }

        # Statistical significance threshold (5% minimum difference)
        self.significance_threshold = 0.05

    def _load_benchmarks(
        self, config_path: Optional[str]
    ) -> Dict[str, BenchmarkMetrics]:
        """Load benchmarks from config file or use defaults."""
        if config_path:
            try:
                with open(config_path, "r") as f:
                    if config_path.endswith(".yaml") or config_path.endswith(".yml"):
                        config = yaml.safe_load(f)
                    else:
                        config = json.load(f)
                return self._parse_benchmark_config(config)
            except Exception as e:
                logger.warning(
                    f"Failed to load config from {config_path}: {e}. Using defaults."
                )

        # Default benchmarks
        return {
            "retail_trader": BenchmarkMetrics(
                win_rate=0.45,
                profit_factor=1.5,
                sharpe_ratio=0.5,
                max_drawdown=0.25,
                avg_trade_duration=5,
                description="Typical retail trader performance",
                weight=1.0,
            ),
            "professional": BenchmarkMetrics(
                win_rate=0.55,
                profit_factor=2.0,
                sharpe_ratio=1.5,
                max_drawdown=0.15,
                avg_trade_duration=3,
                description="Professional trader/fund performance",
                weight=0.8,
            ),
            "day_trader": BenchmarkMetrics(
                win_rate=0.52,
                profit_factor=1.6,
                sharpe_ratio=1.0,
                max_drawdown=0.10,
                avg_trade_duration=0.5,
                description="Full-time day trader performance",
                weight=0.9,
            ),
            "swing_trader": BenchmarkMetrics(
                win_rate=0.48,
                profit_factor=1.7,
                sharpe_ratio=0.9,
                max_drawdown=0.18,
                avg_trade_duration=7,
                description="Swing trader (3-10 day holds)",
                weight=0.85,
            ),
        }

    def _parse_benchmark_config(self, config: Dict) -> Dict[str, BenchmarkMetrics]:
        """Parse benchmark configuration into BenchmarkMetrics objects."""
        benchmarks = {}
        for name, metrics in config.items():
            benchmarks[name] = BenchmarkMetrics(**metrics)
        return benchmarks

    def _validate_benchmarks(self):
        """Validate benchmark data integrity."""
        for name, benchmark in self.benchmarks.items():
            if not 0 <= benchmark.win_rate <= 1:
                raise ValueError(f"Invalid win_rate for {name}: {benchmark.win_rate}")
            if benchmark.profit_factor < 0:
                raise ValueError(
                    f"Invalid profit_factor for {name}: {benchmark.profit_factor}"
                )
            if benchmark.max_drawdown < 0 or benchmark.max_drawdown > 1:
                raise ValueError(
                    f"Invalid max_drawdown for {name}: {benchmark.max_drawdown}"
                )
            if benchmark.avg_trade_duration < 0:
                raise ValueError(
                    f"Invalid avg_trade_duration for {name}: {benchmark.avg_trade_duration}"
                )

    def validate_trader_metrics(self, metrics: Dict[str, float]) -> List[str]:
        """Validate trader metrics and return list of issues."""
        issues = []

        required_metrics = ["win_rate", "profit_factor", "sharpe_ratio", "max_drawdown"]
        for metric in required_metrics:
            if metric not in metrics:
                issues.append(f"Missing required metric: {metric}")

        # Validate ranges
        win_rate = metrics.get("win_rate")
        if win_rate is not None and not 0 <= win_rate <= 1:
            issues.append(f"Win rate must be between 0 and 1, got: {win_rate}")

        profit_factor = metrics.get("profit_factor")
        if profit_factor is not None and profit_factor < 0:
            issues.append(f"Profit factor cannot be negative, got: {profit_factor}")

        max_drawdown = metrics.get("max_drawdown")
        if max_drawdown is not None and (max_drawdown < 0 or max_drawdown > 1):
            issues.append(f"Max drawdown must be between 0 and 1, got: {max_drawdown}")

        return issues

    def compare_to_benchmark(
        self,
        metrics: Dict[str, float],
        benchmark_type: str = "retail_trader",
        sample_size: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Compare metrics against a benchmark with statistical significance.

        Args:
            metrics: Trader's performance metrics dict
            benchmark_type: Type of benchmark to compare against
            sample_size: Number of trades for statistical significance calculation

        Returns:
            Dict with comparisons, ratings, and actionable insights
        """
        # Input validation
        validation_issues = self.validate_trader_metrics(metrics)
        if validation_issues:
            logger.warning(f"Metrics validation issues: {validation_issues}")

        # Get benchmark
        if benchmark_type not in self.benchmarks:
            logger.warning(
                f"Unknown benchmark type: {benchmark_type}. Using retail_trader."
            )
            benchmark_type = "retail_trader"

        benchmark = self.benchmarks[benchmark_type]

        # Perform comparisons
        comparisons = {}
        for metric in ["win_rate", "profit_factor", "sharpe_ratio", "max_drawdown"]:
            trader_value = metrics.get(metric, 0)
            benchmark_value = getattr(benchmark, metric)

            # Calculate difference
            if metric == "max_drawdown":
                # For drawdown: lower is better (negative difference is good)
                difference = benchmark_value - trader_value
                is_better = difference > 0
            else:
                # For other metrics: higher is better
                difference = trader_value - benchmark_value
                is_better = difference > 0

            # Calculate percentage difference
            if benchmark_value != 0:
                difference_pct = (difference / abs(benchmark_value)) * 100
            else:
                difference_pct = (
                    100 if difference > 0 else -100 if difference < 0 else 0
                )

            # Check statistical significance
            significance = self._check_significance(
                trader_value, benchmark_value, metric, sample_size
            )

            # Determine performance label
            if abs(difference_pct) < 5:  # Less than 5% difference
                performance = "equal"
            elif is_better:
                performance = "better"
            else:
                performance = "worse"

            comparisons[metric] = ComparisonResult(
                metric=metric,
                trader_value=trader_value,
                benchmark_value=benchmark_value,
                difference_pct=difference_pct,
                performance=performance,
                significance=significance,
            )

        # Calculate overall scores
        weighted_score = self._calculate_weighted_score(comparisons)
        percentile_score = self._calculate_percentile_score(metrics)

        # Get rating
        rating = PerformanceRating.from_score(weighted_score)

        # Generate insights
        insights = self._generate_insights(comparisons, benchmark_type, metrics)

        return {
            "timestamp": datetime.now().isoformat(),
            "benchmark_type": benchmark_type,
            "benchmark_description": benchmark.description,
            "comparisons": {k: self._result_to_dict(v) for k, v in comparisons.items()},
            "scores": {
                "weighted": weighted_score,
                "percentile": percentile_score,
                "rating": rating.label,
                "rating_icon": rating.icon,
                "rating_description": rating.description,
            },
            "insights": insights,
            "metadata": {
                "sample_size": sample_size,
                "significance_threshold": self.significance_threshold,
                "validation_issues": validation_issues,
            },
        }

    def _check_significance(
        self,
        trader_value: float,
        benchmark_value: float,
        metric: str,
        sample_size: Optional[int],
    ) -> bool:
        """Check if difference is statistically significant."""
        if sample_size is None:
            # Without sample size, use simple threshold
            return abs(trader_value - benchmark_value) > (
                benchmark_value * self.significance_threshold
            )

        # With sample size, could implement proper statistical test
        # For now, use sample-size adjusted threshold
        adjusted_threshold = (
            self.significance_threshold * (30 / max(sample_size, 30)) ** 0.5
        )
        return abs(trader_value - benchmark_value) > (
            benchmark_value * adjusted_threshold
        )

    def _calculate_weighted_score(
        self, comparisons: Dict[str, ComparisonResult]
    ) -> float:
        """Calculate weighted performance score (0-100)."""
        total_score = 0
        total_weight = 0

        for metric, comparison in comparisons.items():
            weight = self.metric_weights.get(metric, 0.1)

            if comparison.metric == "max_drawdown":
                # For drawdown: lower is better
                # Score = 100 * (1 - trader/benchmark) clamped to 0-100
                if comparison.benchmark_value > 0:
                    raw_score = 100 * (
                        1 - comparison.trader_value / comparison.benchmark_value
                    )
                else:
                    raw_score = 100
            else:
                # For other metrics: higher is better
                # Score = 100 * (trader/benchmark) clamped to 0-200
                if comparison.benchmark_value > 0:
                    raw_score = 100 * (
                        comparison.trader_value / comparison.benchmark_value
                    )
                else:
                    raw_score = 100 if comparison.trader_value > 0 else 0

            # Clamp score and apply weight
            clamped_score = max(
                0, min(200, raw_score)
            )  # Allow overperformance up to 200%
            metric_score = clamped_score * weight

            total_score += metric_score
            total_weight += weight

        # Normalize to 0-100 scale
        if total_weight > 0:
            final_score = total_score / total_weight
            return min(100, final_score)  # Cap at 100 for final score

        return 50.0

    def _calculate_percentile_score(self, metrics: Dict[str, float]) -> float:
        """Calculate percentile rank across all benchmarks."""
        percentile_scores = []

        for metric in ["win_rate", "profit_factor", "sharpe_ratio", "max_drawdown"]:
            trader_value = metrics.get(metric, 0)
            benchmark_values = []
            weights = []

            for benchmark_name, benchmark in self.benchmarks.items():
                benchmark_value = getattr(benchmark, metric)
                benchmark_weight = benchmark.weight

                benchmark_values.append(benchmark_value)
                weights.append(benchmark_weight)

            # Weighted percentile calculation
            if benchmark_values:
                # Sort with weights
                sorted_data = sorted(zip(benchmark_values, weights))
                sorted_values, sorted_weights = zip(*sorted_data)

                # Calculate weighted cumulative distribution
                cum_weights = np.cumsum(sorted_weights)
                total_weight = sum(sorted_weights)

                # Find percentile
                percentile = 0
                for i, (bv, cw) in enumerate(zip(sorted_values, cum_weights)):
                    if trader_value <= bv:
                        if i == 0:
                            percentile = 0
                        else:
                            percentile = (
                                cum_weights[i - 1]
                                + (trader_value - sorted_values[i - 1])
                                / (bv - sorted_values[i - 1])
                                * (cw - cum_weights[i - 1])
                            ) / total_weight
                        break
                else:
                    percentile = 1.0

                percentile_scores.append(percentile * 100)

        return np.mean(percentile_scores) if percentile_scores else 50.0

    def _generate_insights(
        self,
        comparisons: Dict[str, ComparisonResult],
        benchmark_type: str,
        metrics: Dict[str, float],
    ) -> Dict[str, Any]:
        """Generate actionable insights and recommendations."""
        strengths = []
        weaknesses = []
        recommendations = []

        # Analyze each metric
        for metric, comparison in comparisons.items():
            if comparison.performance == "better" and comparison.significance:
                strengths.append(
                    f"{metric.replace('_', ' ').title()}: {comparison.difference_pct:+.1f}% better"
                )
            elif comparison.performance == "worse" and comparison.significance:
                weaknesses.append(
                    f"{metric.replace('_', ' ').title()}: {comparison.difference_pct:+.1f}% worse"
                )

        # Generate specific recommendations based on patterns
        win_rate = comparisons.get("win_rate")
        profit_factor = comparisons.get("profit_factor")
        max_drawdown = comparisons.get("max_drawdown")

        if win_rate and profit_factor:
            if (
                win_rate.performance == "worse"
                and profit_factor.performance == "better"
                and profit_factor.trader_value > 2.0
            ):
                recommendations.append(
                    "Your strategy has high profit factor but low win rate. "
                    "Consider taking partial profits earlier to increase win rate."
                )
            elif (
                win_rate.performance == "better"
                and profit_factor.performance == "worse"
            ):
                recommendations.append(
                    "High win rate but low profit factor suggests small winners, big losers. "
                    "Review your risk-reward ratios and consider widening profit targets."
                )

        if max_drawdown and max_drawdown.performance == "worse":
            recommendations.append(
                f"Max drawdown of {max_drawdown.trader_value:.1%} exceeds benchmark. "
                "Consider tightening stop losses or reducing position sizes during drawdowns."
            )

        # Overall assessment
        better_count = sum(
            1
            for c in comparisons.values()
            if c.performance == "better" and c.significance
        )
        total_significant = sum(1 for c in comparisons.values() if c.significance)

        if total_significant > 0:
            outperformance_ratio = better_count / total_significant
            if outperformance_ratio >= 0.75:
                overall = "Strongly outperforming benchmark"
            elif outperformance_ratio >= 0.5:
                overall = "Moderately outperforming benchmark"
            elif outperformance_ratio >= 0.25:
                overall = "Slightly underperforming benchmark"
            else:
                overall = "Significantly underperforming benchmark"
        else:
            overall = "Performance similar to benchmark"

        return {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendations": recommendations,
            "overall_assessment": overall,
            "priority_focus": weaknesses[0]
            if weaknesses
            else "Maintain current strategy",
        }

    def compare_over_time(
        self,
        metrics_history: List[Dict[str, float]],
        benchmark_type: str = "retail_trader",
        window_size: int = 10,
    ) -> Dict[str, Any]:
        """Compare performance trend against benchmark with rolling windows.

        Args:
            metrics_history: List of metrics dicts over time (most recent last)
            benchmark_type: Benchmark to compare against
            window_size: Rolling window size for trend calculation

        Returns:
            Trend analysis with statistics
        """
        if len(metrics_history) < 2:
            return {
                "error": "Insufficient data for trend analysis",
                "minimum_required": 2,
            }

        benchmark = self.benchmarks.get(
            benchmark_type, self.benchmarks["retail_trader"]
        )

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(metrics_history)

        # Calculate trends
        trends = {}
        for metric in ["win_rate", "profit_factor", "sharpe_ratio"]:
            if metric in df.columns:
                values = df[metric].dropna()
                if len(values) >= 2:
                    # Basic trend
                    first_value = values.iloc[0]
                    last_value = values.iloc[-1]
                    total_change_pct = (
                        (last_value - first_value) / (first_value or 1)
                    ) * 100

                    # Rolling trend
                    if len(values) >= window_size:
                        rolling_mean = values.rolling(
                            window=min(window_size, len(values))
                        ).mean()
                        rolling_trend = (
                            "improving"
                            if rolling_mean.iloc[-1] > rolling_mean.iloc[0]
                            else "declining"
                        )
                    else:
                        rolling_trend = "insufficient_data"

                    # Volatility
                    volatility = (
                        values.std() / values.mean() if values.mean() != 0 else 0
                    )

                    # Benchmark comparison
                    benchmark_value = getattr(benchmark, metric, 0)
                    current_vs_benchmark = (
                        "above" if last_value > benchmark_value else "below"
                    )

                    trends[metric] = {
                        "current": float(last_value),
                        "start": float(first_value),
                        "total_change_pct": float(total_change_pct),
                        "rolling_trend": rolling_trend,
                        "volatility": float(volatility),
                        "vs_benchmark": current_vs_benchmark,
                        "benchmark_distance": float(
                            (last_value - benchmark_value) / (benchmark_value or 1)
                        ),
                    }

        # Calculate composite momentum
        momentum = self._calculate_momentum(trends, df)

        # Predict next period if enough data
        prediction = self._predict_next_period(trends, df) if len(df) >= 5 else None

        return {
            "analysis_period": {
                "start_index": 0,
                "end_index": len(metrics_history) - 1,
                "total_periods": len(metrics_history),
            },
            "trends": trends,
            "momentum": momentum,
            "prediction": prediction,
            "summary": self._generate_trend_summary(trends, momentum),
        }

    def _calculate_momentum(self, trends: Dict, df: pd.DataFrame) -> Dict:
        """Calculate momentum metrics from trends."""
        if not trends:
            return {"overall": "insufficient_data", "strength": 0}

        improving_count = sum(
            1 for t in trends.values() if t.get("rolling_trend") == "improving"
        )
        total_count = len(
            [
                t
                for t in trends.values()
                if t.get("rolling_trend") in ["improving", "declining"]
            ]
        )

        if total_count == 0:
            return {"overall": "insufficient_data", "strength": 0}

        improvement_ratio = improving_count / total_count

        # Calculate momentum strength
        strength = 0
        for metric, trend in trends.items():
            if "total_change_pct" in trend:
                strength += trend["total_change_pct"] * self.metric_weights.get(
                    metric, 0.1
                )

        if improvement_ratio >= 0.75:
            momentum_label = "Strong positive momentum 📈"
        elif improvement_ratio >= 0.6:
            momentum_label = "Positive momentum ↗"
        elif improvement_ratio >= 0.4:
            momentum_label = "Mixed momentum ↔"
        elif improvement_ratio >= 0.25:
            momentum_label = "Negative momentum ↘"
        else:
            momentum_label = "Strong negative momentum 📉"

        return {
            "overall": momentum_label,
            "strength": float(strength),
            "improvement_ratio": float(improvement_ratio),
            "direction": "positive" if strength > 0 else "negative",
        }

    def _predict_next_period(self, trends: Dict, df: pd.DataFrame) -> Optional[Dict]:
        """Simple prediction of next period's metrics."""
        try:
            predictions = {}
            for metric in ["win_rate", "profit_factor", "sharpe_ratio"]:
                if metric in df.columns:
                    # Simple moving average prediction
                    values = df[metric].dropna()
                    if len(values) >= 3:
                        # Use last 3 values for prediction
                        recent = values.iloc[-3:]
                        prediction = recent.mean()
                        confidence = 1 - (recent.std() / (recent.mean() or 1))

                        predictions[metric] = {
                            "predicted_value": float(prediction),
                            "confidence": float(max(0, min(1, confidence))),
                            "method": "moving_average",
                        }

            if predictions:
                return {
                    "next_period": predictions,
                    "overall_confidence": float(
                        np.mean([p["confidence"] for p in predictions.values()])
                    ),
                }
        except Exception as e:
            logger.error(f"Prediction error: {e}")

        return None

    def _generate_trend_summary(self, trends: Dict, momentum: Dict) -> str:
        """Generate human-readable trend summary."""
        if not trends:
            return "Insufficient data for trend analysis."

        summary_parts = [f"Momentum: {momentum.get('overall', 'Unknown')}"]

        # Add key trend observations
        for metric, trend in trends.items():
            if trend.get("total_change_pct", 0) > 10:
                summary_parts.append(
                    f"{metric.replace('_', ' ').title()}: +{trend['total_change_pct']:.1f}% improvement"
                )
            elif trend.get("total_change_pct", 0) < -10:
                summary_parts.append(
                    f"{metric.replace('_', ' ').title()}: {trend['total_change_pct']:.1f}% decline"
                )

        return ". ".join(summary_parts)

    def _result_to_dict(self, result: ComparisonResult) -> Dict:
        """Convert ComparisonResult to dictionary."""
        return {
            "metric": result.metric,
            "trader_value": result.trader_value,
            "benchmark_value": result.benchmark_value,
            "difference_pct": result.difference_pct,
            "performance": result.performance,
            "significance": result.significance,
            "percentile": result.percentile,
        }

    def get_benchmark_suggestions(self, metrics: Dict[str, float]) -> List[str]:
        """Suggest which benchmarks are most relevant for the trader."""
        suggestions = []

        # Check against each benchmark
        for name, benchmark in self.benchmarks.items():
            match_score = 0

            # Compare trade duration if available
            trader_duration = metrics.get("avg_trade_duration")
            if trader_duration:
                duration_diff = abs(trader_duration - benchmark.avg_trade_duration)
                if duration_diff < 2:
                    match_score += 2
                elif duration_diff < 5:
                    match_score += 1

            # Compare other metrics
            for metric in ["win_rate", "profit_factor"]:
                trader_value = metrics.get(metric, 0)
                benchmark_value = getattr(benchmark, metric)

                if abs(trader_value - benchmark_value) < (benchmark_value * 0.2):
                    match_score += 1

            if match_score >= 2:
                suggestions.append(name)

        return suggestions if suggestions else ["retail_trader"]

    def export_comparison_report(
        self, comparison_result: Dict[str, Any], format: str = "json"
    ) -> Union[str, Dict]:
        """Export comparison result in specified format."""
        if format.lower() == "json":
            return json.dumps(comparison_result, indent=2, default=str)
        elif format.lower() == "yaml":
            return yaml.dump(comparison_result, default_flow_style=False)
        elif format.lower() == "summary":
            return self._generate_text_summary(comparison_result)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _generate_text_summary(self, result: Dict) -> str:
        """Generate text summary of comparison results."""
        lines = [
            f"Benchmark Comparison Report",
            f"Generated: {result.get('timestamp', 'N/A')}",
            f"Benchmark: {result['benchmark_type']} - {result.get('benchmark_description', '')}",
            f"Overall Rating: {result['scores']['rating']} {result['scores']['rating_icon']}",
            f"Score: {result['scores']['weighted']:.1f}/100",
            "",
            "Metric Comparisons:",
        ]

        for metric, comp in result["comparisons"].items():
            perf_icon = (
                "✅"
                if comp["performance"] == "better"
                else "⚠️"
                if comp["performance"] == "worse"
                else "➖"
            )
            lines.append(
                f"  {metric}: {comp['trader_value']:.3f} vs {comp['benchmark_value']:.3f} "
                f"({comp['difference_pct']:+.1f}%) {perf_icon}"
            )

        lines.extend(
            [
                "",
                "Insights:",
                f"  Overall: {result['insights']['overall_assessment']}",
                f"  Priority: {result['insights']['priority_focus']}",
                "",
            ]
        )

        if result["insights"]["strengths"]:
            lines.append("Strengths:")
            for strength in result["insights"]["strengths"]:
                lines.append(f"  • {strength}")
            lines.append("")

        if result["insights"]["recommendations"]:
            lines.append("Recommendations:")
            for rec in result["insights"]["recommendations"]:
                lines.append(f"  • {rec}")

        return "\n".join(lines)


# Example usage
if __name__ == "__main__":
    # Initialize benchmark comparison
    benchmark = BenchmarkComparison()

    # Example trader metrics
    trader_metrics = {
        "win_rate": 0.58,
        "profit_factor": 2.3,
        "sharpe_ratio": 1.8,
        "max_drawdown": 0.12,
        "avg_trade_duration": 2.5,
    }

    # Compare against professional benchmark
    result = benchmark.compare_to_benchmark(
        metrics=trader_metrics, benchmark_type="professional", sample_size=100
    )

    # Print results
    print(benchmark.export_comparison_report(result, format="summary"))

    # Get benchmark suggestions
    suggestions = benchmark.get_benchmark_suggestions(trader_metrics)
    print(f"\nSuggested benchmarks: {suggestions}")
