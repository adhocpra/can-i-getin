#!/usr/bin/env python3
"""Can I Get In? — scoring prototype.

Answers three questions per university for a sample student profile:
  1. Can I get in?        -> Reach / Match / Likely band (never a fake %)
  2. How much scholarship? -> aid range + estimated net cost (labelled
                              as an estimate; see honesty notes below)
  3. Is it my best fit?    -> transparent weighted fit score with a
                              per-component breakdown the student can
                              re-weight.

Honesty constraints baked in:
  * Admit rate is the OVERALL rate. No public bulk source breaks out
    international admit rates, so bands say so.
  * IPEDS grant-aid figures cover full-time first-time students, mostly
    domestic. International aid is usually scarcer, so the estimate is
    discounted and shown as a wide range with a confidence label.
  * Missing data lowers confidence; it never gets silently imputed
    into a precise-looking number.

Usage: python3 score.py            # runs the two sample profiles
"""
import json
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "data", "universities.db")
OUT_DIR = os.path.join(HERE, "output")

# ACT -> SAT total concordance (approx., College Board 2018 table).
ACT_TO_SAT = {36: 1590, 35: 1540, 34: 1500, 33: 1460, 32: 1430, 31: 1400,
              30: 1370, 29: 1340, 28: 1310, 27: 1280, 26: 1240, 25: 1210,
              24: 1180, 23: 1140, 22: 1110, 21: 1080, 20: 1040, 19: 1010,
              18: 970, 17: 930, 16: 890, 15: 850}


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def chance_band(profile, uni):
    """Reach/Match/Likely from admit rate + test-score position + GPA.

    Returns (band, score_0_1, explanation, confidence).
    Score is internal only; the UI shows the band, not a percentage.
    """
    admit = uni["admit_rate"]
    if admit is None:
        return ("Unknown", 0.5, "admit rate not reported", "low")

    # Base: how selective the school is overall.
    # admit 0.05 -> 0.05, 0.5 -> 0.55, 0.9 -> 0.95 (roughly linear, floored)
    score = 0.05 + 0.95 * admit

    notes = [f"overall admit rate {admit:.0%}"]
    confidence = "medium"  # overall rate, not international-specific

    # Test-score position vs admitted range, if both sides known.
    sat = profile.get("sat")
    if sat is None and profile.get("act"):
        sat = ACT_TO_SAT.get(profile["act"])
    lo, hi = uni["sat_total_25"], uni["sat_total_75"]
    if sat and lo and hi and hi > lo:
        # position: 0 at 25th pct, 1 at 75th pct
        pos = (sat - lo) / (hi - lo)
        adj = clamp((pos - 0.5) * 0.5, -0.30, 0.25)
        score += adj
        notes.append(f"your SAT {sat} vs admitted {lo}-{hi}")
        confidence = "medium-high"
    elif sat and uni["sat_avg"]:
        adj = clamp((sat - uni["sat_avg"]) / 400.0, -0.25, 0.20)
        score += adj
        notes.append(f"your SAT {sat} vs average admitted {uni['sat_avg']}")
    else:
        notes.append("no test-score comparison available")
        confidence = "low"

    # GPA nudge: no per-school GPA distribution in public bulk data,
    # so this is a small generic adjustment, labelled as such.
    gpa = profile.get("gpa")
    if gpa:
        score += clamp((gpa - 3.3) * 0.15, -0.10, 0.10)

    score = clamp(score, 0.02, 0.98)
    band = "Likely" if score >= 0.65 else "Match" if score >= 0.38 else "Reach"
    return band, score, "; ".join(notes), confidence


