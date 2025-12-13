"""
QuantCoach Streamlit Web UI - Enhanced Edition

A comprehensive trading journal analysis platform with advanced visualizations,
real-time insights, and interactive features.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path
import json
import logging
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import warnings
import io

# Configure logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- IMPORT HANDLING & MOCKING ---
# This block ensures the app runs even if the specific backend files are missing
# by providing fallback/mock implementations.

# Define the root path outside the try/except for broader use if imports fail
_PROJECT_ROOT = Path(__file__).resolve().parents[1]

try:
    sys.path.insert(0, str(_PROJECT_ROOT))

    # --- Real Imports ---
    # Attempting to import all required functions/classes from the backend
    from data.journal_parser import _map_columns
    from data.data_processor import process_data
    from models.pattern_detector import detect_patterns
    from models.risk_analyzer import analyze_risk
    from insights.performance_tracker import track_performance

    # *** NEW IMPORTS from the user-specified modules ***
    from insights.psychology_analyzer import analyze_psychology
    from insights.strategy_advisor import get_strategy_advice
    from insights.benchmark_comparison import compare_to_benchmark
    # ****************************************************

    from insights.trading_analytics_advanced import TradingAnalyticsAdvanced

    IMPORTS_LOADED = True
    logger.info("Backend modules successfully loaded.")

except ImportError as e:
    logger.warning(
        f"Backend modules not found. Using internal mock functions for UI demonstration. Error: {e}"
    )
    IMPORTS_LOADED = False

    # --- Mock Functions to allow UI to function without backend ---
    def _map_columns(df):
        return df

    def process_data(df):
        # Ensure minimal required columns exist
        if "pnl" not in df.columns:
            # Added a 'date' column to the mock data for plotting/time analysis
            if "date" not in df.columns:
                df["date"] = pd.to_datetime(
                    pd.date_range(start="2024-01-01", periods=len(df), freq="D")
                )
            df["pnl"] = np.random.randn(len(df)) * 100
        return df

    def track_performance(df):
        # ... (Mock function body unchanged, as it was well-defined) ...
        # Ensure 'pnl_curve' index uses the trade index or a date column if available
        if "date" in df.columns and pd.api.types.is_datetime64_any_dtype(df["date"]):
            index = df["date"]
        else:
            index = df.index  # Use numeric index if date is unavailable

        df["cumulative_pnl"] = df["pnl"].cumsum()
        df["drawdown"] = df["cumulative_pnl"] - df["cumulative_pnl"].cummax()

        # Replaced df index with explicit index assignment for robustness in plots
        return {
            "metrics": {
                # ... (metrics calculation unchanged) ...
                "total_pnl": df["pnl"].sum(),
                "total_trades": len(df),
                "win_rate": len(df[df["pnl"] > 0]) / len(df) if len(df) > 0 else 0,
                "profit_factor": abs(
                    df[df["pnl"] > 0]["pnl"].sum() / df[df["pnl"] <= 0]["pnl"].sum()
                )
                if len(df[df["pnl"] <= 0]) > 0
                else 0,
                "sharpe_ratio": 1.5,
                "max_drawdown": df["drawdown"].min(),
                "avg_win": df[df["pnl"] > 0]["pnl"].mean()
                if not df[df["pnl"] > 0].empty
                else 0,
                "avg_loss": df[df["pnl"] <= 0]["pnl"].mean()
                if not df[df["pnl"] <= 0].empty
                else 0,
                "expectancy": 50.0,
                "recovery_factor": 2.5,
                "sortino_ratio": 1.8,
                "kelly_criterion": 0.15,
                "consecutive_wins": 3,
                "consecutive_losses": 2,
            },
            # Return Series explicitly indexed for plotting consistency
            "pnl_curve": pd.Series(df["cumulative_pnl"].values, index=index),
            "drawdown_curve": pd.Series(df["drawdown"].values, index=index),
        }

    # Mock functions for other modules
    def detect_patterns(df):
        return pd.DataFrame(
            {
                "pattern_id": [1, 2, 3],
                "description": [
                    "Breakout fail",
                    "Trend continuation",
                    "Reversal success",
                ],
                "win_rate": [0.3, 0.75, 0.6],
            }
        )

    def analyze_risk(df):
        return {}

    # *** MOCK for psychology_analyzer.py ***
    def analyze_psychology(df):
        return {
            "top_emotion_loss": "Fear",
            "top_emotion_win": "Confidence",
            "psychology_report_summary": "Fear-based trades often lead to premature exits, costing an average of $50 per trade.",
        }

    # *** MOCK for strategy_advisor.py ***
    def get_strategy_advice(metrics, risk, psych, patterns):
        return {
            "priority_areas": ["Risk Management", "Consistency"],
            "recommendations": [
                {
                    "priority": "HIGH",
                    "area": "Risk",
                    "finding": "High Drawdown",
                    "advice": "Reduce position size",
                    "expected_impact": "Lower volatility",
                },
                {
                    "priority": "MEDIUM",
                    "area": "Timing",
                    "finding": "Morning losses",
                    "advice": "Avoid first 15 mins",
                    "expected_impact": "Higher win rate",
                },
            ],
            "action_items": ["Review stop loss strategy", "Journal emotions"],
            "risk_alerts": ["Max drawdown exceeded 10%"],
            "summary": {
                "total_recommendations": 2,
                "high_priority_count": 1,
                "success_probability": 0.75,
            },
        }

    # *** MOCK for benchmark_comparison.py ***
    def compare_to_benchmark(df):
        # Mock data representing performance vs a benchmark (e.g., S&P 500)
        dates = pd.date_range(start="2024-01-01", periods=len(df), freq="D")
        trader_curve = df["pnl"].cumsum().values
        # Create a synthetic benchmark curve that is slightly lower/different
        benchmark_curve = np.cumsum(np.random.normal(0.5, 50, len(df)))

        return {
            "trader_curve": pd.Series(trader_curve, index=dates),
            "benchmark_curve": pd.Series(benchmark_curve, index=dates),
            "trader_return": trader_curve[-1] if len(trader_curve) > 0 else 0,
            "benchmark_return": benchmark_curve[-1] if len(benchmark_curve) > 0 else 0,
            "outperformance": trader_curve[-1] - benchmark_curve[-1]
            if len(trader_curve) > 0
            else 0,
            "benchmark_name": "S&P 500 (SPY)",
        }

    class TradingAnalyticsAdvanced:
        def analyze_trading_times(self, df):
            # Requires 'date' column for realistic mock
            if "date" in df.columns and pd.api.types.is_datetime64_any_dtype(
                df["date"]
            ):
                return {"best_time": "10:00 AM", "worst_time": "2:00 PM"}
            return {"best_time": "N/A", "worst_time": "N/A"}

        def analyze_instruments(self, df):
            return {
                "by_instrument": {
                    "EUR/USD": {"total_pnl": 500, "win_rate": 0.6},
                    "BTC/USD": {"total_pnl": -200, "win_rate": 0.4},
                },
                "best_instrument": "EUR/USD",
                "worst_instrument": "BTC/USD",
            }


# --- END IMPORT HANDLING ---


class QuantCoachUI:
    """Main UI class for QuantCoach application."""

    def __init__(self):
        # Initialize Session State variables
        if "df" not in st.session_state:
            st.session_state.df = None
        if "performance_data" not in st.session_state:
            st.session_state.performance_data = None
        # Removed unused 'theme' state
        if "currency_code" not in st.session_state:
            st.session_state.currency_code = "USD"
            st.session_state.currency_symbol = "$"
        # Add a state to handle file hashing for better cache invalidation
        if "file_hash" not in st.session_state:
            st.session_state.file_hash = None

    def setup_page_config(self):
        """Configure Streamlit page settings."""
        try:
            st.set_page_config(
                page_title="QuantCoach AI - Trading Journal Analyzer",
                page_icon="📈",
                layout="wide",
                initial_sidebar_state="expanded",
                menu_items={
                    "Get Help": "https://github.com/yourrepo/quantcoach",
                    "About": "# QuantCoach AI\nAdvanced Trading Journal Analysis Platform",
                },
            )
        except st.errors.StreamlitAPIException:
            pass

        self._inject_custom_css()

    def _inject_custom_css(self):
        """Inject custom CSS for better UI styling."""
        st.markdown(
            """
        <style>
        .metric-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 10px;
            padding: 20px;
            color: white;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            transition: transform 0.3s ease;
            margin-bottom: 10px;
        }
        .metric-card:hover { transform: translateY(-5px); }
        .metric-value { font-size: 2rem; font-weight: bold; margin: 0; }
        .metric-label { font-size: 0.9rem; opacity: 0.9; margin: 0; }
        .status-good { color: #10b981; font-weight: bold; }
        .status-warning { color: #f59e0b; font-weight: bold; }
        .status-critical { color: #ef4444; font-weight: bold; }
        </style>
        """,
            unsafe_allow_html=True,
        )

    def create_sidebar(self):
        """Create the sidebar with upload and settings."""
        with st.sidebar:
            st.markdown(
                """
            <div style="text-align: center; margin-bottom: 30px;">
                <h1 style="color: #667eea;">📈 QuantCoach AI</h1>
                <p style="color: #666; font-size: 0.9rem;">Advanced Trading Journal Analysis</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

            if not IMPORTS_LOADED:
                st.warning("⚠️ Running in Demo Mode (Backend not found)")

            # File upload
            st.header("📁 Upload Journal")
            uploaded_file = st.file_uploader(
                "Choose a file",
                type=["csv", "xlsx", "json"],
                label_visibility="collapsed",
            )

            # --- Load/Reset Buttons ---
            col1, col2 = st.columns(2)
            with col1:
                # Use a callback for the sample button to avoid explicit st.rerun
                if st.button("📊 Load Sample", use_container_width=True):
                    self.load_sample_data()

            with col2:
                # Use a callback for the reset button to avoid explicit st.rerun
                if st.button("🔄 Reset", use_container_width=True):
                    st.session_state.df = None
                    st.session_state.performance_data = None
                    st.session_state.file_hash = None
                    st.rerun()  # Explicit rerun is okay here for a full reset

            st.divider()
            st.header("⚙️ Settings")

            # Currency
            currency_options = {
                "USD": "$",
                "EUR": "€",
                "GBP": "£",
                "JPY": "¥",
                "BTC": "₿",
            }
            # Set the default index based on the current state value if available
            default_index = (
                list(currency_options.keys()).index(st.session_state.currency_code)
                if st.session_state.currency_code in currency_options
                else 0
            )

            # Use a key to stabilize the widget and allow value change to trigger rerun
            selected_code = st.selectbox(
                "💰 Currency",
                options=list(currency_options.keys()),
                index=default_index,
                key="currency_selector",
            )

            # Update session state based on selection
            st.session_state.currency_code = selected_code
            st.session_state.currency_symbol = currency_options.get(selected_code, "$")

            # Modules selection
            st.subheader("📊 Modules")
            modules = {
                "Pattern Detection": st.checkbox(
                    "Pattern Detection", value=True, key="module_patterns"
                ),
                "Advanced Analytics": st.checkbox(
                    "Advanced Analytics", value=True, key="module_advanced"
                ),
                # *** NEW CHECKBOX FOR BENCHMARK ***
                "Benchmark Comparison": st.checkbox(
                    "Benchmark Comparison", value=True, key="module_benchmark"
                ),
            }

            return uploaded_file, modules

    def load_sample_data(self):
        """Load sample trading data for demonstration."""
        # Use a consistent mock date range that includes different days/times
        dates = pd.date_range(start="2024-01-01 09:00:00", periods=50, freq="1H")
        sample_data = {
            "date": dates,
            "symbol": np.random.choice(["EUR/USD", "BTC/USD", "AAPL", "GOOGL"], 50),
            "side": np.random.choice(["long", "short"], 50),
            "entry_price": np.random.uniform(100, 200, 50),
            "exit_price": np.random.uniform(80, 220, 50),
            "quantity": np.random.randint(1, 100, 50),
            "pnl": np.random.normal(50, 500, 50),
            "emotion_entry": np.random.choice(["Confident", "Neutral", "Anxious"], 50),
            "notes": ["Sample trade"] * 50,
        }

        df = pd.DataFrame(sample_data)

        # Process and store immediately
        processed_df = process_data(df)
        st.session_state.df = processed_df
        st.session_state.performance_data = track_performance(processed_df)
        st.session_state.file_hash = "SAMPLE_DATA_HASH"  # Dummy hash for sample data
        st.success("✅ Sample data loaded!")
        st.rerun()

    # Use a non-self argument for st.cache_data to allow caching
    @st.cache_data(show_spinner="Parsing and cleaning file data...")
    def process_uploaded_file(
        _self, uploaded_file_bytes: bytes, file_ext: str, file_hash_key: str
    ):
        """Load and parse journal file with caching."""
        try:
            # Use io.BytesIO to read from bytes, which is hashable
            data_io = io.BytesIO(uploaded_file_bytes)

            if file_ext == "csv":
                df = pd.read_csv(data_io)
            elif file_ext in ["xlsx", "xls"]:
                df = pd.read_excel(data_io)
            elif file_ext == "json":
                # Reset stream position for json reader
                data_io.seek(0)
                df = pd.read_json(data_io)
            else:
                return None

            # Apply mapping and basic cleaning
            df = _map_columns(df)

            # Basic date parsing (optimized)
            date_cols = [
                col
                for col in df.columns
                if "date" in col.lower() or "time" in col.lower()
            ]
            for col in date_cols:
                # Use errors='coerce' to turn invalid dates into NaT
                df[col] = pd.to_datetime(df[col], errors="coerce", utc=True)

            return df
        except Exception as e:
            logger.error(f"Error parsing file: {str(e)}")
            st.error(
                f"Error parsing file: Please check format or column names. Details: {str(e)}"
            )
            return None

    def format_currency(self, value):
        if pd.isna(value):
            return "N/A"
        # Handle negative zero case
        if value == 0:
            return f"{st.session_state.currency_symbol}0.00"
        return f"{st.session_state.currency_symbol}{value:,.2f}"

    def create_metrics_dashboard(self):
        """Create main metrics dashboard."""
        st.markdown("## 📊 Performance Dashboard")

        if st.session_state.performance_data is None:
            return

        metrics = st.session_state.performance_data["metrics"]

        # Top metrics row
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            self._metric_card(
                "Total P&L",
                self.format_currency(metrics.get("total_pnl", 0)),
                f"{metrics.get('total_trades', 0)} trades",
            )
        with col2:
            win_rate = metrics.get("win_rate", 0)
            self._metric_card("Win Rate", f"{win_rate:.1%}", "Hit Ratio")
        with col3:
            pf = metrics.get("profit_factor", 0)
            self._metric_card("Profit Factor", f"{pf:.2f}", "Gross Win / Gross Loss")
        with col4:
            sharpe = metrics.get("sharpe_ratio", 0)
            self._metric_card("Sharpe Ratio", f"{sharpe:.2f}", "Risk-Adjusted Return")

        # Second metrics row
        col5, col6, col7, col8 = st.columns(4)

        with col5:
            self._metric_card(
                "Max Drawdown",
                # Max drawdown is negative, using abs() might be better for display
                self.format_currency(abs(metrics.get("max_drawdown", 0))),
                "Max Peak to Valley",
            )
        with col6:
            self._metric_card(
                "Expectancy",
                self.format_currency(metrics.get("expectancy", 0)),
                "Value per Trade",
            )
        with col7:
            self._metric_card(
                "Recovery Factor",
                f"{metrics.get('recovery_factor', 0):.2f}",
                "Net Profit / Max DD",
            )
        with col8:
            # Added a zero-division check for robustness
            avg_loss_val = metrics.get("avg_loss", 1)
            # Use ternary operator to prevent ZeroDivisionError, ensure negative loss is handled
            ratio = (
                metrics.get("avg_win", 0) / abs(avg_loss_val)
                if avg_loss_val != 0
                else 0
            )
            self._metric_card(
                "Avg Win/Loss",
                f"{ratio:.2f}",
                "Risk/Reward Ratio",
            )

    def _metric_card(self, title, value, description):
        st.markdown(
            f"""
        <div class="metric-card">
            <p class="metric-label">{title}</p>
            <p class="metric-value">{value}</p>
            <p style="font-size: 0.8rem; opacity: 0.8;">{description}</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

    def create_visualizations(self):
        """Create interactive visualizations."""
        st.markdown("## 📈 Visual Analytics")

        data = st.session_state.performance_data
        if not data:
            return

        viz_tabs = st.tabs(
            ["📊 P&L Curve", "📉 Drawdown", "🎯 Distribution", "📊 Instruments"]
        )

        # Plotting uses the Series index, which should be 'date' from the mock/processing now
        with viz_tabs[0]:
            if "pnl_curve" in data:
                # Use index name if available (date)
                index_name = (
                    data["pnl_curve"].index.name
                    if data["pnl_curve"].index.name
                    else "Trade Index"
                )
                fig = px.line(
                    x=data["pnl_curve"].index,
                    y=data["pnl_curve"].values,
                    title="Cumulative P&L",
                    labels={
                        "x": index_name,
                        "y": f"Equity ({st.session_state.currency_symbol})",
                    },
                )
                fig.update_traces(line_color="#667eea", fill="tozeroy")
                st.plotly_chart(fig, use_container_width=True)

        with viz_tabs[1]:
            if "drawdown_curve" in data:
                index_name = (
                    data["drawdown_curve"].index.name
                    if data["drawdown_curve"].index.name
                    else "Trade Index"
                )
                fig = px.area(
                    x=data["drawdown_curve"].index,
                    y=data["drawdown_curve"].values,
                    title="Drawdown",
                    labels={
                        "x": index_name,
                        "y": f"Drawdown ({st.session_state.currency_symbol})",
                    },
                )
                fig.update_traces(line_color="#ef4444")
                st.plotly_chart(fig, use_container_width=True)

        with viz_tabs[2]:
            df = st.session_state.df
            if df is not None and "pnl" in df.columns:
                fig = go.Figure()
                # Ensure PNL is numeric before filtering
                df["pnl_clean"] = pd.to_numeric(df["pnl"], errors="coerce").fillna(0)

                fig.add_trace(
                    go.Histogram(
                        x=df[df["pnl_clean"] > 0]["pnl_clean"],
                        name="Wins",
                        marker_color="#10b981",
                    )
                )
                fig.add_trace(
                    go.Histogram(
                        x=df[df["pnl_clean"] <= 0]["pnl_clean"],
                        name="Losses",
                        marker_color="#ef4444",
                    )
                )
                fig.update_layout(
                    title="Win/Loss Distribution",
                    barmode="overlay",
                    xaxis_title=f"P&L ({st.session_state.currency_symbol})",
                    yaxis_title="Count",
                )
                fig.update_traces(opacity=0.75)
                st.plotly_chart(fig, use_container_width=True)

        with viz_tabs[3]:
            df = st.session_state.df
            # Check for 'symbol' or 'instrument'
            instrument_col = (
                "symbol"
                if "symbol" in df.columns
                else ("instrument" if "instrument" in df.columns else None)
            )

            if df is not None and instrument_col:
                # Use clean PNL column from previous step or re-clean
                df["pnl_clean"] = pd.to_numeric(df["pnl"], errors="coerce").fillna(0)

                perf = df.groupby(instrument_col)["pnl_clean"].sum().sort_values()
                fig = px.bar(
                    x=perf.index,
                    y=perf.values,
                    title="P&L by Instrument",
                    color=perf.values,
                    color_continuous_scale=["red", "green"],
                    labels={
                        "x": instrument_col.capitalize(),
                        "y": f"Total P&L ({st.session_state.currency_symbol})",
                    },
                )
                st.plotly_chart(fig, use_container_width=True)

    def create_strategy_insights(self):
        """Create strategy insights. (Strategy Advisor Feature)"""
        st.markdown("## 🧠 AI-Powered Strategy Advisor")

        df = st.session_state.df
        if df is None:
            return

        # Perform Analysis
        with st.spinner("Analyzing patterns, risk, and psychology..."):
            # The functions now come from the imported modules or the robust mocks.
            risk = analyze_risk(df)
            psych = analyze_psychology(df)
            patterns_df = detect_patterns(df)

            # Check if performance data is available before passing metrics
            metrics = (
                st.session_state.performance_data["metrics"]
                if st.session_state.performance_data
                else {}
            )
            advice = get_strategy_advice(
                metrics, risk, psych, patterns_df.to_dict("records")
            )  # Pass patterns as list of dicts for generic use

        # Psychology Insight Summary
        st.subheader("💡 Psychology Insight")
        psych_summary = psych.get(
            "psychology_report_summary", "No deep psychological insights available yet."
        )
        st.info(f"**Key Finding:** {psych_summary}")
        st.markdown(
            f"Top emotion during **losing** trades: **{psych.get('top_emotion_loss', 'N/A')}**"
        )
        st.markdown(
            f"Top emotion during **winning** trades: **{psych.get('top_emotion_win', 'N/A')}**"
        )

        st.subheader("🎯 Identified Patterns")
        if not patterns_df.empty:
            # Display top 3 patterns by win rate
            top_patterns = patterns_df.sort_values(by="win_rate", ascending=False).head(
                3
            )
            col_p = st.columns(3)
            for i, row in top_patterns.iterrows():
                with col_p[i]:
                    win_rate_color = "#10b981" if row["win_rate"] > 0.5 else "#f59e0b"
                    st.markdown(
                        f"""
                        <div style='border: 1px solid #ddd; padding: 10px; border-radius: 5px; background-color: #f9f9f9;'>
                            <p style='margin: 0; font-weight: bold;'>Pattern #{row["pattern_id"]}</p>
                            <p style='margin: 0; font-size: 0.9em;'>{row["description"]}</p>
                            <p style='margin: 0; font-size: 0.9em; color: {win_rate_color};'>Win Rate: {row["win_rate"]:.1%}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        else:
            st.info("No recurring patterns detected yet.")

        # Action Items
        if advice.get("action_items"):
            st.subheader("✅ Actionable Tasks")
            cols = st.columns(2)
            for idx, item in enumerate(advice["action_items"]):
                with cols[idx % 2]:
                    # Added unique key to prevent duplicate ID error, kept original fix
                    st.checkbox(item, key=f"action_item_{idx}")

        # Recommendations
        if advice.get("recommendations"):
            st.subheader("💡 Personalized Recommendations")
            for rec in advice["recommendations"]:
                priority = rec.get("priority", "LOW")
                color = (
                    "#ef4444"
                    if priority == "HIGH"
                    else ("#f59e0b" if priority == "MEDIUM" else "#10b981")
                )
                with st.expander(f"{priority} PRIORITY: {rec.get('area', 'General')}"):
                    st.markdown(
                        f"**<span style='color:{color}'>{priority} PRIORITY</span>**: {rec.get('area', 'General')}",
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**Insight:** {rec.get('finding')}")
                    st.markdown(f"**Action:** {rec.get('advice')}")
                    st.caption(f"Impact: {rec.get('expected_impact')}")

    def create_advanced_analytics(self):
        """Advanced analytics for trading times and instrument performance."""
        st.markdown("## 🔬 Advanced Analytics")
        if st.session_state.df is None:
            return

        analytics = TradingAnalyticsAdvanced()

        tabs = st.tabs(["⏰ Timing", "📊 Instruments"])

        with tabs[0]:
            time_analysis = analytics.analyze_trading_times(st.session_state.df)
            col1, col2 = st.columns(2)
            col1.success(f"Best Time: **{time_analysis.get('best_time')}**")
            col2.error(f"Worst Time: **{time_analysis.get('worst_time')}**")

        with tabs[1]:
            inst_analysis = analytics.analyze_instruments(st.session_state.df)
            if "by_instrument" in inst_analysis:
                # Add currency formatting to PNL column in the dataframe view
                df_inst = pd.DataFrame(inst_analysis["by_instrument"]).T
                df_inst = df_inst.reset_index().rename(columns={"index": "Instrument"})
                df_inst["total_pnl"] = df_inst["total_pnl"].apply(self.format_currency)
                df_inst["win_rate"] = df_inst["win_rate"].apply(lambda x: f"{x:.1%}")
                st.dataframe(df_inst, hide_index=True)

    # *** NEW FUNCTION: Benchmark Comparison ***
    def create_benchmark_comparison(self):
        """Compare trader performance against a market benchmark."""
        st.markdown("## 🥇 Benchmark Comparison")
        df = st.session_state.df
        if df is None or st.session_state.performance_data is None:
            st.info("Please upload data to compare performance.")
            return

        with st.spinner("Comparing against market benchmark..."):
            # Call the benchmark function (real or mock)
            comparison_data = compare_to_benchmark(df)

        bench_name = comparison_data.get("benchmark_name", "Market Index")

        # Metrics for comparison
        col1, col2, col3 = st.columns(3)

        with col1:
            self._metric_card(
                "Trader Return",
                self.format_currency(comparison_data.get("trader_return", 0)),
                f"Total P&L: {len(df)} Trades",
            )
        with col2:
            self._metric_card(
                bench_name + " Return",
                self.format_currency(comparison_data.get("benchmark_return", 0)),
                "Market Performance",
            )
        with col3:
            outperformance = comparison_data.get("outperformance", 0)
            status_text = "Outperformed" if outperformance > 0 else "Underperformed"
            self._metric_card(
                "Outperformance", self.format_currency(outperformance), status_text
            )

        # Plotting the comparison curve
        trader_curve = comparison_data.get("trader_curve")
        benchmark_curve = comparison_data.get("benchmark_curve")

        if trader_curve is not None and benchmark_curve is not None:
            df_plot = pd.DataFrame(
                {"Trader P&L": trader_curve, bench_name: benchmark_curve}
            )

            fig = px.line(
                df_plot,
                title="Performance Comparison Over Time",
                labels={
                    "value": f"P&L ({st.session_state.currency_symbol})",
                    "variable": "Performance Type",
                },
            )
            fig.update_traces(
                patch={"line": {"dash": "solid"}}, selector={"name": "Trader P&L"}
            )
            fig.update_traces(
                patch={"line": {"dash": "dot"}}, selector={"name": bench_name}
            )
            st.plotly_chart(fig, use_container_width=True)

    # *** END NEW FUNCTION ***

    def create_export_section(self):
        """Export buttons."""
        st.markdown("## 💾 Data Export")

        if st.session_state.df is not None:
            col1, col2 = st.columns(2)
            with col1:
                st.download_button(
                    "📥 Download CSV",
                    st.session_state.df.to_csv(index=False).encode("utf-8"),
                    "journal_export.csv",
                    "text/csv",
                    use_container_width=True,
                )
            with col2:
                json_str = st.session_state.df.to_json(
                    orient="records", date_format="iso"
                )
                st.download_button(
                    "📥 Download JSON",
                    json_str,
                    "journal_export.json",
                    "application/json",
                    use_container_width=True,
                )

    def _show_landing_page(self):
        st.title("Welcome to QuantCoach AI")
        st.markdown(
            """
            ### Analyze Your Trading Journal to Find Your Edge 🚀

            QuantCoach provides deep, AI-powered insights into your trading performance,
            psychology, and strategy effectiveness.

            **To get started:**

            1.  **Upload** your trading journal (CSV, Excel, or JSON) using the sidebar.
            2.  **Or**, click the **'Load Sample'** button to explore the features instantly.

            ---
            **Core Features:**
            * **Performance Tracking:** Max Drawdown, Sharpe Ratio, P&L.
            * **AI-Powered Advisor:** Personalized recommendations based on risk, patterns, and emotions.
            * **Pattern Detection:** Find out which setups work best for you.
            * **Benchmark Comparison:** See how you stack up against the market.
            """
        )

    def create_footer(self):
        st.markdown("---")
        st.caption("QuantCoach AI - Advanced Trading Journal Analysis Platform.")

    def run(self):
        """Main application runner."""
        self.setup_page_config()

        uploaded_file, modules = self.create_sidebar()

        # --- Enhanced File Upload/Processing Logic ---
        current_file_hash = None
        if uploaded_file is not None:
            # Generate a hash of the uploaded file bytes to check against the session state hash
            uploaded_file.seek(0)
            file_bytes = uploaded_file.read()
            # Use basic hashing/length check for cache key
            current_file_hash = hash(file_bytes)

        # Determine if processing needs to run
        needs_processing = (
            st.session_state.df is None  # No data loaded
            or current_file_hash
            != st.session_state.file_hash  # New file or different file
        )

        # Only process if a file is uploaded AND processing is needed
        if uploaded_file is not None and needs_processing:
            file_ext = uploaded_file.name.split(".")[-1].lower()

            # Call the cached function with hashable args (bytes)
            processed_df = self.process_uploaded_file(
                file_bytes, file_ext, current_file_hash
            )

            if processed_df is not None:
                # Run the non-cached processing and analysis
                with st.spinner("Analyzing performance..."):
                    final_df = process_data(processed_df)
                    st.session_state.df = final_df
                    st.session_state.performance_data = track_performance(final_df)
                    st.session_state.file_hash = (
                        current_file_hash  # Update hash to prevent re-processing
                    )
                    st.success(f"✅ Data loaded! {len(final_df)} trades processed.")
                    # Force rerun after successfully processing a new file
                    st.rerun()
            # Note: If processing failed, df is None and the app proceeds to show the landing page.

        # --- Display Content ---
        if st.session_state.df is not None:
            self.create_metrics_dashboard()
            st.divider()
            self.create_visualizations()
            st.divider()

            # Strategy Advisor is now part of the main flow
            self.create_strategy_insights()
            st.divider()

            # Conditional Advanced Analytics
            if modules.get("Advanced Analytics"):
                self.create_advanced_analytics()
                st.divider()

            # Conditional Benchmark Comparison
            if modules.get("Benchmark Comparison"):
                self.create_benchmark_comparison()
                st.divider()

            self.create_export_section()
        else:
            self._show_landing_page()

        self.create_footer()


def main():
    app = QuantCoachUI()
    app.run()


if __name__ == "__main__":
    # Suppress specific pandas warnings related to chain assignment if needed
    warnings.filterwarnings("ignore", category=pd.errors.SettingWithCopyWarning)
    main()
