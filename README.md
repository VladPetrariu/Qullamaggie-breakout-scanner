<p align="center">
  <h1 align="center">Qullamaggie Breakout Scanner</h1>
  <p align="center">
    A free, open-source pre-market stock scanner that finds momentum breakout setups<br>across the entire NYSE + NASDAQ universe — based on <a href="https://twitter.com/Qullamaggie">Kristjan Kullamägi's</a> methodology.
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/python-3.10+-blue?logo=python&logoColor=white" alt="Python 3.10+">
    <img src="https://img.shields.io/badge/data-yfinance_(free)-green" alt="Free data">
    <img src="https://img.shields.io/badge/API_keys-none_required-brightgreen" alt="No API keys">
    <img src="https://img.shields.io/badge/output-HTML_dashboard-orange" alt="HTML output">
    <img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="MIT license">
  </p>
</p>

---

Scans **~2,300 liquid stocks** every morning, computes **6 factor categories** across each one, and ranks them into a self-contained dark-mode HTML dashboard. No paid data feeds, no API keys, no server — just run it and open the output.

> **Philosophy:** The scanner organizes the homework — *you* decide every trade. Raw values only, no composite scores, no buy/sell signals.

<p align="center">
  <img width="1508" height="830" alt="Screenshot 2026-04-10 at 1 50 34 PM" src="https://github.com/user-attachments/assets/4ad51c8b-aa82-4cde-9155-b8bf13fbffde" />
</p>

<p align="center">
  <img width="1509" height="826" alt="Screenshot 2026-04-10 at 1 50 46 PM" src="https://github.com/user-attachments/assets/0fdab515-35fe-41a3-b64e-808c85d9157f" />
</p>

## High-Level Overview

**The stock market has ~7,000 stocks listed on the two major US exchanges (NYSE and NASDAQ).** Every day, some of those stocks are about to make big moves — breakouts — where the price suddenly jumps up after sitting still for a while. Traders who catch these moves early can make money.

The problem is finding them. You'd have to look at thousands of charts every morning before the market opens at 9:30 AM. Nobody has time for that.

**This scanner does that work for you.** It downloads price data for all ~7,000 stocks, filters down to ~2,300 that are liquid enough to trade, runs each one through a checklist of factors that indicate a breakout might be coming, ranks them, and shows you the top results in a visual dashboard.

### What the factors mean in plain English

