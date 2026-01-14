"""Stock analysis tools."""

import json
from typing import Any

from fagent.core.tools.base import Tool
from fagent.data.market.yahoo import YahooFinanceProvider


class GetStockPriceTool(Tool):
    """Tool to get current stock price."""

    def __init__(self) -> None:
        self._provider = YahooFinanceProvider()

    @property
    def name(self) -> str:
        return "get_stock_price"

    @property
    def description(self) -> str:
        return "Get the current price of a stock, including daily change and percent change."

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "The stock ticker symbol (e.g., AAPL, GOOGL, MSFT)",
                },
            },
            "required": ["symbol"],
        }

    def execute(self, symbol: str) -> str:
        result = self._provider.get_current_price(symbol)
        return json.dumps(result, indent=2)


class GetStockInfoTool(Tool):
    """Tool to get detailed stock information."""

    def __init__(self) -> None:
        self._provider = YahooFinanceProvider()

    @property
    def name(self) -> str:
        return "get_stock_info"

    @property
    def description(self) -> str:
        return (
            "Get detailed information about a stock including company name, sector, "
            "market cap, PE ratio, 52-week range, and business description."
        )

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "The stock ticker symbol (e.g., AAPL, GOOGL, MSFT)",
                },
            },
            "required": ["symbol"],
        }

    def execute(self, symbol: str) -> str:
        result = self._provider.get_stock_info(symbol)
        return json.dumps(result, indent=2)


class GetPriceHistoryTool(Tool):
    """Tool to get historical price data."""

    def __init__(self) -> None:
        self._provider = YahooFinanceProvider()

    @property
    def name(self) -> str:
        return "get_price_history"

    @property
    def description(self) -> str:
        return (
            "Get historical price data for a stock. Returns daily open, high, low, "
            "close prices and volume for the specified period."
        )

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "The stock ticker symbol (e.g., AAPL, GOOGL, MSFT)",
                },
                "period": {
                    "type": "string",
                    "description": "Time period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max",
                    "default": "1mo",
                },
            },
            "required": ["symbol"],
        }

    def execute(self, symbol: str, period: str = "1mo") -> str:
        result = self._provider.get_price_history(symbol, period)
        return json.dumps(result, indent=2)


class GetFinancialsTool(Tool):
    """Tool to get financial metrics."""

    def __init__(self) -> None:
        self._provider = YahooFinanceProvider()

    @property
    def name(self) -> str:
        return "get_financials"

    @property
    def description(self) -> str:
        return (
            "Get key financial metrics for a stock including revenue, profit margins, "
            "return on equity, debt ratios, and growth metrics."
        )

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "The stock ticker symbol (e.g., AAPL, GOOGL, MSFT)",
                },
            },
            "required": ["symbol"],
        }

    def execute(self, symbol: str) -> str:
        result = self._provider.get_financials(symbol)
        return json.dumps(result, indent=2)
