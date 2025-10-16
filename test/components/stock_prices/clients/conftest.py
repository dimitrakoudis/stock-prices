from collections.abc import AsyncGenerator

import httpx
import pytest_asyncio
from stock_prices.clients.yahoo_finance_client import YahooFinanceClient

TEST_YAHOO_FINANCE_BASE_URL = "http://localhost/yahoo/finance"


@pytest_asyncio.fixture
async def yahoo_finance_client() -> AsyncGenerator[YahooFinanceClient]:
    async with httpx.AsyncClient(base_url=TEST_YAHOO_FINANCE_BASE_URL) as http:
        yield YahooFinanceClient(http)
