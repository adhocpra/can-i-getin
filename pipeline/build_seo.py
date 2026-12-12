#!/usr/bin/env python3
"""Generate static SEO landing pages + sitemap/robots from web/data.json.
All figures are computed from the dataset; estimates use the same aid model
as the app (IPEDS grant share x average x 0.55 international discount).
Run: python3 pipeline/build_seo.py"""
import json, html, os, statistics, math

ROOT = os.path.join(os.path.dirname(__file__), "..")
WEB = os.path.join(ROOT, "web")
BASE = "https://can-i-get-in.pages.dev"
d = json.load(open(os.path.join(WEB, "data.json")))
cols = d["meta"]["cols"]
U = [dict(zip(cols, r)) for r in d["rows"]]
UNI = [u for u in U if u["kind"] != "cc"]
CC = [u for u in U if u["kind"] == "cc"]
NPR = 133

def money(n): return "—" if n is None else "$" + f"{round(n):,}"
def pct(x, dec=0): return "—" if x is None else f"{x*100:.{dec}f}%"
def esc(s): return html.escape(str(s))

def est_net(u):
    """Same model as app aid(): expected grant discounted for internationals."""
    s = u["intl_sticker_cost"]
    if s is None: return None, "low"
    if u["inst_grant_pct"] is None or u["inst_grant_avg"] is None:
        return s, "low"
    exp = (u["inst_grant_pct"]/100) * u["inst_grant_avg"] * 0.55
    return max(s - exp, 0), ("medium" if u["inst_grant_pct"] >= 60 else "low")

for u in U:
    u["_net"], u["_conf"] = est_net(u)

LOCALE = {11:"Large city",12:"Midsize city",13:"Small city",21:"Large suburb",22:"Midsize suburb",
          23:"Small suburb",31:"Fringe town",32:"Distant town",33:"Remote town",
          41:"Fringe rural",42:"Distant rural",43:"Remote rural"}
CONTROL = {1:"Public",2:"Private nonprofit",3:"Private for-profit"}

CSS = """
:root{--bg:#faf7f1;--card:#fff;--ink:#1c2420;--mut:#5c6a62;--line:#e4ddd0;--grn:#14663f;--gold:#b7791f;--gold-soft:#fdf3e0}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,Segoe UI,Roboto,sans-serif}
.wrap{max-width:880px;margin:0 auto;padding:24px 18px 48px}
header a.logo{font:700 22px Georgia,serif;color:var(--ink);text-decoration:none}header a.logo span{color:var(--gold)}
h1{font:700 34px/1.2 Georgia,serif;margin:22px 0 10px}h2{font:700 24px Georgia,serif;margin:34px 0 10px}h3{margin:22px 0 6px}
.lede{font-size:18px;color:#33413a}.mut{color:var(--mut)}.small{font-size:13.5px}
.cta{display:inline-block;background:var(--grn);color:#fff;padding:12px 22px;border-radius:999px;text-decoration:none;font-weight:600;margin:8px 8px 8px 0}
.cta.ghost{background:#fff;color:var(--grn);border:1.5px solid var(--grn)}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px 20px;margin:16px 0;box-shadow:0 2px 10px rgba(60,50,20,.05)}
table{width:100%;border-collapse:collapse;font-size:14.5px}th,td{text-align:left;padding:9px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mut);font-size:12.5px;text-transform:uppercase;letter-spacing:.04em}
.tablewrap{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:6px 14px;margin:16px 0}
.note{border-left:4px solid var(--gold);background:var(--gold-soft);padding:12px 16px;border-radius:0 14px 14px 0;margin:16px 0}
a{color:var(--grn)}footer{border-top:1px solid var(--line);margin-top:44px;padding-top:18px;color:var(--mut);font-size:14px}
.guides a{display:inline-block;margin:0 10px 8px 0}
"""

GUIDES = [
    ("nepali-students.html", "US Universities for Nepali Students"),
    ("cheapest-universities-international-students.html", "Cheapest Universities for International Students"),
    ("texas-in-state-tuition-waiver.html", "Texas In-State Tuition Waiver"),
    ("no-car-universities.html", "Universities You Can Attend Without a Car"),
    ("community-college-transfer.html", "Community College → University Transfer"),
    ("masters-assistantships.html", "Master's & PhD Assistantships (RA/TA/GA)"),
]

