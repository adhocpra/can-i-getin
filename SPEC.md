# Can I Get In? — Product Spec

*Web-first. Responsive web app, deployable free on Cloudflare Pages.
No native app / App Store work for now; a native shell can come later
from the same backend and scoring engine if the web product earns it.*

## 1. The student

First-time international applicants, starting with Nepal / South Asia →
US bachelor's degrees. Budget-sensitive, often no counselor, deciding
with family. Every feature is tested against that person, not "all
students everywhere."

The three questions they actually ask, per school:

1. **Can I get in?** — Reach / Match / Likely band
2. **How much scholarship?** — aid range + estimated net cost
3. **Is it my best fit?** — transparent weighted fit score they can re-weight

## 2. MVP screens (web, responsive, mobile-first)

1. **Profile quiz** (~2 min): country, degree level, field of study,
   GPA (with % / division conversion help for Nepali boards), SAT/ACT
   or "not taken yet", annual budget in USD (NPR converter shown),
   priorities (cheapest / best outcomes / big city / Nepali community).
2. **Shortlist**: 10 schools, each card answering all three questions,
   with band variety guaranteed (at least one Reach, Match, Likely).
3. **School detail**: full numbers, where each number came from,
   confidence labels, deadlines, aid reality, international share,
   graduation rate, earnings, cost breakdown in USD + NPR.
4. **Compare**: side-by-side saved schools.
5. **Deadline tracker**: application, scholarship, I-20, visa interview
   dates with email reminders (web push later).
6. **Cost calculator**: tuition + living + insurance − aid range,
   4-year total, NPR conversion.

Later: AI profile sharpener, people-to-reach-out, accounts/saved
shortlists, master's track.

## 3. Scoring formulas

Prototype implementation: `pipeline/score.py` (mirrored in `web/` JS).
These formulas are deliberately simple and explainable; every output
shows its basis in plain words.

### 3.1 Chance band (Reach / Match / Likely — never a fake %)

Internal score 0–1, shown only as a band:

- Base from overall admit rate: `0.05 + 0.95 × admit_rate`
- Test-score adjustment: student SAT positioned against the school's
  admitted 25th–75th percentile range; above the 75th adds up to
  +0.25, below the 25th subtracts up to −0.30. ACT converted via
  College Board concordance. No score / no school range → no
  adjustment, confidence drops.
- GPA nudge: `clamp((gpa − 3.3) × 0.15, −0.10, +0.10)` — small,
  because no public bulk source has per-school GPA distributions.
- Bands: ≥ 0.65 Likely, 0.38–0.65 Match, < 0.38 Reach.

Known limit, stated in the UI: admit rate is the **overall** rate.
No free bulk source breaks out international admit rates; at selective
schools the international rate is often much lower. Confidence:
medium-high (rate + score range), medium (rate + average score),
low (rate only).

### 3.2 Scholarship range + net cost

- Sticker cost for internationals: cost of attendance, adjusted to
  out-of-state tuition at public universities.
- Expected institutional grant =
  `P(grant) × avg grant × 0.55`, from IPEDS SFA full-time first-time
  data. The 0.55 discount exists because that data is mostly domestic
  students and federal/state aid is closed to internationals;
  institutional merit aid is the main door.
- Strength adjustment: SAT at/above the school's 75th percentile
  × 1.35; below the 25th × 0.6.
- Shown as a **range**: `[0.4 × expected, 1.6 × expected]`, capped at
  sticker cost. Net cost estimate = sticker − expected.
- No grant data → assume full price, confidence low, said plainly.
- Hard budget gate: if even the optimistic net cost exceeds
  1.6 × budget, the school is excluded from the shortlist.

### 3.3 Fit score (0–100, transparent, re-weightable)

Components (each 0–1, shown on the card):

| Component | Default weight | Basis |
|---|---|---|
| Affordability | 35 | estimated net cost vs budget |
| Chance | 25 | internal chance score |
| Outcomes | 20 | graduation rate + median earnings 10 yrs out |
| Community | 10 | international student share (sweet spot 3–15%) |
| Size | 10 | gentle preference for 2k–25k undergraduates |

Students pick a priority preset (Cheapest / Balanced / Best outcomes /
Community) which changes weights; ranking reshuffles live. The
breakdown is always visible — no black box.

## 4. Data sources (all free, bulk, no account)

