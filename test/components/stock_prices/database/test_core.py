from stock_prices.database.core import a


def test_sample():
    assert a() == "localhost"
