# wing_vol_recorder

A minimal daily job that snapshots the **Deribit options implied-volatility
surface** (quoted `mark_iv` per strike/maturity, plus `mark_price`/bid/ask) for
BTC, ETH and every USDC-margined alt, and commits one gzipped JSON per day to
this repo.

This is the free way to build a **historical per-strike ("wing") IV surface**:
Deribit serves the surface *live* but does not provide bulk historical
per-strike IV, so anyone who needs it must record it going forward.

## Why a separate public repo

GitHub Actions runs **free and always-on for public repos** with no laptop to
keep powered, and a daily commit keeps the schedule from being disabled (the
60-day inactivity rule). This repo holds only the recorder and its data, so it
can stay public without exposing anything else.

## Setup (one time)

1. Create a new **public** repo on GitHub (e.g. `wing_vol_recorder`).
2. Push this directory to it:

```bash
cd wing_vol_recorder
git init -b main
git add .
git commit -m "initial: daily Deribit IV-surface recorder"
git remote add origin git@github.com:<you>/wing_vol_recorder.git
git push -u origin main
```

3. Wait for the first scheduled run (00:17 UTC), or trigger it manually under
   the repo's **Actions → daily-wing-vol-snapshot → Run workflow**.

## What lands where

- `snapshots/YYYY-MM-DD.json.gz` — one file per day (~2.8 MB raw/day, ~110–150 MB/yr),
  each holding `{ts, spot, chains: {BTC, ETH, USDC}}`.
- Gzipped JSON is committed as binary and compresses ~8–10× in git, so a year is
  ~110–150 MB of history — comfortably inside GitHub's per-repo guidance.

## Cadence / notes

- Runs in ~10 s, well inside the free runner allowance.
- `mark_iv` only (no `bid_iv`/`ask_iv`); the bid/ask band needs per-instrument
  `ticker` calls and is unnecessary for an end-of-day backtest.
- If you also want spot underlyings beyond BTC/ETH/SOL, extend `SPOTS` in
  `snapshot.py` and the `get_index_price` call.