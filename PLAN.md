# Can I Get In? — Planning Document

*Status: PLAN ONLY (user instruction, Dec 12, 2026). Web-first product.
No native app / App Store work. A working data + scoring prototype was
built earlier the same day before the plan-only correction; it is kept
as evidence for this plan's data claims, not as a launched product.*

---

## 1. Product definition and niche

**One sentence:** A free web tool that answers the three questions a
first-time international student actually asks about every US
university — *Can I get in? How much scholarship? Is it my best fit?* —
with honest bands, ranges, and a fit score they can see inside.

**Initial niche (deliberately narrow):** first-time applicants from
**Nepal, then South Asia**, applying to **US bachelor's degrees**,
budget-sensitive, often without a counselor, deciding with family.

Why this niche is real, not a guess:

- Nepal sent **24,890 students to the US in 2024/25**, the 6th-largest
  source country, up ~49% year over year — the steepest rise among
  top-15 senders (IIE Open Doors 2025). Undergraduates are the largest
  share (~51%). Sources: https://www.uni2study.com/articles/nepali-students-in-the-usa-community-campuses-and-daily-life ,
  https://www.lingobright.com/statistics/international-student-in-us/
- Texas alone hosts ~5,340 Nepali students; Nepal is the #1 origin
  country for international students in Louisiana, Idaho, and South
  Dakota — community gravity is a real selection factor, and it is
  measurable. Source: https://intandemscholars.com/blog/where-nepali-students-study-in-usa-2026/
- The environment got harsher: F-1 refusal rates for Nepali applicants
  were reported at **81% in FY2025** (from 59% in FY2024), so school
  choice, funding realism, and academic fit now carry visa
  consequences, not just admission ones. Source:
  https://www.studypointnepal.com/countries/usa
- Top fields for Nepali students: Math & Computer Science (~30%),
  Physical & Life Sciences, Engineering, Business — STEM/OPT
  eligibility is therefore a first-class fit factor. Source:
  https://study.yatraforfun.com/countries/usa

**Positioning:** "The honest shortlist." Rankings lie to international
students; this product ranks by cost after real aid, admit realism,
STEM/OPT eligibility, graduation outcomes, and community — and shows
its work. Trust is the brand; every design choice below serves it.

**Non-goals:** not a counselor marketplace, not a loan broker, not a
test-prep product, not an application-submission service, not a
rankings site. Those are the incumbents' games (see §3).

## 2. The three core questions

### 2.1 Can I get in? — Reach / Match / Likely

- Internal score 0–1, **shown only as a band**, never a percentage.
- Base from overall admit rate; adjusted by where the student's SAT
  (or ACT via concordance) falls against the school's admitted
  25th–75th percentile range; small GPA nudge.
- Shortlist guarantees band variety (at least one Reach, Match,
  Likely) so students build a balanced list, not ten identical schools.
- **Honesty limit, stated in UI:** admit rate is the *overall* rate.
  No free bulk source breaks out international admit rates; at
  selective schools the international rate is often far lower.
  Confidence labels: medium-high (rate + score range), medium
  (rate + average), low (rate only).

### 2.2 How much scholarship? — range + net cost

- Sticker cost adjusted for internationals (out-of-state tuition at
  publics + living costs).
- Expected institutional grant = P(grant) × average grant × 0.55
  discount, from IPEDS full-time first-time data; strength adjustment
  for students above/below the school's score range.
- Shown as a **range** [0.4×, 1.6×] of expectation with a confidence
  label; net cost = sticker − expected. No data → assume full price,
  said plainly.
- Hard budget gate: schools whose optimistic net cost exceeds
  1.6× budget never enter the shortlist.

### 2.3 Is it my best fit? — transparent weighted score

Components (each 0–1, always visible on the card): affordability
(default 35), chance (25), outcomes — graduation rate + median
earnings (20), international community share (10), size (10).
Priority presets (Cheapest / Balanced / Best outcomes / Community)
re-weight and reshuffle live. No black box; the breakdown *is* the
feature.

### 2.4 Honesty rules (non-negotiable)

1. Bands and ranges, never precise-looking numbers the data can't support.
2. Every figure carries source + confidence label in the UI.
3. Missing data lowers confidence; never silently imputed.
4. Aid estimates explain the domestic-data proxy in plain words.
5. Admit bands say "overall admit rate" until an international source exists.
6. Never recommend a school that cannot plausibly enroll the student
   (online-only, territories, federal service academies excluded;
   SEVP/I-20 verification as a planned hard filter).
