"""Trading Journal AI - Backtest Simulator Module

Simple backtester for validating trading patterns against historical price data.
Uses yfinance to download free historical OHLC data.
"""

import logging
from typing import Dict, Any, Optional

import pandas as pd

logger = logging.getLogger(__name__)


def download_price_data(
    symbol: str, start_date: str, end_date: str
) -> Optional[pd.DataFrame]:
    """Download historical price data from yfinance.

    Args:
        symbol: Ticker or currency pair (e.g., AAPL, EURUSD)
        start_date: YYYY-MM-DD
        end_date: YYYY-MM-DD

    Returns:
        DataFrame with OHLCV data or None if download fails.
    """
    try:
        import yfinance as yf
    except ImportError:
        logger.error("yfinance not installed. Install with: pip install yfinance")
        return None

    try:
        # For forex pairs, yfinance expects a suffix (e.g., EURUSD=X)
        if len(symbol) == 6 and symbol.isupper():
            # Likely a currency pair
            ticker_str = f"{symbol}=X"
        else:
            ticker_str = symbol

        data = yf.download(ticker_str, start=start_date, end=end_date, progress=False)

        if data.empty:
            logger.warning(f"No data downloaded for {symbol}")
            return None

        return data

    except Exception as e:
        logger.error(f"Failed to download data for {symbol}: {e}")
        return None


def run_backtest(
    trades_df: pd.DataFrame,
    symbol: str,
    start_date: str,
    end_date: str,
    initial_capital: float = 10000.0,
    commission: float = 0.001,
) -> Dict[str, Any]:
    """Run a simple backtest of trades against historical price data.

    Args:
        trades_df: DataFrame with trades from journal (columns: date, entry_price, exit_price, quantity, side)
        symbol: Stock ticker or currency pair
        start_date: Backtest period start (YYYY-MM-DD)
        end_date: Backtest period end (YYYY-MM-DD)
        initial_capital: Starting account balance
        commission: Transaction cost per trade (0.001 = 0.1%)

    Returns:
        Dictionary with backtest results: equity curve, metrics, trade list.
    """
    # Download price data
    prices = download_price_data(symbol, start_date, end_date)

    if prices is None or prices.empty:
        return {
            "status": "failed",
            "error": f"Could not download price data for {symbol}",
            "symbol": symbol,
        }

    # Ensure price data has required columns
    prices = prices[["Open", "High", "Low", "Close"]].copy()
    prices.index = pd.to_datetime(prices.index)

    # Simulate trades
    equity = initial_capital
    equity_curve = [equity]
    dates_curve = [prices.index[0]]
    trade_results = []

    trades_df = trades_df.copy()
    trades_df["date"] = pd.to_datetime(trades_df.get("date"), errors="coerce")

    for _, trade in trades_df.iterrows():
        trade_date = trade.get("date")
        entry_price = trade.get("entry_price")
        exit_price = trade.get("exit_price")
        quantity = trade.get("quantity", 0)
        side = (trade.get("side") or "").lower()

        # Skip if missing required fields
        if pd.isna(entry_price) or pd.isna(exit_price) or quantity == 0:
            continue

        # Compute P&L based on side
        if side == "long":
            pnl = (exit_price - entry_price) * quantity
        elif side == "short":
            pnl = (entry_price - exit_price) * quantity
        else:
            pnl = 0

        # Deduct commission (entry + exit)
        commission_cost = (entry_price * quantity + exit_price * quantity) * commission
        net_pnl = pnl - commission_cost

        equity += net_pnl
        equity_curve.append(equity)
        dates_curve.append(trade_date)

        trade_results.append(
            {
                "date": trade_date,
                "side": side,
                "entry": entry_price,
                "exit": exit_price,
                "qty": quantity,
                "pnl": pnl,
                "commission": commission_cost,
                "net_pnl": net_pnl,
                "equity": equity,
            }
        )

    # Compute metrics
    equity_series = pd.Series(equity_curve, index=dates_curve)
    returns = equity_series.pct_change().dropna()

    total_return = (
        (equity - initial_capital) / initial_capital if initial_capital > 0 else 0
    )
    final_equity = equity

    # Drawdown
    running_max = equity_series.cummax()
    drawdown = (equity_series - running_max) / running_max
    max_drawdown = drawdown.min() if not drawdown.empty else 0

    # Sharpe (annualized, assuming 252 trading days)
    sharpe = None
    if not returns.empty and returns.std() > 0:
        sharpe = (returns.mean() / returns.std()) * (252**0.5)

    results = {
        "status": "success",
        "symbol": symbol,
        "initial_capital": initial_capital,
        "final_equity": final_equity,
        "total_return": total_return,
        "total_return_pct": f"{total_return:.2%}",
        "max_drawdown": max_drawdown,
        "sharpe_ratio": sharpe,
        "trades_simulated": len(trade_results),
        "equity_curve": equity_series.to_dict(),
        "trades": trade_results,
    }

    return results
