# Can I Get In?

A student assistant that filters by lived reality, not just rankings — a free, honest university shortlist tool for first-time international students — built Nepal-first, useful across South Asia.

Every school on your shortlist answers the three questions students actually ask:

1. **Can I get in?** — Reach / Match / Likely bands with the exact reasons, never a fake percentage.
2. **How much scholarship?** — Estimated aid range and net cost per year (and 4-year total) in USD and NPR.
3. **Is it my best fit?** — A transparent fit score you can re-weight: affordability, admit chance, outcomes, location, and international community.

**Live demo:** https://can-i-get-in.pages.dev

## Features

- Profile quiz: degree level (Bachelor's/Master's/PhD/transfer), current stage with intake timeline, English test, **transport situation (no car / car / don't care)**, GPA (Nepal board % conversion help), SAT/ACT optional, yearly budget, field, region, and your own fit weights
- Ranked shortlist of 1,795 real four-year US colleges and universities — every operating, bachelor's-predominant four-year school with cost data (schools missing admit/SAT data are kept and labelled low-confidence, not hidden). **Community colleges (906) are listed separately under the transfer pathway** — never mixed into the direct bachelor's list, each card answering all three questions with confidence labels
- University profile pages: required scores (SAT/ACT middle-50%), international student ratio, graduation/retention/earnings, your real chances with reasons, outreach helpers, and an honesty strip listing missing data
- **Swipe mode — "It's a match 🎓":** card-stack shortlist, swipe right to save, left to skip; saved list feeds Compare
- **University identity tags:** Carnegie class (R1/R2/Master's/Liberal Arts), "known for" from real program mix, field-strength match, international-community proxy tagline
- **🚇 Getting-around layer (highlighted differentiator):** many international students have no car. Every school shows a public-transit indicator estimated from Scorecard locale data (large city → transit-friendly; rural → car practically required), and no-car students get car-required campuses penalised in fit score
- Field selection now affects fit score via program-share data, explained in the breakdown
- **💼 Campus-life layer (highlighted differentiator, with transport):** on-campus job difficulty estimated from university size (competitive / moderate / many roles — never claimed job counts) and campus vibe (quiet small community → big-city buzz) from enrollment, locale, international share, and retention. Quiz asks vibe preference and whether campus-job income matters; fit score adjusts with explained breakdown bars
- **🧭 Student assistant filter bar:** type "only warm places, no car needed, under $25k, lively" or tap chips — simple keyword rules (no fake AI) over lived-reality indicators: climate comfort, diverse-campus proxy (food/faith cannot be verified from data — labelled), religious-affiliation flag, housing-cost band, safety context with Clery-report links (no invented crime stats), STEM/OPT reality, international-support proxy
- **🆓 Application-fee layer:** curated, sourced subset (free / waivable / fixed $X with source + year in `pipeline/fee-data.json`); every other school honestly labelled "Fee not in dataset". Free/waivable filter chip; Saved page totals known application costs with unknowns counted separately. Never an invented fee
- **🔎 University search:** search box in the header and on the homepage — instant results across all 2,701 schools by name, city, or state (typo-tolerant), keyboard navigable, each result showing your chance band and estimated net cost; tap to open the full profile with your fit answers
- Compare up to 3 schools side by side
- Cost calculator with USD/NPR and 4-year totals
- Shareable links encoding your profile, built for WhatsApp sharing
- Mobile-first, no accounts, no tracking, works as a static site

## Coverage: why 1,795 schools?

Earlier versions shipped 1,181 schools because the filter also required a reported admit rate and 800+ undergraduates. That hid hundreds of real four-year options. Now the list is **all qualifying four-year schools**: operating, four-year, bachelor's-predominant, degree-granting institutions with any cost data. Excluded: community colleges appear only under the transfer pathway (906 schools, transfer-out rate from Scorecard TRANS_L4, 2+2 cost estimate vs median four-year sticker; articulation agreements are an admitted gap), graduate-only and certificate-only schools, closed institutions, distance-only schools (F-1 study is in-person), federal service academies (effectively closed to internationals), and schools with no cost data at all.

## Data sources and honesty

Data comes from public US sources:

- [College Scorecard](https://collegescorecard.ed.gov/) (US Department of Education)
- [IPEDS](https://nces.ed.gov/ipeds/) student financial aid survey

Public data has real gaps: there is no published international-specific admit rate or nonresident aid figure for most schools, and some fields (English-test minimums, deadlines, published rankings) are not in these datasets. Where a number is estimated, the app labels it as an estimate with a confidence level. Every figure carries its source. No number without provenance, and no fake precision.

## Run locally

The web app is static — no build step.

```bash
cd web
python3 -m http.server 8000
# open http://localhost:8000
```

To rebuild the dataset from source:

```bash
cd pipeline
python3 build_db.py   # downloads College Scorecard + IPEDS, builds universities.db
python3 score.py      # scoring prototype on sample profiles
```

Raw downloads and the SQLite database are git-ignored; the exported `web/data.json` is what the site ships with.

## Repo structure

```
web/          Static web app (index.html + data.json)
pipeline/     Data pipeline: build_db.py (ingest), score.py (scoring prototype)
PLAN.md       Product plan: niche, scoring strategy, roadmap
SPEC.md       Build specification
```

## Money vs reputation + scholarship rules

The quiz asks what matters most — **money, ranking & reputation, or balanced** — and re-weights the fit score transparently (sliders stay adjustable). Reputation is a *selectivity & reputation proxy* from public data (admit rate, admitted SAT, graduation, earnings, R1/R2), never an official ranking. In reputation mode expensive selective schools stay visible with an above-budget warning instead of being hidden; in money mode a data-confidence guardrail stops tiny outlier schools topping the list on cheapness alone.

A source-verified **scholarship-rules layer** flags "Based on your profile, you might qualify for…" — e.g. Texas's competitive-scholarship in-state tuition waiver (≥$1,000 scholarship, Tex. Educ. Code §54.213), UNM's International Amigo in-state rate, and automatic merit grids at Alabama, Oklahoma State, ULM, Ole Miss, and Kansas. Rules live in `pipeline/scholarship-rules.json` with official source + year; a match never guarantees eligibility — verify current rules with the university.

## Hardening (Dec 12, 2026)

Share-link and localStorage profiles are validated against allowlists and numeric ranges, so a malformed link or corrupted storage can never blank a page. All rendering escapes user/data-derived strings, interactive elements use event delegation (no inline handlers), and a hash-based Content-Security-Policy blocks injected scripts. Render errors show a friendly fallback with a way home; unknown routes and missing universities get a notice plus search; data-load failures offer retry. Stale saved/compare IDs are pruned, empty states name their actual cause with a next step, and quiz/calculator inputs are clamped to sane ranges.

## Roadmap

- v1 (this): quiz, shortlist, profiles, compare, calculator, shareable links
- v2: accounts and deadline tracking, AI profile sharpener, people-to-reach-out-to, master's programs (GRE/GMAT)
- Never: essay writing, admission guarantees, commission-based placement

## Contributing

Issues and pull requests welcome — especially data corrections with sources, and outcome reports (where you applied, aid offered) that help calibrate estimates for the next student.

## License

MIT — see [LICENSE](LICENSE).

Built by [Pravat Adhikari](https://github.com/adhocpra).

## Growth pass (Dec 12, 2026)

Static SEO guides generated from the dataset by `pipeline/build_seo.py` (real figures, labelled estimates): Nepali students, cheapest universities, Texas in-state tuition waiver, no-car universities, community-college transfer — plus `sitemap.xml` and `robots.txt`. The shortlist can be shared as a downloadable PNG card (client-side canvas, top 5 matches) or via WhatsApp text with the top 3. Draft guide in `guides/`, honest outreach templates in `OUTREACH.md`.

## RA/GA assistantships + verdict tiers (Dec 12, 2026)

For Master's/PhD pathways the quiz asks **"Need RA/GA assistantship funding?"** (no / yes / must have). No public dataset counts research/teaching assistantship positions per school — Scorecard has no research-expenditure or RA/GA fields — so every university gets a labelled **assistantship outlook estimate** (Strong / Moderate / Limited) from research activity: Carnegie class (146 R1, 129 R2), graduate enrollment (reported for 1,501 of 1,795 four-year schools) and graduate share, highest degree offered, instructional spending, and full-time faculty share. It feeds the fit score when funding is needed, appears as a card tag, profile section, compare row, assistant chip ("🔬 RA/GA outlook: strong") and keyword filter (`ra`, `ga`, `ta`, `assistantship`, `stipend`). Master's reality (mostly self-pay; assistantships mainly at R1/R2, stronger in STEM) and PhD funded-norm messaging are stated plainly. It never guarantees funding — positions are department-level and competitive; confirm with the department. Guide: `/masters-assistantships.html`.

Beyond Reach/Match/Likely, every school also gets a plain **verdict for your profile** — ⭐ Excellent choice / ✅ Strong match / 👍 Recommended / ⚠️ Possible, with trade-offs / ❌ Not recommended for you — derived transparently from fit score, band, budget gap, and your money-vs-reputation priority (a Reach is never Excellent/Strong unless you chose reputation-first). Each card and profile lists **"Why it fits"** (top 3 strengths) and **"Watch out"** (top 3 shortcomings for *this* profile: above budget by $X, car required but you have none, harsh winter vs warm preference, weak in your field, low graduation rate, competitive campus jobs, small community, fee unknown, limited RA/GA outlook…). Verdicts show in search results and compare, and the shortlist filters by verdict. A verdict summarises the estimates on the card — it is not a guarantee of admission or aid.


## Graduate window (Dec 12, 2026)
Master's/PhD pathway opens a dedicated graduate quiz: funding need/flexibility, work + research experience, skills, prior institution, optional GRE/GMAT (many programs test-optional/waived), advisor fit, career + OPT goals; no SAT/ACT. 39 granular fields mapped to PCIP shares (export_web.py granular groups). Grad fit boosts field strength, research strength, and funding match; chance band is a labeled department-level estimate; bachelor-only schools capped. Professor outreach draft variant on profile pages.
