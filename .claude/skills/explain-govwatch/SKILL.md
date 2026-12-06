---
name: explain-govwatch
description: Explain how GovWatch (Civic Issue India) works from first principles — the problem, the idea, the five parts (catch, sort, judge, match, show), how one complaint travels from a post on X to the dashboard, costs, and honest limits. Use when the founder asks to explain, pitch, present, walk through, onboard someone to, or "show how GovWatch works", for any audience (government official, investor, developer, resident, journalist), or asks for a write-up, one-pager, script, email, deck outline or diagram describing the project.
---

# Explain GovWatch

Turn GovWatch into an explanation that anyone can read once and understand: what problem it solves, the idea, the parts, and how data reaches the dashboard. The goal is that the reader can then form their own view on how it *should* work.

## Sources of truth (read these, don't rely on memory)

1. `docs/HOW_IT_WORKS.md`: the master explanation. Start from it.
2. Live numbers: run `python3 .claude/skills/explain-govwatch/scripts/stats.py` from the repo root. **Always use these figures**, never ones remembered from earlier sessions. If they differ from `HOW_IT_WORKS.md`, update that doc's figures and its "taken on" date.
3. Only for detail you need: `docs/ARCHITECTURE.md` (pipeline), `docs/product/USER_FLOWS.md` (site and users), `docs/product/FILING_AGENT.md` (what's next), `.github/workflows/refresh.yml` (schedule), `docs/CHANGELOG.md` (latest state).

If code and docs disagree, trust the code and say so.

## The spine: always explain in this order

1. **The problem.** Residents complain publicly on X. Nobody collects it, most matching posts are noise, and finding the responsible official across BBMP/GBA, BESCOM, BWSSB and traffic police, in 369 wards, is hard.
2. **The idea, in one sentence.** Treat public posts as a free stream of civic reports: catch them, drop the noise, work out what and where, attach the responsible official, show it on one page.
3. **The five parts.** For each one, give its name, what it does in one line, and the file:
   - Catch: `fetch_tweets.py`, X API, only new posts (`since_id`)
   - Sort: `process_issues.py`, keyword rules → category, severity, area/ward
   - Judge: `filter_issues.py`, Claude Haiku says yes/no; verdicts saved forever; keep when unsure
   - Match: `data/officials/`, ward directory and routing rules
   - Show: the static website (Complaints, Insights, Report a problem, Find officials)
   - plus the daily scheduler (GitHub Actions, about 6 AM IST)
4. **One complaint, end to end.** A concrete walk-through (see section 4 of the master doc). Make clear it's an illustration, not a real post.
5. **Why it's built this way.** No server, no database, $0 hosting; AI only where rules fail; never pay for or judge the same post twice.
6. **Numbers.** Posts fetched → judged → kept, the top categories, and the size of the officials directory.
7. **Honest limits and open decisions.** Vague locations, severity based on likes, English only, the 7-day window, no direct filing yet.
8. **What's next.** The filing agent, described by its real status (planning and prototype; awaiting permission).

## Fit it to the audience

| Audience | Lead with | Go light on |
|---|---|---|
| Government official | What they see for their department, routing and escalation, `?role=` link | Code, AI details |
| Investor or funder | Problem size, the 4-in-5 noise figure, near-zero cost, the roadmap | File names |
| Developer | The pipeline diagram, file names, data model, verdict cache, limits | Pitch language |
| Resident | Report a problem: the 5 steps, and the fact that the site hands over rather than files | Pipeline internals |
| Journalist or researcher | Where the data comes from, how noise is removed, the limits, CSV export | Roadmap |

If no audience is named, write for a smart non-technical reader and ask nothing.

## Style rules

- Plain English, short sentences, no jargon without a one-line meaning ("API: the doorway X gives programs to read posts").
- One diagram: the five-part flow from the master doc, as a text diagram, Mermaid, or a drawn graphic for pages and decks.
- Be confident about real strengths (it costs almost nothing, it removes about 80% noise, there's a 369-ward directory), but **every claim must match the data or code**. Never invent users, officials' adoption, results or partnerships. Say what is planned as planned.
- Name the open decisions as questions the reader can weigh in on, not as excuses.
- Keep the founder's personal details out of anything meant for sharing.

## Output formats

- **Chat answer / email**: problem → idea → five parts (one line each) → numbers → limits, in under about 400 words.
- **One-pager or doc**: follow the spine fully; use the master doc's tables.
- **Deck**: one slide per spine step (8 slides), with the flow diagram on slide 3.
- **Talk script**: about 2 minutes, spoken style, with the walk-through as the story.
- **Page or artifact to share**: the five-part flow as the main graphic, then the sections in spine order.

After producing anything new and lasting in the repo, log it in `docs/CHANGELOG.md` (and `docs/BUILD_LOG.md` for new files), as `CLAUDE.md` requires.
