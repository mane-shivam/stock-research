# WL Desk blueprint (v5, 17 Dec 2026)

This document explains how the WL Event Brief works and why. The scheduled-task prompt (v5) is the procedure each run follows; this file is the design behind it. Runs read it for context only.

## 1. What the desk is for

An India-only, long-only book of 155 watchlist stocks (2 held: HAL, POLICYBZR). The owner watches prices; the desk covers everything behind them and answers one question each run: do I need to act or think about anything?

Every stock answers to four questions. Every item the desk reports names the one it moves:

| Question | What feeds it |
|---|---|
| Earnings: what will the business earn? | Filings, orders, results, guidance, customers, suppliers and inputs, industry data, regulation |
| Multiple: what will the market pay? | Broker views and estimates, global parents and peers, Indian peers, themes, rates and the dollar |
| Flows: who is buying or selling the shares? | Index events, funds, FII/DII, promoters, pre-IPO holders, blocks, OFS, lock-ins, F&O |
| Permanent loss: what could break the case? | Governance, business-group stress, legal and regulatory action, credit, disruption |

The rule since 17 Dec: cover each stock 360 degrees. A stock that moves because its parent, a peer, a customer or a theme moved must be explained that way, and the morning brief should say it before the open.

## 2. The 29 gaps found on 17 Dec and how v5 covers them

Status: Live = in v5 from the next run; Building = needs the map or ledgers to fill over the coming week; Blocked = no working source yet.

