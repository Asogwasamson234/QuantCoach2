"""
QuantCoach Advanced CLI - Trading Journal Analysis Platform

Command-line interface to run the complete parsing -> processing -> analysis pipeline
with enhanced features, visualization, and interactive capabilities.
"""

import argparse
import logging
import sys
import json
import csv
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
import pandas as pd
import numpy as np
from rich.console import Console
from rich.table import Table
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TimeElapsedColumn,
)
from rich.panel import Panel
from rich.layout import Layout
from rich.live import Live
import warnings

warnings.filterwarnings("ignore")

# Ensure project root is on sys.path
_PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_PROJECT_ROOT))

# Import modules with fallbacks
try:
    from data.journal_parser import parse_journal
    from data.data_processor import process_data
    from models.pattern_detector import detect_patterns
    from insights.performance_tracker import track_performance
    from insights.risk_analyzer import analyze_risk
    from insights.psychology_analyzer import PsychologyAnalyzer
    from insights.strategy_advisor import StrategyAdvisor
    from insights.benchmark_comparison import BenchmarkComparison
    from utils.action_tracker import ActionItemTracker

    MODULES_AVAILABLE = True
except ImportError as e:
    logger = logging.getLogger(__name__)
    logger.warning(f"Some modules not available: {e}. Running in basic mode.")
    MODULES_AVAILABLE = False

logger = logging.getLogger(__name__)


class OutputFormat(Enum):
    """Output format options."""

    TABLE = "table"
    JSON = "json"
    CSV = "csv"
    HTML = "html"
    MARKDOWN = "markdown"
    RICH = "rich"


class AnalysisMode(Enum):
    """Analysis mode options."""

    QUICK = "quick"
    STANDARD = "standard"
    COMPREHENSIVE = "comprehensive"
    ADVANCED = "advanced"


class ReportType(Enum):
    """Report type options."""

    SUMMARY = "summary"
    DETAILED = "detailed"
    EXECUTIVE = "executive"
    TECHNICAL = "technical"


def setup_logging(verbose: bool = False, log_file: Optional[str] = None):
    """Setup comprehensive logging configuration."""
    log_level = logging.DEBUG if verbose else logging.INFO

    # Configure handlers
    handlers = []

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_format = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s", datefmt="%H:%M:%S"
    )
    console_handler.setFormatter(console_format)
    handlers.append(console_handler)

    # File handler if specified
    if log_file:
        file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        file_handler.setLevel(log_level)
        file_format = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(file_format)
        handlers.append(file_handler)

    # Configure root logger
    logging.basicConfig(level=log_level, handlers=handlers)


def find_journal_files(
    search_patterns: Optional[List[str]] = None,
    search_dirs: Optional[List[Path]] = None,
) -> List[Path]:
    """Search for journal files in multiple locations.

    Args:
        search_patterns: List of file patterns to search for
        search_dirs: List of directories to search in

    Returns:
        List of found journal file paths
    """
    if search_patterns is None:
        search_patterns = [
            "*trading*journal*.csv",
            "*trading*journal*.xlsx",
            "*trading*journal*.xls",
            "*trade*journal*.csv",
            "*trade*log*.csv",
            "*journal*.csv",
            "*journal*.xlsx",
            "*trades*.csv",
            "*trades*.xlsx",
            "*.csv",  # Generic CSV as last resort
        ]

    if search_dirs is None:
        search_dirs = [
            _PROJECT_ROOT / "data",
            _PROJECT_ROOT / "trading_data",
            _PROJECT_ROOT / "journals",
            _PROJECT_ROOT / "Trading",
            _PROJECT_ROOT.parent / "Trading",
            Path.home() / "Documents" / "Trading",
            Path.home() / "Documents" / "Trade Journals",
            Path.home() / "Desktop" / "Trading",
            Path.home() / "Downloads",
            Path.home() / "Documents",
            Path.cwd(),
        ]

    found_files = []

    for search_dir in search_dirs:
        try:
            if not search_dir.exists():
                continue

            for pattern in search_patterns:
                try:
                    for file_path in search_dir.rglob(pattern):
                        # Skip very large files (>100MB)
                        if file_path.stat().st_size > 100 * 1024 * 1024:
                            continue
                        # Skip backup files
                        if (
                            file_path.name.startswith("~$")
                            or file_path.suffix == ".tmp"
                        ):
                            continue
                        if file_path not in found_files:
                            found_files.append(file_path)
                except (OSError, PermissionError) as e:
                    logger.debug(f"Could not search {search_dir} for {pattern}: {e}")
                    continue
        except Exception as e:
            logger.debug(f"Error searching {search_dir}: {e}")
            continue

    # Remove duplicates and sort by modification time (newest first)
    unique_files = list(set(found_files))
    unique_files.sort(
        key=lambda x: x.stat().st_mtime if x.exists() else 0, reverse=True
    )

    return unique_files


