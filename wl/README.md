# WL Desk state store

This folder holds the working files for the twice-daily WL Event Brief, shown at https://mane-shivam.github.io/stock-research/wl/. Each scheduled run starts in an empty workspace, clones this repository, updates the files in this folder and pushes them back. The page (index.html) only displays them.

## Files

| File | Columns or contents |
|---|---|
| WL-Master.md | The live watchlist: groups, symbols, legal names and tiers. Edit stocks and tiers here. |
| WL-Status.csv | symbol, field, value, since, source, checked. One row per recorded status. Fields: asm_lt, asm_st, gsm, esm, fno_member, fno_ban, series, price_band, listed, allotment, lockin. A WL name with no row for a field had nothing recorded at the last check. |
| WL-EventLog.csv | date, run, symbol, category, event, size, tag, source_url, class, direction, thread, call, close_at_call. Append-only. |
| WL-Tape.csv | symbol, n, avg_abs_move_pct, avg_volume, last_close, last_date. One row per WL name, rolling averages only. |
| WL-RunLog.csv | run_ist, mode, window_start, sources_fresh, sources_stale, sources_failed, source_stamps, cuts, bottom_line. One row per run. |
| WL-Threads.md | Open threads as a Markdown list. |
| briefs/index.json | A JSON array, one record per line: {"file": "briefs/WL-PM-2026-12-07.md", "date": "2026-12-07", "mode": "PM"}. |
| briefs/WL-AM-YYYY-MM-DD.md, briefs/WL-PM-YYYY-MM-DD.md | The saved briefs. |

## Rules

- Dates are YYYY-MM-DD. Times are IST.
- CSV fields that contain a comma, quote or line break are quoted.
- class is one of Thesis, Estimates, Ownership, Trading status, Sentiment, Noise. direction is positive, negative or neutral.
- Do not rename files or columns: the page reads them by name.
