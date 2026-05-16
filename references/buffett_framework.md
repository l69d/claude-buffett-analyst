# Buffett Framework — Checklist

Walk every item. Be honest; default to skepticism.

## 1. Circle of competence
- Can you explain what the company does in two sentences?
- Do you understand how they make money?
- If "no" to either → mark `Avoid` and move on. Don't analyze businesses you don't understand.

## 2. Moat (durable competitive advantage)

Rate exactly one: **Wide / Narrow / None**.

Sources of moat:
- **Brand** — pricing power, customers ask for the product by name (Coca-Cola, Apple)
- **Scale / cost advantage** — lowest-cost producer in a commodity, or scale-derived unit economics (Walmart, Hindustan Zinc)
- **Network effects** — value rises with each user (Visa, exchanges like MCX)
- **Switching costs** — painful or expensive to leave (Microsoft, ERP vendors, banks)
- **Regulatory / license** — protected by law (toll roads, exchanges, regulated utilities)
- **Intangibles / patents** — protected IP (pharma during exclusivity)

Wide ≈ moat is widening or has been intact > 10 years. Narrow ≈ identifiable advantage but contestable. None ≈ commodity or fashion business with no pricing power.

## 3. Financial quality

| Metric | Buffett-quality threshold |
|---|---|
| ROE (5y avg) | > 15% (> 20% is excellent) |
| ROE consistency | Above threshold every year, not just on average |
| Debt/Equity | < 0.5 (allow < 1.0 for utilities, banks, capital-intensive) |
| Operating margin | Stable or expanding over 5y |
| FCF | Positive every year, growing |
| Earnings | Positive in at least 9 of last 10 years |

If the company fails 3+ rows, the moat thesis is probably wrong.

## 4. Earnings predictability

- Recurring revenue / repeat customers / brand loyalty → predictable
- Commodity prices / one-off projects / cyclical demand → unpredictable
- For cyclicals: explicitly note where in the cycle today's earnings sit. Buffett uses normalized (mid-cycle) earnings, never peak.

## 5. Reinvestment runway

- Where can the company put incremental capital at high returns?
- A great business that can only reinvest 10% of earnings is a melting ice cube — eventually it's just a cash dispenser.
- Look at: revenue growth, capex/sales, ROIC vs cost of capital, market share trajectory.

## 6. Management & capital allocation

- Compensation tied to per-share metrics or to absolute size? (per-share = good)
- Buybacks: only good below intrinsic value. Look at shares outstanding trend and average buyback price vs intrinsic.
- Dividends: payout ratio sustainable? Are they paying out instead of reinvesting because reinvestment opportunities are gone?
- Debt: increasing leverage to fund buybacks during peak earnings is a red flag.
- Related-party transactions, governance issues, frequent CFO turnover → flag explicitly.

## 7. Valuation

Do all three, then triangulate:

### a) Multiples vs history & peers
- Current P/E, P/B, EV/EBITDA — are they at the high or low end of the company's own 10-year range?
- Vs sector median?

### b) Owner earnings (Buffett's preferred number)
```
Owner earnings ≈ Net Income
              + Depreciation & Amortization
              − Maintenance Capex (use total capex as conservative proxy)
              ± Working capital changes
```

### c) Quick DCF on FCF
- Years 1–10: FCF growth = `min(historical 5y FCF CAGR, 8%)`. If business is cyclical, use 4–5%.
- Discount rate: 10% (Buffett's hurdle)
- Terminal value: 12× year-10 FCF (use 15× only for Wide-moat + ROE > 20% + 9/10 positive earnings)
- Subtract net debt → equity intrinsic value
- Per-share intrinsic = equity intrinsic / shares outstanding

### Margin of safety

```
margin_of_safety = (intrinsic_value − market_cap) / intrinsic_value
```

- > 30% → Strong Buy candidate
- 15–30% → Buy
- −10% to +15% → Hold (already owned) or Watchlist
- < −10% → overvalued, Watchlist for drawdowns

## 8. The "would I buy the whole company" test

Imagine you can buy the entire business at today's market cap with no exit. Would you? If no, why is owning a tiny slice different? (Usually: it isn't.)

## 9. Disqualifiers (assign `Avoid` regardless of cheapness)

- Persistent negative FCF
- Going-concern accounting flags / qualified audit opinion
- Repeated dilutive equity raises
- Governance issues (related-party transactions, accounting restatements)
- Industry in secular decline that the company has no defense against (e.g., legacy media without streaming pivot)
- Heavy reliance on a single customer (> 30% of revenue) or single product

## 10. Verdict ladder

| Verdict | Conditions |
|---|---|
| `Strong Buy` | Wide moat + ROE > 18% (5y) + FCF positive every year + margin of safety > 30% + no disqualifiers |
| `Buy` | Wide/Narrow moat + ROE > 15% + healthy balance sheet + margin of safety > 15% |
| `Hold` | Quality business, fairly priced (margin of safety −10% to +15%) |
| `Watchlist` | Quality business, materially overvalued (< −10%) |
| `Avoid` | Any disqualifier OR no moat + weak financials |

When uncertain, choose the more conservative verdict. Buffett: "The first rule is do not lose money. The second rule is do not forget the first rule."