def select_journal_interactive(
    journal_files: List[Path], console: Console
) -> Optional[Path]:
    """Interactively select a journal file from found files."""
    if not journal_files:
        console.print("[red]No journal files found.[/red]")
        return None

    console.print(f"[cyan]Found {len(journal_files)} journal file(s):[/cyan]")

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("#", style="dim", width=4)
    table.add_column("File", style="cyan")
    table.add_column("Size", style="green")
    table.add_column("Modified", style="yellow")

    for i, file_path in enumerate(journal_files[:20], 1):  # Show first 20
        try:
            size = file_path.stat().st_size
            size_str = (
                f"{size / 1024:.1f} KB"
                if size < 1024 * 1024
                else f"{size / (1024 * 1024):.1f} MB"
            )
            mod_time = datetime.fromtimestamp(file_path.stat().st_mtime)
            mod_str = mod_time.strftime("%Y-%m-%d")

            # Truncate path for display
            display_path = str(file_path)
            if len(display_path) > 60:
                display_path = "..." + display_path[-57:]

            table.add_row(str(i), display_path, size_str, mod_str)
        except Exception:
            table.add_row(str(i), str(file_path), "N/A", "N/A")

    console.print(table)

    if len(journal_files) > 20:
        console.print(f"[dim]... and {len(journal_files) - 20} more files[/dim]")

    while True:
        try:
            choice = (
                console.input(
                    "[yellow]Select file number (or 'q' to quit, 's' to specify custom path): [/yellow]"
                )
                .strip()
                .lower()
            )

            if choice == "q":
                return None
            elif choice == "s":
                custom_path = console.input(
                    "[yellow]Enter custom file path: [/yellow]"
                ).strip()
                custom_path = Path(custom_path).expanduser()
                if custom_path.exists():
                    return custom_path
                else:
                    console.print(f"[red]File not found: {custom_path}[/red]")
                    continue

            try:
                idx = int(choice) - 1
                if 0 <= idx < len(journal_files):
                    return journal_files[idx]
                else:
                    console.print(
                        f"[red]Invalid selection. Choose 1-{len(journal_files)}[/red]"
                    )
            except ValueError:
                console.print("[red]Please enter a number[/red]")

        except KeyboardInterrupt:
            console.print("\n[yellow]Selection cancelled.[/yellow]")
            return None