| Field | Source | Coverage in prototype* |
|---|---|---|
| Name, city, state, control, degree level | College Scorecard | 100% |
| Admit rate (overall) | College Scorecard `ADM_RATE` | 30.5% of all rows |
| SAT/ACT admitted ranges | College Scorecard | ~15% |
| Tuition in/out-of-state, cost of attendance | College Scorecard | ~52–58% |
| International share of undergrads | College Scorecard `UGDS_NRA` | 87.3% |
| Graduation rate (overall + nonresident cohort) | College Scorecard `C150_4`, `C150_4_NRA` | 36% / 26% |
| Median earnings, grad debt | College Scorecard | 84% / 76% |
| Institutional grant % and average | IPEDS SFA2223 `IGRNT_P/A` | 82% / 59% |

*Coverage is over all 6,272 Scorecard rows (incl. grad-only, 2-year,
closed). The shipped universe is **1,795 schools**: all operating,
four-year, bachelor's-predominant, degree-granting institutions with
any cost data (missing admit/SAT kept, labelled low-confidence).
Community colleges (906) ship as a separate kind=cc set shown only
under the transfer pathway. Excluded: two-year without associate
degree, graduate-only/certificate-only, closed, distance-only,
federal service academies, no cost data. The earlier
1,181 count additionally required admit rate + 800+ undergraduates.

Releases used: College Scorecard bulk file dated 2026-11-02
(`Most-Recent-Cohorts-Institution_11022026.zip`), IPEDS SFA2223
(2022-23; SFA2324 bulk zip returned 404 on 2026-12-12).

Planned additions, still free: SEVP school list (can the school issue
I-20s?), STEM CIP list (36-month OPT eligibility), IPEDS completions
by field (does the school actually graduate CS students?), Common
Data Set nonresident aid where schools publish it.

## 5. Honesty / confidence rules (non-negotiable)

1. Bands and ranges, never precise-looking percentages or dollar
   figures the data can't support.
2. Every number carries its source and a confidence label
   (low / medium / medium-high) in the UI.
3. Missing data lowers confidence; it is never silently imputed.
4. Aid estimates say "estimate" and explain the domestic-data proxy.
5. Admit bands say "overall admit rate" until an international rate
   source exists.
6. No school is recommended that cannot plausibly enroll the student:
   online-only, territory, and federal service academy exclusions are
   in the pipeline; SEVP verification is a planned hard filter.
7. Religious-affiliation and similar fit factors are disclosed, not
   hidden (e.g. BYU, College of the Ozarks appear in prototype output
   on numbers alone — the UI must flag affiliation).

## 6. AI features (phase 2) + integrity lines

- **Profile sharpener**: reads the profile like an admissions officer,
  names the weakest point and one fix for the next 3 months, re-scores
  the shortlist as the profile improves. Essay feedback = structure,
  clarity, clichés. **Never writes the essay.**
- **People to reach out to**: alumni/current students from the
  student's country via public sources only (university ambassador
  pages, student association pages, public profiles). AI drafts a
  short, specific outreach message; **the student reviews and sends it
  themselves** from their own account. No scraping private data, no
  messaging on the student's behalf.
- AI cost control: per-user caps, cached school summaries, small
  models for drafts. Free tier first; premium covers heavy use.

## 7. Monetization (later, not v1)

1. Freemium: shortlist + bands free; premium unlocks full scholarship
   breakdowns, unlimited comparisons, AI coach sessions, deadline
   alerts (e.g. $4.99/mo or an application-season pass).
2. Premium parent report (one-time PDF) — parents are often the buyers.
3. Counselor / test-prep referrals once there's traffic and trust.

## 8. Build + deploy plan (free)

- Frontend: static responsive web (vanilla JS prototype in `web/`),
  Cloudflare Pages free tier.
- Data: pipeline regenerates `universities.json` / SQLite on each new
  Scorecard/IPEDS release; later a small API on Cloudflare Workers +
  D1 (free tier) for saved shortlists and deadline reminders.
- Accounts: email magic-link when saved data ships; no passwords.
- Costs until traction: $0 hosting, $0 data, AI pay-per-use capped.
  Optional custom domain ~$10/yr when branding matters.
- Native app: explicitly out of scope for now. If web traction
  justifies it, the same backend + scoring engine can power an
  Expo/React Native shell later.

## 9. Open questions

- Undergrad only for v1, or master's too? (Prototype assumes undergrad.)
- GPA conversion tables for Nepali boards (NEB %, GPA 4.0 scale).
- Deadline data source: no free bulk source; start with curated
  deadlines for shortlisted schools + student-entered dates.
- Field-of-study strength: add IPEDS completions by CIP before
  claiming "best for CS."