| # | Gap | How v5 covers it | Where | Status |
|---|---|---|---|---|
| 1 | No thesis or KPIs per stock | WL-Thesis.md; H names drafted 17 Dec; Saturday adds names with heavy news; every item on a name is tested against its KPIs and breakers | WL-Thesis.md, Step C2, section 14.3 | Live for H names (drafts await you); Building for the rest |
| 2 | Customer health not tracked (Bloom for MTAR, Boeing/Airbus, truck makers, hyperscalers, innovators) | Customer rows in the 360 map, checked daily or each evening | WL-Ecosystem.csv, Step G2 | Live (seed rows); Building (verification) |
| 3 | Supplier and input risk | Supplier and input rows (GE engines, Honeywell, rare earths, China APIs, copper, gold, cotton, milk, crude) | WL-Ecosystem.csv, Steps G2 and G4 | Live |
| 4 | Industry data seen once, not as a trend | WL-Series.csv stores each release; judged against last period, last year and trend | Step F1 | Live (series fill as releases land) |
| 5 | Orders known before filings | PIB/MoD, tender results and L1 positions from news | Steps N1, F1 | Live |
| 6 | Management voice outside filings | StockScans management interviews; broker meet takeaways | Step N3 | Live |
| 7 | Results-season preparation | Results calendar (WL and linked entities), broker previews and consensus | Steps A9, N2, section 14.7 | Live |
| 8 | Full broker picture, with history | Every broker view on WL names, domestic and foreign, into WL-Brokers.csv with old and new values; broker PDFs from the Research Reports Telegram channel | Steps N2, N5 | Live |
| 9 | Global themes that set multiples | Theme rows checked daily (AI capex, grid, defence, EVs, CDMO, GLP-1, IT spend, tariffs, China chemicals, crude, gold, rates) | Step G4 | Live |
| 10 | Global parent and peer moves and news | Parent and global-peer rows; the section-2 rule now allows their % moves when they explain a WL move | Step G2 | Live (prices only from dated reports; see section 4) |
| 11 | Indian peer read-across | india_peer rows; their prices from the same NSE bhavcopy; their news from the StockScans sweep | Steps G3, D | Live |
| 12 | Parent actions (ratings, strategy, stakes) | Parent rows checked daily; rating agencies cover parents | Step G2, section 8 | Live |
| 13 | Index events and passive flows | MSCI, FTSE, Nifty, Sensex reviews and broker flow estimates | Step A11 | Live |
| 14 | Supply before it hits | Block term sheets, OFS (incl. government), QIPs, PE exits, minimum public shareholding, parent stake sales | Step A10 | Live |
| 15 | Institutional ownership | Daily FII/DII; monthly MF holdings; FPI sector data | Step A12, section 14.6 | Live (daily via news) |
| 16 | Derivatives positioning | For flagged F&O names, OI and build-up as reported in news | Step D | Partly blocked: NSE OI files are zips that cannot be opened |
| 17 | Business-group stress | Group rows (Adani, Tata, Murugappa, Hinduja, Inox and others) | Step G5 | Live |
| 18 | Credit-market warnings | Rating actions; bond and CP stress as reported | Step G5 | Live (as reported; no bond-price feed) |
| 19 | Court and rule-making calendars | Hearing dates, comment deadlines, bills, GST Council, DGTR initiations into the calendar | Step E | Live |
| 20 | Plant-level regulator actions | USFDA, CDSCO, NPPA by plant, now every pharma rotation and on news | Step E | Live |
| 21 | Disruption and new entrants | Competitor rows (Bima Sugam, quick-commerce rivals, unlisted platforms); IPO filings of rivals | Steps G2, N1 | Live |
| 22 | Morning run before broker notes appear | Morning run reads early notes; the evening run catches every same-day broker call via StockScans | Step N | Live (a midday run is an option; see section 7) |
| 23 | Stale search and blocked outlets | StockScans news index carries ET, Moneycontrol, Mint, CNBC-TV18, BS, FE, BT, BusinessLine, Zee; BS RSS direct | Step N | Live if StockScans is connected to the tasks |
| 24 | Ecosystem checked weekly and unused | 360 map drives daily checks; map built 10 names an evening, 35 on Saturday | Steps G, C4 | Building |
| 25 | Moves explained without the ecosystem | Step D causes now checked in order: corporate action, own news, ecosystem, broker calls, search | Step D | Live |
| 26 | Rule barred quoting peer and parent moves | Section 2 changed | Section 2 | Live |
| 27 | No self-check | Evening recall audit; WL-Misses.csv; Saturday review of misses and fixes | Step D, section 14.10 | Live (11 misses seeded) |
| 28 | No per-stock view | WL-Scorecard.csv refreshed on Saturdays and on Thesis items | Section 14.4 | Building |
| 29 | No alerts between briefs | Notifications only when something needs you (H-name items, Calls, broker rating changes, supply due, failures) | Section 13 | Live for each run; intraday needs a midday run |

## 3. The 360 map (WL-Ecosystem.csv)

One row per linked entity, with the WL stocks it touches, the mechanism, what to watch and how often:

- Types: parent, global_peer, india_peer, customer, supplier, input, theme, data, group, shareholder, competitor, credit.
- Check: daily (every run, 31 rows), evening, weekly (Saturday).
- Verified: yes when a dated source confirms the link; seed when it is the desk's judgement. Seed rows decide where to look, never what to state.
- Seeded 17 Dec with 179 rows covering all 155 stocks (17 verified). The map build verifies and extends it: 10 names each evening and 35 on Saturday, H names first, then power, defence, CDMO, autos, pharma, electronics, capital goods, then the names added on 17 Dec.

## 4. Sources (tested 17 Dec 2026)