- **Market regime** — Is the overall market healthy? If most stocks are falling, even good setups tend to fail. The scanner checks 5 health indicators and classifies the market as Favorable, Mixed, Caution, or Risk Off (don't trade at all).
- **Catalyst** — Did something happen to this stock recently? The scanner detects days where trading volume was 3x+ normal and scores how "fresh" the catalyst is.
- **Consolidation** — After a stock runs up, it often pauses and trades sideways (like a spring coiling). The tighter and cleaner that pause, the more likely the next breakout is explosive. The scanner measures how tight the range is, how clean the price action looks, and whether the moving averages are lined up.
- **Relative strength** — Is this stock stronger than most other stocks? If the market is flat but this stock is quietly rising, that's a sign of underlying demand.
- **Breakout level** — Where is the stock trying to break out? An all-time high is the strongest because there's nobody above wanting to sell. A 52-week high is decent. Old resistance is weaker.
- **Weekly confirmation** — Is the weekly chart also setting up, not just the daily? When both timeframes align, the move tends to be bigger.

### What you can do with the results

**If you trade stocks:**
- Run it every morning before market open
- Look through the top-ranked cards and their charts
- Pick the 3-5 best setups for your watchlist
- Use `python -m scanner --watch` during the day — it'll notify you when a stock approaches its breakout level
- Over time, the track record feature shows how well the scanner's top picks performed historically

**If you're a developer:**
- It's a full data pipeline project (API ingestion → computation → visualization)
- Demonstrates pandas, matplotlib, yfinance, Jinja2 templating, caching, threading

**What it does NOT do:** It does not guarantee profits. The scanner identifies setups with a statistically validated edge, but trading involves risk. An autonomous paper-trading bot now runs the full pipeline live every weekday morning — unattended — to validate real-world execution before any real money is involved ([details below](#paper-trading-the-bots-first-leg)).

## Features

- **NYSE + NASDAQ universe** — fetches every NYSE/NASDAQ ticker from SEC EDGAR, drops funds (SEC name filter + Nasdaq Trader ETF flag; a Yahoo quote-type check also keeps funds out of trade signals), then filters to liquid names ($5+ price, 500K+ daily volume). Scheduled runs currently miss part of the universe; see [Limitations](#limitations)
- **Market context gate** — breadth indicators, VIX, breakout follow-through rate; risk-off regime suppresses all output
- **6 factor categories** computed per stock:

| Factor | What it measures |
|--------|-----------------|
| **Catalyst** | Volume spike detection with half-life freshness scoring |
| **Volume** | Daily pace vs 50-day avg, flag volume contraction, ABR distance to level |
| **Consolidation** | EMA stack, price structure (HH/HL), candle quality, pole+flag, ATR compression |
| **Relative Strength** | ATR-normalized percentile vs universe, 5-day direction, vs SPY & sector ETF |
| **Breakout Level** | ATH > multi-year > 52-week > prior resistance classification |
| **Weekly Confluence** | Daily + weekly coiling/breakout simultaneously |

- **Evidence-based ranking** — quality count (multi-factor combos) → HH/HL price structure → ATR compression → ABR distance to level
- **Dark-mode dashboard** — filterable by sector, EMA stack, catalyst status, breakout level
- **Clickable tickers** — each stock links directly to its TradingView chart
- **Historical comparison** — NEW badges and rank change arrows vs prior day's scan
- **Trade signals + paper trading** — sized entry/stop signals (1% risk) and a local fill simulator that tracks P&L against real next-day data, no broker account needed
- **Offline & private** — everything runs locally, no data leaves your machine

## Quick Start

```bash
git clone https://github.com/VladPetrariu/Qullamaggie-breakout-scanner.git
cd Qullamaggie-breakout-scanner
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m scanner
```

| Run | Time | Notes |
|-----|------|-------|
| First run | ~4 min | Downloads 1 year of daily data for 7,000+ tickers |
| Cached run | ~12 sec | Uses local parquet cache, refreshes every 16 hours |

The dashboard opens automatically at `scans/scan_YYYY-MM-DD.html`.

### Other modes

```bash
python -m scanner --watch              # Intraday monitor — polls prices, macOS alerts on breakout
python -m scanner --backtest           # Walk-forward backtest — validates rankings against historical data
python -m scanner --backtest-multi     # Robustness test — 6 non-overlapping windows across 3 years
python -m scanner --analyze            # Multi-factor combination analysis on saved backtest results
python -m scanner --exit-backtest      # Exit-strategy backtest — simulates stops/trailing on saved picks
python -m scanner --signals            # Print actionable trade signals (entry / stop / size) for today
python -m scanner --signals --equity 50000  # Override default $25K account size
python -m scanner --paper              # Paper trading — simulate fills for saved signals, track P&L
python -m scanner --paper-status       # Quick view of the paper account
python -m scanner --paper-report      # Full report: stats, signal funnel, go-live gate, daily equity
python -m scanner --paper-reset       # Archive the paper account and start over (asks you to type "reset")
python -m scanner --no-open            # Run the scan without opening the dashboard (for cron/launchd)
```

Signals are always written to `scans/signals_YYYY-MM-DD.json` whenever the scanner runs — the `--signals` flag just also prints them to the terminal. The paper simulator consumes those files: run the scan before the open, then run `--paper` any later day to find out what actually happened to each signal.

### Run it automatically every morning (macOS)

```bash
./scripts/install_automation.sh                      # launchd agent: weekdays 5:45 AM local
sudo pmset repeat wakeorpoweron MTWRF 05:43:00       # wake the Mac 2 min early (optional)
```

The agent runs the scan pre-market, then the paper simulator, logging to `logs/`. If the Mac is asleep at 5:45 it runs at the next wake; if it was off, the next run catches up the simulation automatically (processing is idempotent). Keep the Mac plugged in and logged in for unattended runs. Note: macOS blocks background jobs from reading `~/Desktop`/`~/Documents` — keep the project somewhere like `~/Projects`.

## Dashboard

The output is a single self-contained HTML file (no dependencies, works offline):

- **Market context banner** — regime classification with breadth indicators
- **Stock cards** — every factor value displayed, color-coded by quality
- **Filters** — search by ticker/name, filter by EMA stack, catalyst, breakout level, sector
- **Sort** — by any factor (RS percentile, ATR compression, volume pace, catalyst freshness, etc.)
- **Keyboard shortcut** — press `/` to focus the search bar

## How It Works

```
SEC EDGAR tickers → yfinance OHLCV download → price/volume filter
                                                      ↓
                                              Market Context (gate)
                                                      ↓
                                          ┌───────────────────────┐
                                          │  Factor Analysis      │
                                          │  • Catalyst           │
                                          │  • Volume             │
                                          │  • Consolidation      │
                                          │  • Relative Strength  │
                                          │  • Breakout Level     │
                                          │  • Weekly Confluence  │
                                          └───────────────────────┘
                                                      ↓
                                            4-tier ranking sort
                                                      ↓
                                        HTML dashboard + JSON export
                                                      ↓
                                     trade signals (entry / stop / size)
                                                      ↓
                                       local paper-trading simulator
```

## Project Structure

```
scanner/
├── __main__.py              # 8-step pipeline orchestrator + CLI dispatch
├── config.py                # All thresholds and constants (single source of truth)
├── cache.py                 # Parquet + JSON file cache with TTL
├── universe.py              # SEC EDGAR ticker fetch + price/volume filter
├── data.py                  # yfinance batch downloader (500/chunk)
├── profile.py               # Float, short interest, sector (threaded)
├── ranking.py               # Evidence-based watchlist sort
├── dashboard.py             # Jinja2 HTML generation + historical comparison
├── charts.py                # Mini candlestick chart generator (matplotlib)
├── tracker.py               # Historical result tracking (post-scan outcomes)
├── watcher.py               # Intraday --watch mode with price alerts
├── backtest.py              # Walk-forward backtesting engine
├── exit_backtest.py         # Stop/trailing/partial-profit exit simulation
├── signals.py               # Trade signal generator (entry / stop / size)
├── paper_simulator.py       # Local paper-trading simulator (no broker needed)
├── paper_report.py          # Full account report: stats, funnel, go-live gate
└── factors/
    ├── market_context.py    # 5 breadth indicators → regime classification
    ├── catalyst.py          # Volume spike proxy → tier → freshness scoring
    ├── volume.py            # Volume pace, ABR distance, flag volume pattern
    ├── consolidation.py     # EMA, HH/HL, candle quality, pole+flag, ATR compression
    ├── relative_strength.py # ATR-normalized RS vs universe + sector ETF
    ├── breakout_level.py    # ATH / multi-year / 52wk / prior resistance
    └── weekly.py            # Weekly resampling → coiling/breakout confluence
scripts/
├── daily_run.sh             # Scan → paper simulation, with retries and logging
└── install_automation.sh    # One-command launchd setup (weekday pre-market runs)
tests/
├── test_paper_simulator.py  # Unit + end-to-end tests for fills, exits, sizing
└── test_paper_report.py     # Tests for report statistics and go-live gate
```

## Configuration

All thresholds live in [`scanner/config.py`](scanner/config.py). Key parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `MIN_PRICE` | $5 | Minimum stock price |
| `MIN_AVG_VOLUME` | 500K | Minimum 20-day average volume |
| `VOLUME_SPIKE_THRESHOLD` | 3.0x | Volume multiple to detect catalysts |
| `EMA_PERIODS` | 10, 20, 50 | EMA stack periods |
| `STOP_ATR_MULTIPLIER` | 3.0 | ATR multiple used to calculate the initial stop |
| `MIN_STOP_DISTANCE_PCT` | 3.0% | Minimum stop distance. A candidate whose ATR stop would be tighter is skipped (`atr_too_low`), not floored |
| `CACHE_PRICES_TTL_HOURS` | 16 | Hours before price data refreshes |

## Data Sources

Everything is free — no API keys, no subscriptions:

| Data | Source |
|------|--------|
| Ticker universe | [SEC EDGAR](https://www.sec.gov/files/company_tickers_exchange.json) |
| ETF flags (fund filter) | [Nasdaq Trader symbol directory](https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqtraded.txt) |
| Price & volume | [yfinance](https://github.com/ranaroussi/yfinance) (Yahoo Finance) |
| Float, short interest, sector, quote type | yfinance `Ticker.info` |

## Requirements

- Python 3.10+
- ~200MB disk space for cached data
- Internet connection (for data download only — dashboard works offline)

For development, install pytest and run the test suite:

```bash
pip install -r requirements-dev.txt
python -m pytest tests/
```

## Backtesting & Results

The scanner includes a walk-forward backtesting engine (`--backtest` mode) that validates whether the ranking system actually predicts positive forward returns. For each trading day in the test period, it computes what the scanner *would have output* using only data available up to that day (no lookahead), then measures what happened next.

### Latest results (Mar 2025 -- Mar 2026, 250 trading days)

**Current ranking performance (top 20 picks per day, 4,840 total picks):**

| Horizon | Win Rate | W. Avg Return | Median Return |
|---------|----------|---------------|---------------|
| 1 day | 50.6% | +0.12% | +0.04% |
| 3 day | 51.2% | +0.17% | +0.09% |
| 5 day | **52.4%** | **+0.33%** | **+0.21%** |
| 10 day | **56.1%** | **+0.95%** | **+0.80%** |

Win rate above 50% at all horizons. Median and winsorized average returns positive across the board. The 5-day win rate of 52.4% over 4,840 picks has a z-score of 3.34 (p < 0.001) — statistically significant. The 10-day results are the strongest: **56.1% win rate with +0.80% median return**.

Top 5 ranked stocks outperform top 20 (10d winsorized avg: +1.15% vs +0.95%), confirming the ranking correctly identifies the best setups.

### Multi-window robustness (Jun 2023 -- Mar 2026, 6 windows)

The same ranking tested across 6 non-overlapping ~6-month windows spanning 3 years (13,500 total picks):

| Window | 5d Win Rate | 5d Median | 10d Win Rate | Market conditions |
|--------|-------------|-----------|--------------|-------------------|
| Jun-Dec 2023 | 51.0% | +0.08% | 51.1% | Mixed-heavy |
| Dec 2023-May 2024 | 54.5% | +0.44% | 56.0% | Bull market |
| May-Nov 2024 | 52.1% | +0.18% | 50.4% | Bull market |
| Nov 2024-Apr 2025 | 46.6% | -0.34% | 45.0% | Choppy/mixed |
| Apr-Oct 2025 | 56.1% | +0.61% | 59.3% | Strong bull |
| Oct 2025-Mar 2026 | 50.4% | +0.03% | 53.0% | Mostly favorable |
| **Average** | **51.8%** | **+0.17%** | **52.5%** | |

The edge is consistent in favorable market conditions (5 of 6 windows positive) but disappears in choppy/mixed regimes. Regime-adaptive position sizing — fewer trades in mixed markets — is the key to translating this edge into actual profits.

### How we got here: iterative backtesting

The ranking system was overhauled through five iterations, each validated by walk-forward backtest:

| Version | What changed | Period | 5d Win% | 5d Median | 10d Win% |
|---------|-------------|--------|---------|-----------|----------|
| v1 — Freshness-first | Original ranking | 6mo | 45.9% | -0.64% | -- |
| v2 — ATR-first (no gate) | Tightest ATR stocks first | 6mo | 41.4% | -0.27% | -- |
| v3 — ATR + quality gate | Required uptrend + RS + volume | 6mo | 51.4% | +0.05% | 53.0% |
| v4 — Phase 7 refinements | ATR floor, HH/HL double-weighted | 6mo | 51.2% | +0.05% | 52.9% |
| **v5 — Quality-first** | **Quality count primary, HH/HL secondary** | **12mo** | **52.4%** | **+0.21%** | **56.1%** |

**v1** revealed that catalyst freshness was anti-predictive. **v3** added a quality gate that flipped the scanner from harmful to useful. **v5** used multi-factor combination analysis (Phase 8) to discover that every top-performing factor combo includes HH/HL price structure, and ATR compression alone barely beats baseline — leading to the quality-first sort that produced the best results.

### Current ranking system

The ranking applies these rules in order:

1. **Quality gate** — stock must have EMA stack (full/partial/weak), RS percentile >= 20, and volume ratio >= 0.1. Stocks failing any criteria sort last.
2. **Factor quality count** (primary sort key) — how many factors are in their "strong" range (12 factors checked, HH/HL double-weighted). Multi-factor combos drive win rates.
3. **HH/HL price structure** (secondary) — higher percentage of higher-highs/higher-lows = higher rank. Strongest single predictor in combo analysis.
4. **ATR compression** (tertiary) — tighter consolidation = higher rank, floored at 0.3 to prevent stagnant stocks ranking first.
5. **ABR distance to level** (quaternary) — closer to breakout level = higher rank.
6. **Penalties** — post-catalyst cooldown (fresh catalyst + loose ATR = penalty) and extension penalty (>2 ABR above breakout level).

### Exit strategy backtest (May 2026)

Before wiring trade execution, simulated 12 stop / trailing / time-based exit strategies on the same 13,500 multi-window picks (`--exit-backtest` mode). Findings:

- **Tight stops destroy the edge.** Every variant tighter than 3×ATR (5%, 2×ATR, 2×ATR trailing) flipped the median return negative — they get whipsawed by normal pullbacks.
- **Trailing stops are net-harmful** even at 3×ATR — breakouts need room to consolidate.
- **3×ATR initial stop, 10-day max hold** matches buy-and-hold on win rate (51.4% vs 52.6%) and median (+0.20% vs +0.34%) while cutting the average drawdown to ~5%. Only fires 19% of the time. (Stops are not a hard floor — a stock can still gap far below the stop overnight, so position sizing carries the real risk control.)
- **Mixed regime is unprofitable across every strategy** — so the bot started out skipping mixed-regime days entirely.

Full results: [`test_results/2026-05-01_exit_strategies.md`](test_results/2026-05-01_exit_strategies.md).

**Revised in v6 (2026-07-29).** A counterfactual re-test ([`test_results/2026-07-29_counterfactual_analysis.md`](test_results/2026-07-29_counterfactual_analysis.md)) changed two of these calls. The May test never tried partial profits, and its trailing simulation was too pessimistic. Selling half at +3×ATR and trailing the rest 3×ATR below the highest close (same 3×ATR stop and 10-day hold) raised the winsorized average per trade, so that is now the bot's exit. Mixed-regime days now trade at half risk: favorable-only trading left too few trades to ever evaluate the bot, and a later re-run on shifted windows found only caution and risk-off days reliably negative.

### Paper trading: the bot's first leg

**Phase 10 (in progress):** Fully autonomous bot. Three of seven steps shipped so far:

- ✅ **Step 53b — exit strategy backtest** (above): chose 3×ATR / 10d / favorable-regime-only as the bot's first policy (replaced in v6 by the partial-plus-trail exit and half-risk mixed days, above).
- ✅ **Step 51 — trade signal generator** ([`scanner/signals.py`](scanner/signals.py)): converts each day's ranked watchlist into actionable signals — entry price, stop, position size (1% account risk, halved on mixed-regime days; 20% position cap), up to 5 signals a day (the simulator holds at most 8 positions). Saved automatically to `scans/signals_*.json`; `--signals` flag also prints them.
- ✅ **Step 52 — local paper-trading simulator** ([`scanner/paper_simulator.py`](scanner/paper_simulator.py)): consumes the saved signals and simulates execution against actual daily OHLC bars — no broker account, no KYC, no API keys. Deliberately *more* pessimistic than the backtest:
  - Entries fill at the limit when the day's high crosses it, at the open on a small gap up, and are **abandoned entirely if price gaps >0.5% past the level** — the bot never chases
  - Gap-down opens fill stops **at the open**, not at the stop price
  - If the entry day's low also touched the stop, it assumes the worst and exits same-day
  - Detects stock splits between signal and simulation; fractional shares settle as cash-in-lieu
  - Positions re-size against current account equity, so compounding stays honest
  - State persists in `paper_trades/` (account, trade log with MAE/MFE analytics, equity curve); re-runs are idempotent
- ✅ **Daily automation + account reporting**: a launchd agent ([`scripts/`](scripts/)) runs the scan pre-market and the simulator after, every weekday, unattended — the Mac can even wake itself for it. `--paper-report` renders the full picture: trade statistics, signal funnel (issued → filled → expired), day-by-day equity curve, and live progress against the go-live gate.
- 🔜 Steps 53-57: regime-adaptive risk engine, live tracker, feedback loop, go-live gate. The gate judges expectancy in R rather than the sign of total P&L: the lower Student-t 95% bound of mean R must clear zero, and the live interval must not sit below the +0.081R backtest expectancy. The report also shows roughly how many trades it would take to resolve the observed edge at 2σ. The 60-trade minimum, win-rate confidence interval, and max drawdown <10% checks remain.

**First replay** (5 signals from the 2026-05-02 scan, simulated against the five weeks of real market data that followed):

| Signal | Result | What happened |
|--------|--------|---------------|
| WOLF | **+57.9%** (time exit) | Dipped -14.9% mid-hold — the wide 3×ATR stop held, then it ran |
| EXTR | +5.2% (time exit) | Clean breakout, clean exit |
| CC | -12.5% (stopped) | Loss = $250, exactly the 1% risk budget — sizing did its job |
| SILA | no fill | Never crossed the breakout level |
| STX | no fill | Gapped past the entry — correctly not chased |

Account: **+1.39% in 10 trading days of exposure, max drawdown -1.14%.** Five weeks of out-of-sample data, and the two design pillars both showed up: wide stops let winners breathe, and risk-based sizing kept the loser at exactly one risk unit.

**Current state of the account (2026-11-16):** -2.03% after 51 closed trades (25W / 26L), with 5 positions open and a max drawdown of -5.15%. The mean result is -0.041R per trade, with a 95% confidence interval of -0.23R to +0.15R. That interval contains both zero and the backtest's +0.081R expectancy, so 51 trades can't yet tell the two apart. No new signals were issued from 2026-09-09 to 2026-10-27: every scan day was caution or risk-off, except 2026-09-23, which the data preflight refused. The last open position closed on 2026-09-21.

`--paper-report` on the same day (excerpt; the report prints one equity bar per trading day, condensed here to one bar per week):

```
PAPER TRADING REPORT
============================================================================================
Inception 2026-05-04   As of 2026-11-16   Trading days 137
Equity $24,492.10  (-2.03% total)   Cash $17,415.73   Positions $7,076.37 (5/8)
Realized P&L $-505.77   Unrealized $-2.13   Max DD -5.15%   Current DD -4.48%

TRADE STATISTICS
Closed 51 (25W/26L, 49.0% win rate)   Expectancy $-9.92/trade   Profit factor 0.83
Avg win $+101.46   Avg loss $-117.01   Avg hold 8.8d   Best WOLF +57.9%   Worst MYGN -16.8%
Exits: stop 10, stop_gap 1, time 40   Avg MAE -6.3%   Avg MFE +8.0%

GO-LIVE GATE  (Phase 10 criteria)
[✗] 60+ closed trades                              51/60
[✗] lower 95% bound of mean R > 0                  mean -0.041R (SE 0.096R) [CI -0.234 to +0.151R] (n=51)
[·] live mean R consistent with backtest           backtest +0.081R (n=51 — need 60+ to judge)
[✓] win rate consistent with backtest (47-56%)     49.0% [CI 35.9-62.3] (n=51)
[✓] max drawdown < 10%                             -5.15%

WEEKLY EQUITY  (May 8 → Nov 16, low $24,356 / high $25,456)
▅█▇▇▇▇▅▆▅▃▂▁▁▃▂▃▂▂▂▃▃▃▃▃▃▃▁▁▁
```

The [2026-09-16 profitability audit](test_results/2026-09-16_live_trade_audit.md), written at 41 trades, looked for why the account isn't making money and found four things:

1. **The payoff structure caps expectancy at ~0.05R per trade.** Time exits give back most of the peak (+10.4% average MFE, +4.1% at exit), and the partial-profit target is rarely reached.
2. **Sizing puts the most money in the stocks least able to break out.** Risk-based sizing on a 3×ATR stop makes position size inversely proportional to volatility. The 13k-pick backtest does *not* support simply cutting low-ADR names, though: they are its best bucket, and the audit reads the live losses on them (14 trades) as an era effect.
3. **Seven weeks at full size in the wrong regime.** Until the v6 regime fix went live on 2026-07-30, a bug labelled every day favorable, so the bot traded what were really mixed days at full size.
4. **Entries take any intraday touch of the level, unconfirmed.** 51% of live fills closed below the entry price on the fill day.

It ruled out slots/throughput and market beta (0.10). It also cleared the data feed, but that was before the download gap described under [Limitations](#limitations) was measured.

**What you can reproduce:** `paper_trades/` and `scans/` are gitignored personal state, so the live account above is not in this repo. The backtests re-run from scratch: `python -m scanner --backtest-multi`, then `--exit-backtest` on the saved picks. The six windows are the ~3 years before the download date, so a run today tests a later span than the dated tables above, on a universe that now excludes funds. Expect the numbers to differ from these tables. Each dated run's summary is in [`test_results/`](test_results/).

**Phase 9 (deferred):** AI-enhanced analysis using Claude. Originally planned next, but reprioritized — its value is unverifiable at backtest scale (too expensive across 13,500 picks). Will revisit as an A/B filter on top of the running bot once we have ≥100 paper trades.

Full quintile breakdowns and methodology details are in [`test_results/`](test_results/).

## Limitations

- **End-of-day data only** — yfinance provides daily bars, not intraday. Use this for pre-market watchlist building, not live entries
- **Catalyst detection is approximate** — volume spikes are a proxy for actual news events (earnings, FDA, contracts)
- **Ranking has modest, regime-dependent edge** — backtesting shows 51.8% average win rate across 6 time windows (range: 46.6%-56.1%). Edge strongest in favorable markets, weakest in mixed/choppy conditions
- **Live results before 2026-12-28 came from a partial universe** — launchd's 256 open-file limit made the scheduled runs lose about a third of their tickers, mega-caps included, so they ranked roughly 1,100–1,650 stocks a day instead of about 2,100. The scanner now raises that limit at startup, retries tickers that come back empty, and prints how many are missing ([#12](https://github.com/VladPetrariu/Qullamaggie-breakout-scanner/issues/12)). The backtests weren't affected. Separately, occasional yfinance throttling on a first run is normal

## Background

This scanner implements the screening methodology described by [Kristjan Kullamägi (Qullamaggie)](https://twitter.com/Qullamaggie), a Swedish trader known for turning a small account into tens of millions trading momentum breakouts. The core idea: find stocks consolidating after a strong move, near a significant resistance level, with relative strength vs the market — then watch for the breakout with volume confirmation.

The flowchart defining the full pipeline logic is included in the repo.

## License

MIT
