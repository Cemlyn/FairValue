import pytest
from typing import get_type_hints, Union, Literal, Dict, Any

from fairvalue import Stock
from fairvalue.models.financials import ForecastTickerFinancials, TickerFinancials
from fairvalue._exceptions import FairValueException


def test_stock_invalid_initialization_no_ticker():
    """
    Test that the user-defined financials input method works
    where the user inputs all financials information.
    """
    with pytest.raises(
        FairValueException,
        match="ticker_id must be provided",
    ):

        historical_finances = {
            "operating_cashflows": [10],
            "capital_expenditures": [1],
            "year_end_dates": ["2020-01-01"],
            "free_cashflows": [-3],
            "shares_outstanding": [100],
        }

        Stock(
            exchange=["NASDAQ"],
            cik="123ABC",
            latest_shares_outstanding=3200,
            entity_name="test corp",
            historical_financials=historical_finances,
        )


def test_stock_invalid_initialization_no_financials():
    """
    Test that the user-defined financials input method works
    where the user inputs all financials information.
    """
    with pytest.raises(
        FairValueException,
        match="latest_shares_outstanding or historical_financials cannot both be None",
    ):

        Stock(
            ticker_id="test",
            exchange=["NASDAQ"],
            cik="123ABC",
            entity_name="test corp",
        )


# =============================================================================
# Test type hints
# =============================================================================


def test_stock_init_type_hints():
    """Test that the Stock class __init__ method has correct type hints."""
    hints = get_type_hints(Stock.__init__)

    assert hints["ticker_id"] == Union[str, None], "ticker_id should be str or None"
    assert (
        hints["exchange"] == Union[Literal["NYSE", "CBOE", "NASDAQ"], None]
    ), "exchange should be a Literal or None"
    assert hints["cik"] == Union[str, None], "cik should be str or None"
    assert (
        hints["latest_shares_outstanding"] == Union[int, None]
    ), "latest_shares_outstanding should be int or None"
    assert hints["entity_name"] == Union[str, None], "entity_name should be str or None"
    assert (
        hints["historical_financials"] == Union[TickerFinancials, Dict[str, Any], None]
    ), "historical_financials should be TickerFinancials, a dict or None"


def test_stock_predict_fairvalue_type_hints():
    """Test that predict_fairvalue has correct type hints."""
    hints = get_type_hints(Stock.predict_fairvalue)

    assert hints["growth_rate"] == float, "growth_rate should be float"
    assert (
        hints["terminal_growth_rate"] == float
    ), "terminal_growth_rate should be float"
    assert hints["discounting_rate"] == float, "discounting_rate should be float"
    assert hints["number_of_years"] == int, "number_of_years should be int"
    assert hints["historical_features"] == bool, "historical_features should be bool"
    assert (
        hints["forecast_financials"] == Union[ForecastTickerFinancials, None]
    ), "forecast_financials should be ForecastTickerFinancials or None"
    assert (
        hints["forecast_date"] == Union[str, None]
    ), "forecast_date should be str or None"
    assert hints["use_historic_shares"] == bool, "use_historic_shares should be bool"
    assert hints["return"] == Dict[str, Any], "Return type should be dict"


# =============================================================================
# Test valuation
# =============================================================================


@pytest.mark.parametrize("number_of_years", [1, 2, 10])
def test_predict_fairvalue_flat_perpetuity(number_of_years):
    """
    A flat cashflow of 100 discounted at 10% with no growth is a perpetuity worth
    100 / 0.1 = 1000, regardless of the forecast horizon. Guards against cashflows
    being discounted more than once.
    """
    stock = Stock(
        ticker_id="TEST",
        latest_shares_outstanding=10,
        historical_financials={
            "year_end_dates": ["2020-12-31"],
            "free_cashflows": [100.0],
            "shares_outstanding": [10],
        },
    )

    result = stock.predict_fairvalue(
        growth_rate=0.0,
        terminal_growth_rate=0.0,
        discounting_rate=0.1,
        number_of_years=number_of_years,
        forecast_date="2021-06-01",
    )

    assert result["company_value"] == pytest.approx(1000.0)
    assert result["intrinsic_value"] == pytest.approx(100.0)


def _stock_with_missing_capex(capital_expenditures):
    return Stock(
        ticker_id="TEST",
        historical_financials={
            "year_end_dates": [
                "2017-12-31",
                "2018-12-31",
                "2019-12-31",
                "2020-12-31",
            ],
            "operating_cashflows": [100.0, 110.0, 120.0, 130.0],
            "capital_expenditures": capital_expenditures,
            "shares_outstanding": [10, 10, 10, 10],
        },
    )


def test_predict_fairvalue_latest_fcf_missing():
    """
    The latest year's capex is missing, so the valuation can't be made rather
    than treating the capex as zero.
    """
    stock = _stock_with_missing_capex([10.0, 10.0, 10.0, None])

    with pytest.raises(FairValueException, match="Free cashflow is unknown"):
        stock.predict_fairvalue(forecast_date="2021-06-01")


def test_predict_fairvalue_earlier_fcf_missing():
    """
    A gap in earlier years doesn't block the valuation, but historical features
    based on the full series are skipped.
    """
    stock = _stock_with_missing_capex([10.0, None, 10.0, 10.0])

    result = stock.predict_fairvalue(
        discounting_rate=0.1, forecast_date="2021-06-01", historical_features=True
    )

    assert result["starting_fcf"] == pytest.approx(120.0)
    assert "fcf_autocorrelation" not in result
