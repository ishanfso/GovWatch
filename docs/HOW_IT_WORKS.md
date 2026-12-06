# How GovWatch Works

A first-principles explanation: the problem, the idea, the parts, and how one complaint travels from a resident's phone to an official's screen.

Figures marked *(live)* are refreshed by `python3 .claude/skills/explain-govwatch/scripts/stats.py`. The ones below were taken on 2026-12-06.

---

## 1. The problem

Bengaluru residents already complain in public. Every day people post on X (Twitter) about potholes, power cuts, garbage, water cuts and flooding, often tagging a department.

Those posts go nowhere useful:

- **Nobody collects them.** They are scattered across thousands of accounts and hashtags.
- **Most posts are noise.** For every real complaint there are news items, political visits, weather alerts and campaigns that use the same words.
- **The right person is hard to find.** One street involves several bodies: the city corporation (BBMP/GBA) for roads and garbage, BESCOM for power, BWSSB for water, and the traffic police. Each one is split into zones, divisions and 369 wards, with different officers in each.

So a resident doesn't know who to contact, and an official can't see what people are saying.

---

## 2. The idea

> Treat public posts as a free, constant stream of civic reports. Catch them, throw away the noise, work out what and where each one is, attach the official responsible, and show the result on one page.

Three choices make it cheap and simple:

1. **No server and no database.** The website is plain files on GitHub Pages. The "database" is a set of JSON files in the repository. Hosting costs nothing.
2. **A robot does the daily work.** A scheduled GitHub job runs the pipeline every morning and saves the results back into the repository.
3. **AI only where rules fail.** Simple keyword rules do the sorting. A small, cheap Claude model handles the one hard question: is this a genuine complaint?

---

## 3. The parts

```
 X / Twitter
     │  1. CATCH    scripts/fetch_tweets.py      → data/raw_tweets.json
     ▼
 Raw posts
     │  2. SORT     scripts/process_issues.py    → category, severity, area, ward
     ▼
 Sorted posts (still noisy)
     │  3. JUDGE    scripts/filter_issues.py     → Claude Haiku: "real complaint?"
     ▼                                             verdicts saved in data/filter_verdicts.json
 data/issues.json   (clean complaints only)
     │
     │  4. MATCH    data/officials/*.json        → who is responsible in this ward
     ▼
 5. SHOW   the website (Complaints · Insights · Report a problem · Find officials)
```

The scheduler sits around all of this: `.github/workflows/refresh.yml`.

### Part 1: Catch (`scripts/fetch_tweets.py`)

- Asks the X API (paid "Basic" plan, about $100 a month while fetching) a fixed set of searches: Bengaluru plus words like pothole, power cut, BESCOM, water supply, garbage, waterlogged, traffic signal, and posts tagging the mayor.
- Asks only for posts **newer than the last one it has** (`since_id`), so the same post is never paid for twice.
- Appends new posts to `data/raw_tweets.json`.

### Part 2: Sort (`scripts/process_issues.py`)

Plain rules, no AI:

| Question | How it's answered |
|---|---|
| What kind of problem? | Keywords → one of 8 categories: Roads, Water, Electricity, Waste, Parks, Traffic, Flooding, Other |
| How urgent? | Likes + reposts: 50 or more = high, 10–49 = medium, under 10 = low |
| Where? | The post is scanned for neighbourhood names (Koramangala, Whitefield…), then matched to a ward |

Keyword rules are fast but blind: "Ex-PM visits Cubbon Park" contains "park", so it is wrongly sorted as a Parks complaint. That is what Part 3 fixes.

### Part 3: Judge (`scripts/filter_issues.py`)

- Sends posts to **Claude Haiku** in batches of 20, asking: *"Is this a genuine civic complaint a citizen wants the government to fix?"* Answer: yes or no.
- The rules part of the request is cached, which makes each run about 85% cheaper. A run costs roughly 5–10 cents.
- **Every verdict is saved** in `data/filter_verdicts.json`. A post is judged once, ever.
- **When unsure, keep it.** If an answer comes back incomplete, the post stays. Showing a borderline post is better than losing a real complaint.
- A backup of everything before filtering is kept in `data/issues_unfiltered.json`.

| Removed (examples) | Kept (examples) |
|---|---|
| "BESCOM declares 18% dividend" (financial news) | "BWSSB water supply cut for 48 hours in HSR Layout, no communication" |
| "IMD issues yellow alert for Bangalore" (forecast) | "Ground floor completely waterlogged in BTM Layout. Drainage not working" |

