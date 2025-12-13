"""
Trading Journal AI - Advanced Psychology Analysis Module

Analyze trader psychology from journal entries, emotions, and behaviors.
Correlates psychological patterns with trading outcomes using behavioral finance principles.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import warnings
import streamlit as st  # Added Streamlit import

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore")

logger = logging.getLogger(__name__)


# --- Data Structures (Enums and DataClasses) ---


class EmotionalState(Enum):
    """Trader emotional states."""

    CONFIDENT = ("Confident", 0.8, "High conviction, patient")
    CALM = ("Calm", 0.6, "Neutral, methodical")
    ANXIOUS = ("Anxious", -0.4, "Worried, rushed decisions")
    FEARFUL = ("Fearful", -0.7, "Panicked, risk-averse")
    GREEDY = ("Greedy", -0.5, "Overconfident, chasing")
    FRUSTRATED = ("Frustrated", -0.6, "Impatient, revenge-prone")
    EUPHORIC = ("Euphoric", -0.8, "Overly optimistic, reckless")
    DEPRESSED = ("Depressed", -0.9, "Hopeless, paralyzed")
    OPTIMISTIC = ("Optimistic", 0.4, "Positive but realistic")
    PESSIMISTIC = ("Pessimistic", -0.3, "Negative outlook")


class CognitiveBias(Enum):
    """Common cognitive biases in trading."""

    OVERCONFIDENCE = "Overconfidence"
    LOSS_AVERSION = "Loss Aversion"
    CONFIRMATION_BIAS = "Confirmation Bias"
    RECENCY_BIAS = "Recency Bias"
    ANCHORING = "Anchoring"
    GAMBLERS_FALLACY = "Gambler's Fallacy"
    SUNK_COST_FALLACY = "Sunk Cost Fallacy"
    HERD_MENTALITY = "Herd Mentality"
    AVAILABILITY_BIAS = "Availability Bias"
    DISPOSITION_EFFECT = "Disposition Effect"
    # Additional biases used in pattern detection
    REVENGE_TRADING = "Revenge Trading"
    FOMO = "FOMO"


class PsychologyRiskLevel(Enum):
    """Psychology risk assessment levels."""

    LOW = ("Low Risk", "Green", "Healthy psychology, minimal interference")
    MODERATE = ("Moderate Risk", "Yellow", "Some concerning patterns, needs monitoring")
    HIGH = (
        "High Risk",
        "Red",
        "Serious issues affecting performance, intervention needed",
    )
    CRITICAL = (
        "Critical Risk",
        "Black",
        "Immediate action required, significant performance impact",
    )


@dataclass
class BehavioralPattern:
    """Data class for identified behavioral patterns."""

    pattern_type: str
    description: str
    confidence: float  # 0-1
    frequency: int
    avg_impact_on_pnl: float  # Average impact on PnL when pattern occurs
    examples: List[Dict[str, Any]]
    suggested_intervention: str
    severity: str  # Low, Medium, High, Critical


@dataclass
class PsychologyProfile:
    """Data class for trader's psychological profile."""

    emotional_stability_score: float  # 0-100
    discipline_score: float  # 0-100
    risk_tolerance: str  # Conservative, Moderate, Aggressive
    cognitive_biases: List[str]
    stress_resilience: float  # 0-100
    decision_making_style: str  # Intuitive, Analytical, Impulsive, Systematic
    self_awareness_level: str  # Low, Moderate, High
    improvement_areas: List[str]


@dataclass
class PsychologyConfig:
    """Configuration for psychology analysis."""

    # Detection thresholds
    overtrade_threshold: int = 5  # Trades per day
    revenge_trade_increase_pct: float = 50.0  # % increase in size after losses
    fomo_threshold_minutes: int = 30  # Time between trades for FOMO detection
    emotional_extremes_threshold: float = (
        0.7  # Sentiment score threshold for extreme emotions
    )

    # Scoring parameters
    discipline_weights: Dict[str, float] = field(
        default_factory=lambda: {
            "plan_adherence": 0.3,
            "position_sizing": 0.25,
            "risk_management": 0.25,
            "emotional_control": 0.2,
        }
    )

    # Risk assessment
    high_risk_threshold: float = 0.3  # Probability of destructive behavior
    critical_risk_threshold: float = 0.5

    # Time windows
    pattern_detection_window: int = 20  # Trades to look back for patterns
    stress_detection_period: int = 5  # Days for stress pattern detection


# --- Main Analyzer Class ---