def analyze_with_progress(df: pd.DataFrame, mode: AnalysisMode) -> Dict[str, Any]:
    """Run analysis with progress indicators."""
    results = {}

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
    ) as progress:
        # Performance tracking
        task1 = progress.add_task("[cyan]Analyzing performance...", total=1)
        try:
            if MODULES_AVAILABLE:
                results["performance"] = track_performance(df)
            else:
                # Basic performance calculation
                results["performance"] = calculate_basic_performance(df)
        except Exception as e:
            logger.error(f"Performance analysis failed: {e}")
            results["performance"] = {"error": str(e)}
        progress.update(task1, advance=1)

        # Pattern detection
        task2 = progress.add_task("[magenta]Detecting patterns...", total=1)
        try:
            if MODULES_AVAILABLE:
                results["patterns"] = detect_patterns(df)
            else:
                results["patterns"] = pd.DataFrame()
        except Exception as e:
            logger.error(f"Pattern detection failed: {e}")
            results["patterns"] = {"error": str(e)}
        progress.update(task2, advance=1)

        # Advanced analyses for comprehensive mode
        if (
            mode in [AnalysisMode.COMPREHENSIVE, AnalysisMode.ADVANCED]
            and MODULES_AVAILABLE
        ):
            # Risk analysis
            task3 = progress.add_task("[red]Analyzing risk...", total=1)
            try:
                results["risk"] = analyze_risk(df)
            except Exception as e:
                logger.error(f"Risk analysis failed: {e}")
                results["risk"] = {"error": str(e)}
            progress.update(task3, advance=1)

            # Psychology analysis
            task4 = progress.add_task("[blue]Analyzing psychology...", total=1)
            try:
                analyzer = PsychologyAnalyzer()
                results["psychology"] = analyzer.analyze_comprehensive_psychology(
                    df=df, journal_entries=None
                )
            except Exception as e:
                logger.error(f"Psychology analysis failed: {e}")
                results["psychology"] = {"error": str(e)}
            progress.update(task4, advance=1)

        # Advanced analysis only
        if mode == AnalysisMode.ADVANCED and MODULES_AVAILABLE:
            # Strategy advice
            task5 = progress.add_task("[green]Generating strategy advice...", total=1)
            try:
                advisor = StrategyAdvisor()
                results["strategy_advice"] = advisor.get_comprehensive_advice(
                    performance_metrics=results.get("performance", {}).get(
                        "metrics", {}
                    ),
                    risk_metrics=results.get("risk", {}),
                    psychology_metrics=results.get("psychology", {}),
                    pattern_analysis=results.get("patterns", {}),
                )
            except Exception as e:
                logger.error(f"Strategy advice failed: {e}")
                results["strategy_advice"] = {"error": str(e)}
            progress.update(task5, advance=1)

            # Benchmark comparison
            task6 = progress.add_task("[yellow]Comparing to benchmarks...", total=1)
            try:
                benchmark = BenchmarkComparison()
                results["benchmark"] = benchmark.compare_to_benchmark(
                    metrics=results.get("performance", {}).get("metrics", {}),
                    benchmark_type="professional",
                    sample_size=len(df),
                )
            except Exception as e:
                logger.error(f"Benchmark comparison failed: {e}")
                results["benchmark"] = {"error": str(e)}
            progress.update(task6, advance=1)

    return results


def calculate_basic_performance(df: pd.DataFrame) -> Dict[str, Any]:
    """Calculate basic performance metrics when advanced modules aren't available."""
    if df.empty or "pnl" not in df.columns:
        return {"error": "No PnL data available"}

    metrics = {
        "total_trades": len(df),
        "winning_trades": int((df["pnl"] > 0).sum()),
        "losing_trades": int((df["pnl"] < 0).sum()),
        "breakeven_trades": int((df["pnl"] == 0).sum()),
        "total_pnl": float(df["pnl"].sum()),
        "avg_pnl": float(df["pnl"].mean()),
        "win_rate": float((df["pnl"] > 0).mean()) * 100,
        "largest_win": float(df["pnl"].max()),
        "largest_loss": float(df["pnl"].min()),
        "std_pnl": float(df["pnl"].std()),
    }

    # Calculate profit factor
    gross_profit = df[df["pnl"] > 0]["pnl"].sum()
    gross_loss = abs(df[df["pnl"] < 0]["pnl"].sum())
    metrics["profit_factor"] = (
        float(gross_profit / gross_loss) if gross_loss > 0 else float("inf")
    )

    return {"metrics": metrics}


def format_output(
    results: Dict[str, Any], format: OutputFormat, report_type: ReportType
) -> str:
    """Format results according to specified output format."""

    if format == OutputFormat.JSON:
        return json.dumps(results, indent=2, default=str)

    elif format == OutputFormat.CSV:
        # Flatten metrics for CSV
        output_lines = []

        if "performance" in results and "metrics" in results["performance"]:
            metrics = results["performance"]["metrics"]
            output_lines.append("metric,value")
            for key, value in metrics.items():
                output_lines.append(f'{key},"{value}"')

        return "\n".join(output_lines)

    elif format == OutputFormat.RICH:
        return format_rich_output(results, report_type)

    elif format == OutputFormat.MARKDOWN:
        return format_markdown_output(results, report_type)

    elif format == OutputFormat.HTML:
        return format_html_output(results, report_type)

    else:  # TABLE format (default)
        return format_table_output(results, report_type)