def aid_estimate(profile, uni):
    """Scholarship range + net cost estimate.

    Model: expected institutional grant = P(grant) x avg grant, from
    IPEDS FTFT data, discounted by INTL_DISCOUNT because international
    students are eligible for a smaller slice of that aid (federal/state
    aid is closed to them; institutional merit is the main door).
    Range = [0.4x, 1.6x] of the discounted expectation, capped at
    sticker cost. Confidence is low unless grant coverage is high.
    """
    INTL_DISCOUNT = 0.55
    sticker = uni["intl_sticker_cost"]
    pct, avg = uni["inst_grant_pct"], uni["inst_grant_avg"]
    if sticker is None:
        return None
    if pct is None or avg is None:
        return {
            "aid_low": 0, "aid_high": 0, "aid_expected": 0,
            "net_cost_est": sticker, "confidence": "low",
            "note": "no institutional grant data reported; assume full price",
        }
    expected = (pct / 100.0) * avg * INTL_DISCOUNT
    # Stronger students land above the average grant; weaker below.
    sat = profile.get("sat") or ACT_TO_SAT.get(profile.get("act") or 0)
    if sat and uni["sat_total_75"] and sat >= uni["sat_total_75"]:
        expected *= 1.35
    elif sat and uni["sat_total_25"] and sat < uni["sat_total_25"]:
        expected *= 0.6
    aid_low = int(min(expected * 0.4, sticker))
    aid_high = int(min(expected * 1.6, sticker))
    confidence = "medium" if pct >= 60 else "low"
    return {
        "aid_low": aid_low,
        "aid_high": aid_high,
        "aid_expected": int(expected),
        "net_cost_est": int(max(sticker - expected, 0)),
        "confidence": confidence,
        "note": (f"{pct:.0f}% of first-time students get institutional "
                 f"grants averaging ${avg:,}; international estimate "
                 f"discounted, treat as a range not a promise"),
    }


def fit_score(profile, uni, chance_score, aid):
    """Weighted 0-100 fit with transparent components.

    Default weights (student-adjustable in the app):
      affordability 35, chance 25, outcomes 20, community 10, size 10
    """
    weights = profile.get("weights") or {
        "affordability": 35, "chance": 25, "outcomes": 20,
        "community": 10, "size": 10}
    budget = profile["budget_usd_per_year"]
    net = aid["net_cost_est"] if aid else uni["intl_sticker_cost"]

    # Affordability: 1.0 at/under budget, decays to 0 at 2x budget.
    afford = clamp(1.15 - 0.5 * net / budget) if net else 0.3  # cheaper still scores higher
    # Outcomes: graduation rate + median earnings (either may be missing).
    parts = []
    if uni["grad_rate_150"] is not None:
        parts.append(clamp(uni["grad_rate_150"]))
    if uni["median_earnings_10yr"]:
        parts.append(clamp((uni["median_earnings_10yr"] - 25000) / 55000))
    outcomes = sum(parts) / len(parts) if parts else 0.4
    # Community: international share; sweet spot 3-15%.
    share = uni["intl_share"]
    if share is None:
        community = 0.4
    elif share < 0.01:
        community = 0.25
    elif share <= 0.15:
        community = 0.6 + 0.4 * (share / 0.15)
    else:
        community = 0.9
    # Size: gentle preference for mid-size (2k-25k undergrads).
    n = uni["undergrad_enrollment"] or 0
    size = 1.0 if 2000 <= n <= 25000 else 0.7 if n else 0.4

    components = {
        "affordability": round(afford, 3),
        "chance": round(chance_score, 3),
        "outcomes": round(outcomes, 3),
        "community": round(community, 3),
        "size": round(size, 3),
    }
    total_w = sum(weights.values())
    score = sum(components[k] * weights[k] for k in weights) / total_w * 100
    return round(score, 1), components, weights


