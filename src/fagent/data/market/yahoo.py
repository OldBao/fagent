"""Yahoo Finance data provider."""

from datetime import datetime
from typing import Any

import yfinance as yf


class YahooFinanceProvider:
    """Provider for fetching stock data from Yahoo Finance."""

    def get_stock_info(self, symbol: str) -> dict[str, Any]:
        """Get basic stock information.

        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL').

        Returns:
            Dict with stock info including name, sector, market cap, etc.
        """
        ticker = yf.Ticker(symbol)
        info = ticker.info

        return {
            "symbol": symbol.upper(),
            "name": info.get("longName", "N/A"),
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "market_cap": info.get("marketCap", 0),
            "pe_ratio": info.get("trailingPE", None),
            "forward_pe": info.get("forwardPE", None),
            "dividend_yield": info.get("dividendYield", None),
            "52_week_high": info.get("fiftyTwoWeekHigh", None),
            "52_week_low": info.get("fiftyTwoWeekLow", None),
            "avg_volume": info.get("averageVolume", 0),
            "description": info.get("longBusinessSummary", "N/A"),
        }

    def get_current_price(self, symbol: str) -> dict[str, Any]:
        """Get current stock price and daily change.

        Args:
            symbol: Stock ticker symbol.

        Returns:
            Dict with current price, change, and percent change.
        """
        ticker = yf.Ticker(symbol)
        info = ticker.info

        current = info.get("currentPrice") or info.get("regularMarketPrice", 0)
        previous = info.get("previousClose", 0)
        change = current - previous if current and previous else 0
        pct_change = (change / previous * 100) if previous else 0

        return {
            "symbol": symbol.upper(),
            "price": current,
            "change": round(change, 2),
            "percent_change": round(pct_change, 2),
            "currency": info.get("currency", "USD"),
            "timestamp": datetime.now().isoformat(),
        }

    def get_price_history(
        self,
        symbol: str,
        period: str = "1mo",
    ) -> list[dict[str, Any]]:
        """Get historical price data.

        Args:
            symbol: Stock ticker symbol.
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max).

        Returns:
            List of dicts with date, open, high, low, close, volume.
        """
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period)

        return [
            {
                "date": idx.strftime("%Y-%m-%d"),
                "open": round(row["Open"], 2),
                "high": round(row["High"], 2),
                "low": round(row["Low"], 2),
                "close": round(row["Close"], 2),
                "volume": int(row["Volume"]),
            }
            for idx, row in hist.iterrows()
        ]

    def get_financials(self, symbol: str) -> dict[str, Any]:
        """Get key financial metrics.

        Args:
            symbol: Stock ticker symbol.

        Returns:
            Dict with revenue, earnings, and other financial data.
        """
        ticker = yf.Ticker(symbol)
        info = ticker.info

        return {
            "symbol": symbol.upper(),
            "revenue": info.get("totalRevenue", 0),
            "gross_profit": info.get("grossProfits", 0),
            "net_income": info.get("netIncomeToCommon", 0),
            "ebitda": info.get("ebitda", 0),
            "profit_margin": info.get("profitMargins", None),
            "operating_margin": info.get("operatingMargins", None),
            "return_on_equity": info.get("returnOnEquity", None),
            "debt_to_equity": info.get("debtToEquity", None),
            "current_ratio": info.get("currentRatio", None),
            "book_value": info.get("bookValue", None),
            "earnings_growth": info.get("earningsGrowth", None),
            "revenue_growth": info.get("revenueGrowth", None),
        }