def format_table_output(results: Dict[str, Any], report_type: ReportType) -> str:
    """Format results as simple table."""
    output_lines = []

    if report_type == ReportType.SUMMARY:
        if "performance" in results and "metrics" in results["performance"]:
            metrics = results["performance"]["metrics"]
            output_lines.append("=" * 60)
            output_lines.append("PERFORMANCE SUMMARY")
            output_lines.append("=" * 60)
            output_lines.append("")

            # Key metrics
            key_metrics = [
                ("Total Trades", metrics.get("total_trades", "N/A")),
                ("Win Rate", f"{metrics.get('win_rate', 0):.1f}%"),
                ("Total PnL", f"${metrics.get('total_pnl', 0):.2f}"),
                ("Avg PnL", f"${metrics.get('avg_pnl', 0):.2f}"),
                ("Profit Factor", f"{metrics.get('profit_factor', 0):.2f}"),
            ]

            for name, value in key_metrics:
                output_lines.append(f"{name:20} : {value}")

    elif report_type == ReportType.DETAILED:
        if "performance" in results and "metrics" in results["performance"]:
            metrics = results["performance"]["metrics"]
            output_lines.append("=" * 80)
            output_lines.append("DETAILED PERFORMANCE METRICS")
            output_lines.append("=" * 80)
            output_lines.append("")

            # Group metrics
            trade_metrics = []
            pnl_metrics = []
            ratio_metrics = []

            for key, value in metrics.items():
                if "trade" in key.lower() or "count" in key.lower():
                    trade_metrics.append((key, value))
                elif (
                    "pnl" in key.lower()
                    or "profit" in key.lower()
                    or "loss" in key.lower()
                ):
                    pnl_metrics.append((key, value))
                elif (
                    "rate" in key.lower()
                    or "ratio" in key.lower()
                    or "factor" in key.lower()
                ):
                    ratio_metrics.append((key, value))

            output_lines.append("Trade Metrics:")
            output_lines.append("-" * 40)
            for key, value in trade_metrics:
                output_lines.append(f"  {key:30} : {value}")

            output_lines.append("\nPnL Metrics:")
            output_lines.append("-" * 40)
            for key, value in pnl_metrics:
                if isinstance(value, (int, float)):
                    value = (
                        f"${value:.2f}"
                        if abs(value) < 1000000
                        else f"${value / 1000000:.2f}M"
                    )
                output_lines.append(f"  {key:30} : {value}")

            output_lines.append("\nRatio Metrics:")
            output_lines.append("-" * 40)
            for key, value in ratio_metrics:
                if isinstance(value, float):
                    value = f"{value:.3f}"
                output_lines.append(f"  {key:30} : {value}")

    return "\n".join(output_lines)