def page(slug, title, desc, body, faqs):
    faq_json = ""
    if faqs:
        faq_json = ('<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}) + "</script>")
    guides = "".join(f'<a href="/{s}">{esc(t)}</a>' for s, t in GUIDES if s != slug)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; base-uri 'self'; object-src 'none'">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🎓</text></svg>">
<title>{esc(title)} | Can I Get In?</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}/{slug}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{BASE}/{slug}">
<meta property="og:image" content="{BASE}/og.png">
<meta property="og:site_name" content="Can I Get In?">
<meta name="twitter:card" content="summary_large_image">
{faq_json}
<style>{CSS}</style></head><body><div class="wrap">
<header><a class="logo" href="/">Can I Get In<span>?</span></a></header>
{body}
<h2>More honest guides</h2><p class="guides">{guides}</p>
<footer>
<p><b>Honest numbers promise:</b> bands and ranges, never fake percentages. Figures below come from the U.S. Department of Education College Scorecard (bulk release Nov 2026) and IPEDS Student Financial Aid 2022–23. Estimated net costs use institutional grant data (mostly domestic students) discounted for international students — a range to plan with, not a promise. Always verify aid, fees, and deadlines on the university's own site before you apply or pay anything.</p>
<p><b>Built by <a href="https://github.com/adhocpra" rel="noopener">Pravat Adhikari</a></b> · <a href="https://github.com/adhocpra/can-i-getin" rel="noopener">Open source (MIT)</a> · Free tool, no commissions, no guarantees.</p>
</footer></div></body></html>"""

def table(rows, headers):
    th = "".join(f"<th>{esc(h)}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tablewrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'

def uni_link(u):
    return f'<a href="/#/uni/{u["unitid"]}">{esc(u["name"])}</a><br><span class="mut small">{esc(u["city"])}, {esc(u["state"])} · {LOCALE.get(u["locale"],"")}</span>'

CTA = ('<p><a class="cta" href="/#/quiz">Build my shortlist (2 minutes, free)</a>'
       '<a class="cta ghost" href="/#/list">See a sample shortlist</a></p>')

# ---------- 1. Nepali students ----------
pool = [u for u in UNI if u["control"] != 3 and (u["undergrad_enrollment"] or 0) >= 2000
        and (u["intl_share"] or 0) >= 0.03 and u["_net"] is not None
        and (u["grad_rate_150"] or 0) >= 0.45]
pool.sort(key=lambda u: (u["_net"] / 60000) - (u["intl_share"] or 0) * 2 - (u["grad_rate_150"] or 0))
top = pool[:15]
rows = [[uni_link(u), money(u["intl_sticker_cost"]), f'<b>{money(u["_net"])}</b><br><span class="mut small">≈ रू {round(u["_net"]*NPR):,}</span>',
         pct(u["intl_share"], 1), pct(u["admit_rate"]), pct(u["grad_rate_150"])] for u in top]
med_net = statistics.median([u["_net"] for u in UNI if u["_net"] is not None])
body = f"""
<h1>US Universities for Nepali Students: Scholarships, Costs, Honest Chances</h1>
<p class="lede">About 24,890 Nepali students were studying in the US in 2024/25, up roughly 49% in a year. Most chose their university from rankings and consultancy advice. This page starts from the three questions that actually decide your life: <b>Can I get in? How much scholarship? Is it my best fit?</b></p>
{CTA}
<h2>What a US degree really costs a Nepali family</h2>
<p>The sticker price is not your price. Across the {len(UNI):,} four-year universities in our dataset, the median estimated net cost for an international student is about <b>{money(med_net)} per year</b> (roughly रू {round(med_net*NPR):,}) after institutional grants, using IPEDS grant data discounted for internationals. Some universities land far below that; selective private universities can exceed $70,000 a year before aid. Four years means multiplying by four, then adding flights, insurance, and the application fees themselves — eight applications can quietly cost $400 or more.</p>
<h2>Universities with real international communities and survivable costs</h2>
<p>Exact Nepali student counts are not published, so we use international share as an honest proxy and label it as one. These established universities (2,000+ undergraduates, graduation rate 45%+) combine a visible international community with lower estimated net costs:</p>
{table(rows, ["University","Sticker /yr","Est. net /yr","International","Admit rate (overall)","Graduation rate"])}
<p class="small mut">Estimated net = sticker minus expected institutional grant (grant share × average grant × 0.55 international discount). Admit rates are overall rates; no public source breaks out international admit rates. Tap a university for its full profile: transport, climate, campus jobs, community, and fee status.</p>
<h2>The things rankings never tell you</h2>
<div class="card"><h3>🚇 Getting around without a car</h3><p>A cheap university in a remote town can mean a forty-minute winter walk, an hourly bus, and groceries carried home in the cold. Our <a href="/no-car-universities.html">no-car guide</a> lists large-city universities where public transit is realistic.</p></div>
<div class="card"><h3>🎓 Scholarship rules you might qualify for</h3><p>Some states and universities publish rules most students never hear about — for example, Texas public universities may charge in-state tuition to an international student holding a competitive scholarship of $1,000 or more. See the <a href="/texas-in-state-tuition-waiver.html">Texas waiver guide</a>.</p></div>
<div class="card"><h3>🏫 The transfer pathway</h3><p>Two years at a community college, then transfer to a university, can cut the total cost dramatically. It is a separate pathway with its own visa and credit-transfer risks — read the <a href="/community-college-transfer.html">transfer guide</a> before choosing it.</p></div>
<h2>How to use this properly</h2>
<p>Take the two-minute profile quiz: GPA (with Nepal board percentage help), SAT/ACT if you have them, family budget in dollars or rupees, transport situation, climate preference, and whether money or reputation matters most. You get Reach / Match / Likely bands with reasons, scholarship ranges, and a fit score you can re-weight. No commissions, no guarantees, open source.</p>
{CTA}
"""
faqs = [
 ("How much does it cost a Nepali student to study in the US per year?",
  f"It depends heavily on the university and scholarship. Across {len(UNI):,} four-year universities in public US data, the median estimated net cost for an international student is about {money(med_net)} per year after institutional grants. Affordable public universities can be far lower; selective private universities far higher. Always verify on the university's own aid page."),
 ("Which US universities give scholarships to Nepali students?",
  "Many public universities publish automatic merit grids or in-state tuition waivers open to international students, such as the Texas competitive-scholarship waiver and named awards at universities in New Mexico, Alabama, Oklahoma, Louisiana, Mississippi, and Kansas. Our tool flags source-verified rules your profile might qualify for."),
 ("Can I study in the US without SAT or ACT scores?",
  "Yes. Many universities are test-optional or test-free for admission, though scores can still affect merit scholarships. Our shortlist works with GPA and budget alone and labels lower-confidence estimates honestly."),
]
open(os.path.join(WEB, "nepali-students.html"), "w").write(page(
    "nepali-students.html",
    "US Universities for Nepali Students: Scholarships, Costs, Honest Chances",
    "Honest costs, scholarship rules, and university shortlists for Nepali students applying to the US. Real data, no commissions.",
    body, faqs))

# ---------- 2. Cheapest ----------
pool = [u for u in UNI if u["control"] != 3 and (u["undergrad_enrollment"] or 0) >= 1500 and u["_net"] is not None
        and (u["grad_rate_150"] or 0) >= 0.50]
pool.sort(key=lambda u: u["_net"])
top = pool[:20]
rows = [[uni_link(u), money(u["intl_sticker_cost"]), f'<b>{money(u["_net"])}</b>',
         pct(u["inst_grant_pct"]/100) if u["inst_grant_pct"] is not None else "—",
         pct(u["grad_rate_150"]), pct(u["intl_share"], 1)] for u in top]
body = f"""
<h1>Cheapest Universities for International Students in the US (Honest Estimates)</h1>
<p class="lede">"Cheapest" lists usually rank by sticker price and ignore scholarships, graduation rates, and whether you can survive daily life there. This list ranks established four-year universities (1,500+ undergraduates, graduation rate 50%+, public and nonprofit only) by <b>estimated net cost</b> for an international student.</p>
{CTA}
{table(rows, ["University","Sticker /yr","Est. net /yr","Students getting grants","Graduation rate","International"])}
<div class="note"><b>Read this before you fall in love with a number.</b> Estimated net uses IPEDS institutional grant data (mostly domestic students) discounted by 45% for internationals. Your actual award depends on your grades, scores, and each university's budget that year. A cheap university with a low graduation rate, no public transit, and no community can cost more in years and wellbeing than a slightly pricier one. Check each profile for transport, climate, campus jobs, and community.</div>
<h2>Cheaper still: the transfer pathway</h2>
<p>Community colleges often charge a fraction of university tuition for the first two years. The saving is real; so are the risks (credit transfer, visa interview, scholarship loss). See the <a href="/community-college-transfer.html">community college transfer guide</a> with {len(CC):,} colleges and transfer-out rates.</p>
<h2>Money-first or reputation-first?</h2>
<p>Harvard is expensive and everyone wants a shot. Our quiz asks what matters most — money, ranking and reputation, or balanced — and re-weights your shortlist transparently. In reputation mode, selective schools stay visible with an honest "aid needed" warning instead of being hidden.</p>
{CTA}
"""
faqs = [
 ("What is the cheapest university in the US for international students?",
  "By estimated net cost among established four-year universities, the lowest figures in public data are in the table on this page, but the cheapest sticker is not always the cheapest degree: graduation rate, living costs, transport, and scholarship renewal rules matter. Verify current tuition and aid on the university's site."),
 ("Are community colleges cheaper for international students?",
  "Usually yes for the first two years, often by a large margin. The total saving depends on credits transferring and scholarships at the receiving university. Our transfer guide shows sticker costs and transfer-out rates for 906 community colleges."),
]
open(os.path.join(WEB, "cheapest-universities-international-students.html"), "w").write(page(
    "cheapest-universities-international-students.html",
    "Cheapest Universities for International Students in the US",
    "Established US universities ranked by estimated net cost for international students, with graduation rates and honest caveats.",
    body, faqs))

# ---------- 3. Texas waiver ----------
tx = [u for u in UNI if u["state"] == "TX" and u["control"] == 1 and u["_net"] is not None]
tx_big = sorted([u for u in tx if (u["undergrad_enrollment"] or 0) >= 2000], key=lambda u: u["_net"])[:15]
rows = [[uni_link(u), f'{(u["undergrad_enrollment"] or 0):,}', money(u["tuition_out_state"]),
         money(u["intl_sticker_cost"]), f'<b>{money(u["_net"])}</b>', pct(u["admit_rate"])] for u in tx_big]
body = f"""
<h1>Texas In-State Tuition Waiver for International Students: The $1,000 Scholarship Rule</h1>
<p class="lede">Here is a rule most international students never hear about: at Texas public universities, holding a <b>competitive scholarship of at least $1,000 for the academic year</b> can qualify a nonresident — including an international student — to pay <b>resident (in-state) tuition and fees</b> instead of nonresident rates.</p>
{CTA}
<h2>What the law says</h2>
<p>The rule is <a href="https://codes.findlaw.com/tx/education-code/educ-sect-54-213/" rel="noopener">Texas Education Code §54.213</a> (current as of Jan 1, 2026). In plain terms:</p>
<div class="card"><ul>
<li>The scholarship must be <b>competitive</b> and worth <b>$1,000 or more</b> for the academic year.</li>
<li>It must be awarded by an officially recognised scholarship committee, and Texas residents must also be eligible to compete for it.</li>
<li>Universities may cap the number of waivers at <b>5% of prior-year same-semester enrollment</b>.</li>
<li>Awarding is at the institution's discretion — it is <b>not automatic and never guaranteed</b>.</li>
</ul></div>
<p>The practical sequence: apply, win a competitive scholarship of $1,000+, then ask the university <b>in writing</b> whether the scholarship qualifies you for the §54.213 waiver, before you commit. Get the answer, the renewal conditions, and the exact resident rate in writing.</p>
<h2>Texas public universities in our dataset</h2>
<p>There are {len(tx)} Texas public four-year universities in the dataset. These established ones (2,000+ undergraduates) show the lowest estimated net costs before any waiver:</p>
{table(rows, ["University","Undergrads","Out-of-state tuition","Sticker /yr","Est. net /yr","Admit rate (overall)"])}
<p class="small mut">Resident tuition rates are not in the public dataset, so the waiver's dollar value varies by university — ask each one. Estimated net uses the same grant model as the app.</p>
<h2>Honest warnings</h2>
<div class="note">Rules change, caps fill, and committees decide. A scholarship below $1,000, a non-competitive award, or a scholarship closed to Texas residents does not qualify. Never choose a university assuming the waiver until the university confirms it for you, in writing, with renewal terms.</div>
<p>Our shortlist flags Texas public universities with "you might qualify" badges when your profile makes a $1,000+ competitive scholarship plausible, alongside other source-verified rules in New Mexico, Alabama, Oklahoma, Louisiana, Mississippi, and Kansas.</p>
{CTA}
"""
faqs = [
 ("Can international students pay in-state tuition in Texas?",
  "Possibly. Under Texas Education Code §54.213, a nonresident student holding a competitive scholarship of at least $1,000 for the academic year may be charged resident tuition and fees at a Texas public university, if the scholarship is open to Texas residents and awarded by an officially recognised committee. Waivers can be capped at 5% of enrollment and are discretionary."),
 ("How do I get the Texas tuition waiver?",
  "First win a qualifying competitive scholarship of $1,000 or more at the Texas public university, then ask the university in writing whether it qualifies you for the §54.213 resident-rate waiver and what the renewal conditions are. Confirm before committing."),
]
open(os.path.join(WEB, "texas-in-state-tuition-waiver.html"), "w").write(page(
    "texas-in-state-tuition-waiver.html",
    "Texas In-State Tuition Waiver: The $1,000 Scholarship Rule",
    "Texas Education Code §54.213 explained: how a $1,000+ competitive scholarship can qualify international students for in-state tuition.",
    body, faqs))

# ---------- 4. No car ----------
pool = [u for u in UNI if u["control"] != 3 and u["locale"] in (11, 12) and (u["undergrad_enrollment"] or 0) >= 3000
        and u["_net"] is not None and (u["grad_rate_150"] or 0) >= 0.45]
pool.sort(key=lambda u: u["_net"] - (u["intl_share"] or 0) * 40000)
top = pool[:20]
rows = [[uni_link(u), f'<b>{money(u["_net"])}</b>', pct(u["intl_share"], 1),
         pct(u["admit_rate"]), pct(u["grad_rate_150"])] for u in top]
n_city = len([u for u in UNI if u["locale"] in (11, 12)])
body = f"""
<h1>Universities You Can Attend Without a Car: Public-Transit-Friendly US Colleges</h1>
<p class="lede">Nobody warns you about this before you arrive: no car, no license, no family nearby — and a campus where the bus comes once an hour. Commuting decides your daily life. This guide lists established universities in large and midsize cities, where public transit is realistic.</p>
{CTA}
<h2>How we judge "no car needed"</h2>
<p>We use College Scorecard locale data. Large-city and midsize-city campuses are labelled <b>🚇 Public-transit friendly</b>; suburbs are bus-dependent; towns and rural campuses are usually <b>🚗 car practically required</b>. It is an estimate from locale, not a transit schedule — always check the city's actual bus and rail map, and whether the university runs shuttles or gives students a transit pass. Of the {len(UNI):,} four-year universities in our dataset, {n_city:,} sit in large or midsize cities.</p>
{table(rows, ["University","Est. net /yr","International","Admit rate (overall)","Graduation rate"])}
<h2>Questions to ask before you commit</h2>
<div class="card"><ul>
<li>How far is affordable off-campus housing from campus, really, in winter?</li>
<li>Does the city bus run evenings and weekends, when campus jobs end?</li>
<li>Where is the nearest grocery store, and how do students without cars reach it?</li>
<li>Is there an airport connection for arriving with two suitcases?</li>
</ul></div>
<p>In the quiz, tell us your transport situation. If you have no car, car-required schools are penalised in your fit score and the breakdown shows you exactly why.</p>
{CTA}
"""
faqs = [
 ("Which US universities are good without a car?",
  "Large-city and midsize-city universities are generally the most realistic without a car, because public transit, housing, groceries, and campus jobs are reachable. The table on this page lists established city universities by estimated net cost. Always verify the actual transit map before committing."),
 ("Is a rural university a bad choice for international students?",
  "Not automatically — rural campuses can be cheaper and close-knit. But if you will not have a car, daily life (groceries, jobs, medical care, airport trips) can become the hardest part of your degree. Our tool labels transport reality on every school."),
]
open(os.path.join(WEB, "no-car-universities.html"), "w").write(page(
    "no-car-universities.html",
    "Universities You Can Attend Without a Car",
    "Public-transit-friendly US universities for international students without a car, ranked by estimated net cost.",
    body, faqs))

# ---------- 5. CC transfer ----------
pool = [u for u in CC if (u["undergrad_enrollment"] or 0) >= 2000 and u["intl_sticker_cost"] is not None
        and u["transfer_rate"] is not None]
pool.sort(key=lambda u: u["intl_sticker_cost"] - u["transfer_rate"] * 30000)
top = pool[:20]
rows = [[uni_link(u), money(u["intl_sticker_cost"]), pct(u["transfer_rate"]),
         pct(u["intl_share"], 1), "Open admission" if u["open_admission"] else pct(u["admit_rate"])] for u in top]
med_cc = statistics.median([u["intl_sticker_cost"] for u in CC if u["intl_sticker_cost"]])
med_uni = statistics.median([u["intl_sticker_cost"] for u in UNI if u["intl_sticker_cost"]])
body = f"""
<h1>Community College → University Transfer for International Students: The 2+2 Pathway</h1>
<p class="lede">Two years at a community college, then transfer to a university for the bachelor's degree. Done well, it can save a family a fortune. Done carelessly, credits evaporate and scholarships vanish. Here is the honest version.</p>
{CTA}
<h2>The money</h2>
<p>Across the {len(CC):,} community colleges in our dataset, the median sticker cost is about <b>{money(med_cc)} per year</b>, versus about <b>{money(med_uni)}</b> at four-year universities. Two years at that gap is real money — before living costs, which still apply, and before any scholarship you might have won by entering a university directly.</p>
{table(rows, ["Community college","Sticker /yr","Transfer-out rate","International","Admission"])}
<p class="small mut">Transfer-out rate is the share of students who transfer out (College Scorecard). It is not a guarantee that your credits will transfer to your target university.</p>
<h2>The risks nobody puts in the brochure</h2>
<div class="card"><ul>
<li><b>Credit transfer:</b> articulation agreements decide which courses count. Get the transfer map for your exact target university and major, in writing.</li>
<li><b>Visa interview:</b> officers may ask why this pathway. A clear academic and financial plan matters; a vague one hurts.</li>
<li><b>Scholarships:</b> many big merit awards are for first-time freshmen. Transfer scholarships exist but are usually smaller — compare the full four-year cost, not year one.</li>
<li><b>Community and support:</b> check international student services, housing (many community colleges have no dorms), and transport.</li>
</ul></div>
<h2>Who this pathway suits</h2>
<p>Students with a firm target university, a written articulation path, and a budget where the saving changes what is possible. In our quiz, choose <b>Community college → transfer</b> as your entry pathway: community colleges appear as their own clearly labelled set with transfer-out rates and 2+2 cost estimates, never mixed into the direct bachelor's list.</p>
{CTA}
"""
faqs = [
 ("Is community college a good option for international students?",
  "It can be, if you have a target university, a written credit-transfer (articulation) path, and a full four-year cost comparison including scholarships you might lose. Median sticker cost is far below four-year universities, but credit transfer and visa planning decide whether the saving is real."),
 ("Do community college credits transfer to universities?",
  "Only under articulation agreements and each receiving university's rules. Some courses transfer as electives rather than major requirements. Confirm the transfer map for your exact major before enrolling."),
]
open(os.path.join(WEB, "community-college-transfer.html"), "w").write(page(
    "community-college-transfer.html",
    "Community College to University Transfer (2+2) for International Students",
    "Honest 2+2 transfer guide: costs, transfer-out rates for 906 community colleges, credit and visa risks.",
    body, faqs))


# ---------- 6. Master's / PhD assistantships (RA/TA/GA) ----------
def clamp01(x): return max(0.0, min(1.0, x))
def assistantship_outlook(u):
    """Mirror of assistantshipInfo() in web/index.html. Labeled proxy:
    no public dataset counts RA/GA/TA positions per school."""
    if u["kind"] == "cc": return 0.05, "Limited"
    parts = []
    res = {15:1,16:.85,17:.65,18:.55,19:.45,20:.35,21:.2,22:.15,23:.12,27:.6,25:.5,26:.4,24:.25}.get(u.get("ccbasic"))
    if res is not None: parts.append((res,.34))
    g = u.get("grad_enrollment")
    if g is not None:
        parts.append((clamp01((math.log10(g+1)-2)/2.6),.24))
        tot = g + (u.get("undergrad_enrollment") or 0)
        if tot > 0: parts.append((clamp01((g/tot)/.35),.14))
    if u.get("highest_degree") is not None:
        parts.append((.75 if u["highest_degree"]>=4 else .08,.12))
    if u.get("instr_spend"):
        parts.append((clamp01((u["instr_spend"]-5000)/22000),.08))
    if u.get("ft_faculty_share") is not None:
        parts.append((clamp01(u["ft_faculty_share"]),.08))
    if not parts: return 0.3, "Limited"
    score = sum(v*w for v,w in parts)/sum(w for _,w in parts)
    if u.get("highest_degree") is not None and u["highest_degree"] < 4:
        score = min(score,.25)
    return score, ("Strong" if score>=.68 else "Moderate" if score>=.45 else "Limited")

for u in UNI:
    u["_assist"], u["_assist_tier"] = assistantship_outlook(u)
from collections import Counter as _Counter
_tiers = _Counter(u["_assist_tier"] for u in UNI)
_r1 = sum(1 for u in UNI if u.get("ccbasic")==15)
_r2 = sum(1 for u in UNI if u.get("ccbasic")==16)
_grad_cov = sum(1 for u in UNI if u.get("grad_enrollment") is not None)
pool = [u for u in UNI if u.get("ccbasic") in (15,16) and (u.get("grad_enrollment") or 0) >= 3000
        and u["control"] != 3]
pool.sort(key=lambda u: -u["_assist"])
top = pool[:20]
rows = [[uni_link(u), "R1" if u["ccbasic"]==15 else "R2",
         f'{u["grad_enrollment"]:,}' if u.get("grad_enrollment") else "—",
         pct(u["grad_enrollment"]/max(u["grad_enrollment"]+(u["undergrad_enrollment"] or 0),1)) if u.get("grad_enrollment") else "—",
         u["_assist_tier"], money(u["_net"]), pct(u["intl_share"],1)] for u in top]
body = f"""
<h1>Master's &amp; PhD Assistantships in the US: RA, TA, and GA Explained Honestly</h1>
<p class="lede">An assistantship can turn an unaffordable US degree into a funded one: tuition waiver plus a monthly stipend, in exchange for research or teaching work. It is also the most oversold promise in study-abroad marketing. Here is how it actually works, and where the odds are real.</p>
{CTA}
<h2>RA, TA, GA — what the letters mean</h2>
<div class="card"><ul>
<li><b>RA (Research Assistant):</b> you work in a professor's lab or project, paid from their research grants. Most common in STEM. This is why field matters: grant money concentrates in engineering, computer science, and the sciences.</li>
<li><b>TA (Teaching Assistant):</b> you grade, run lab/discussion sections, and hold office hours for undergraduate courses. Departments with large undergraduate programs hire many TAs — including in humanities and social sciences.</li>
<li><b>GA (Graduate Assistant):</b> the umbrella term, sometimes administrative or student-services roles.</li>
</ul>
<p>Typical packages combine a partial or full <b>tuition waiver</b> with a <b>stipend</b> for roughly 20 hours of work per week (the F-1 on-campus limit during term). Exact amounts vary enormously by university, department, and field — anyone quoting you a guaranteed figure before admission is guessing.</p></div>
<h2>The honest odds: master's vs PhD</h2>
<p><b>PhD:</b> at research universities, a funded offer (waiver + stipend, usually via RA/TA) is the norm, especially in STEM. An unfunded PhD offer is usually a polite no — think very carefully before self-funding a doctorate.</p>
<p><b>Master's:</b> most master's students self-pay. Assistantships exist mainly at <b>R1</b> (doctoral, very high research activity) and <b>R2</b> (high research activity) universities, are department-level and competitive, and are often won <i>after</i> your first semester, once professors know your work. Plan your finances as if you will pay; treat an assistantship as a win, not a plan — unless you target research universities deliberately and apply early.</p>
<h2>Where assistantships concentrate</h2>
<p>No public dataset counts RA/GA/TA positions per university, so our tool estimates an <b>assistantship outlook</b> from research activity: Carnegie classification, graduate enrollment and share, graduate degrees offered, instructional spending, and full-time faculty share (College Scorecard). It is labelled an estimate everywhere, and it never guarantees funding. Of the {len(UNI):,} four-year universities in our dataset, {_r1} are R1 and {_r2} are R2; graduate enrollment is reported for {_grad_cov:,} of them. Outlook across all four-year schools: <b>{_tiers['Strong']} Strong · {_tiers['Moderate']} Moderate · {_tiers['Limited']} Limited</b>.</p>
{table(rows, ["University","Research class","Graduate students","Grad share","RA/GA outlook (est.)","Est. net /yr (undergrad proxy)","International"])}
<p class="small mut">Estimated net uses our undergraduate aid model as a rough university-level proxy — graduate tuition and funding differ by program. Confirm assistantship lines, waiver terms, and deadlines with the department, not the marketing page.</p>
<h2>How students actually win assistantships</h2>
<div class="card"><ol>
<li><b>Target research universities</b> in your field — use the RA/GA filter in our shortlist (quiz: Master's/PhD + "Need RA/GA assistantship funding?").</li>
<li><b>Email professors, specifically.</b> Read a recent paper, name the exact problem you want to work on, attach a one-page CV. Generic "Dear Professor, I want funding" emails are deleted.</li>
<li><b>Mind the earlier deadline.</b> Funding consideration deadlines are often weeks before admission deadlines — December/January for fall intake is common.</li>
<li><b>Ask the department directly:</b> How many RA/TA lines went to incoming master's students last year? Is the waiver full or partial? Is summer funding included? What GPA keeps it?</li>
<li><b>Get it in writing.</b> Waiver, stipend, duration, and renewal terms belong in your offer letter before you pay a deposit or face a visa interview.</li>
</ol></div>
<div class="note"><b>Red flags:</b> anyone charging a fee to "arrange" an assistantship; a university promising funding before reviewing your application; an unfunded PhD presented as normal. Assistantships are employment decided by departments and professors — no agent can sell you one.</div>
<p>In the quiz, choose <b>Master's</b> or <b>PhD</b>, answer the RA/GA funding question honestly, and every school gets an outlook estimate, a plain verdict for your profile, and "why it fits / watch out" notes — including when assistantship odds are the weak point.</p>
{CTA}
"""
faqs = [
 ("Can international master's students get RA/GA assistantships in the US?",
  "Yes, mainly at R1/R2 research universities and more often in STEM fields where research grants fund RA roles. They are department-level and competitive; most master's students still self-pay, so plan finances without one and treat an assistantship as a win. Our tool estimates outlook from research activity and labels it an estimate."),
 ("Are PhD programs in the US funded for international students?",
  "At research universities, funded PhD offers with tuition waiver and stipend (usually via RA/TA assistantship) are the norm, especially in STEM. An unfunded PhD offer should be treated as a soft rejection in most cases."),
 ("How do I apply for a research assistantship?",
  "Apply to research universities in your field before funding deadlines, email professors whose recent work matches yours with a specific research interest and one-page CV, and ask the department how many assistantship lines go to incoming students. Get waiver and stipend terms in the offer letter in writing."),
]
open(os.path.join(WEB, "masters-assistantships.html"), "w").write(page(
    "masters-assistantships.html",
    "Master's & PhD Assistantships (RA/TA/GA) for International Students",
    "Honest RA/TA/GA guide: where assistantships concentrate (R1/R2), master's vs PhD funding reality, and how students actually win them.",
    body, faqs))

# ---------- sitemap + robots ----------
urls = ["/"] + ["/" + s for s, _ in GUIDES]
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
    "".join(f"  <url><loc>{BASE}{u}</loc><changefreq>monthly</changefreq></url>\n" for u in urls) + "</urlset>\n"
open(os.path.join(WEB, "sitemap.xml"), "w").write(sitemap)
open(os.path.join(WEB, "robots.txt"), "w").write(
    f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
print("generated", [s for s, _ in GUIDES], "sitemap.xml robots.txt")
print("counts uni", len(UNI), "cc", len(CC), "median net", round(med_net))
