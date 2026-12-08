# Job sets for 3 public job-seekers: method

Collected 5-6 Dec 2026 (IST). These are facts only. No fit ratings, applications or contacts were made.

## Files
- `tim-mccune.md`: Director, Sr Director or Head of Engineering in agentic AI or platform engineering. LA or remote.
- `gunnar-tapper.md`: Sr Director, VP or Head of Engineering in data platforms, distributed systems or streaming. US, remote OK.
- `tracy-wong.md`: remote VP, Head or Sr Director of Product at mission-driven B2B SaaS.

## How the jobs were found
1. I pulled about 287 public ATS boards (Greenhouse, Ashby and Lever) through their JSON APIs, about 16.5k postings, and filtered titles by level and function. Script: scratchpad `sweep.py` / `filt.py`.
2. I ran Exa searches through `C:/Users/Lenovo/tools/web/search.py`, using `site:` queries on job-boards.greenhouse.io, jobs.ashbyhq.com and jobs.lever.co plus free-text queries. Aggregator hits (Built In, LinkedIn, Simplify and others) were used only to find the employer's own posting.
3. No Firecrawl or paid tools were used, and no logins.

## How each job was checked as live (5-6 Dec 2026)
- **Greenhouse**: `GET https://boards-api.greenhouse.io/v1/boards/<board>/jobs/<id>?pay_transparency=true`. 200 means live, 404 means closed. The response gives `updated_at`, `first_published` and pay ranges.
- **Ashby**: `GET https://api.ashbyhq.com/posting-api/job-board/<org>?includeCompensation=true`. The job is live only if its id appears in the board list. The response gives `publishedAt` and the comp summary.
- **Lever**: `GET https://api.lever.co/v0/postings/<org>/<id>`. 200 means live. `createdAt` (epoch ms) was converted to a date.
- **Workday**: `GET https://<tenant>.<wdN>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/job/<path>` with a browser User-Agent. The job counts as live when `canApply: true`; the response gives `postedOn` and `startDate`. A 403 "permission denied" together with absence from the tenant's job search meant the job was closed.
- **Rippling ATS / company page**: page fetched with `read.py --via crawl4ai`. Live means the page rendered with an "Apply now" button.

## Postings found closed (excluded)
- CreatorIQ, Director of Engineering, Agentic AI & Architecture (LA): Ashby id not on board.
- Lightspeed Commerce, Sr Director, Agentic Engineering: Ashby id not on board.
- Toast, Sr Dir Eng, Developer & Agent Experience (GH 7977158): 404.
- Reddit, Director of Eng, Developer Productivity (GH 7947591): 404.
- Apollo, Sr Director Eng, Native Data (GH 6199327004): 404.
- ServiceTitan, Sr Director PM, Accounting (Workday JR115239): 403 and not in the job search.
- Excluded on location: Starburst Head of Eng AI Platform (India), Everway VP Product (UK remote), BlueCat VP Eng Network Observability (Ontario).

## Rules followed
- Team sizes, reporting lines and must-haves are taken only from the posting text. Anything missing is written as "not stated".
- "Level" means the title level against the client's target: on-target, one up, one down, or near-miss function.
- Company size or stage comes from the posting where possible. Otherwise it is a widely known fact (public or private), marked "(general knowledge)".