def format_rich_output(results: Dict[str, Any], report_type: ReportType) -> str:
    """Format results using rich formatting."""
    console = Console()

    with console.capture() as capture:
        if report_type == ReportType.SUMMARY:
            console.print(
                Panel.fit(
                    "[bold cyan]QuantCoach Trading Analysis[/bold cyan]",
                    border_style="cyan",
                )
            )

            if "performance" in results and "metrics" in results["performance"]:
                metrics = results["performance"]["metrics"]

                # Key metrics table
                table = Table(
                    title="Key Performance Metrics",
                    show_header=True,
                    header_style="bold magenta",
                )
                table.add_column("Metric", style="cyan", width=20)
                table.add_column("Value", style="green", justify="right")
                table.add_column("Status", style="yellow", width=15)

                key_metrics = [
                    ("Total Trades", metrics.get("total_trades", 0), ""),
                    (
                        "Win Rate",
                        f"{metrics.get('win_rate', 0):.1f}%",
                        "✅" if metrics.get("win_rate", 0) > 50 else "⚠️",
                    ),
                    (
                        "Total PnL",
                        f"${metrics.get('total_pnl', 0):.2f}",
                        "📈" if metrics.get("total_pnl", 0) > 0 else "📉",
                    ),
                    ("Avg PnL", f"${metrics.get('avg_pnl', 0):.2f}", ""),
                    (
                        "Profit Factor",
                        f"{metrics.get('profit_factor', 0):.2f}",
                        "✅" if metrics.get("profit_factor", 0) > 1.5 else "⚠️",
                    ),
                ]

                for name, value, status in key_metrics:
                    table.add_row(name, value, status)

                console.print(table)

        elif report_type == ReportType.EXECUTIVE:
            console.print(
                Panel.fit(
                    "[bold green]Executive Summary[/bold green]", border_style="green"
                )
            )

            if "performance" in results and "metrics" in results["performance"]:
                metrics = results["performance"]["metrics"]

                # Calculate overall assessment
                win_rate = metrics.get("win_rate", 0)
                profit_factor = metrics.get("profit_factor", 0)
                total_pnl = metrics.get("total_pnl", 0)

                if win_rate > 60 and profit_factor > 2.0 and total_pnl > 0:
                    assessment = "[green]Excellent Performance[/green] 🏆"
                    recommendation = "Continue current strategy, consider scaling up"
                elif win_rate > 50 and profit_factor > 1.5 and total_pnl > 0:
                    assessment = "[green]Good Performance[/green] ✅"
                    recommendation = "Solid results, focus on consistency"
                elif profit_factor > 1.0:
                    assessment = "[yellow]Needs Improvement[/yellow] ⚠️"
                    recommendation = "Review losing trades, improve risk management"
                else:
                    assessment = "[red]Review Required[/red] 🔴"
                    recommendation = "Immediate strategy review recommended"

                console.print(f"Overall Assessment: {assessment}")
                console.print(f"Recommendation: {recommendation}")
                console.print("")

                # Quick stats
                console.print(
                    Panel(
                        f"[cyan]Win Rate:[/cyan] {win_rate:.1f}%\n"
                        f"[cyan]Profit Factor:[/cyan] {profit_factor:.2f}\n"
                        f"[cyan]Total PnL:[/cyan] ${total_pnl:.2f}\n"
                        f"[cyan]Total Trades:[/cyan] {metrics.get('total_trades', 0)}",
                        title="[bold]Quick Stats[/bold]",
                        border_style="blue",
                    )
                )

    return capture.get()