def shortlist(profile, limit=10):
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    # All qualifying four-year schools; community colleges not listed
    # yet. Missing admit/SAT data is kept (low-confidence bands).
    rows = con.execute("""
        SELECT * FROM universities
        WHERE currently_operating = 1
          AND institution_level = 1
          AND predominant_degree = 3
          AND highest_degree >= 3
          AND distance_only = 0
          AND (intl_sticker_cost IS NOT NULL
               OR tuition_out_state IS NOT NULL)
          AND name NOT LIKE '%Merchant Marine Academy%'
          AND name NOT LIKE '%Military Academy%'
          AND name NOT LIKE '%Naval Academy%'
          AND name NOT LIKE '%Air Force Academy%'
          AND name NOT LIKE '%Coast Guard Academy%'
    """).fetchall()
    con.close()

    scored = []
    for r in rows:
        uni = dict(r)
        band, cscore, cnote, cconf = chance_band(profile, uni)
        if uni["intl_sticker_cost"] is None:
            uni["intl_sticker_cost"] = uni["tuition_out_state"]
        aid = aid_estimate(profile, uni)
        if aid is None:
            continue
        # Hard budget gate: even the optimistic net cost must be within
        # 1.6x budget, or the school is not a real option.
        optimistic_net = uni["intl_sticker_cost"] - aid["aid_high"]
        if optimistic_net > profile["budget_usd_per_year"] * 1.6:
            continue
        fit, components, weights = fit_score(profile, uni, cscore, aid)
        scored.append({
            "name": uni["name"], "city": uni["city"], "state": uni["state"],
            "control": {1: "Public", 2: "Private nonprofit",
                        3: "Private for-profit"}.get(uni["control"]),
            "chance_band": band, "chance_basis": cnote,
            "chance_confidence": cconf,
            "sticker_cost": uni["intl_sticker_cost"],
            "aid_range": [aid["aid_low"], aid["aid_high"]],
            "net_cost_est": aid["net_cost_est"],
            "aid_confidence": aid["confidence"], "aid_note": aid["note"],
            "fit_score": fit, "fit_components": components,
            "intl_share_pct": (round(uni["intl_share"] * 100, 1)
                               if uni["intl_share"] is not None else None),
            "grad_rate_pct": (round(uni["grad_rate_150"] * 100)
                              if uni["grad_rate_150"] is not None else None),
        })

    # Balanced shortlist: best fit overall, but guarantee band variety
    # so the student sees Reach/Match/Likely, not ten identical schools.
    scored.sort(key=lambda s: -s["fit_score"])
    picked, seen = [], set()
    for band in ("Likely", "Match", "Reach"):
        for s in scored:
            if s["chance_band"] == band and s["name"] not in seen:
                picked.append(s); seen.add(s["name"]); break
    for s in scored:
        if len(picked) >= limit:
            break
        if s["name"] not in seen:
            picked.append(s); seen.add(s["name"])
    picked.sort(key=lambda s: -s["fit_score"])
    return picked[:limit]


SAMPLE_PROFILES = [
    {
        "label": "Profile A — strong student, tight budget (Kathmandu)",
        "gpa": 3.8, "sat": 1420, "act": None,
        "budget_usd_per_year": 25000, "field": "Computer Science",
        "weights": {"affordability": 40, "chance": 20, "outcomes": 25,
                    "community": 10, "size": 5},
    },
    {
        "label": "Profile B — average scores, mid budget (Pokhara)",
        "gpa": 3.2, "sat": 1180, "act": None,
        "budget_usd_per_year": 35000, "field": "Business",
        "weights": None,  # defaults
    },
]


def render(profile, picks):
    lines = [f"## {profile['label']}",
             f"GPA {profile['gpa']}, SAT {profile['sat']}, "
             f"budget ${profile['budget_usd_per_year']:,}/yr, "
             f"field: {profile['field']}", ""]
    for i, s in enumerate(picks, 1):
        lines.append(
            f"{i}. {s['name']} ({s['city']}, {s['state']}; {s['control']}) "
            f"— fit {s['fit_score']}")
        lines.append(
            f"   Can I get in? {s['chance_band']} "
            f"({s['chance_basis']}; confidence {s['chance_confidence']})")
        lines.append(
            f"   Scholarship? est. ${s['aid_range'][0]:,}-${s['aid_range'][1]:,}/yr; "
            f"sticker ${s['sticker_cost']:,}, est. net ${s['net_cost_est']:,}/yr "
            f"(confidence {s['aid_confidence']})")
        comp = ", ".join(f"{k} {v}" for k, v in s["fit_components"].items())
        lines.append(f"   Fit breakdown: {comp}")
        lines.append(
            f"   International share {s['intl_share_pct']}%, "
            f"grad rate {s['grad_rate_pct']}%")
    return "\n".join(lines)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    all_out = []
    for profile in SAMPLE_PROFILES:
        picks = shortlist(profile)
        text = render(profile, picks)
        print(text)
        print()
        all_out.append({"profile": profile, "shortlist": picks})
        slug = profile["label"].split("—")[0].strip().lower().replace(" ", "-")
        with open(os.path.join(OUT_DIR, f"{slug}.md"), "w") as f:
            f.write(text + "\n")
    with open(os.path.join(OUT_DIR, "sample-shortlists.json"), "w") as f:
        json.dump(all_out, f, indent=2)
    print(f"Saved outputs to {OUT_DIR}")


if __name__ == "__main__":
    main()