| Need | Source | Status |
|---|---|---|
| Filings | Tapetide filings list; NSE PDFs; StockScans searchDocuments and readDocument for BSE-only filings | Works |
| Exchange files | NSE ban, flags, circulars, deals, bhavcopy, insider feed; Trendlyne BSE surveillance | Works (tag links) |
| Indian news, broker calls, interviews | StockScans getNews and getManagementInterviews | Works in this session; **must be connected to both scheduled tasks** |
| Indian news, direct | Business Standard markets RSS | Works |
| ET, Moneycontrol, Mint, CNBC-TV18 sites and feeds | Blocked for the fetch tool | Read through StockScans |
| Domestic broker reports | Trendlyne research pages | Works (domestic brokers only) |
| Global market wrap | AP index tables and AP/Reuters stories (via syndicating sites) | Works |
| Global stock quotes | Google Finance, Stooq, cnbc.com, nasdaq.com, MarketWatch | None work: global % moves come only from dated reports |
| Ownership activity | NSE files plus StockScans getOwnershipActivity | Works |
| RBI releases | rbi.org.in pages and RSS | Blocked (20 runs); RBI news via listed outlets |
| SEBI | SEBI RSS | Works |
| Broker reports (Telegram) | Research Reports channel preview (t.me/s/researchreportss): broker PDFs with captions naming broker, company and upside | Works (captions only; image posts unreadable); views logged as unverified until a listed outlet confirms |
| Fast headlines (Telegram) | RedboxGlobal India preview (t.me/s/Indiaredboxglobal) | Works; no sources credited, so leads only |

## 5. State files

| File | Purpose | New in v5 |
|---|---|---|
| WL-Master.md | The 155 stocks in 20 groups, with tiers | Rebuilt 17 Dec; UNIMECH added the same evening |
| WL-Ecosystem.csv | The 360 map | Yes |
| WL-Brokers.csv | Every broker view, old and new | Yes |
| WL-Thesis.md | Thesis, KPIs, breakers per name | Yes |
| WL-Scorecard.csv | One-row view per stock | Yes |
| WL-Series.csv | Industry data as time series | Yes |
| WL-Misses.csv | What the briefs missed, why, and the fix | Yes |
| WL-Blueprint.md | This design | Yes |
| WL-Sources, Status, EventLog, Threads, Calendar, Rumours, Guidance, Dossier, Drivers, Tape, RunLog | As in v4; the calendar now includes linked entities' results; Tape also tracks Indian peers | Changed |

## 6. Runs

| Run | Time (IST) | What it does |
|---|---|---|
| Morning | 07:45 daily | Exchange lists, filings, news and broker sweep (Step N), the global and ecosystem tape (Step G), H names, regulation, data. Brief: 400-600 words, led by what overnight moves mean at the open |
| Evening | 19:30 daily | Everything in the morning plus prices and why the WL moved (ecosystem-first), the recall audit, rotation groups (about 30 names), and the map build (10 names). Brief: 1,000-1,400 words |
| Saturday | morning run | Deep dive: map build 35 names, theses, scorecard, slow ownership data, results-season prep, misses review, source tests |

Rotation (evening): Mon G1-G4 (capital markets, banks, fintech, IT); Tue G5, G6, G17 (power, defence, electronics); Wed G7, G8, G16, G18, G20 (autos, metals, jewellery, capital goods, Adani and aviation); Thu G9, G10, G12 (pharma, CDMO, healthcare); Fri G11, G13, G14, G15, G19 (chemicals, platforms, telecom, consumer, textiles).

## 7. Notifications

A run notifies you only when there is something to act on or a failure: a non-Noise item on HAL or POLICYBZR, any Call, a lead note, a broker rating change on a WL stock, supply or an index event within 3 days, StockScans not connected, or a store, core-source or run failure. Otherwise it stays silent and the brief waits in the store.

## 8. Open items for the owner

1. Connect the StockScans connector to both scheduled tasks ("WL Event Brief: Morning" and "WL Event Brief: Evening"). Without it, Step N falls back to web search, which returned stale pages on 17 Dec.
2. Done 17 Dec: Telegram channels added (Research Reports for broker notes, RedboxGlobal India for fast headlines).
3. Correct the HAL and POLICYBZR thesis drafts in WL-Thesis.md, and name any other stocks you hold or are close to buying (they become tier H or 1).
4. Decide whether to add a midday run (about 13:00) for same-day broker calls and intraday alerts.
5. A market-data connector for global quotes, if you have one, would replace report-based global price moves.
6. Confirm RAYMOND's group (StockScans files it under realty).