*(live)* So far: **4,989 posts judged, 3,977 thrown out, 1,012 kept.** About four in five posts that match the keywords are not complaints.

### Part 4: Match (`data/officials/`)

A hand-built directory of who is responsible for what, in 15 JSON files:

- **`wards.json`**: all 369 wards, each with its councillor, MLA, MP, garbage, power, water and traffic contacts.
- **`issue_routing.json`**: 10 problem types, each with a first contact, who to copy, two escalation levels, the elected representative, and the expected fix time. Example: *garbage not collected* → ward garbage inspector first, copy the health officer and councillor, escalate to the zonal engineer and then the commissioner, expected in 24–48 hours.
- Department directories: 428 BBMP email entries, 198 ward-level garbage inspectors, 484 BESCOM units, 122 BWSSB stations, 36 MLAs, 3 MPs, 66 traffic police stations.
- **`official_channels.json`**: the official app, helpline or WhatsApp for each problem type (Sahaaya, BESCOM 1912, BWSSB 1916…), each with a "last checked" date.

### Part 5: Show (the website)

The browser downloads the JSON files directly and builds the page itself. There is no server in between.

- **Complaints**: list (most urgent first), map, and Insights (totals by department, corporation, ward, type and week). `?role=bescom` (or `bbmp`, `bwssb`, `btp`) opens one department's view. Export to CSV.
- **Report a problem**: a 5-step path for a resident: what's wrong → where → who's responsible → complain officially (pre-written text, then the official app, call, WhatsApp or email) → what to do if it isn't fixed.
- **Find officials**: look anyone up by ward or name.
- Email buttons open a pre-filled Gmail message to the right person, with the next person up copied in.
- Sign-in is switched off for now: anyone can use everything except admin, and status changes are saved in their own browser.

### The scheduler (`.github/workflows/refresh.yml`)

Every day at about 6:07 AM IST, GitHub runs: Catch → (stop here if nothing new) → Sort → Judge → save and publish. If the X API refuses every search, the job fails loudly instead of quietly publishing nothing.

---

## 4. One complaint, start to finish

1. 8:40 PM: a resident posts *"No power in HSR Layout sector 2 for 5 hours @NammaBESCOM"*.
2. Next morning, 6:07 AM: the scheduler starts. **Catch** finds the post because it matches "Bengaluru + BESCOM / power".
3. **Sort** labels it *Electricity*, *low* severity (few likes yet), area *HSR Layout*, and finds its ward.
4. **Judge**: Claude answers "yes, a genuine complaint". The verdict is saved forever.
5. The updated `issues.json` is committed and GitHub Pages publishes it within minutes.
6. A BESCOM officer opens `dashboard/?role=bescom`, sees the complaint, opens it, sees the ward's BESCOM section officer and the escalation path, and clicks **email**.
7. A neighbour with the same problem uses **Report a problem**, gets the 1912 helpline and WhatsApp, and a ready-to-paste complaint.

---

## 5. What it costs

| Part | Cost |
|---|---|
| Website hosting (GitHub Pages) | $0 |
| Database (JSON files in the repo) | $0 |
| Maps (OpenStreetMap + Leaflet) and charts (Chart.js) | $0 |
| Daily scheduler (GitHub Actions) | $0 |
| AI filter (Claude Haiku) | about 5–10 cents a run |
| X API (Basic) | about $100 a month while fetching; $0 when paused |

---

## 6. Honest limits: decisions still open

| Limit | Why it matters | Possible fix |
|---|---|---|
| *(live)* 365 of 1,012 complaints only say "Bangalore", and 114 have a ward number | Hard to route to a ward | Better place detection; ask Claude to extract location |
| *(live)* 1,001 of 1,012 are "low" severity | Severity by likes rarely flags anything | Score by content (danger, duration, people affected) |
| English only | Kannada complaints are missed | Add Kannada search terms and translation |
| X search sees only the last 7 days | Gaps if the job stops for a week | Keep the daily run healthy |
| Officials don't file it themselves yet | The site hands over; it doesn't lodge | The planned filing agent (see `docs/product/FILING_AGENT.md`) |
| Contact data ages | Officers get transferred | Re-check every few months |

---

## 7. What's next

See [[ROADMAP]]. The biggest planned step is the **filing agent**: with the resident's permission and their own OTP, it would file the complaint on Karnataka's official portal and return an official grievance number. It's at the planning and prototype stage. Permission emails to the portal owners are awaiting a reply.
