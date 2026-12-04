# FairValue

![Test Status](https://github.com/Cemlyn/FairValue/actions/workflows/test.yml/badge.svg)
[![Quality gate status](https://sonarcloud.io/api/project_badges/measure?project=Cemlyn_FairValue&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=Cemlyn_FairValue)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=Cemlyn_FairValue&metric=coverage)](https://sonarcloud.io/summary/new_code?id=Cemlyn_FairValue)
[![Maintainability Rating](https://sonarcloud.io/api/project_badges/measure?project=Cemlyn_FairValue&metric=sqale_rating)](https://sonarcloud.io/summary/new_code?id=Cemlyn_FairValue)

[![Python Version](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/downloads/release/python-312/)
[![code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Status: Alpha](https://img.shields.io/badge/status-alpha-orange.svg)](https://www.example.com)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

A Python library for company valuations using Discounted Cash Flow (DCF) analysis.

FairValue does the valuation only. You supply a company's annual financials, and FairValue
projects its free cashflows and discounts them to a fair value per share. It doesn't fetch or
parse filings: getting correct financials is the job of whatever produces them.

## Features

- DCF valuation from annual free cashflows, or from operating cashflow and capital expenditure
- Validated inputs through Pydantic models
- Missing values are kept as missing, never guessed
- Historical features such as free cashflow growth and stability

## Quick Start

```python
from fairvalue import Stock

financials = {
    "year_end_dates": ["2025-01-01"],
    "free_cashflows": [108807000000],
    "shares_outstanding": [15115823000],
}

stock = Stock(ticker_id="AAPL", historical_financials=financials)
valuation = stock.predict_fairvalue(
    growth_rate=0.02,
    number_of_years=10,
    discounting_rate=0.04,
)
```

**Output** (with `forecast_date="2025-02-20"`):
```
{
    "ticker_id": "AAPL",
    "exchange": None,
    "cik": None,
    "entity_name": None,
    "forecast_date": "2025-02-20",
    "forecast_horizon": 10,
    "shares_outstanding": 15115823000,
    "starting_fcf": 110983140000.0,
    "present_value_fcf": 979376533630.56,
    "present_value_terminal": 2240088463906.59,
    "company_value": 3219464997537.15,
    "intrinsic_value": 212.99
}
```

### Supplying Financials

`historical_financials` is a `TickerFinancials`, or a dict of its fields. Each list holds one value
per fiscal year, oldest first.

| Field | Required | Notes |
|---|---|---|
| `year_end_dates` | yes | `YYYY-MM-DD`, at most one per year |
| `shares_outstanding` | yes | non-negative integers |
| `free_cashflows` | if operating cashflows and capex aren't given | `None` where unknown |
| `operating_cashflows` | with `capital_expenditures`, if free cashflows aren't given | |
| `capital_expenditures` | with `operating_cashflows`, if free cashflows aren't given | non-negative, `None` where unknown |
| `capital_expenditure_sources` | no | where each capex value came from. Kept for reference, not used in the valuation |

```python
from fairvalue import Stock, TickerFinancials

financials = TickerFinancials(
    year_end_dates=["2023-12-31", "2024-12-31"],
    operating_cashflows=[110.0, 120.0],
    capital_expenditures=[10.0, 12.0],
    shares_outstanding=[100, 100],
)

stock = Stock(ticker_id="TEST", exchange="NASDAQ", historical_financials=financials)
```

### What FairValue Checks

FairValue takes the meaning of your numbers on trust, so it can't tell whether a figure really is
a company's capex. It does check that they can be used:

- every list has the same length, and dates are valid with one per year;
- capex and shares outstanding aren't negative;
- free cashflow is `None` for any year missing operating cashflow or capex, rather than treating the
  gap as zero;
- a valuation raises `FairValueException` if the latest year's free cashflow is unknown;
- historical features are skipped if any year's free cashflow is unknown or years are missing.

Correcting data, such as sign errors or restated figures, belongs before FairValue.

## Methodology

### Data Validation
- Robust data validation using Pydantic models
- Automated validation of the financial data inputs

### DCF Calculation
- Based on free cash flow projections
- Uses [Gordon Growth Model](https://www.investopedia.com/ask/answers/032415/what-are-advantages-and-disadvantages-gordon-growth-model.asp) for terminal value. Exit multiple terminal value to be added as an option.
- Does not include debt, assets, or liabilities in calculation. (tbd - will be added in future)

### Key Parameters
- `growth_rate`: Expected annual growth rate of free cash flows
- `number_of_years`: Forecast horizon
- `discounting_rate`: Rate used to discount future cash flows

## Limitations

- Focuses solely on free cash flows
- Excludes balance sheet items
- Does not consider market conditions or company-specific risks

## 🚀 Roadmap & Planned Improvements

### Near Term
- Balance sheet integration for more comprehensive valuations
- Terminal value calculation using exit multiples

### Medium Term
- Automated growth rate suggestions based on historical data

## License

Apache 2.0 - See [LICENSE](LICENSE) for details.

## ⚠️ Disclaimer

This software is for educational and research purposes only. It should not be construed as financial advice or a recommendation to buy, sell, or hold any investment or security.

- **No Investment Advice**: The calculations and outputs provided by this tool are based on historical data and assumptions that may not reflect future performance.
- **Not Financial Advice**: Always conduct your own due diligence and consult with qualified financial advisors before making investment decisions.
- **Limited Scope**: The DCF valuation method used here:
  - Does not account for all factors that influence stock prices
  - Uses simplifying assumptions about growth rates and discount rates
  - Does not consider market sentiment, economic conditions, or company-specific risks
- **No Warranty**: This software is provided "as is" without warranty of any kind, either express or implied.

By using this software, you acknowledge and accept these limitations and risks.
