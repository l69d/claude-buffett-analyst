# buffett-analyst

A [Claude Code](https://claude.ai/code) skill that analyses any stock the way Warren Buffett would — moat, financial quality, owner earnings, intrinsic value, margin of safety — and saves a structured deep-dive note to your Obsidian vault (or any folder you choose).

## What you get

For every company you ask about:

- **5-line summary** printed in chat (business · moat · quality · valuation · verdict)
- **Deep-dive note** saved as Markdown — business model, moat thesis, financial quality table, DCF valuation, risks, verdict
- Auto-detects US, Indian NSE (`.NS`), and BSE (`.BO`) tickers from a company name or symbol

## Prerequisites

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (CLI or desktop app)
- Python 3.8+

## Install

```bash
git clone https://github.com/l69d/buffett-analyst ~/.claude/skills/buffett-analyst
pip3 install -r ~/.claude/skills/buffett-analyst/requirements.txt
```

That's it. The skill is automatically available to Claude Code.

## Configure output folder (optional)

By default, notes are saved to `~/Obsidian/Consistent Compounding/Companies/`. To use a different folder, add this to your shell profile (`~/.zshrc` or `~/.bashrc`):

```bash
export BUFFETT_VAULT_PATH="/path/to/your/notes/folder"
```

Then reload: `source ~/.zshrc`

## Usage

In any Claude Code conversation:

```
/buffett-analyst Apple
/buffett-analyst RELIANCE.NS
/buffett-analyst Hindustan Unilever
/buffett-analyst Berkshire Hathaway
```

The skill resolves the ticker automatically. If it can't, Claude will ask you to confirm the symbol.

## How the analysis works

The `scripts/fetch_fundamentals.py` script pulls data from Yahoo Finance (free, no API key needed) and returns a structured JSON with:

- Valuation multiples (P/E, P/B, EV/EBITDA, PEG)
- Profitability (ROE, ROA, all margin layers)
- Balance sheet health (debt/equity, current ratio, book value)
- Cash flow (FCF, OCF, FCF yield)
- 5-year CAGRs (revenue, net income, FCF)
- Annual ROE and D/E history for consistency checks

Claude then applies the full Buffett framework from `references/buffett_framework.md`:

1. Circle of competence — understandable business?
2. Moat rating — Wide / Narrow / None, and the source
3. Financial quality — ROE consistency, debt discipline, FCF generation
4. Earnings predictability — cyclical vs. recurring
5. Reinvestment runway — where can capital compound?
6. Management & capital allocation — payout ratio, buybacks, debt discipline
7. Valuation — multiples, owner earnings, 10-year DCF, margin of safety
8. Verdict — Strong Buy / Buy / Hold / Watchlist / Avoid

## Project structure

```
buffett-analyst/
├── SKILL.md                        # Claude Code skill definition
├── requirements.txt
├── scripts/
│   └── fetch_fundamentals.py       # yfinance data fetcher → JSON
└── references/
    ├── buffett_framework.md        # Full Buffett checklist & verdict ladder
    └── obsidian_template.md        # Markdown note template
```

## Limitations

- Data sourced from Yahoo Finance — coverage is good for US and Indian listed companies; thinner for smaller markets
- Financial statements go back ~4 years on Yahoo Finance (for longer history, a paid data provider like Financial Modeling Prep would be needed)
- This is an analytical tool, not financial advice

## License

MIT
