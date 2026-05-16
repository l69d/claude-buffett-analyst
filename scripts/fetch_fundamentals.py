#!/usr/bin/env python3
"""Fetch fundamentals for Buffett-style stock analysis.

Usage:
    python3 fetch_fundamentals.py "<company name or ticker>"

Output: a single JSON object on stdout. On error, prints {"error": "..."} and
exits non-zero.
"""

import json
import sys
import warnings
from datetime import datetime

warnings.filterwarnings("ignore")

try:
    import yfinance as yf
    import pandas as pd
except ImportError as e:
    print(json.dumps({"error": f"Missing dependency: {e}. "
                               "Run: ~/anaconda3/bin/pip install yfinance"}))
    sys.exit(1)


# ---------- ticker resolution ----------

def resolve_ticker(query: str):
    """Return (ticker_symbol, yf.Ticker) or (None, None)."""
    s = query.strip()
    if not s:
        return None, None

    candidates = []
    if "." in s:
        candidates.append(s.upper())
    else:
        u = s.upper().replace(" ", "")
        candidates.extend([u, f"{u}.NS", f"{u}.BO"])

    # Yahoo search by name
    try:
        from yfinance import Search
        search = Search(s, max_results=5)
        quotes = getattr(search, "quotes", None) or []
        for r in quotes:
            sym = r.get("symbol")
            if sym and sym not in candidates:
                candidates.append(sym)
    except Exception:
        pass

    for ticker in candidates:
        try:
            t = yf.Ticker(ticker)
            info = t.info or {}
            price = info.get("currentPrice") or info.get("regularMarketPrice")
            name = info.get("longName") or info.get("shortName")
            if price and name:
                return ticker, t
        except Exception:
            continue
    return None, None


# ---------- helpers ----------

def _series_from_index(df, key):
    """Pull a row from a yfinance financials dataframe as a Series, else None."""
    if df is None or getattr(df, "empty", True):
        return None
    if key in df.index:
        return df.loc[key]
    return None


def _first_series(df, *keys):
    """Return the first row whose key is present in df, as a Series, else None.
    Avoids `Series or Series` (which raises on ambiguous truth value)."""
    for k in keys:
        s = _series_from_index(df, k)
        if s is not None:
            return s
    return None


def _df_to_dict(df, max_periods=10):
    """Serialize a financial-statement dataframe to dict-of-dicts (col -> row -> val)."""
    if df is None or getattr(df, "empty", True):
        return {}
    df = df.iloc[:, :max_periods]
    out = {}
    for col in df.columns:
        col_str = col.strftime("%Y-%m-%d") if hasattr(col, "strftime") else str(col)
        out[col_str] = {}
        for idx in df.index:
            val = df.loc[idx, col]
            try:
                if pd.isna(val):
                    out[col_str][str(idx)] = None
                else:
                    out[col_str][str(idx)] = float(val)
            except Exception:
                out[col_str][str(idx)] = None
    return out


def _cagr(series, max_years=5):
    """CAGR over up to max_years, expressed as percent. Series most-recent-first."""
    if series is None:
        return None
    s = series.dropna()
    if len(s) < 2:
        return None
    latest = s.iloc[0]
    end_idx = min(max_years - 1, len(s) - 1)
    oldest = s.iloc[end_idx]
    years = end_idx
    if years <= 0 or latest is None or oldest is None:
        return None
    try:
        if oldest <= 0 or latest <= 0:
            return None
        return ((latest / oldest) ** (1.0 / years) - 1.0) * 100.0
    except Exception:
        return None


def _series_to_year_dict(series):
    if series is None:
        return {}
    out = {}
    for idx, val in series.dropna().items():
        key = idx.strftime("%Y") if hasattr(idx, "strftime") else str(idx)
        try:
            out[key] = float(val)
        except Exception:
            continue
    return out


def _pct(x):
    """yfinance gives ratios as fractions (e.g. 0.18 = 18%). Convert to percent."""
    if x is None:
        return None
    try:
        return float(x) * 100.0
    except Exception:
        return None


# ---------- main builder ----------