7. Fit-relevant affiliations (e.g. religious colleges) disclosed, not hidden.

## 3. Competitive landscape and the gap

| Player | What they do | Gap we exploit |
|---|---|---|
| **LeapScholar** | Free 60-second shortlist from 7–8 questions; counselling funnel; earns university commissions; app leans postgraduate. https://leapscholar.com/blog/university-shortlist-by-leap-scholar/ | Shortlist is a lead-gen funnel into counsellor meetings; commission incentives are disclosed but still shape recommendations. We have no commission to chase — neutrality is the pitch. |
| **Yocket** | Community + Admit Predictor (compare profile vs past admits); premium counselling ₹59,999–₹134,999 one-time; loans, test prep. https://www.thegeeksclub.com/platforms/yocket/ | India/master's-centric, expensive premium, predictor quality depends on self-reported community data. We are undergrad + Nepal-first, free, formula-transparent. |
| **Shiksha / study-abroad portals** | Content + listings + counselor leads, India-centric. | SEO content farms; generic. We win on specificity (Nepali boards, NPR, community data). |
| **College Board BigFuture / Niche** | US-domestic college search, net-price calculators built on federal aid. | Their cost math assumes FAFSA eligibility internationals don't have. Our net-cost model is built for internationals from the start. |
| **Local consultancies (Kathmandu etc.)** | In-person counselling, often lakhs of rupees, commission-driven school lists. | Expensive, opaque incentives, variable quality. Free + transparent + self-serve is the wedge; later they become referral partners, not just competitors. |

**Positioning gap in one line:** nobody serves the Nepali/South-Asian
undergrad first-timer with a free, neutral, numbers-honest shortlist
that treats scholarship realism and visa-era fit as first-class.

## 4. Feature keep / cut analysis

### v1 — keep (the smallest thing that answers the three questions well)

| Feature | Why |
|---|---|
| Profile quiz (~2 min) with Nepali GPA/% conversion help, NPR budget | Garbage in, garbage out; conversion help is niche-specific value |
| Shortlist of 10 with band variety | The core product |
| School detail page with sources + confidence | Trust surface; also SEO surface |
| Compare saved schools (no account; local storage + shareable link) | Decisions are comparative and family-shared |
| Cost calculator (4-year, USD + NPR) | Parents are co-deciders |
| Priority presets re-weighting fit | Transparency made interactive |
| Shareable shortlist link (WhatsApp-ready) | Distribution is built into the artifact |

### v2 — after v1 proves people come back

| Feature | Why wait |
|---|---|
| Accounts + saved shortlists + deadline tracker with email reminders | Needs backend/auth; only worth it with returning users |
| AI profile sharpener (weakest point + one fix; essay structure feedback) | Cost + quality control; needs usage data to prompt well |
| People to reach out to (alumni/students, AI-drafted outreach) | Data sourcing + privacy care; emotional hook, but heavy |
| Master's track | Different data (funding, assistantships); don't dilute v1 |
| Field-strength scoring (IPEDS completions by CIP, STEM designation) | Data exists; add once core loop works |
| Deadline database (curated for shortlisted schools) | No free bulk source; curation cost |

### Never (explicit cuts, with reasons)

| Feature | Why never |
|---|---|
| Writing essays/SOPs for students | Integrity; also admissions fraud risk |
| Messaging alumni on the student's behalf / scraping private profiles | Privacy, platform ToS, spam |
| Visa-outcome predictions or "guaranteed admit/scholarship" claims | Dishonest and dangerous in an 81%-refusal environment |
| Loan brokerage / commission-driven school placement | Destroys the neutrality that is the brand |
| Test-prep courses | Different business; incumbents own it |
| Native app before web traction | Cost without evidence (user decision, Dec 12, 2026) |

## 5. Data strategy

### Sources (all free, bulk, no account — verified Dec 12, 2026)

- **College Scorecard** institution bulk file (release 2026-11-02):
  admit rate, SAT/ACT admitted ranges, tuition in/out-of-state, cost
  of attendance, international share, graduation rates (incl.
  nonresident cohort), median earnings, debt. 6,272 rows.
