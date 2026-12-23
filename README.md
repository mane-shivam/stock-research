# Niveshak business files

A library of business files on listed Indian companies, one page per company.

- `index.html` is the library page with search, filters and reading marks. Its `LIST` holds every company in order. A company is readable once its last value is 1.
- `f/<slug>.html` holds one company file, loaded by the library page.
- Read marks, saves, notes and the reading position are not kept here. They live in `state.json` on the `state` branch, which the library page reads and writes through GitHub.
- `symbols.json` maps each company file to its watchlist symbol, so the library page can show the desk's log under the file. `built.json` records when each file was last written and last independently checked.
- `tools/sync_desk_list.py` keeps the library queue, `symbols.json` and the watchlist (`wl/WL-Master.md`) in step with the research desk's queue, which is the master list. It adds and reorders and never removes.
- `tools/wl_maps.py` finds and fills gaps in the watchlist maps: company profiles, links between companies, themes and group drivers. It adds and never removes.
- `tools/deepen.py` picks, compares and publishes finished files that get extra company-report, supply and ownership facts each night; `tools/DEEPEN.md` holds the briefs, `tools/deepened.json` the progress and `tools/check_file.py` the format check.
- `tools/limits.py` and `tools/limits.json` pause the research jobs when a data allowance is used up and keep the unfinished batch to be taken first after the restart.
- `wl/` is the watchlist desk: its page, the morning and evening briefs and the files the briefs are built from.

The site is plain HTML and needs no build step. To read it locally, run `python3 -m http.server` in this folder and open http://localhost:8000.

Niveshak is not registered with SEBI as a research analyst or investment adviser. These files are for education only.
