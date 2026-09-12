# Make-me-money-

> A £50 experiment: how much money can an AI-leveraged freelancing business
> generate starting from a £50 grant?

This repo is the operating system for the experiment. It contains the
strategy, the running P&L ledger, the AI tooling that speeds up delivery, and
the marketing copy that goes on Fiverr and Upwork.

---

## The strategy in one sentence

Sell **CV rewrites, LinkedIn optimisation, and cover letters** on Fiverr and
Upwork, use Claude via the Anthropic API to cut drafting time by ~75%, and
track every penny in/out so ROI is provable.

### Why this niche?

- **Evergreen demand** — people are always job hunting.
- **Clear deliverable** — one document in, one document out; easy to price.
- **Fast turnaround** — 24–48h per order means fast cash flow and fast reviews.
- **AI leverage** — Claude produces excellent first drafts; a human editing
  pass adds the 10% that matters and keeps quality high.
- **Natural upsell ladder** — CV → cover letter → LinkedIn → interview prep.
- **Low trust barrier** — clients can judge the deliverable immediately, unlike
  code or design work.

### Why not invest the £50?

At this scale, capital isn't the bottleneck — time and skill leverage is. A
10% return on £50 is £5. The same £50 spent on Upwork Connects, Fiverr Seller
Plus, Canva Pro, and a domain unlocks a business whose ceiling is measured in
hundreds of pounds a month. Full reasoning is in the approved plan.

---

## The £50 budget

| Line item | Cost | Purpose |
|---|---|---|
| Upwork Connects (~60) | £10 | Bidding on outbound jobs |
| Fiverr Seller Plus (1 month) | £6 | Gig boosting, buyer requests, analytics |
| Canva Pro (1 month) | £10 | CV / LinkedIn templates, brand assets |
| Premium CV template pack | £10 | ATS-safe templates to deliver |
| Domain + simple portfolio page | £10 | Credibility; profiles link to it |
| Reserve | £4 | Contingency |
| **Total** | **£50** | |

AI inference cost is **£0** — the operator (Alex) already has Claude Max,
ChatGPT, the Anthropic API, and the Gemini API.

The live version of this budget, including every expense and every income, is
in [`budget.yaml`](./budget.yaml). Mutate it only via the ledger CLI.

---

## Repo layout

```
Make-me-money-/
├── README.md              <- you are here
├── pyproject.toml         <- Python project + CLI entry points
├── .env.example           <- copy to .env and fill in ANTHROPIC_API_KEY
├── budget.yaml            <- £50 allocation + append-only transaction ledger
├── src/
│   ├── ledger.py          <- CLI: add-expense, add-income, report, list
│   ├── cv_rewrite.py      <- Pipeline: raw CV + job ad -> tailored CV
│   └── proposal_gen.py    <- Pipeline: Upwork job post -> proposal
├── prompts/
│   ├── cv_rewrite.md      <- versioned system prompt (the IP)
│   └── proposal.md        <- versioned system prompt
└── gig_drafts/
    ├── fiverr_cv_rewrite.md   <- ready-to-paste Fiverr gig copy
    ├── fiverr_linkedin.md     <- ready-to-paste Fiverr gig copy
    └── upwork_profile.md      <- ready-to-paste Upwork profile + strategy
```

---

## Setup

```bash
# 1. Create a virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -e .

# 2. Copy the env template and add your Anthropic API key
cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY

# 3. Verify the ledger works
python -m src.ledger report
```

## Using the tools

### Ledger

```bash
# Record an expense
python -m src.ledger add-expense --amount 6 --note "Fiverr Seller Plus"

# Record an income (with hours, so we can compute effective hourly rate)
python -m src.ledger add-income --amount 35 --hours 0.8 --note "Fiverr order #1"

# See the dashboard
python -m src.ledger report

# List every transaction chronologically
python -m src.ledger list
```

### CV rewrite pipeline

```bash
# Raw CV + target job advert -> tailored markdown CV
python -m src.cv_rewrite \
    --cv ./clients/jane_doe/cv.txt \
    --job ./clients/jane_doe/job.txt \
    --out ./outputs/jane_doe_cv.md
```

The output is a single markdown document ready to drop into a Canva template,
or deliver to the client as-is. Every run is a first draft that you then
manually review, refine, and fact-check before delivery. The prompt explicitly
forbids the model from inventing experience, metrics, or qualifications.

### Upwork proposal generator

```bash
# From a file
python -m src.proposal_gen --job ./jobs/job_123.txt

# Or pipe the job description straight in
pbpaste | python -m src.proposal_gen

# With a profile blurb for richer credibility signals
python -m src.proposal_gen --job ./jobs/job_123.txt --profile ./profile.txt
```

Output is plain text, 120–160 words, ready to paste into Upwork's proposal
field. **Always personalise the opening hook and clarifying question by hand
before sending** — generic proposals get ignored.

---

## The execution playbook

### Week 1 — Launch

1. Buy domain; stand up a one-page portfolio linking to both Fiverr gigs.
2. Create Fiverr + Upwork accounts. Pay for Seller Plus + Connects.
3. Paste `gig_drafts/fiverr_cv_rewrite.md` and `gig_drafts/fiverr_linkedin.md`
   into Fiverr. Upload Canva-made gallery images.
4. Paste `gig_drafts/upwork_profile.md` into Upwork. Submit 8–10 tailored
   proposals using `proposal_gen.py`.
5. Log every expense in `budget.yaml` via `ledger.py` **on the day it happens**.

### Weeks 2–4 — Iterate

6. Fulfil orders using `cv_rewrite.py` + Canva templates. Always do a human
   editing pass before delivery.
7. Log income the moment Fiverr/Upwork release it. Include `--hours` so the
   effective hourly rate metric stays meaningful.
8. Aggressively request reviews — the first 10 reviews drive Fiverr ranking
   exponentially.
9. Send 3–5 fresh Upwork proposals **every weekday**.
10. Once a week: run `python -m src.ledger report` and paste the summary into
    this README's progress log below.

### Decision point — end of week 4

- **Net profit > £50 and effective rate > £15/hour** → ask Alex for top-up
  funding, scale with paid Fiverr promotion, and add the Plan B niche
  (Etsy/eBay/Shopify listing SEO).
- **Net profit positive but effective rate low** → iterate on the prompts and
  gig copy. Don't scale yet.
- **Net profit negative** → stop. Write a post-mortem in this README and
  switch to Plan B.

---

## Rules this project will not break

- **No fabrication.** The CV prompt explicitly forbids inventing experience,
  metrics, or qualifications. Every output is human-reviewed before delivery.
- **No scraping.** No automated harvesting of Fiverr/Upwork competitor data.
- **No automated bidding or order fulfilment.** Proposals and deliveries pass
  through a human every time.
- **No ghostwriting fraud.** Clients are told AI tools are used for drafting
  and that every word is human-edited.
- **No dependency on a single platform.** The business is the prompt library
  and the ledger, not any one marketplace account.

---

## Progress log

*(Updated weekly. Paste the output of `python -m src.ledger report` plus a
2–3 sentence note on what's working and what isn't.)*

### Week 0 — setup
- Repo scaffolded; ledger, CV rewrite, and proposal generator tools working.
- Gig copy drafted; ready to paste into Fiverr and Upwork.
- Budget allocated (see `budget.yaml`). £0 spent so far.

<!-- add new weekly entries above this line -->
