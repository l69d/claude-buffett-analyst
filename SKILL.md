---
name: buffett-analyst
description: Warren Buffett-style stock analysis. Invoke when the user asks to analyze a stock through Buffett's lens, value-investing framing, "is this a good business", or types /buffett-analyst <company>. Fetches fundamentals via yfinance, evaluates moat/quality/valuation/margin-of-safety, prints a 5-line summary, and writes a deep-dive note to the configured output folder. Auto-detects US, NSE (.NS) and BSE (.BO) tickers.
version: 1.0.0
user-invocable: true
argument-hint: "<company name or ticker>"
---

# Buffett Analyst

Analyze a stock the way Warren Buffett would: business quality first, durable moat, owner earnings, conservative valuation, margin of safety. Output is a 5-line summary in chat and a structured deep-dive note saved to a folder of the user's choosing.

## Input

`$ARGUMENTS` is the company name or ticker. Examples:

- `Apple` or `AAPL`
- `Reliance Industries` or `RELIANCE.NS`
- `Hindustan Unilever` or `HINDUNILVR`
- `Tesla`, `TSLA`, `Nestle`

If `$ARGUMENTS` is empty, ask the user which company.

## Steps

### 1. Resolve output path

Run:

```bash
echo "${BUFFETT_VAULT_PATH:-$HOME/Obsidian/Consistent Compounding/Companies}"
```

Use the result as `<OUTPUT_DIR>` for all subsequent file operations. If `BUFFETT_VAULT_PATH` is not set, default to `~/Obsidian/Consistent Compounding/Companies`. If that folder does not exist, create it with `mkdir -p`.

### 2. Fetch fundamentals

```bash
python3 ~/.claude/skills/buffett-analyst/scripts/fetch_fundamentals.py "$ARGUMENTS"
```

If the script fails with a missing-dependency error, install yfinance once:

```bash
pip3 install yfinance --quiet
```

The script prints a single JSON object. Top-level keys:

- `identity` — longName, sector, industry, country, business_summary, website
- `market` — price, market cap, currency, 52w range, beta
- `valuation` — pe_trailing/forward, pb, ev_ebitda, peg, analyst targets
- `profitability` — roe_pct, roa_pct, gross/operating/profit margins
- `balance_sheet_health` — cash, debt, debt_to_equity, current/quick ratio, book value
- `cashflow` — free_cash_flow, operating_cash_flow, fcf_yield_pct
- `growth` — TTM growth + 5y CAGR for revenue, net income, FCF
- `consistency` — ROE history (yearly), debt/equity history, positive_earnings_years
- `statements` — full annual income statement, balance sheet, cash flow
- `analyst_view` — recommendation summary

If the response is `{"error": "Could not resolve ticker..."}`, ask the user to confirm the symbol or paste the longer-form company name.

### 3. (Optional) Pull qualitative context

Only if the JSON metrics leave you uncertain about the moat or recent narrative, use WebFetch on:

- `identity.website` for the investor relations / about page
- A recent annual report or shareholder letter URL if you find one

Skip this step unless it would change the verdict. Do NOT spend more than one or two web fetches.

### 4. Apply the Buffett framework

Read `~/.claude/skills/buffett-analyst/references/buffett_framework.md` and walk every checklist item. Compute these explicitly (the script gives you the inputs):

- **ROE 5y average and trend** — from `consistency.roe_history_pct`
- **Debt/equity trend** — from `consistency.debt_to_equity_history`
- **FCF 5y CAGR + positive years** — from `growth.fcf_cagr_5y_pct` and the cash flow statement
- **Earnings consistency** — `consistency.positive_earnings_years` / `total_years_recorded`
- **Owner earnings** ≈ Net Income + D&A − maintenance capex (use total capex as a conservative proxy)
- **Intrinsic value** — quick 10-year DCF on FCF: cap growth at `min(fcf_cagr_5y, 8%)`, discount 10%, terminal multiple 12x FCF (15x only if moat is Wide and earnings highly consistent). Compare to current market cap.
- **Margin of safety** = (intrinsic_value − market_cap) / intrinsic_value, expressed as %

Verdict ladder (assign exactly one):

- `Strong Buy` — Wide moat + ROE > 18% (5y avg) + positive FCF every year + margin of safety > 30%
- `Buy` — Wide/Narrow moat + ROE > 15% + healthy balance sheet + margin of safety > 15%
- `Hold` — Quality business, fairly priced (margin of safety between −10% and +15%)
- `Watchlist` — Quality business, materially overvalued (margin of safety < −10%) — re-check on drawdowns
- `Avoid` — No moat, weak ROE/FCF, OR governance/structural risks that disqualify regardless of price

When in doubt, default to `Watchlist`. Buffett would rather miss a winner than overpay.

### 5. Compose the 5-line summary

Use this exact template (no extra prose):

```
1. Business — <one sentence: what they do, who pays>
2. Moat — Wide/Narrow/None: <one-line source>
3. Quality — ROE <X%>, D/E <Y>, FCF <growth/decline> over 5y, <Z>/<N> positive earnings years
4. Valuation — P/E <x> vs intrinsic ~<currency value>, margin of safety <±%>
5. Verdict — <Strong Buy/Buy/Hold/Watchlist/Avoid>: <one risk that would change it>
```

### 6. Write the note

Target path: `<OUTPUT_DIR>/<longName>.md`

Use `identity.longName` as the filename, Title Case. Drop the trailing `Limited`, `Ltd.`, `Inc.`, or `Corp.` suffix for cleaner names (e.g. "Apple" not "Apple Inc.").

**If the file already exists**: read it, then preserve these sections verbatim:

- `## Connected to` (user-curated links)
- All prior `## Recent insights (auto-appended)` entries — append today's at the top
- `## Open questions` — add to it, don't drop existing

Refresh all other sections. If today's date already has an entry under Recent insights, update it in place rather than duplicating.

**If the file does not exist**: use `~/.claude/skills/buffett-analyst/references/obsidian_template.md` as the structure and fill it in. Leave `## Connected to` blank for the user to fill.

Frontmatter:

```yaml
type: hub
category: company
ticker: <TICKER without exchange suffix, uppercase>
tags: [company, <country>, <sector>, <industry>]
last_analyzed: YYYY-MM-DD
verdict: <Strong Buy|Buy|Hold|Watchlist|Avoid>
```

Tags: lowercase, hyphenated (e.g. `consumer-electronics`, `united-states`).

### 7. Show the user

Print to chat:

```
<5-line summary block>

Saved to: <OUTPUT_DIR>/<Name>.md
```

No further commentary unless the user asks.

## Notes

- Never trades. Read-only on Yahoo Finance, write-only on the output folder.
- Respect native currency (`identity.currency`) — show ₹ for INR, $ for USD. Never convert.
- Write `n/a` for any `null` metric rather than fabricating a value.
- For commodity/cyclical names (mining, oil, shipping), note the cycle position in the verdict — Buffett discounts peak-cycle earnings.
