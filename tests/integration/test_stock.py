import pytest

from fairvalue import Stock
from fairvalue.models.financials import ForecastTickerFinancials, TickerFinancials


# =============================================================================
# User-Defined Financials Tests
# =============================================================================


def test_stock_initialization_with_user_financials():
    """
    Test that the user-defined financials input method works
    where the user inputs all financials information.
    """
    historical_finances = {
        "operating_cashflows": [10],
        "capital_expenditures": [1],
        "year_end_dates": ["2020-01-01"],
        "free_cashflows": [-3],
        "shares_outstanding": [100],
    }

    stock = Stock(
        ticker_id="TEST",
        exchange=["NASDAQ"],
        cik="123ABC",
        latest_shares_outstanding=3200,
        entity_name="test corp",
        historical_financials=historical_finances,
    )

    assert stock.ticker_id == "TEST"
    assert stock.cik == "123ABC"
    assert stock.financials.capital_expenditures == [1]
    assert stock.financials.shares_outstanding == [100]
    assert stock.financials.year_end_dates == ["2020-01-01"]
    assert stock.financials.operating_cashflows == [10]
    assert stock.financials.free_cashflows == [-3]


def test_stock_initialization_with_ticker_financials():
    """
    A TickerFinancials can be passed directly, e.g. one built by a data project,
    and is used as given.
    """
    financials = TickerFinancials(
        year_end_dates=["2020-12-31", "2021-12-31"],
        operating_cashflows=[10.0, 12.0],
        capital_expenditures=[1.0, None],
        capital_expenditure_sources=["PaymentsToAcquirePropertyPlantAndEquipment", None],
        shares_outstanding=[100, 100],
    )

    stock = Stock(ticker_id="TEST", historical_financials=financials)

    assert stock.financials is financials
    assert stock.financials.free_cashflows == [9.0, None]
    assert stock.latest_shares_outstanding == 100


def test_stock_initialization_with_user_financials_fcf_only():
    """
    Test that the user-defined financials input method works
    where the user inputs provides free cashflows only
    """
    historical_finances = {
        "year_end_dates": ["2020-01-01"],
        "free_cashflows": [-3],
        "shares_outstanding": [100],
    }

    stock = Stock(
        ticker_id="TEST",
        exchange=["NASDAQ"],
        cik="123ABC",
        latest_shares_outstanding=3200,
        entity_name="test corp",
        historical_financials=historical_finances,
    )

    assert stock.ticker_id == "TEST"
    assert stock.cik == "123ABC"
    assert stock.financials.shares_outstanding == [100]
    assert stock.financials.year_end_dates == ["2020-01-01"]
    assert stock.financials.free_cashflows == [-3]


def test_stock_initialization_with_user_financials_no_fcf():
    """
    Test that the user-defined financials input method works
    where the user inputs provides free cashflows only
    """
    historical_finances = {
        "operating_cashflows": [10, 12],
        "capital_expenditures": [1, 2],
        "year_end_dates": ["2020-01-01", "2021-01-01"],
        "shares_outstanding": [100, 100],
    }

    stock = Stock(
        ticker_id="TEST",
        exchange=["NASDAQ"],
        cik="123ABC",
        latest_shares_outstanding=3200,
        entity_name="test corp",
        historical_financials=historical_finances,
    )

    assert stock.ticker_id == "TEST"
    assert stock.cik == "123ABC"
    assert stock.financials.capital_expenditures == [1, 2]
    assert stock.financials.shares_outstanding == [100, 100]
    assert stock.financials.year_end_dates == ["2020-01-01", "2021-01-01"]
    assert stock.financials.operating_cashflows == [10, 12]
    assert stock.financials.free_cashflows == [9, 10]


def test_stock_initialization_with_no_financials_but_forecast():
    """
    Test that the user-defined financials input method works
    where the user inputs provides free cashflows only
    """

    stock = Stock(
        ticker_id="TEST",
        exchange=["NASDAQ"],
        cik="123ABC",
        latest_shares_outstanding=3200,
        entity_name="test corp",
    )

    assert stock.ticker_id == "TEST"
    assert stock.cik == "123ABC"

    forecast_financials = ForecastTickerFinancials(
        year_end_dates=["2025-01-01", "2026-01-01"],
        free_cashflows=[1000, 1000],
        discount_rates=[0.04, 0.04],
        terminal_growth=0.02,
        shares_outstanding=1000,
    )

    stock.predict_fairvalue(
        growth_rate=0.02,
        terminal_growth_rate=0.01,
        discounting_rate=0.04,
        number_of_years=10,
        forecast_financials=forecast_financials,
    )