- **IPEDS SFA** (Student Financial Aid, 2022-23 file; 2023-24 bulk zip
  404'd on check): institutional grant % and average amount.
- Planned: **SEVP school list** (I-20 eligibility hard filter),
  **STEM CIP list** (OPT eligibility), **IPEDS completions by field**,
  **Open Doors** community context, Common Data Set nonresident aid
  where published.

### Coverage reality (measured on the prototype build)

Usable universe (updated Dec 12, 2026): **1,795** schools — all
operating, four-year, bachelor's-predominant, degree-granting
institutions with any cost data. The earlier 1,181 figure came from
also requiring a reported admit rate and 800+ undergraduates, which
hid hundreds of real options; schools with missing admit/SAT data are
now kept with low-confidence labels. Community colleges (906) are a separate labelled set shown only
under the CC → transfer pathway. Still excluded: two-year schools
without an associate degree, graduate-only/certificate-only, closed,
distance-only (F-1 is in-person), federal service academies, and
no-cost-data schools. Coverage in the shipped set: admit rate 86%, SAT range 51%,
grant % 97%, graduation rate 97%. Field coverage over all rows: international share
87%, grant % 82%, earnings 84%, cost of attendance 52%, admit rate
31%, SAT ranges 15%, graduation rate 36%. The long tail of US higher
ed is data-poor; the product lives on the well-documented core and
says so.

### Quality gaps and mitigations

| Gap | Mitigation |
|---|---|
| No international admit rate | Bands + confidence labels; later, opt-in outcome reporting from users ("I applied / got in") builds a proprietary dataset — the long-term moat |
| No nonresident-specific aid in IPEDS | Discounted range model now; Common Data Set scraping for top schools later; user-reported aid outcomes long-term |
| SAT ranges only ~15% of rows | ACT concordance, average-score fallback, confidence drop |
| Aid model can overstate at generous-on-paper privates | Range framing, budget gate, "verify on the school's aid page" on every card |
| Religious/special-mission schools score well on numbers alone | Affiliation disclosure flag in UI |
| Data staleness (annual releases) | Show data vintage per school; refresh pipeline on each release; deadlines curated separately |

### Refresh cadence

Pipeline re-run on each Scorecard/IPEDS release (annual, with
mid-year Scorecard updates); automated coverage report each run;
manual spot-checks of top-50 shortlisted schools per cycle.

## 6. AI features strategy (v2)

**Profile sharpener.** Reads the profile like an admissions officer:
names the weakest point, one concrete fix for the next 3 months, and
re-scores the shortlist as the profile improves (Reach → Match motion
is the retention hook). Essay feedback limited to structure, clarity,
clichés. **Never writes the essay** — integrity line, stated publicly.

**People to reach out to.** For each shortlisted school, surface
alumni/current students from the student's country from **public
sources only** (university ambassador pages, Nepali student
association pages, public profiles). AI drafts a short, specific
message; **the student reviews and sends it themselves.** No scraping
private data, no automated messaging, opt-out honored immediately if
anyone listed asks.

**Cost/quality controls:** small models for drafts, cached school
summaries, per-user caps on free tier, human-reviewed prompt templates,
no AI-generated numbers — AI explains, data decides.

## 7. User journey and screen-by-screen plan

1. **Landing** — one promise, one button, three sample school cards.
   Trust strip: data sources named. No signup wall.
2. **Profile quiz** — 6 steps, progress bar, "not taken yet" paths for
   SAT/ACT, GPA conversion helper, budget in NPR with USD shown.
3. **Shortlist** — 10 cards, band variety, each answering the three
   questions; priority presets reshuffle live; save/compare toggles.
4. **School detail** — full numbers, source + confidence per figure,
   cost breakdown, community context, deadlines, "verify aid" link.
5. **Compare** — side-by-side table, differences highlighted.
6. **Cost calculator** — 4-year totals, NPR, family-shareable summary.
7. **Share** — link + WhatsApp-formatted summary; parents see the same
   numbers the student sees.
8. **(v2) Account + deadlines** — magic-link login, saved shortlists,
   deadline reminders, outcome reporting ("did you get in?").

Design principles: mobile-first (the audience is phone-first),
low-bandwidth friendly, plain language over jargon, every number
explainable in one tap.

## 8. Growth / distribution strategy

- **WhatsApp first:** shareable shortlist links formatted for WhatsApp;
  seed in Nepali student/aspirant groups with genuine help, not spam.
  The artifact markets itself when a student sends it to family.
- **Student associations:** Nepali student associations at US
  universities (Texas, Ohio, Minnesota clusters) — ambassador content,
  "students from Nepal at X" pages, Chiya-Guff-style online sessions.
- **SEO:** school pages + long-tail guides ("cheapest universities in
  Texas for Nepali students", "scholarships for Nepali students
  2027") — specific queries incumbents answer generically.
- **Long View synergy:** essays on the Nepali student journey, data
  stories from the pipeline (e.g. where Nepali students actually go,
  what they actually pay), newsletter cross-promotion. Editorial trust
  transfers; keep product and magazine clearly separated in branding.
- **Community data flywheel:** outcome reporting (applied/admitted/aid
  received) improves bands and aid ranges — the moat incumbents'
  commission model can't copy quickly.
- **Partnerships later:** EducationUSA/USEF Nepal events, school
  counselors in Nepal, test-prep centers as referral (not commission)
  partners.

## 9. Monetization options and timing

| Option | Timing | Notes |
|---|---|---|
| Free everything | v1 | Earn trust + outcome data; costs are near-zero (free hosting/data) |
| Premium season pass (~$4.99/mo or one-time) | After repeat usage proven | Full aid breakdowns, unlimited compare, AI coach, deadline alerts |
| Parent report (one-time PDF) | With premium | Parents are co-buyers; NPR pricing option |
| Counselor/test-prep referrals | After traffic | Flat referral fees, disclosed; never per-enrollment commissions that bend rankings |
| School partnerships | Much later, if ever | Only with neutrality firewall; probably skip |

Honest expectation: revenue is a lagging indicator. The near-term
return is audience, data, and portfolio/story value; premium only
works if the free product is genuinely loved first.

## 10. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Aid/chance estimates wrong → student harm, trust loss | Ranges, confidence labels, verify-links, budget gate, no guarantees ever |
| Visa environment worsens (refusals already ~81% reported) | Fit framing includes funding realism + academic fit; content on genuine-student preparation; never sell false hope |
| Incumbents copy the niche | Speed + community data flywheel + neutrality they can't claim |
| Data source changes/disappears | Bulk files archived per release; multiple sources; pipeline documented |
| AI feature misuse (essay writing requests) | Hard product lines, refusal patterns, public integrity statement |
| Privacy (minors applying, family finances) | Minimal data collection, no account in v1, no selling data, clear privacy policy |
| Solo-builder bandwidth vs job search | Phased roadmap (§11); v1 is deliberately small; plan-only until user says build |

## 11. Phased roadmap with effort estimates

*Effort = focused build days for one builder with AI assistance;
calendar time depends on job-search priority.*

| Phase | Scope | Effort |
|---|---|---|
| 0. Plan (this document) | Decisions in §12 | done |
| 1. Data pipeline hardening | SEVP filter, STEM CIP, completions-by-field, refresh automation | 2–3 days |
| 2. Web v1 | Quiz, shortlist, detail, compare, calculator, share links; Cloudflare Pages | 4–6 days |
| 3. Beta | 10–20 Nepali students, fix top issues, outcome-reporting form | 1 week elapsed |
| 4. Content + SEO seed | 10 school/community pages, 3 guides, Long View launch essay | 2–3 days |
| 5. Accounts + deadlines | Magic-link auth, saved lists, reminders (Workers + D1 free tier) | 3–4 days |
| 6. AI sharpener | Prompt design, caps, quality review | 2–3 days |
| 7. People outreach | Public-source directory for top schools, draft generator | 3–5 days |
| 8. Premium | Payments, parent report | 2–3 days, only if metrics justify |

## 12. Open decisions for the user

1. **Degree level:** undergrad only for v1 (recommended), or include
   master's from the start?
2. **Name:** "Can I Get In?" as the product name, or something more
   brandable for later expansion?
3. **Geography order:** Nepal-only launch, then South Asia — or
   South Asia from day one with Nepal-deep features?
4. **Domain:** free subdomain first, or ~$10/yr custom domain at launch?
5. **Outcome data:** ask beta users to report admits/aid from day one
   (recommended — it's the moat), with what incentive?
6. **Long View tie-in:** launch essay + cross-promotion, or keep fully
   separate until traction?
7. **Build trigger:** what has to be true (job-search milestone, date,
   beta interest) before Phase 1 starts?

## Addendum (Dec 12, 2026, user direction): the university profile page

When a student opens a university, one page answers everything about that school:

- **Ranking:** national/global rank shown with source + year, plus our own fit rank for this student (never presented as the same thing).
- **Required scores:** ACT and SAT middle-50% ranges (undergrad), GRE/GMAT typical ranges (master's, v2), English tests (IELTS/TOEFL/Duolingo minimums), GPA range of admitted students. Each labeled with source and whether it is a minimum, average, or middle-50%.
- **International students:** count and ratio of internationals, top source countries if available, Nepali/South Asian presence where public data exists, international office / student association links.
- **Rating:** graduation rate, retention, student-faculty ratio, earnings after graduation, safety/location context — each with source, no invented star ratings.
- **Real chances for this profile:** Reach/Match/Likely band with the exact reasons (your SAT vs their range, admit rate, budget vs net cost), scholarship range, net cost per year and 4-year total in USD + NPR.
- **Outreach:** people to talk to (alumni/current students from student's country via public sources), AI-drafted message the student sends themselves, admissions office contact, virtual tour / info session links, application + scholarship deadlines.
- **Honesty strip:** what data is missing for this school and how that lowers confidence, shown on the page, not hidden.

Design rule: every number carries source + year + confidence. No number without provenance.

## Addendum 2 (Dec 12, 2026): personalization, identity, swipe, transport — shipped v1.1

- **Education level + stage + English test** in quiz; Master's/PhD labelled as undergraduate-data proxies with funding reality (PhD funded norm, master's self-pay); GRE/GMAT and English minimums marked honest gaps; stage drives an intake timeline sequence.
- **Identity tags:** Carnegie R1/R2/etc from CCBASIC (99% coverage; 146 R1, 126 R2 in set); "known for" from PCIP program mix (100% coverage); Nepali-presence tagline only as labelled proxy; athletics/NCAA and industry partners are honest gaps with search links — never invented; sports/fitness program share shown as program strength.
- **Field match:** chosen field's degree share feeds fit score with its own breakdown bar and weight slider.
- **Swipe mode:** card stack, touch/buttons/keys, saved list (localStorage) feeding Compare, "It's a match 🎓" for high-fit Likely saves.
- **🚇 Transport layer (highlighted differentiator):** quiz asks transport situation; locale/urbanicity (100% coverage) maps to Public-transit friendly / Bus-dependent / Car practically required, labelled an estimate, not a schedule. No-car profile penalises car-required schools in fit (verified: no-car top-10 locales shift to large cities vs car profile). Competitors ignore this; for a student without a car it decides daily life.

## Addendum 3 (Dec 12, 2026): campus-life layer — shipped

On-campus job difficulty (size-derived estimate: competitive <2,500 undergrads, moderate, moderate–many, many roles ≥15,000; high international share flagged as more competition) and campus vibe (quiet small community / calm / lively college town / big-city buzz from enrollment + locale + international share + retention). Quiz: vibe preference + needs campus-job income; both feed fit score with breakdown bars. Never actual job counts. Highlighted alongside transport as differentiators competitors ignore.

## Addendum 4 (Dec 12, 2026): student-assistant lived-reality filters + application fees — shipped

Positioning: **a student assistant that filters by lived reality, not just rankings.** Climate tag + warm-only preference; diverse-campus proxy for food/faith (halal/temple/mosque proximity unverifiable — labelled); religious-affiliation flag from RELAFFIL; housing band from room & board (96% coverage); safety = locale note + Clery link only; STEM/OPT 36-month note by field, co-op gap; application friction gaps labelled; international-support proxy (intl share + intl graduation). Assistant bar: keyword parsing + chips (warm, transit, lively, quiet, diverse, jobs, public/private, secular, STEM, under-$25k, support, free-fee) — rules, not fake AI. Verified parse of "only warm places, no car needed, under $25k, lively" → 9 matches.

Application fees: curated subset of 11 schools in `pipeline/fee-data.json`, each with source URL + year (official: Colby/Grinnell/Denison free, Minot State $35, South Dakota State $25 waivable in Oct–Nov free period; secondary-sourced free/waivable: Bates, Davidson, Oberlin, Reed, Clark, Berea). All other schools: "Fee not in dataset — check admissions page." Saved page totals known fees, unknowns separate.

## Addendum 5 (Dec 12, 2026): money vs reputation priority + scholarship-rules layer — shipped

Quiz asks "What matters most?" — Money / Ranking & reputation / Balanced. Choosing re-weights fit-score sliders transparently (money: affordability 60, reputation 5; reputation: reputation 60, affordability 10; balanced in between); sliders remain fine-tunable. Reputation is a **selectivity & reputation proxy** (admit rate, admitted SAT, graduation, earnings, R1/R2 class) labelled everywhere "proxy from public data, not an official ranking" — no published ranking exists in the dataset. Ranking-first mode softens the budget gate for selective schools (proxy ≥0.55): Harvard-type schools appear as Reach with an above-budget warning naming the aid needed; need-based aid at wealthy privates noted generally, no invented figures. Money-first mode adds a data-confidence/size guardrail so tiny outlier schools cannot top the list on cheapness alone; small/specialized schools are flagged "verify carefully." Cards show both lenses (net cost/yr and reputation tier), priority lens emphasised. Verified: strong profile (3.9/1550/$28k) reputation mode surfaces Georgia Tech/MIT/CMU/Columbia/Stanford with warnings, Harvard #15 Reach; money mode top = established CUNY/BYU-type affordable schools.

Scholarship-rules layer ("Based on your profile, you might qualify for…"): curated source-verified rules in `pipeline/scholarship-rules.json` (official source URL + year each, verified Dec 12, 2026): Texas competitive-scholarship in-state waiver (Tex. Educ. Code §54.213, ≥$1,000 competitive scholarship, 5% cap, discretionary), UNM International Amigo in-state rate, Alabama automatic merit grid (same for internationals), Oklahoma State International Achievement assured waiver (+transfer), ULM Warhawk $12,100 waiver (+transfer), Ole Miss International Academic Excellence GPA tiers, Kansas international GPA merit. Badges on cards + profiles, results summary of top qualification opportunities (incl. rule schools outside the budget gate, labelled), assistant chip "🎓 Scholarship-rule matches." Every badge: "Verify current rules with the university — rules change. This never guarantees eligibility."

Contribute section (Dec 12, 2026): homepage + footer invite contributions via GitHub Issues (github.com/adhocpra/can-i-getin/issues) — wrong-data reports with sources, feature ideas, scholarship-rule/fee additions with official sources, outcome reports (admit/reject + scholarship received), code PRs, country packs. Copy: "Built by a fellow traveler, improved by travelers."

## Addendum 6 — Search + QA hardening (Dec 12, 2026)
University search (header + homepage, all 2,701 schools, name/city/state, typo-tolerant, keyboard navigable, band + net cost in results). QA fix pass from static audit: profile/storage sanitization, attribute escaping, apostrophe-name draft fix via event delegation, render error boundary, unknown-route notice, data-load retry, null-aid guards, stale-ID pruning, clipboard fallbacks, cause-specific empty states, input clamping, swipe pointercancel, focus/scroll preservation, aria basics, hash-based CSP. Verified with a 35-check headless crawl (mobile + desktop, all routes, malformed share links, corrupted storage).

## Addendum 7 — RA/GA assistantship layer + verdict tiers (Dec 12, 2026)

RA/GA: no public per-school assistantship counts (Scorecard lacks research-expenditure/RA-GA fields) → labelled proxy from CCBASIC, GRADS graduate enrollment (1,501/1,795 four-year = 84%) + grad share, HIGHDEG, INEXPFTE, PFTFAC. Outlook Strong 240 / Moderate 638 / Limited 917 among four-year; CCs and bachelor's-only schools can never be Strong. Quiz funding-need question (no/yes/must) weights fit (25/45) for Master's/PhD only; chip + keywords (ra/ga/ta/assistantship/stipend); card tag, profile section, compare row; SEO guide /masters-assistantships.html with R1/R2 table + how-to. PhD funded-norm and master's self-pay reality stated; never guarantees funding.

Verdicts: ⭐ Excellent / ✅ Strong / 👍 Recommended / ⚠️ Possible with trade-offs / ❌ Not recommended, from fit + band + budget gap + priority; Reach capped at Recommended unless reputation-first. "Why it fits" top-3 strengths and "Watch out" top-3 profile-specific shortcomings on cards/profiles/swipe; verdict in search results + compare; shortlist verdict filter with honest empty state. Default-profile distribution across 1,474 gated schools: 6/80/536/705/147.


## Addendum 8 — Graduate pathway redesign (Dec 12, 2026)
Separate Master's/PhD window with funding/experience/research questions, expanded granular fields (PCIP), grad-weighted scoring, funding-soft budget gate for assistantship seekers, advisor outreach draft. Undergrad flow unchanged.