class PsychologyAnalyzer:
    """Advanced psychology analyzer with behavioral finance insights."""

    def __init__(self, config: Optional[PsychologyConfig] = None):
        """Initialize psychology analyzer with configuration."""
        self.config = config or PsychologyConfig()
        self._setup_emotional_dictionary()
        self._setup_bias_patterns()

    def _setup_emotional_dictionary(self):
        """Setup emotional word dictionary for sentiment analysis."""
        self.emotional_words = {
            "positive": {
                "confident": EmotionalState.CONFIDENT,
                "calm": EmotionalState.CALM,
                "patient": EmotionalState.CALM,
                "focused": EmotionalState.CONFIDENT,
                "disciplined": EmotionalState.CONFIDENT,
                "optimistic": EmotionalState.OPTIMISTIC,
                "satisfied": EmotionalState.CALM,
                "prepared": EmotionalState.CONFIDENT,
                "win": EmotionalState.CONFIDENT,
            },
            "negative": {
                "anxious": EmotionalState.ANXIOUS,
                "fearful": EmotionalState.FEARFUL,
                "greedy": EmotionalState.GREEDY,
                "frustrated": EmotionalState.FRUSTRATED,
                "panicked": EmotionalState.FEARFUL,
                "euphoric": EmotionalState.EUPHORIC,
                "depressed": EmotionalState.DEPRESSED,
                "stressed": EmotionalState.ANXIOUS,
                "reckless": EmotionalState.GREEDY,
                "impatient": EmotionalState.FRUSTRATED,
                "hopeless": EmotionalState.DEPRESSED,
                "revenge": EmotionalState.FRUSTRATED,
                "anger": EmotionalState.FRUSTRATED,
            },
        }

    def _setup_bias_patterns(self):
        """Setup patterns for cognitive bias detection."""
        self.bias_patterns = {
            CognitiveBias.OVERCONFIDENCE: {
                "indicators": [
                    "no stop loss",
                    "max size",
                    "all in",
                    "guaranteed",
                    "sure thing",
                ],
                "emotional_triggers": [
                    EmotionalState.EUPHORIC,
                    EmotionalState.CONFIDENT,
                ],
                "behavioral_signs": [
                    "increasing position sizes after wins",
                    "ignoring risk parameters",
                ],
            },
            CognitiveBias.LOSS_AVERSION: {
                "indicators": [
                    "can't take loss",
                    "holding loser",
                    "hoping for comeback",
                    "breakevenitis",
                ],
                "emotional_triggers": [
                    EmotionalState.FEARFUL,
                    EmotionalState.FRUSTRATED,
                ],
                "behavioral_signs": [
                    "holding losing positions too long",
                    "taking profits too early",
                ],
            },
            CognitiveBias.REVENGE_TRADING: {
                "indicators": ["make back", "revenge", "anger trade", "frustration"],
                "emotional_triggers": [
                    EmotionalState.FRUSTRATED,
                    EmotionalState.ANXIOUS,
                ],
                "behavioral_signs": [
                    "trading immediately after big loss",
                    "increasing size after losses",
                ],
            },
            CognitiveBias.FOMO: {
                "indicators": [
                    "missed move",
                    "have to get in",
                    "chasing",
                    "late entry",
                ],
                "emotional_triggers": [EmotionalState.ANXIOUS, EmotionalState.GREEDY],
                "behavioral_signs": [
                    "entering without setup",
                    "chasing price",
                    "entering at highs/lows",
                ],
            },
        }

    def analyze_comprehensive_psychology(
        self,
        df: pd.DataFrame,
        journal_entries: Optional[List[Dict]] = None,
        market_conditions: Optional[Dict[str, Any]] = None,
        trader_profile: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Comprehensive psychology analysis with behavioral insights."""
        # Validate inputs
        self._validate_input_data(df)

        # Prepare data
        df_prepared = self._prepare_data(df, journal_entries)

        # Initialize results structure
        results = {
            "meta": {
                "analysis_timestamp": datetime.now().isoformat(),
                "trades_analyzed": len(df_prepared),
                "analysis_period": self._get_analysis_period(df_prepared),
            },
            "risk_assessment": {},
            "behavioral_patterns": [],
            "emotional_analysis": {},
            "cognitive_biases": [],
            "performance_correlations": {},
            "psychology_profile": {},
            "actionable_insights": [],
            "recommendations": [],
            "risk_level": PsychologyRiskLevel.LOW.value,
            "warning_signs": [],
        }

        try:
            # Perform comprehensive analysis
            self._analyze_basic_psychology(results, df_prepared)
            self._analyze_emotional_patterns(results, df_prepared, journal_entries)
            self._analyze_cognitive_biases(results, df_prepared, journal_entries)
            self._analyze_performance_correlations(results, df_prepared)
            self._detect_behavioral_patterns(results, df_prepared)
            self._assess_psychology_profile(results, df_prepared, trader_profile)
            self._evaluate_risk_level(results)
            self._generate_insights_and_recommendations(results, market_conditions)

            # Calculate overall psychology score
            results["psychology_score"] = self._calculate_psychology_score(results)

        except Exception as e:
            logger.error(f"Error in psychology analysis: {e}", exc_info=True)
            results["error"] = str(e)
            results["risk_level"] = PsychologyRiskLevel.CRITICAL.value

        return results

    def _get_analysis_period(self, df: pd.DataFrame) -> str:
        """Calculate the duration of the analysis period."""
        if df.empty:
            return "N/A"
        start_date = df["date"].min().strftime("%Y-%m-%d")
        end_date = df["date"].max().strftime("%Y-%m-%d")
        return f"{start_date} to {end_date}"

    def _validate_input_data(self, df: pd.DataFrame):
        """Validate input dataframe structure."""
        if df is None:
            raise ValueError("Input DataFrame cannot be None")

        required_columns = {"date", "pnl"}
        missing = required_columns - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        if df.empty:
            raise ValueError("DataFrame is empty")

        # Ensure pnl is numeric
        if not pd.api.types.is_numeric_dtype(df["pnl"]):
            raise ValueError("PNL column must be numeric")

    def _calculate_streaks(self, series: pd.Series) -> pd.Series:
        """
        [COMPLETED METHOD]
        Calculate consecutive true streaks in a boolean Series.
        e.g., [T, T, F, T, T, T] -> [1, 2, 0, 1, 2, 3] (if applied to 'is_win')
        """
        return series.groupby((series != series.shift()).cumsum()).cumcount() + 1

    def _prepare_data(
        self, df: pd.DataFrame, journal_entries: Optional[List[Dict]]
    ) -> pd.DataFrame:
        """Prepare and enhance dataframe for psychology analysis."""
        df_prepared = df.copy()

        # Ensure datetime
        if not pd.api.types.is_datetime64_any_dtype(df_prepared["date"]):
            df_prepared["date"] = pd.to_datetime(df_prepared["date"], errors="coerce")

        # Sort by date
        df_prepared = df_prepared.sort_values("date").reset_index(drop=True)

        # Add derived columns
        df_prepared["trade_number"] = range(1, len(df_prepared) + 1)

        # Calculate win/loss streaks
        df_prepared["is_win"] = df_prepared["pnl"] > 0
        df_prepared["is_loss"] = df_prepared["pnl"] < 0

        # Calculate streak lengths
        df_prepared["win_streak"] = self._calculate_streaks(df_prepared["is_win"])
        df_prepared["loss_streak"] = self._calculate_streaks(df_prepared["is_loss"])

        # Calculate position size metrics if available
        if "quantity" in df_prepared.columns or "position_size" in df_prepared.columns:
            size_col = (
                "quantity" if "quantity" in df_prepared.columns else "position_size"
            )
            df_prepared["position_size"] = pd.to_numeric(
                df_prepared[size_col], errors="coerce"
            )

            # Normalize position sizes
            if df_prepared["position_size"].notna().any():
                avg_size = df_prepared["position_size"].replace(0, np.nan).mean()
                if avg_size > 0:
                    df_prepared["size_ratio"] = df_prepared["position_size"] / avg_size
                else:
                    df_prepared["size_ratio"] = 1.0
                df_prepared["size_deviation"] = abs(df_prepared["size_ratio"] - 1)
            else:
                df_prepared["size_ratio"] = 1.0
                df_prepared["size_deviation"] = 0.0
        else:
            # Fallback if no size column
            df_prepared["size_ratio"] = 1.0
            df_prepared["size_deviation"] = 0.0

        # Add time-based features
        df_prepared["time_since_last_trade"] = (
            df_prepared["date"].diff().dt.total_seconds() / 60
        )  # minutes

        # Merge journal entries if provided
        if journal_entries:
            df_prepared = self._merge_journal_entries(df_prepared, journal_entries)

        return df_prepared

    def _merge_journal_entries(
        self, df: pd.DataFrame, journal_entries: List[Dict]
    ) -> pd.DataFrame:
        """Merge journal entries with trades dataframe based on date."""
        if not journal_entries:
            return df

        # Create journal dataframe
        journal_df = pd.DataFrame(journal_entries)

        if "date" not in journal_df.columns:
            return df

        # Prepare journal data for merging
        journal_df["date"] = pd.to_datetime(journal_df["date"], errors="coerce")
        # Normalize to date only (midnight) for matching with trades on that day
        journal_df["join_date"] = journal_df["date"].dt.normalize()

        # Aggregate journal entries if multiple exist per day
        # We concatenate notes and flatten emotion lists
        agg_funcs = {}
        if "notes" in journal_df.columns:
            agg_funcs["notes"] = lambda x: " | ".join(
                [str(v) for v in x if pd.notna(v)]
            )

        if "emotions" in journal_df.columns:
            # Helper to flatten lists
            def flatten_emotions(series):
                all_emotions = []
                for item in series:
                    if isinstance(item, list):
                        all_emotions.extend(item)
                    elif pd.notna(item):
                        all_emotions.append(item)
                return list(set(all_emotions))

            agg_funcs["emotions"] = flatten_emotions

        if not agg_funcs:
            return df

        daily_journal = journal_df.groupby("join_date").agg(agg_funcs).reset_index()

        # Prepare trade dataframe for merge
        df["join_date"] = df["date"].dt.normalize()

        # Merge
        merged_df = pd.merge(
            df, daily_journal, on="join_date", how="left", suffixes=("", "_journal")
        )

        # Cleanup
        merged_df.drop(columns=["join_date"], inplace=True)

        # If journal had 'notes' and trades had 'notes', we might now have 'notes' and 'notes_journal'
        # Let's prioritize keeping trade notes but allow analysis to see journal notes
        if "notes_journal" in merged_df.columns:
            # Combine notes for analysis purposes
            merged_df["combined_notes"] = merged_df.apply(
                lambda x: f"{str(x.get('notes', ''))} {str(x['notes_journal'])}", axis=1
            ).str.strip()

        return merged_df

    # ... (Rest of the _analyze_basic_psychology methods are included from original) ...
    def _analyze_basic_psychology(self, results: Dict[str, Any], df: pd.DataFrame):
        """Analyze basic psychology metrics (overtrading, revenge trading, etc.)."""
        if df.empty:
            return

        # Overtrading analysis
        trades_per_day = df.groupby(df["date"].dt.date).size()
        overtrade_days = trades_per_day[
            trades_per_day > self.config.overtrade_threshold
        ]

        total_trading_days = len(trades_per_day)

        results["basic_metrics"] = {
            "total_trades": len(df),
            "trading_days": total_trading_days,
            "avg_trades_per_day": float(trades_per_day.mean())
            if not trades_per_day.empty
            else 0,
            "max_trades_per_day": int(trades_per_day.max())
            if not trades_per_day.empty
            else 0,
            "overtrade_days_count": len(overtrade_days),
            "overtrade_days_pct": (len(overtrade_days) / total_trading_days * 100)
            if total_trading_days > 0
            else 0,
            "overtrade_examples": df[
                df["date"].dt.date.isin(overtrade_days.index)
            ].to_dict("records")[:5],
        }

        # Revenge trading analysis
        revenge_trades = self._detect_revenge_trades(df)
        results["basic_metrics"]["revenge_trades_count"] = len(revenge_trades)
        results["basic_metrics"]["revenge_trades_pct"] = (
            (len(revenge_trades) / len(df) * 100) if len(df) > 0 else 0
        )
        results["basic_metrics"]["revenge_examples"] = revenge_trades[:5]

        # FOMO trading analysis
        fomo_trades = self._detect_fomo_trades(df)
        results["basic_metrics"]["fomo_trades_count"] = len(fomo_trades)
        results["basic_metrics"]["fomo_examples"] = fomo_trades[:5]

        # Size variation analysis
        if "size_ratio" in df.columns and len(df) > 1:
            size_stats = df["size_ratio"].describe()
            results["basic_metrics"]["position_size_variability"] = {
                "mean": float(size_stats["mean"]),
                "std": float(size_stats["std"]),
                "max": float(size_stats["max"]),
                "min": float(size_stats["min"]),
            }

            # Detect size increasing after losses
            size_increase_after_loss = self._detect_size_increase_after_loss(df)
            results["basic_metrics"]["size_increase_after_loss_count"] = len(
                size_increase_after_loss
            )
        else:
            results["basic_metrics"]["position_size_variability"] = {}
            results["basic_metrics"]["size_increase_after_loss_count"] = 0

    def _detect_revenge_trades(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect revenge trading patterns."""
        revenge_trades = []

        if "loss_streak" not in df.columns or "size_ratio" not in df.columns:
            return revenge_trades

        for i, row in df.iterrows():
            if i == 0:
                continue

            # Check if after consecutive losses (current row streak reflects state AFTER trade, so look at prev row)
            # Actually, standard is: if I lost previous trades, and NOW I act recklessly.
            prev_row = df.iloc[i - 1]

            if prev_row["is_loss"]:  # Check if previous trade was a loss
                # Check if position size increased significantly
                # or if trading immediately after loss
                is_rushed = (
                    row.get("time_since_last_trade", 1440)
                    < self.config.fomo_threshold_minutes
                )
                is_oversized = row["size_ratio"] > (
                    1 + self.config.revenge_trade_increase_pct / 100
                )

                if is_rushed or is_oversized:
                    revenge_trades.append(
                        {
                            "index": i,
                            "date": row["date"].isoformat()
                            if hasattr(row["date"], "isoformat")
                            else str(row["date"]),
                            "loss_streak_before": int(prev_row["loss_streak"]),
                            "size_increase_pct": float(
                                (row["size_ratio"] - prev_row["size_ratio"])
                                / prev_row["size_ratio"]
                                * 100
                                if prev_row["size_ratio"] > 0
                                else 0
                            ),
                            "pnl": float(row["pnl"]),
                            "time_since_last_trade_minutes": float(
                                row.get("time_since_last_trade", 0)
                            ),
                        }
                    )

        return revenge_trades

    def _detect_fomo_trades(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect FOMO (Fear Of Missing Out) trades."""
        fomo_trades = []

        if "time_since_last_trade" not in df.columns:
            return fomo_trades

        # Look for clusters of trades in short time periods
        for i in range(1, len(df)):
            time_diff = df.iloc[i].get("time_since_last_trade", 1440)

            if pd.isna(time_diff):
                continue

            # Multiple trades in quick succession
            if time_diff < self.config.fomo_threshold_minutes:
                fomo_trades.append(
                    {
                        "index": i,
                        "date": df.iloc[i]["date"].isoformat()
                        if hasattr(df.iloc[i]["date"], "isoformat")
                        else str(df.iloc[i]["date"]),
                        "time_since_last_trade_minutes": float(time_diff),
                        "cluster_size": self._get_trade_cluster_size(df, i),
                        "pnl": float(df.iloc[i]["pnl"]),
                    }
                )

        return fomo_trades

    def _get_trade_cluster_size(
        self, df: pd.DataFrame, index: int, window_minutes: int = 60
    ) -> int:
        """Get number of trades in time window."""
        if index >= len(df):
            return 0

        current_time = df.iloc[index]["date"]
        window_start = current_time - timedelta(minutes=window_minutes)

        # Count trades in window
        cluster_trades = df[(df["date"] >= window_start) & (df["date"] <= current_time)]
        return len(cluster_trades)

    def _detect_size_increase_after_loss(
        self, df: pd.DataFrame
    ) -> List[Dict[str, Any]]:
        """Detect increases in position size after losses."""
        increases = []

        if "size_ratio" not in df.columns or "is_loss" not in df.columns:
            return increases

        for i in range(1, len(df)):
            if (
                df.iloc[i - 1]["is_loss"]
                and df.iloc[i]["size_ratio"] > df.iloc[i - 1]["size_ratio"] * 1.2
            ):
                increases.append(
                    {
                        "index": i,
                        "previous_loss_pnl": float(df.iloc[i - 1]["pnl"]),
                        "size_increase_pct": float(
                            (
                                df.iloc[i]["size_ratio"] / df.iloc[i - 1]["size_ratio"]
                                - 1
                            )
                            * 100
                        ),
                        "current_pnl": float(df.iloc[i]["pnl"]),
                    }
                )

        return increases

    def _analyze_emotional_patterns(
        self,
        results: Dict[str, Any],
        df: pd.DataFrame,
        journal_entries: Optional[List[Dict]],
    ):
        """Analyze emotional patterns and their impact on trading."""
        emotional_data = {
            "emotion_frequency": {},
            "emotion_pnl_correlation": {},
            "emotional_extremes": [],
            "emotional_stability_score": 0.0,
        }

        # 1. Analyze Journal Entries Directly (if provided)
        emotions_list = []
        pnl_list = []

        if journal_entries:
            for entry in journal_entries:
                if "emotions" in entry and "trade_pnl" in entry:
                    emotions = entry["emotions"]
                    if isinstance(emotions, list):
                        emotions_list.extend(emotions)
                        # Assume pnl applies to all emotions in that entry
                        pnl_list.extend([entry["trade_pnl"]] * len(emotions))

        # 2. Analyze Merged Data (Journal cols in DF)
        if "emotions" in df.columns:
            # If emotions were merged into df, use them correlated with specific trade pnl
            for idx, row in df.iterrows():
                if isinstance(row.get("emotions"), list):
                    for emo in row["emotions"]:
                        emotions_list.append(emo)
                        pnl_list.append(row["pnl"])

        # Calculate statistics if we found emotions
        if emotions_list:
            # Frequency
            unique_emotions, counts = np.unique(emotions_list, return_counts=True)
            for emotion, count in zip(unique_emotions, counts):
                emotional_data["emotion_frequency"][str(emotion)] = int(count)

            # PnL Correlation
            emotion_df = pd.DataFrame({"emotion": emotions_list, "pnl": pnl_list})
            emotion_pnl_stats = emotion_df.groupby("emotion")["pnl"].agg(
                ["mean", "count", "std"]
            )

            for emotion, stats in emotion_pnl_stats.iterrows():
                emotional_data["emotion_pnl_correlation"][str(emotion)] = {
                    "avg_pnl": float(stats["mean"]),
                    "trade_count": int(stats["count"]),
                    "pnl_std": float(stats["std"]) if pd.notna(stats["std"]) else 0,
                }

        # 3. Detect emotional extremes from text (Notes)
        notes_col = "combined_notes" if "combined_notes" in df.columns else "notes"
        if notes_col in df.columns:
            for idx, row in df.iterrows():
                text = row.get(notes_col)
                if isinstance(text, str):
                    sentiment = self._analyze_text_sentiment(text)
                    if abs(sentiment) > self.config.emotional_extremes_threshold:
                        emotional_data["emotional_extremes"].append(
                            {
                                "index": idx,
                                "date": row["date"].isoformat()
                                if hasattr(row["date"], "isoformat")
                                else str(row["date"]),
                                "sentiment_score": sentiment,
                                "pnl": float(row["pnl"]),
                                "extreme_type": "positive"
                                if sentiment > 0
                                else "negative",
                            }
                        )

        # Calculate emotional stability score
        emotional_data["emotional_stability_score"] = (
            self._calculate_emotional_stability(emotional_data, df)
        )

        results["emotional_analysis"] = emotional_data

    def _analyze_text_sentiment(self, text: str) -> float:
        """Simple sentiment analysis of text."""
        if not isinstance(text, str):
            return 0.0

        text_lower = text.lower()
        positive_words = [
            "good",
            "great",
            "excellent",
            "perfect",
            "win",
            "profit",
            "happy",
            "confident",
            "plan",
        ]
        negative_words = [
            "bad",
            "terrible",
            "awful",
            "lose",
            "loss",
            "angry",
            "frustrated",
            "stupid",
            "panic",
            "revenge",
        ]

        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        total_words = len(text_lower.split())

        if total_words == 0:
            return 0.0

        # Simple sentiment score between -1 and 1
        sentiment = (positive_count - negative_count) / max(1, total_words * 0.5)
        return max(-1.0, min(1.0, sentiment))

    def _detect_emotions_from_text(self, text: str) -> List[str]:
        """Detect emotions from text using keyword matching."""
        if not isinstance(text, str):
            return []

        text_lower = text.lower()
        detected_emotions = []

        # Check for emotional words
        for category, emotions in self.emotional_words.items():
            for word, emotion in emotions.items():
                if word in text_lower:
                    detected_emotions.append(emotion.value[0])

        return list(set(detected_emotions))

    def _calculate_emotional_stability(
        self, emotional_data: Dict, df: pd.DataFrame
    ) -> float:
        """Calculate emotional stability score (0-100)."""
        score = 70.0  # Base score

        if df.empty:
            return score

        # Penalize for emotional extremes
        extremes_count = len(emotional_data.get("emotional_extremes", []))
        if extremes_count > 0:
            extremes_ratio = extremes_count / len(df)
            score -= min(30, extremes_ratio * 100)

        # Reward for positive emotion dominance
        emotion_freq = emotional_data.get("emotion_frequency", {})
        if emotion_freq:
            positive_emotions = ["Confident", "Calm", "Optimistic"]
            positive_count = sum(emotion_freq.get(e, 0) for e in positive_emotions)
            total_emotions = sum(emotion_freq.values())
            if total_emotions > 0:
                positive_ratio = positive_count / total_emotions
                score += positive_ratio * 20

        return max(0, min(100, score))

    def _analyze_cognitive_biases(
        self,
        results: Dict[str, Any],
        df: pd.DataFrame,
        journal_entries: Optional[List[Dict]],
    ):
        """Detect cognitive biases from trading patterns and journal entries."""
        detected_biases = []
        bias_evidence = {}

        # Combine journal entries and trade notes for text analysis
        all_text_sources = []
        notes_col = "combined_notes" if "combined_notes" in df.columns else "notes"

        # Add journal notes
        if journal_entries:
            for entry in journal_entries:
                if isinstance(entry.get("notes"), str):
                    all_text_sources.append(
                        {"source": "journal", "text": entry["notes"]}
                    )

        # Add trade notes
        if notes_col in df.columns:
            for idx, row in df.iterrows():
                # Use combined notes if available, otherwise 'notes'
                note_text = (
                    row.get(notes_col)
                    if pd.notna(row.get(notes_col))
                    else row.get("notes")
                )
                if isinstance(note_text, str) and note_text.strip():
                    all_text_sources.append(
                        {"source": f"trade_{idx}", "text": note_text}
                    )

        # Check each bias pattern
        for bias, pattern in self.bias_patterns.items():
            bias_evidence[bias.value] = []

            # Check text sources
            for source in all_text_sources:
                text_lower = source["text"].lower()
                for indicator in pattern["indicators"]:
                    if indicator in text_lower:
                        if bias.value not in detected_biases:
                            detected_biases.append(bias.value)

                        evidence = {
                            "source": source["source"],
                            "text": source["text"][:100] + "..."
                            if len(source["text"]) > 100
                            else source["text"],
                            "indicator": indicator,
                        }
                        # Avoid duplicating evidence for the same bias from the same source/indicator
                        if evidence not in bias_evidence[bias.value]:
                            bias_evidence[bias.value].append(evidence)

            # Check trading patterns for behavioral signs
            if bias == CognitiveBias.REVENGE_TRADING:
                revenge_trades = results["basic_metrics"].get("revenge_trades_count", 0)
                if revenge_trades > 0:
                    if bias.value not in detected_biases:
                        detected_biases.append(bias.value)
                    bias_evidence[bias.value].append(
                        {
                            "source": "trading_pattern",
                            "finding": f"{revenge_trades} revenge trades detected (e.g., increased size/speed after loss)",
                            "impact": "Increased risk after losses",
                        }
                    )

            elif bias == CognitiveBias.OVERCONFIDENCE:
                overtrade_days_pct = results["basic_metrics"].get(
                    "overtrade_days_pct", 0
                )
                if overtrade_days_pct > 10:
                    if bias.value not in detected_biases:
                        detected_biases.append(bias.value)
                    bias_evidence[bias.value].append(
                        {
                            "source": "trading_pattern",
                            "finding": f"{overtrade_days_pct:.1f}% of days had overtrading (>{self.config.overtrade_threshold} trades)",
                            "impact": "Likely trading based on ego, not setup",
                        }
                    )

            elif bias == CognitiveBias.FOMO:
                fomo_trades_count = results["basic_metrics"].get("fomo_trades_count", 0)
                if fomo_trades_count > 0:
                    if bias.value not in detected_biases:
                        detected_biases.append(bias.value)
                    bias_evidence[bias.value].append(
                        {
                            "source": "trading_pattern",
                            "finding": f"{fomo_trades_count} trades were in quick succession (<{self.config.fomo_threshold_minutes} min)",
                            "impact": "Chasing the market, poor entry timing",
                        }
                    )

            elif bias == CognitiveBias.LOSS_AVERSION:
                if "pnl" in df.columns:
                    # Very simple proxy: big difference between average win and average loss magnitude
                    avg_win = df[df["pnl"] > 0]["pnl"].mean()
                    avg_loss = df[df["pnl"] < 0]["pnl"].abs().mean()

                    if (
                        avg_win > avg_loss * 1.5 and avg_win > 0
                    ):  # Winning trades are much larger than losing trades
                        if bias.value not in detected_biases:
                            detected_biases.append(bias.value)
                        bias_evidence[bias.value].append(
                            {
                                "source": "trading_stats",
                                "finding": f"Avg Win (${avg_win:.2f}) is significantly larger than Avg Loss (${avg_loss:.2f})",
                                "impact": "Possible sign of cutting winners short and letting losers run, suggesting difficulty realizing losses.",
                            }
                        )

        results["cognitive_biases"] = detected_biases
        results["bias_evidence"] = bias_evidence

    def _analyze_performance_correlations(
        self, results: Dict[str, Any], df: pd.DataFrame
    ):
        """
        [COMPLETED METHOD]
        Analyze how behavioral factors correlate with PnL.
        """
        if df.empty:
            return

        correlations = {}

        # 1. Streaks and PnL
        max_win_streak = df["win_streak"].max() if not df.empty else 0
        max_loss_streak = df["loss_streak"].max() if not df.empty else 0

        # 2. Size Deviation and PnL (Volatility)
        if "size_deviation" in df.columns and len(df) > 1:
            size_pnl_corr = df[["size_deviation", "pnl"]].corr().iloc[0, 1]
        else:
            size_pnl_corr = 0.0

        correlations["max_win_streak"] = int(max_win_streak)
        correlations["max_loss_streak"] = int(max_loss_streak)
        correlations["size_deviation_pnl_correlation"] = float(size_pnl_corr)
        correlations["streak_data"] = (
            df[["date", "pnl", "win_streak", "loss_streak"]]
            .tail(self.config.pattern_detection_window)
            .to_dict("records")
        )

        # 3. Time Since Last Trade (FOMO/Revenge Proxy) and PnL
        if "time_since_last_trade" in df.columns and len(df) > 1:
            time_pnl_corr = df[["time_since_last_trade", "pnl"]].corr().iloc[0, 1]
        else:
            time_pnl_corr = 0.0

        correlations["time_since_last_trade_pnl_correlation"] = float(time_pnl_corr)

        # 4. Impact of Extreme Emotional Trades
        extreme_trades = results["emotional_analysis"].get("emotional_extremes", [])
        if extreme_trades:
            extreme_pnl = [t["pnl"] for t in extreme_trades]
            avg_pnl_extreme = np.mean(extreme_pnl)
            correlations["avg_pnl_during_extreme_emotion"] = float(avg_pnl_extreme)
        else:
            correlations["avg_pnl_during_extreme_emotion"] = 0.0

        results["performance_correlations"] = correlations

    def _detect_behavioral_patterns(self, results: Dict[str, Any], df: pd.DataFrame):
        """
        [COMPLETED METHOD]
        Aggregates pattern detection into BehavioralPattern objects.
        """
        patterns = []
        total_trades = len(df)

        # 1. Overtrading Pattern
        overtrade_count = results["basic_metrics"].get("overtrade_days_count", 0)
        if overtrade_count > 0 and total_trades > 0:
            avg_pnl = df[
                df["date"].dt.date.isin(
                    [d["date"] for d in results["basic_metrics"]["overtrade_examples"]]
                )
            ]["pnl"].mean()

            patterns.append(
                BehavioralPattern(
                    pattern_type="Overtrading",
                    description=f"Trading excessively on {overtrade_count} days ({results['basic_metrics']['overtrade_days_pct']:.1f}% of trading days).",
                    confidence=min(
                        1.0,
                        overtrade_count / (len(df.groupby(df["date"].dt.date)) or 1),
                    ),
                    frequency=overtrade_count,
                    avg_impact_on_pnl=float(avg_pnl) if pd.notna(avg_pnl) else 0.0,
                    examples=results["basic_metrics"]["overtrade_examples"][:2],
                    suggested_intervention="Set and strictly adhere to a daily trade limit. Take breaks after reaching the limit.",
                    severity="High"
                    if results["basic_metrics"]["overtrade_days_pct"] > 20
                    else "Moderate",
                ).__dict__
            )

        # 2. Revenge Trading Pattern
        revenge_count = results["basic_metrics"].get("revenge_trades_count", 0)
        if revenge_count > 0 and total_trades > 0:
            # Calculate average PnL for revenge trades
            revenge_indices = [
                r["index"] for r in results["basic_metrics"]["revenge_examples"]
            ]
            revenge_pnl = (
                df.iloc[revenge_indices]["pnl"].mean() if revenge_indices else 0.0
            )

            patterns.append(
                BehavioralPattern(
                    pattern_type="Revenge Trading",
                    description=f"Detected {revenge_count} instances of trading quickly or increasing size after a loss.",
                    confidence=min(1.0, revenge_count / total_trades * 2),
                    frequency=revenge_count,
                    avg_impact_on_pnl=float(revenge_pnl),
                    examples=results["basic_metrics"]["revenge_examples"][:2],
                    suggested_intervention="Implement a mandatory cool-down period (e.g., 60 minutes) after any loss. Do not increase size after a loss.",
                    severity="High"
                    if revenge_count / total_trades > 0.1
                    else "Moderate",
                ).__dict__
            )

        # 3. FOMO (Fear of Missing Out) Pattern
        fomo_count = results["basic_metrics"].get("fomo_trades_count", 0)
        if fomo_count > 0 and total_trades > 0:
            fomo_indices = [
                f["index"] for f in results["basic_metrics"]["fomo_examples"]
            ]
            fomo_pnl = df.iloc[fomo_indices]["pnl"].mean() if fomo_indices else 0.0

            patterns.append(
                BehavioralPattern(
                    pattern_type="FOMO (Fear of Missing Out)",
                    description=f"Detected {fomo_count} trades made in quick succession, possibly chasing the market.",
                    confidence=min(1.0, fomo_count / total_trades * 2),
                    frequency=fomo_count,
                    avg_impact_on_pnl=float(fomo_pnl),
                    examples=results["basic_metrics"]["fomo_examples"][:2],
                    suggested_intervention="Define strict entry criteria. If criteria are missed, wait for the next setup. Use pending orders.",
                    severity="Moderate",
                ).__dict__
            )

        results["behavioral_patterns"] = patterns

    def _assess_psychology_profile(
        self,
        results: Dict[str, Any],
        df: pd.DataFrame,
        trader_profile: Optional[Dict[str, Any]],
    ):
        """
        [COMPLETED METHOD]
        Generates a summary PsychologyProfile.
        """
        profile = PsychologyProfile(
            emotional_stability_score=results["emotional_analysis"].get(
                "emotional_stability_score", 0.0
            ),
            discipline_score=0.0,  # Calculated below
            risk_tolerance=trader_profile.get("risk_tolerance", "Moderate"),
            cognitive_biases=results["cognitive_biases"],
            stress_resilience=75.0,  # Placeholder/Default
            decision_making_style="Analytical",  # Placeholder/Default
            self_awareness_level="Moderate",  # Placeholder/Default
            improvement_areas=[],  # Populated below
        )

        # Calculate Discipline Score (0-100)
        # Using a proxy blend of pattern counts and size deviation
        total_trades = len(df)
        if total_trades > 0:
            pattern_penalties = 0
            # Penalty for overtrading days (max 25 points)
            overtrade_penalty = min(
                25, results["basic_metrics"].get("overtrade_days_pct", 0) * 0.5
            )
            # Penalty for revenge trades (max 25 points)
            revenge_penalty = min(
                25,
                results["basic_metrics"].get("revenge_trades_count", 0)
                / total_trades
                * 200,
            )
            # Penalty for FOMO trades (max 20 points)
            fomo_penalty = min(
                20,
                results["basic_metrics"].get("fomo_trades_count", 0)
                / total_trades
                * 150,
            )

            # Penalty for size variability (Max 30 points)
            size_std = (
                results["basic_metrics"]
                .get("position_size_variability", {})
                .get("std", 0.0)
            )
            size_penalty = min(30, size_std * 50)

            discipline_score = 100 - (
                overtrade_penalty + revenge_penalty + fomo_penalty + size_penalty
            )
            profile.discipline_score = max(0.0, min(100.0, discipline_score))

        # Determine Improvement Areas
        if profile.discipline_score < 70:
            profile.improvement_areas.append("Trade Discipline and Rule Adherence")
        if profile.emotional_stability_score < 70:
            profile.improvement_areas.append("Emotional Control and Stability")
        if profile.cognitive_biases:
            profile.improvement_areas.append(
                "Awareness and Mitigation of Cognitive Biases"
            )
        if results["basic_metrics"].get("max_loss_streak", 0) > 4:
            profile.improvement_areas.append(
                "Stress Resilience and Management of Drawdowns"
            )

        results["psychology_profile"] = profile.__dict__

    def _evaluate_risk_level(self, results: Dict[str, Any]):
        """
        [COMPLETED METHOD]
        Determines the overall Psychology Risk Level.
        """

        # Score-based risk
        psy_profile = results.get("psychology_profile", {})
        discipline = psy_profile.get("discipline_score", 100)
        stability = psy_profile.get("emotional_stability_score", 100)

        avg_score = (discipline + stability) / 2

        # Pattern-based risk
        risk_patterns = results.get("behavioral_patterns", [])
        high_risk_count = len(
            [p for p in risk_patterns if p["severity"] in ["High", "Critical"]]
        )

        if avg_score < 50 or high_risk_count >= 2:
            risk_level = PsychologyRiskLevel.CRITICAL
        elif avg_score < 70 or high_risk_count >= 1:
            risk_level = PsychologyRiskLevel.HIGH
        elif avg_score < 85 or len(risk_patterns) > 0:
            risk_level = PsychologyRiskLevel.MODERATE
        else:
            risk_level = PsychologyRiskLevel.LOW

        results["risk_level"] = risk_level.value

        # Generate Warning Signs
        warnings = []
        if risk_level in [PsychologyRiskLevel.HIGH, PsychologyRiskLevel.CRITICAL]:
            warnings.append(
                "Significant emotional or behavioral interference detected."
            )
        if results["basic_metrics"].get("max_loss_streak", 0) >= 5:
            warnings.append(
                "Extended losing streak detected, indicating potential structural or psychological failure."
            )
        if results["basic_metrics"].get("overtrade_days_pct", 0) > 25:
            warnings.append(
                "Frequent overtrading suggests impulsive behavior and poor discipline."
            )

        results["warning_signs"] = warnings

    def _calculate_psychology_score(self, results: Dict[str, Any]) -> float:
        """
        [COMPLETED METHOD]
        Calculates a single aggregated psychology score (0-100).
        """
        psy_profile = results.get("psychology_profile", {})
        discipline = psy_profile.get("discipline_score", 70.0)
        stability = psy_profile.get("emotional_stability_score", 70.0)

        # Weighting: 40% Emotional Stability, 60% Trading Discipline
        score = (stability * 0.4) + (discipline * 0.6)

        # Apply slight penalty for each major cognitive bias detected
        bias_penalty = len(results.get("cognitive_biases", [])) * 2.5
        score = score - bias_penalty

        return max(0.0, min(100.0, score))

    def _generate_insights_and_recommendations(
        self, results: Dict[str, Any], market_conditions: Optional[Dict[str, Any]]
    ):
        """
        [COMPLETED METHOD]
        Generates actionable insights and recommendations based on the analysis.
        """
        insights = []
        recommendations = []

        psy_profile = results["psychology_profile"]
        basic_metrics = results["basic_metrics"]

        # Insight 1: Discipline
        if psy_profile["discipline_score"] < 75:
            insights.append(
                f"Discipline Score is low ({psy_profile['discipline_score']:.1f}). Focus on rule adherence and position sizing consistency."
            )
            if basic_metrics.get("revenge_trades_count", 0) > 0:
                recommendations.append(
                    "Implement a '2-Strike Rule': After two consecutive losses, stop trading for the day or take a minimum 1-hour break."
                )

        # Insight 2: Emotional
        if psy_profile["emotional_stability_score"] < 75:
            insights.append(
                f"Emotional Stability Score is low ({psy_profile['emotional_stability_score']:.1f}). Extreme emotions correlate with poor PnL."
            )
            if len(results["emotional_analysis"].get("emotional_extremes", [])) > 0:
                recommendations.append(
                    "Begin journaling before and after each trade, specifically documenting your emotional state and comparing it to your rules."
                )

        # Insight 3: Biases
        if results["cognitive_biases"]:
            bias_str = ", ".join(results["cognitive_biases"])
            insights.append(f"Primary Cognitive Biases identified: {bias_str}.")
            recommendations.append(
                "Study the mechanisms of your top 2 biases and develop a checklist to counteract them before entering a trade."
            )

        # Insight 4: Correlation
        corr_pnl = results["performance_correlations"].get(
            "size_deviation_pnl_correlation", 0.0
        )
        if corr_pnl < -0.2:
            insights.append(
                "High correlation (-0.2 or less) between variable position sizing and negative PnL, indicating undisciplined risk-taking."
            )
            recommendations.append(
                "Standardize your position size based on a fixed percentage of account equity to eliminate variability."
            )

        results["actionable_insights"] = insights
        results["recommendations"] = recommendations


# --- Streamlit Application Functions ---


def simulate_data() -> Tuple[pd.DataFrame, List[Dict]]:
    """Generates synthetic trade and journal data for demonstration."""

    start_date = datetime.now() - timedelta(days=30)
    num_trades = 100

    data = {
        "date": [
            start_date + timedelta(minutes=np.random.randint(1, 1440 * 30))
            for _ in range(num_trades)
        ],
        "pnl": np.random.normal(loc=100.0, scale=300.0, size=num_trades),  # Base PnL
        "quantity": np.random.randint(10, 50, size=num_trades),
        "notes": [
            "Good execution" if np.random.rand() > 0.3 else "Rushed entry"
            for _ in range(num_trades)
        ],
    }

    df = pd.DataFrame(data).sort_values("date").reset_index(drop=True)
    df["quantity"] = np.where(
        df["pnl"] < -500, df["quantity"] * 2, df["quantity"]
    )  # Simulate oversized trades after big losses
    df["notes"] = np.where(
        df["pnl"] < -500,
        "I took revenge on the market after that stupid loss.",
        df["notes"],
    )
    df["notes"] = np.where(
        df["pnl"] > 700, "Guaranteed winner, feeling euphoric!", df["notes"]
    )

    # Synthesize Journal Entries (1 per day)
    journal_entries = []
    for day in df["date"].dt.date.unique()[:10]:
        daily_trades = df[df["date"].dt.date == day]
        if not daily_trades.empty:
            entry = {
                "date": daily_trades["date"].min(),
                "notes": f"Overall feeling today was {'Confident' if daily_trades['pnl'].mean() > 0 else 'Frustrated'}.",
                "emotions": ["Confident", "Calm"]
                if daily_trades["pnl"].mean() > 0
                else ["Frustrated", "Revenge"]
                if daily_trades["pnl"].min() < -300
                else ["Calm"],
                "trade_pnl": daily_trades["pnl"].sum(),
            }
            journal_entries.append(entry)

    return df, journal_entries


def format_risk_level(risk_tuple: Tuple[str, str, str]) -> str:
    """Formats risk level for Streamlit."""
    name, color, _ = risk_tuple
    return f":{color}[{name}]"


def render_analysis_section(title: str, data: Dict[str, Any]):
    """Renders a section of the analysis results."""
    st.subheader(f"📊 {title}")

    if isinstance(data, dict):
        # Use Markdown and DataFrames for clear display
        for key, value in data.items():
            if key in [
                "trade_count",
                "total_trades",
                "trading_days",
                "count",
                "frequency",
            ]:
                st.markdown(
                    f"**{key.replace('_', ' ').title()}:** {value}",
                    help="Number of times this factor occurred.",
                )
            elif isinstance(value, float):
                st.markdown(
                    f"**{key.replace('_', ' ').title()}:** {value:.2f}",
                    help="Calculated metric.",
                )
            elif isinstance(value, list) and all(isinstance(i, dict) for i in value):
                st.markdown(f"**{key.replace('_', ' ').title()}:**")
                try:
                    df_display = pd.DataFrame(value).head(5)
                    st.dataframe(df_display, use_container_width=True)
                except:
                    st.json(value)
            elif isinstance(value, dict):
                with st.expander(f"{key.replace('_', ' ').title()}"):
                    st.json(value)
            else:
                st.markdown(f"**{key.replace('_', ' ').title()}:** {value}")

    elif isinstance(data, list):
        st.write(data)
    else:
        st.write(data)


def main_app():
    """Streamlit application entry point."""
    st.set_page_config(layout="wide", page_title="Trading Psychology AI")

    st.title("🧠 Trading Journal AI: Psychology Analysis Module")
    st.markdown("""
        Analyze trader psychology from journal entries, emotions, and behaviors.
        Correlates psychological patterns with trading outcomes using behavioral finance principles.
    """)
    st.sidebar.header("Data & Configuration")

    # --- Data Input Simulation ---
    use_simulated = st.sidebar.checkbox("Use Simulated Data (Demo)", value=True)

    if use_simulated:
        st.info(
            "Using simulated data for demonstration. In a live app, you would use file upload (CSV/Excel)."
        )
        df_trades, journal_entries = simulate_data()
        st.subheader("Input Data Sample (Trades)")
        st.dataframe(df_trades.head(), use_container_width=True)
        # st.subheader("Input Data Sample (Journal)")
        # st.dataframe(pd.DataFrame(journal_entries).head())

    else:
        uploaded_file = st.sidebar.file_uploader(
            "Upload Trades CSV/Excel", type=["csv", "xlsx"]
        )
        uploaded_journal = st.sidebar.file_uploader(
            "Upload Journal JSON (Optional)", type=["json"]
        )

        df_trades = None
        journal_entries = []
        if uploaded_file:
            try:
                if uploaded_file.name.endswith(".csv"):
                    df_trades = pd.read_csv(uploaded_file)
                else:
                    df_trades = pd.read_excel(uploaded_file)
                st.success("Trade data uploaded successfully.")
            except Exception as e:
                st.error(f"Error reading trade file: {e}")

        if uploaded_journal:
            import json

            try:
                journal_entries = json.load(uploaded_journal)
                st.success("Journal data uploaded successfully.")
            except Exception as e:
                st.error(f"Error reading journal file: {e}")

    # --- Analysis Execution ---
    if df_trades is not None and not df_trades.empty:
        try:
            # Initialize and run analyzer
            analyzer = PsychologyAnalyzer(config=PsychologyConfig())

            # Use st.cache_data for speed if inputs don't change
            @st.cache_data
            def run_analysis(df, journal):
                return analyzer.analyze_comprehensive_psychology(df, journal)

            results = run_analysis(df_trades, journal_entries)

            st.success("Psychology Analysis Complete!")

            # --- Results Display ---

            # 1. Header/Summary
            col1, col2, col3 = st.columns(3)

            risk_level_display = format_risk_level(
                results.get("risk_level", PsychologyRiskLevel.LOW.value)
            )

            with col1:
                st.metric(
                    "Overall Psychology Score (0-100)",
                    f"{results.get('psychology_score', 0.0):.1f}",
                )
            with col2:
                st.markdown(f"### Risk Level: {risk_level_display}")
            with col3:
                st.metric("Total Trades Analyzed", results["meta"]["trades_analyzed"])

            st.markdown("---")

            # 2. Insights and Recommendations
            st.header("🎯 Actionable Insights & Recommendations")
            st.info("\n".join([f"* {i}" for i in results["actionable_insights"]]))
            st.success("\n".join([f"* {r}" for r in results["recommendations"]]))

            st.markdown("---")

            # 3. Detailed Breakdown

            tab1, tab2, tab3, tab4 = st.tabs(
                [
                    "Profile & Risk",
                    "Emotional Analysis",
                    "Behavioral Patterns",
                    "Raw Data",
                ]
            )

            with tab1:
                st.header("👤 Trader Psychology Profile & Risk")
                render_analysis_section(
                    "Psychology Scores", results.get("psychology_profile", {})
                )
                render_analysis_section(
                    "Warning Signs",
                    {"Warnings": results.get("warning_signs", ["None"])},
                )
                render_analysis_section(
                    "Performance Correlations",
                    results.get("performance_correlations", {}),
                )

            with tab2:
                st.header("❤️ Emotional Analysis")
                render_analysis_section(
                    "Emotion Frequency",
                    results["emotional_analysis"].get("emotion_frequency", {}),
                )
                render_analysis_section(
                    "PnL Correlation",
                    results["emotional_analysis"].get("emotion_pnl_correlation", {}),
                )
                render_analysis_section(
                    "Emotional Extremes",
                    {
                        "Count": len(
                            results["emotional_analysis"].get("emotional_extremes", [])
                        )
                    },
                )
                if results["emotional_analysis"].get("emotional_extremes"):
                    st.dataframe(
                        pd.DataFrame(
                            results["emotional_analysis"]["emotional_extremes"]
                        ),
                        use_container_width=True,
                    )

            with tab3:
                st.header("🎭 Behavioral Patterns & Biases")

                st.subheader("Detected Cognitive Biases")
                if results["cognitive_biases"]:
                    for bias in results["cognitive_biases"]:
                        with st.expander(f"**{bias}**"):
                            st.json(results["bias_evidence"].get(bias, {}))
                else:
                    st.write(
                        "No major cognitive biases detected from text or simple patterns."
                    )

                st.subheader("Identified Behavioral Patterns")
                for pattern in results["behavioral_patterns"]:
                    with st.expander(
                        f"**{pattern['pattern_type']}** - Severity: {pattern['severity']}"
                    ):
                        st.markdown(f"**Description:** {pattern['description']}")
                        st.markdown(
                            f"**Frequency:** {pattern['frequency']} occurrences"
                        )
                        st.markdown(
                            f"**Avg PnL Impact:** ${pattern['avg_impact_on_pnl']:.2f}"
                        )
                        st.markdown(
                            f"**Intervention:** {pattern['suggested_intervention']}"
                        )
                        st.markdown(f"**Examples:**")
                        st.json(pattern["examples"])

            with tab4:
                st.header("💾 Raw Analysis Output")
                st.json(results)

        except ValueError as ve:
            st.error(f"Input Data Error: {ve}")
        except Exception as e:
            st.error(f"An unexpected error occurred during analysis: {e}")
            st.exception(e)

    else:
        st.warning(
            "Please upload trade data or select 'Use Simulated Data' in the sidebar to run the analysis."
        )


if __name__ == "__main__":
    main_app()
