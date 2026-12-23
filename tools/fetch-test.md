# Which ways of opening pages work in a scheduled run

Run on 23 Dec 2026, 11:39 to 11:41 IST, unattended, in the cloud. CORRECTION: this run was not unattended. The owner received a permission request and answered "always allow for this site". The run itself did not see it. The first fetches of a site took 19 to 27 seconds, which fits a wait for his answer; addresses that came from a web search opened in 2 to 3 seconds. So it is not shown that addresses from a prompt or a file open without approval.

Worked: WebFetch opened all 8 addresses tried (written in the prompt, time-tagged, from a repository file, from a search result), and WebSearch worked. Two untagged addresses came back as old stored copies; the time-tagged one was current.
Did not work: curl from Bash to tapetide.com, nsearchives.nseindia.com and www.sebi.gov.in (blocked by the session's network settings); curl did open the chatgpt.site desk page.

| # | Method | Address | Result | Seconds |
|---|---|---|---|---|
| 1 | ToolSearch | WebFetch, WebSearch, mcp__claude-code-remote__add_repo | first two loaded; add_repo not returned (no error text). The repository was already cloned, so it was not needed | 0 |
| 2 | WebFetch, address in prompt | https://tapetide.com/insight/company-filings | ok, but OLD: "retrieved_at: 2026-12-21 03:30 UTC (stored copy)" | 23 |
| 3 | WebFetch, address in prompt | https://nsearchives.nseindia.com/content/fo/fo_secban.csv | ok, but OLD: "retrieved_at: 2026-12-22 03:35 UTC (stored copy)", list for trade date 22-DEC-2026 | 19 |
| 4 | WebFetch, time tag in prompt | https://tapetide.com/insight/company-filings?r=202612231139 | ok, current (newest filing 23 Dec 11:34 IST) | 22 |
| 5 | WebFetch, own time tag | https://tapetide.com/insight/company-filings?r=202612231141 | ok, current (newest filing 23 Dec 11:34 IST) | 21 |
| 6 | WebFetch, address from wl/WL-SectorSites.csv row 1 | https://www.indianchemicalnews.com/news/news_list | page opened, answer dropped: "The small, fast model that reads the content quoted too long a passage, so its answer was dropped. Try again with a prompt that asks for facts, not exact wording." | 27 |
| 7 | WebFetch, same address, prompt asking for facts | https://www.indianchemicalnews.com/news/news_list | ok, current (newest item 23 Dec) | 6 |
| 8 | WebFetch, address from wl/WL-SectorSites.csv row 2 | https://chemicalweekly.com/latestnews | ok (item dates not checked) | 26 |
| 9 | WebSearch, standard | "tapetide company filings NSE BSE" | ok, 20 links | 6 |
| 10 | WebSearch, standard | "NSE F&O ban list today" | ok, 19 links, many from 2024 | 5 |
| 11 | WebFetch, address from search 9 | https://tapetide.com/stocks/RPEL.md | ok, current (page generated 23 Dec 11:40 IST) | 3 |
| 12 | WebFetch, address from search 10 | https://www.kotakneo.com/futures-and-options/nse-fno-ban-list/ | opened, but no use: "retrieved_at: unknown (stored copy)", no stock names or date in the text | 2 |
| 13 | curl | https://tapetide.com/insight/company-filings | 000, "curl: (56) CONNECT tunnel failed, response 403" | 0.2 |
| 14 | curl | https://nsearchives.nseindia.com/content/fo/fo_secban.csv | 000, "curl: (56) CONNECT tunnel failed, response 403" | under 0.1 |
| 15 | curl | https://www.sebi.gov.in/sebirss.xml | 000, "curl: (56) CONNECT tunnel failed, response 403" | under 0.1 |
| 16 | curl | https://niveshak-research-desk.shivam-ufony.chatgpt.site/index.html | ok, 200 | 0.8 |

Rows 2 to 6 and 8 were sent together, so their times may include waiting. The tag in row 5 was a minute or two ahead of the clock.