def format_markdown_output(results: Dict[str, Any], report_type: ReportType) -> str:
    """Format results as markdown."""
    output_lines = []

    if "performance" in results and "metrics" in results["performance"]:
        metrics = results["performance"]["metrics"]

        output_lines.append("# Trading Analysis Report")
        output_lines.append(f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
        output_lines.append("")

        if report_type == ReportType.SUMMARY:
            output_lines.append("## Summary")
            output_lines.append("")
            output_lines.append("| Metric | Value |")
            output_lines.append("|--------|-------|")

            key_metrics = [
                ("Total Trades", metrics.get("total_trades", "N/A")),
                ("Win Rate", f"{metrics.get('win_rate', 0):.1f}%"),
                ("Total PnL", f"${metrics.get('total_pnl', 0):.2f}"),
                ("Avg PnL", f"${metrics.get('avg_pnl', 0):.2f}"),
                ("Profit Factor", f"{metrics.get('profit_factor', 0):.2f}"),
            ]

            for name, value in key_metrics:
                output_lines.append(f"| {name} | {value} |")

        elif report_type == ReportType.DETAILED:
            output_lines.append("## Detailed Metrics")
            output_lines.append("")

            # Trade metrics
            output_lines.append("### Trade Statistics")
            output_lines.append("```")
            trade_keys = [
                k
                for k in metrics.keys()
                if "trade" in k.lower() or "count" in k.lower()
            ]
            for key in sorted(trade_keys):
                output_lines.append(f"{key:30}: {metrics[key]}")
            output_lines.append("```")
            output_lines.append("")

            # PnL metrics
            output_lines.append("### PnL Statistics")
            output_lines.append("```")
            pnl_keys = [
                k
                for k in metrics.keys()
                if "pnl" in k.lower() or "profit" in k.lower() or "loss" in k.lower()
            ]
            for key in sorted(pnl_keys):
                value = metrics[key]
                if isinstance(value, (int, float)):
                    value = (
                        f"${value:.2f}"
                        if abs(value) < 1000000
                        else f"${value / 1000000:.2f}M"
                    )
                output_lines.append(f"{key:30}: {value}")
            output_lines.append("```")

    return "\n".join(output_lines)


def format_html_output(results: Dict[str, Any], report_type: ReportType) -> str:
    """Format results as HTML."""
    html = []

    if "performance" in results and "metrics" in results["performance"]:
        metrics = results["performance"]["metrics"]

        html.append(
            """<!DOCTYPE html>
<html>
<head>
    <title>Trading Analysis Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .header { background: #2c3e50; color: white; padding: 20px; border-radius: 5px; }
        .metrics { margin: 20px 0; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #4CAF50; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
        .positive { color: green; font-weight: bold; }
        .negative { color: red; font-weight: bold; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Trading Analysis Report</h1>
        <p>Generated: """
            + datetime.now().strftime("%Y-%m-%d %H:%M")
            + """</p>
    </div>
    """
        )

        if report_type == ReportType.SUMMARY:
            html.append("""
    <div class="metrics">
        <h2>Summary Metrics</h2>
        <table>
            <tr>
                <th>Metric</th>
                <th>Value</th>
            </tr>""")

            key_metrics = [
                ("Total Trades", metrics.get("total_trades", "N/A")),
                ("Win Rate", f"{metrics.get('win_rate', 0):.1f}%"),
                ("Total PnL", f"${metrics.get('total_pnl', 0):.2f}"),
                ("Avg PnL", f"${metrics.get('avg_pnl', 0):.2f}"),
                ("Profit Factor", f"{metrics.get('profit_factor', 0):.2f}"),
            ]

            for name, value in key_metrics:
                html.append(f"""
            <tr>
                <td>{name}</td>
                <td>{value}</td>
            </tr>""")

            html.append("""
        </table>
    </div>""")

    html.append("""
</body>
</html>""")

    return "\n".join(html)


def save_report(
    results: Dict[str, Any],
    output_path: Path,
    format: OutputFormat,
    report_type: ReportType,
):
    """Save analysis report to file."""
    try:
        content = format_output(results, format, report_type)

        # Ensure directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)

        logger.info(f"Report saved to: {output_path}")

        # If saving CSV and we have pattern data
        if (
            format == OutputFormat.CSV
            and "patterns" in results
            and isinstance(results["patterns"], pd.DataFrame)
        ):
            pattern_path = output_path.with_stem(f"{output_path.stem}_patterns")
            results["patterns"].to_csv(pattern_path, index=False)
            logger.info(f"Pattern data saved to: {pattern_path}")

    except Exception as e:
        logger.error(f"Failed to save report: {e}")
        raise


def export_data(df: pd.DataFrame, output_path: Path, export_format: str):
    """Export processed data in specified format."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if export_format == "csv" or output_path.suffix.lower() == ".csv":
            df.to_csv(output_path, index=False)
        elif export_format == "json" or output_path.suffix.lower() == ".json":
            df.to_json(output_path, orient="records", date_format="iso", indent=2)
        elif export_format == "parquet" or output_path.suffix.lower() == ".parquet":
            df.to_parquet(output_path, index=False)
        elif export_format == "excel" or output_path.suffix.lower() in [
            ".xlsx",
            ".xls",
        ]:
            df.to_excel(output_path, index=False)
        else:
            # Default to CSV
            df.to_csv(output_path, index=False)

        logger.info(f"Data exported to: {output_path}")

    except Exception as e:
        logger.error(f"Failed to export data: {e}")
        raise


def create_analysis_pipeline(
    journal_path: Path, args
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Create and run the analysis pipeline."""
    console = Console()

    try:
        # Step 1: Parse journal
        console.print(f"[cyan]Parsing journal: {journal_path}[/cyan]")
        df = parse_journal(str(journal_path))
        console.print(f"[green]✓ Loaded {len(df)} trades[/green]")

        # Step 2: Process data
        console.print("[cyan]Processing data...[/cyan]")
        df = process_data(df)
        console.print("[green]✓ Data processed[/green]")

        # Step 3: Run analysis
        console.print("[cyan]Running analysis...[/cyan]")
        mode = AnalysisMode(args.mode)
        results = analyze_with_progress(df, mode)
        console.print("[green]✓ Analysis complete[/green]")

        return df, results

    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise


def main(argv=None):
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="QuantCoach Advanced CLI - Comprehensive Trading Journal Analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                               # Interactive mode
  %(prog)s trades.csv                    # Analyze specific file
  %(prog)s --mode comprehensive          # Run comprehensive analysis
  %(prog)s --format json --output report.json  # Export JSON report
  %(prog)s --benchmark professional      # Compare against professional benchmark
  
Available Analysis Modes:
  quick        - Basic performance metrics (fastest)
  standard     - Performance + pattern detection (default)
  comprehensive- Full analysis with risk & psychology
  advanced     - All analyses + strategy advice & benchmarks
        """,
    )

    # Input options
    input_group = parser.add_argument_group("Input Options")
    input_group.add_argument(
        "journal",
        nargs="?",
        default=None,
        help="Path to trading journal file (.csv, .xlsx, .xls). "
        "If not provided, interactive selection will be offered.",
    )
    input_group.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Force interactive mode for journal selection",
    )

    # Analysis options
    analysis_group = parser.add_argument_group("Analysis Options")
    analysis_group.add_argument(
        "--mode",
        "-m",
        choices=["quick", "standard", "comprehensive", "advanced"],
        default="standard",
        help="Analysis mode (default: standard)",
    )
    analysis_group.add_argument(
        "--benchmark",
        choices=[
            "retail_trader",
            "professional",
            "day_trader",
            "swing_trader",
            "forex_trader",
        ],
        default=None,
        help="Benchmark to compare against",
    )
    analysis_group.add_argument(
        "--show-patterns", action="store_true", help="Display detected pattern summary"
    )
    analysis_group.add_argument(
        "--show-risk", action="store_true", help="Display risk analysis summary"
    )
    analysis_group.add_argument(
        "--show-psychology",
        action="store_true",
        help="Display psychology analysis summary",
    )

    # Output options
    output_group = parser.add_argument_group("Output Options")
    output_group.add_argument(
        "--output",
        "-o",
        dest="output",
        default=None,
        help="Path to save analysis report",
    )
    output_group.add_argument(
        "--format",
        choices=["table", "json", "csv", "html", "markdown", "rich"],
        default="rich",
        help="Output format (default: rich)",
    )
    output_group.add_argument(
        "--report-type",
        choices=["summary", "detailed", "executive", "technical"],
        default="summary",
        help="Report detail level (default: summary)",
    )
    output_group.add_argument(
        "--export-data",
        metavar="PATH",
        help="Export processed data to file (CSV, JSON, Parquet, Excel)",
    )
    output_group.add_argument(
        "--export-format",
        choices=["csv", "json", "parquet", "excel"],
        default="csv",
        help="Format for exported data (default: csv)",
    )

    # System options
    system_group = parser.add_argument_group("System Options")
    system_group.add_argument(
        "--verbose", "-v", action="store_true", help="Enable verbose logging"
    )
    system_group.add_argument(
        "--quiet", "-q", action="store_true", help="Suppress non-essential output"
    )
    system_group.add_argument("--log-file", help="Log file path")
    system_group.add_argument(
        "--version", action="version", version="QuantCoach CLI v2.0.0"
    )

    args = parser.parse_args(argv)

    # Setup logging
    setup_logging(args.verbose, args.log_file)

    console = Console()

    # Print header
    if not args.quiet:
        console.print(
            Panel.fit(
                "[bold cyan]QuantCoach Trading Analysis Platform[/bold cyan]\n"
                "[dim]Advanced Trading Journal Analysis CLI[/dim]",
                border_style="cyan",
            )
        )

    # Find or select journal file
    journal_path = None
    if args.journal:
        journal_path = Path(args.journal).expanduser()
        if not journal_path.exists():
            console.print(f"[red]Journal file not found: {journal_path}[/red]")
            journal_path = None

    if not journal_path or args.interactive:
        if not args.quiet:
            console.print("[cyan]Searching for journal files...[/cyan]")
        journal_files = find_journal_files()

        if not journal_files:
            console.print("[red]No journal files found.[/red]")
            console.print(
                "\n[yellow]Please specify a file path or place your journal file in one of:[/yellow]"
            )
            console.print("  • data/ folder in project")
            console.print("  • Documents/Trading/ folder")
            console.print("  • Current working directory")
            sys.exit(1)

        journal_path = select_journal_interactive(journal_files, console)
        if not journal_path:
            console.print("[yellow]No journal file selected. Exiting.[/yellow]")
            sys.exit(0)

    # Run analysis pipeline
    try:
        df, results = create_analysis_pipeline(journal_path, args)

        # Display results
        if not args.quiet:
            format_enum = OutputFormat(args.format)
            report_enum = ReportType(args.report_type)
            output_text = format_output(results, format_enum, report_enum)

            if args.format == "rich":
                console.print(output_text)
            else:
                print(output_text)

            # Show additional sections if requested
            if args.show_patterns and "patterns" in results:
                console.print("\n[bold cyan]=== Pattern Summary ===[/bold cyan]")
                if (
                    isinstance(results["patterns"], pd.DataFrame)
                    and not results["patterns"].empty
                ):
                    table = Table(show_header=True, header_style="bold magenta")
                    for col in results["patterns"].columns:
                        table.add_column(col)
                    for _, row in results["patterns"].head(10).iterrows():
                        table.add_row(*[str(v) for v in row])
                    console.print(table)
                    if len(results["patterns"]) > 10:
                        console.print(
                            f"[dim]... and {len(results['patterns']) - 10} more patterns[/dim]"
                        )
                else:
                    console.print("[dim]No significant patterns detected[/dim]")

            if args.show_risk and "risk" in results:
                console.print("\n[bold red]=== Risk Analysis ===[/bold red]")
                if isinstance(results["risk"], dict):
                    for key, value in results["risk"].items():
                        if isinstance(value, (int, float)):
                            console.print(f"[cyan]{key}:[/cyan] {value}")

            if args.show_psychology and "psychology" in results:
                console.print("\n[bold blue]=== Psychology Insights ===[/bold blue]")
                if (
                    isinstance(results["psychology"], dict)
                    and "actionable_insights" in results["psychology"]
                ):
                    for insight in results["psychology"]["actionable_insights"][:3]:
                        console.print(f"• {insight}")

        # Save report if requested
        if args.output:
            output_path = Path(args.output).expanduser()
            format_enum = OutputFormat(args.format)
            report_enum = ReportType(args.report_type)
            save_report(results, output_path, format_enum, report_enum)

        # Export data if requested
        if args.export_data:
            export_path = Path(args.export_data).expanduser()
            export_data(df, export_path, args.export_format)

        if not args.quiet:
            console.print(
                f"\n[green]Analysis complete![/green] [dim]({len(df)} trades processed)[/dim]"
            )

    except KeyboardInterrupt:
        console.print("\n[yellow]Analysis interrupted by user.[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        if args.verbose:
            import traceback

            console.print(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    # Check for rich dependency
    try:
        from rich.console import Console
        from rich.table import Table
        from rich.progress import Progress
        from rich.panel import Panel

        RICH_AVAILABLE = True
    except ImportError:
        print(
            "Warning: 'rich' package not installed. Some formatting features will be limited."
        )
        print("Install with: pip install rich")
        RICH_AVAILABLE = False

    main()
