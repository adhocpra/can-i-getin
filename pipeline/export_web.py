#!/usr/bin/env python3
"""Export web/data.json — ALL qualifying four-year schools.

Coverage rule (Dec 12, 2026): TWO clearly-labeled sets, never mixed.
  * kind="uni": every operating, four-year (ICLEVEL=1),
    bachelor's-predominant (PREDDEG=3), degree-granting (HIGHDEG>=3)
    institution with any cost data (direct bachelor's / master's / PhD).
  * kind="cc": community colleges for the transfer pathway —
    operating, two-year (ICLEVEL=2), certificate/associate-predominant
    (PREDDEG 1-2), offering an associate degree (HIGHDEG>=2), in-person,
    with cost data. Shown ONLY under the CC -> transfer pathway.

Excluded, with reasons:
  * graduate-only / certificate-only / non-degree (PREDDEG 0/4, HIGHDEG<3)
  * closed institutions (CURROPER=0)
  * distance-only institutions (DISTANCEONLY=1) — F-1 study requires
    in-person enrollment
  * federal service academies — effectively closed to internationals
  * no cost data at all (no COSTT4_A and no tuition) — cannot answer
    the scholarship/net-cost question even as a range

Kept even when admit rate / SAT / aid data is missing: the UI labels
those gaps with low-confidence bands instead of hiding the school.
Earlier versions also required admit rate + 800+ undergrads, which cut
the list to 1,181 and hid hundreds of real four-year options.
"""
import csv
import json
import pathlib
import sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent
GROUPS = {"p_cs": [11], "p_eng": [14, 15], "p_bus": [52], "p_math": [27],
          "p_sci": [26, 40], "p_health": [51], "p_soc": [45, 42],
          "p_hum": [23, 38, 39, 50, 54], "p_sport": [31],
          # granular PCIP shares for the graduate field list
          "p_ag": [1], "p_env": [3], "p_arch": [4], "p_comm": [9],
          "p_edu": [13], "p_lang": [16], "p_legal": [22], "p_lib": [25],
          "p_bio": [26], "p_inter": [30], "p_phil": [38], "p_phys": [40],
          "p_psych": [42], "p_sec": [43], "p_pub": [44], "p_socsci": [45],
          "p_arts": [50], "p_hist": [54]}
EXTRA = {"religious_affil": "RELAFFIL", "pell_share": "PCTPELL",
         "roomboard_on": "ROOMBOARD_ON", "women_share": "UGDS_WOMEN",
         "instr_spend": "INEXPFTE",
         # RA/GA assistantship proxy inputs (no public per-school
         # assistantship counts exist; see assistantshipInfo in web app)
         "grad_enrollment": "GRADS", "highest_degree": "HIGHDEG",
         "ft_faculty_share": "PFTFAC"}
BASE_COLS = ["unitid", "name", "city", "state", "website", "control",
             "locale", "admit_rate", "sat_total_25", "sat_total_75",
             "sat_avg", "act_25", "act_75", "act_mid",
             "undergrad_enrollment", "intl_share", "asian_share",
             "cost_of_attendance", "tuition_out_state", "intl_sticker_cost",
             "inst_grant_pct", "inst_grant_avg", "grad_rate_150",
             "grad_rate_intl", "retention_rate", "median_earnings_10yr",
             "median_grad_debt"]
