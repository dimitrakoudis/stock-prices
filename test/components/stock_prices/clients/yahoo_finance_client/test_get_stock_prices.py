import httpx
import pytest
from pytest_httpx import HTTPXMock
from stock_prices.clients.yahoo_finance_client import YahooFinanceClient

from test.components.stock_prices.clients.conftest import (
    TEST_YAHOO_FINANCE_BASE_URL,
)


@pytest.mark.asyncio
async def test_success_200(
    httpx_mock: HTTPXMock,
    yahoo_finance_client: YahooFinanceClient,
):
    httpx_mock.add_response(
        method="GET",
        url=f"{TEST_YAHOO_FINANCE_BASE_URL}/chart/AAPL?range=4h&interval=1h",
        status_code=200,
        json={
            "chart": {
                "result": [
                    {
                        "timestamp": [
                            1760549400,
                            1760553000,
                            1760556600,
                            1760621400,
                            1760622522,
                        ],
                        "indicators": {
                            "quote": [
                                {
                                    "low": [
                                        248.0500030517578,
                                        249.47999572753906,
                                        248.1699981689453,
                                        246.17999267578125,
                                        248.00999450683594,
                                    ],
                                    "close": [
                                        249.64700317382812,
                                        249.9199981689453,
                                        249.42999267578125,
                                        247.86300659179688,
                                        248.00999450683594,
                                    ],
                                    "open": [
                                        248.10499572753906,
                                        249.64999389648438,
                                        249.92999267578125,
                                        248.27000427246094,
                                        248.00999450683594,
                                    ],
                                    "high": [
                                        249.8000030517578,
                                        250.10000610351562,
                                        250.07000732421875,
                                        248.3800048828125,
                                        248.00999450683594,
                                    ],
                                    "volume": [
                                        0,
                                        2139459,
                                        4229173,
                                        5202681,
                                        0,
                                    ],
                                }
                            ]
                        },
                    }
                ],
            }
        },
    )

    stock_prices = await yahoo_finance_client.get_stock_prices(
        stock="AAPL", chart_range="4h", interval="1h"
    )
    assert len(stock_prices) == 5


@pytest.mark.asyncio
async def test_error_500(
    httpx_mock: HTTPXMock,
    yahoo_finance_client: YahooFinanceClient,
):
    httpx_mock.add_response(
        method="GET",
        url=f"{TEST_YAHOO_FINANCE_BASE_URL}/chart/AAPL?range=4h&interval=1h",
        status_code=500,
        text="Internal Server Error",
    )

    with pytest.raises(httpx.HTTPError, match="Internal Server Error"):
        await yahoo_finance_client.get_stock_prices(
            stock="AAPL", chart_range="4h", interval="1h"
        )
