from datetime import UTC, datetime

import httpx
from stock_prices.log.core import get_logger
from stock_prices.service.models.stock_price import StockPrice

logger = get_logger("yahoo_finance_client")


class YahooFinanceClient:
    def __init__(self, http: httpx.AsyncClient) -> None:
        self._http = http
        self._http.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36"
                ),
                "Accept": "application/json",
            }
        )

    async def get_stock_prices(
        self, *, stock: str, chart_range: str, interval: str = "1h"
    ) -> list[StockPrice]:
        params = {"range": chart_range, "interval": interval}
        response = await self._http.get(f"/chart/{stock}", params=params)
        response.raise_for_status()

        response_json = response.json()
        result = response_json["chart"]["result"][0]
        timestamps = result["timestamp"]
        quote = result["indicators"]["quote"][0]

        stock_prices = []

        for price in zip(
            timestamps,
            quote["open"],
            quote["high"],
            quote["low"],
            quote["close"],
            quote["volume"],
            strict=False,
        ):
            stock_price = StockPrice(
                symbol=stock,
                dt=datetime.fromtimestamp(price[0], tz=UTC),
                open=price[1],
                high=price[2],
                low=price[3],
                close=price[4],
                volume=price[5],
            )
            stock_prices.append(stock_price)
        return stock_prices