ACADEMIES = ("Merchant Marine Academy", "Military Academy", "Naval Academy",
             "Air Force Academy", "Coast Guard Academy")


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main():
    raw = {}
    with open(ROOT / "pipeline/data/raw/Most-Recent-Cohorts-Institution.csv",
              newline="", encoding="utf-8", errors="ignore") as f:
        for r in csv.DictReader(f):
            raw[int(r["UNITID"])] = r

    con = sqlite3.connect(ROOT / "pipeline/data/universities.db")
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM universities").fetchall()
    con.close()

    fees = {e["unitid"]: e for e in
            json.load(open(ROOT / "pipeline/fee-data.json"))["entries"]}

    cols = BASE_COLS + ["ccbasic"] + list(GROUPS) + list(EXTRA) + \
        ["fee_status", "fee_amount", "fee_source", "kind",
         "transfer_rate", "open_admission"]
    out, excluded = [], {}
    for r in rows:
        u = dict(r)
        src = raw.get(u["unitid"], {})

        def drop(reason):
            excluded[reason] = excluded.get(reason, 0) + 1

        if u["currently_operating"] != 1:
            drop("closed"); continue
        level, pred = num(src.get("ICLEVEL")), u["predominant_degree"]
        if level == 1 and pred == 3 and (u["highest_degree"] or 0) >= 3:
            kind = "uni"
        elif level == 2 and pred in (1, 2) and (u["highest_degree"] or 0) >= 2:
            kind = "cc"  # community college, transfer pathway only
        elif level in (2, 3) or pred in (1, 2):
            drop("two-year / less-than-two-year, no associate degree"); continue
        else:
            drop("graduate-only / certificate / non-degree"); continue
        if num(src.get("DISTANCEONLY")) == 1:
            drop("distance-only (no in-person F-1)"); continue
        if any(a in u["name"] for a in ACADEMIES):
            drop("federal service academy"); continue
        if not u["intl_sticker_cost"] and not u["tuition_out_state"]:
            drop("no cost data at all"); continue
        if not u["intl_sticker_cost"]:
            u["intl_sticker_cost"] = u["tuition_out_state"]

        rec = []
        for c in BASE_COLS:
            v = u.get(c)
            if isinstance(v, float):
                v = round(v, 4)
            rec.append(v)
        cc = num(src.get("CCBASIC"))
        rec.append(int(cc) if cc and cc > 0 else None)
        for codes in GROUPS.values():
            vals = [num(src.get(f"PCIP{c:02d}")) for c in codes]
            vals = [v for v in vals if v is not None]
            rec.append(round(sum(vals), 3) if vals else None)
        for g, field in EXTRA.items():
            v = num(src.get(field))
            if g == "religious_affil":
                rec.append(1 if v else 0)
            elif g in ("pell_share", "women_share", "ft_faculty_share"):
                rec.append(round(v, 3) if v is not None else None)
            else:
                rec.append(int(v) if v is not None else None)
        fee = fees.get(u["unitid"])
        rec += [fee["status"], fee["amount"],
                f"{fee['source_type']} {fee['year']}"] if fee else [None] * 3
        if kind == "cc":  # two-year outcome fields live under _L4 names
            gi = BASE_COLS.index("grad_rate_150")
            ri = BASE_COLS.index("retention_rate")
            if rec[gi] is None: rec[gi] = num(src.get("C150_L4"))
            if rec[ri] is None: rec[ri] = num(src.get("RET_FTL4"))
        tr = num(src.get("TRANS_L4")) if kind == "cc" else None
        rec += [kind, round(tr, 4) if tr is not None else None,
                1 if num(src.get("OPENADMP")) == 1 else 0]
        out.append(rec)

    out.sort(key=lambda r: r[1].lower())
    data = {"meta": {
        "source": "College Scorecard bulk release 2026-11-02 (incl. "
                  "CCBASIC Carnegie class + PCIP program mix); "
                  "IPEDS SFA 2022-23 grant aid",
        "coverage": "All operating four-year, bachelor's-predominant "
                    "US colleges/universities with cost data, plus "
                    "community colleges (kind=cc) shown only under "
                    "the transfer pathway.",
        "count": len(out), "cols": cols}, "rows": out}
    dest = ROOT / "web/data.json"
    dest.write_text(json.dumps(data, separators=(",", ":")))
    print(f"rows {len(out)} size {dest.stat().st_size}")
    from collections import Counter
    print("kinds:", Counter(r[cols.index('kind')] for r in out))
    print("excluded:", json.dumps(excluded, indent=1))
    for i, c in enumerate(cols):
        n = sum(1 for r in out if r[i] is not None)
        print(f"{c:<24} {n}/{len(out)} = {n/len(out):.0%}")


if __name__ == "__main__":
    main()