def build_metrics(ticker_sym, t):
    info = t.info or {}

    try:
        fin = t.financials
    except Exception:
        fin = None
    try:
        bs = t.balance_sheet
    except Exception:
        bs = None
    try:
        cf = t.cashflow
    except Exception:
        cf = None

    revenue = _series_from_index(fin, "Total Revenue")
    net_income = _series_from_index(fin, "Net Income")

    fcf = _first_series(cf, "Free Cash Flow")
    if fcf is None:
        ocf = _first_series(cf, "Operating Cash Flow", "Total Cash From Operating Activities")
        capex = _first_series(cf, "Capital Expenditure", "Capital Expenditures")
        if ocf is not None and capex is not None:
            try:
                fcf = (ocf + capex).dropna()  # capex usually negative
            except Exception:
                fcf = None

    equity = _first_series(bs, "Stockholders Equity", "Total Stockholder Equity", "Common Stock Equity")
    total_debt = _first_series(bs, "Total Debt", "Long Term Debt")

    roe_series = None
    if net_income is not None and equity is not None:
        try:
            roe_series = (net_income / equity * 100.0).dropna()
        except Exception:
            roe_series = None

    de_series = None
    if total_debt is not None and equity is not None:
        try:
            de_series = (total_debt / equity).dropna()
        except Exception:
            de_series = None

    # earnings consistency
    pos_years = total_years = 0
    if net_income is not None:
        for v in net_income.dropna():
            total_years += 1
            if v > 0:
                pos_years += 1

    market_cap = info.get("marketCap")
    fcf_latest = info.get("freeCashflow")
    fcf_yield = None
    if market_cap and fcf_latest:
        try:
            fcf_yield = float(fcf_latest) / float(market_cap) * 100.0
        except Exception:
            fcf_yield = None

    return {
        "fetched_at": datetime.now().isoformat(timespec="seconds"),
        "identity": {
            "ticker": ticker_sym,
            "longName": info.get("longName") or info.get("shortName"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),
            "country": info.get("country"),
            "website": info.get("website"),
            "business_summary": info.get("longBusinessSummary"),
            "currency": info.get("financialCurrency") or info.get("currency"),
        },
        "market": {
            "price": info.get("currentPrice") or info.get("regularMarketPrice"),
            "currency": info.get("currency"),
            "market_cap": market_cap,
            "enterprise_value": info.get("enterpriseValue"),
            "shares_outstanding": info.get("sharesOutstanding"),
            "float_shares": info.get("floatShares"),
            "52w_high": info.get("fiftyTwoWeekHigh"),
            "52w_low": info.get("fiftyTwoWeekLow"),
            "beta": info.get("beta"),
            "avg_volume": info.get("averageVolume"),
        },
        "valuation": {
            "pe_trailing": info.get("trailingPE"),
            "pe_forward": info.get("forwardPE"),
            "pb": info.get("priceToBook"),
            "ps": info.get("priceToSalesTrailing12Months"),
            "ev_ebitda": info.get("enterpriseToEbitda"),
            "ev_revenue": info.get("enterpriseToRevenue"),
            "peg": info.get("pegRatio"),
            "target_mean_price": info.get("targetMeanPrice"),
            "target_high_price": info.get("targetHighPrice"),
            "target_low_price": info.get("targetLowPrice"),
        },
        "profitability": {
            "roe_pct": _pct(info.get("returnOnEquity")),
            "roa_pct": _pct(info.get("returnOnAssets")),
            "profit_margin_pct": _pct(info.get("profitMargins")),
            "gross_margin_pct": _pct(info.get("grossMargins")),
            "operating_margin_pct": _pct(info.get("operatingMargins")),
            "ebitda_margin_pct": _pct(info.get("ebitdaMargins")),
        },
        "balance_sheet_health": {
            "total_cash": info.get("totalCash"),
            "total_debt": info.get("totalDebt"),
            "debt_to_equity": info.get("debtToEquity"),
            "current_ratio": info.get("currentRatio"),
            "quick_ratio": info.get("quickRatio"),
            "book_value_per_share": info.get("bookValue"),
        },
        "cashflow": {
            "free_cash_flow": fcf_latest,
            "operating_cash_flow": info.get("operatingCashflow"),
            "fcf_yield_pct": fcf_yield,
        },
        "growth": {
            "revenue_growth_pct": _pct(info.get("revenueGrowth")),
            "earnings_growth_pct": _pct(info.get("earningsGrowth")),
            "rev_cagr_5y_pct": _cagr(revenue, 5),
            "ni_cagr_5y_pct": _cagr(net_income, 5),
            "fcf_cagr_5y_pct": _cagr(fcf, 5),
        },
        "eps_dividends": {
            "trailing_eps": info.get("trailingEps"),
            "forward_eps": info.get("forwardEps"),
            "dividend_rate": info.get("dividendRate"),
            "dividend_yield_pct": (
                # Compute from rate/price to avoid yfinance version skew
                # (some versions return dividendYield as fraction, others as %)
                (float(info["dividendRate"]) / float(info["currentPrice"]) * 100.0)
                if info.get("dividendRate") and info.get("currentPrice")
                else None
            ),
            "payout_ratio_pct": _pct(info.get("payoutRatio")),
            "five_year_avg_dividend_yield_pct": info.get("fiveYearAvgDividendYield"),
        },
        "consistency": {
            "positive_earnings_years": pos_years,
            "total_years_recorded": total_years,
            "roe_history_pct": _series_to_year_dict(roe_series),
            "debt_to_equity_history": _series_to_year_dict(de_series),
            "fcf_history": _series_to_year_dict(fcf),
            "net_income_history": _series_to_year_dict(net_income),
            "revenue_history": _series_to_year_dict(revenue),
        },
        "statements": {
            "income_statement_annual": _df_to_dict(fin),
            "balance_sheet_annual": _df_to_dict(bs),
            "cashflow_annual": _df_to_dict(cf),
        },
        "analyst_view": {
            "recommendation": info.get("recommendationKey"),
            "recommendation_mean": info.get("recommendationMean"),
            "num_analysts": info.get("numberOfAnalystOpinions"),
        },
    }


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": 'Usage: fetch_fundamentals.py "<company name or ticker>"'}))
        sys.exit(2)

    query = " ".join(sys.argv[1:]).strip()
    ticker, t = resolve_ticker(query)
    if not ticker:
        print(json.dumps({"error": f"Could not resolve ticker for: {query}"}))
        sys.exit(3)

    metrics = build_metrics(ticker, t)
    print(json.dumps(metrics, default=str, indent=2))


if __name__ == "__main__":
    main()
