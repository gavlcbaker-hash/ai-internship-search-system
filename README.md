# AI Internship Research System

I needed a Summer 2027 internship, and my school requires one to graduate. Searching job boards by hand was slow: postings close quickly, and half of them turn out to need a master's degree. So I built a system that does the research and ranking for me. The agents find and check postings and draft materials. I decide where to apply, rewrite and edit every cover letter, and send each application myself.

I built it in November 2026 with Claude Code. I set the goals, the rules and the scoring, decided what each view should show, and reviewed the output. Claude Code wrote most of the code.

**[Try the live demo](https://gavlcbaker-hash.github.io/ai-internship-search-system/dashboard/demo.html)** (sample data, no sign-in).

![Today view of the dashboard](docs/dashboard-today.jpg)

## What it does

1. **Finds roles.** A scheduled agent runs every 2 days. It searches the web and public job-board APIs (Greenhouse, Ashby, Lever, Workday), skips anything already tracked, and only adds a role after confirming it is open on the employer's own site.
2. **Screens and scores them.** Each role gets a fit score from six weighted factors (analytical skills, experience, eligibility, career fit, location, leadership) and a tier. Roles that need a master's, a CS degree or a different graduation year are removed, with the reason recorded.
3. **Drafts application materials.** For each role, a Python builder makes a one-page resume variant (product, analytics or operations) and a first-draft cover letter for that posting, as Word and PDF files. The drafts follow a style guide based on a letter I wrote myself, and I edit each one before it goes out.
4. **Plans the work.** A dashboard ranks every open role and schedules what to send each day.

## The dashboard

One HTML page with a small shared database. The main views:

- **Today:** the 10 roles with the best estimated odds, plus deadlines coming up.
- **Game plan:** every open role in the order to apply, each with a send date. It is planned day by day with a daily limit, holidays off, and deadlines slotted first. Each card has the posting link and buttons to save that role's resume and cover letter.
- **Best odds:** an estimated interview and offer chance for each role, with the reasons shown as chips (fresh posting, Bay Area, strong fit, selective company).
- **Applied:** days since each application and the next step (wait, follow up, check the portal).

![Game plan view](docs/dashboard-game-plan.jpg)

## Product decisions

- **Verify before adding.** A role only goes in after the employer's own site or job system confirms it is open. Aggregator listings are leads, not sources. When I checked every link on 2026-11-24, 198 of 203 already pointed to the employer, and I fixed the other 5.
- **Remove, don't delete.** Closed or ineligible roles are archived with a reason and can be restored. That keeps the history and stops the search agent from adding them again.
- **Rank by what matters to me.** My school only gives credit for on-site internships in approved regions, so the plan ranks Bay Area on-site roles higher and fully remote roles lower, even when the remote role scores well on fit.
- **Respect company limits.** Some companies cap applications (TikTok allows 2 in total; Zipline allows 3 per 30 days). The plan also holds me to 1 application per small startup and 3 per larger company, since one person often reads every application at a small company.
- **Odds are estimates.** The offer chance is an interview estimate times about 30%. It is a ranking tool, not a prediction, and the dashboard says so.

## Numbers (as of 2026-11-30)

| | |
|---|---|
| Roles tracked since 2026-11-08 | 336 at 200 companies |
| Removed after screening (closed, ineligible, over a company limit, duplicate) | 114 |
| Open roles | 222 |
| Roles with drafted materials ready to review | 205 |
| Roles added by the scheduled agent | 82 over 8 runs (7 succeeded, 1 failed offline) |
| Applications sent (each one reviewed and sent by me) | 19 |

## What's in this repo

```
dashboard/
  index.html          the dashboard as it runs on claude.ai (needs the artifact runtime)
  demo.html           the same page running on sample data, no account needed
  demo-shim.js        stands in for the runtime's database
  sample-data.json    30 real public postings (status reset, no personal notes)
builder/
  build_packages_v4.py  drafts a resume + cover letter per role (python-docx)
  resume_v4.py          resume variants by track; contact details are placeholders
  docx_to_pdf.py        converts to one-page PDFs (reportlab)
  example_packages.py   example input
agents/
  search-agent-prompt.md  the scheduled agent's instructions
```

## Run it

Dashboard demo:

```bash
cd dashboard && python3 -m http.server 8000
```

Then open http://localhost:8000/demo.html.

Package builder:

```bash
pip install python-docx reportlab
cd builder
PKG=example_packages IDX=out/index.json python3 build_packages_v4.py out
python3 docx_to_pdf.py out/*/*.docx
```

## What I'd do next

- **Check the odds model against real results.** Once replies come in (January to March 2027), compare predicted interview rates with actual ones and adjust the weights.
- **Track response time by company type,** so the follow-up reminders match how fast each kind of company replies.
- **Make it reusable.** Move my profile and rules into one config file so another student could run it.

## Tools

Claude Code, Claude (scheduled agents), Python (python-docx, reportlab), JavaScript, HTML/CSS, Greenhouse / Ashby / Lever / Workday public APIs.
