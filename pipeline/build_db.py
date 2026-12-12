#!/usr/bin/env python3
"""Build the Can I Get In? universities database from free public data.

Sources (bulk download, no API key, no account):
  1. College Scorecard "Most Recent Cohorts (Institution-Level Data)"
     https://ed-public-download.scorecard.network/downloads/Most-Recent-Cohorts-Institution_11022026.zip
     (U.S. Dept. of Education; release dated 2026-11-02, downloaded 2026-12-12)
  2. IPEDS Student Financial Aid component SFA2223
     https://nces.ed.gov/ipeds/datacenter/data/SFA2223.zip
     (NCES; 2022-23 collection. SFA2324 returned 404 on 2026-12-12.)

Output: pipeline/data/universities.db (SQLite) with one clean
`universities` table plus a `field_coverage` table documenting the
source and non-null coverage of every field.

Run:  python3 build_db.py            (uses CSVs already in data/raw/)
      python3 build_db.py --download (fetch fresh copies first)
"""
import argparse
import csv
import os
import sqlite3
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "data", "raw")
DB_PATH = os.path.join(HERE, "data", "universities.db")

DOWNLOADS = {
    "scorecard.zip":
        "https://ed-public-download.scorecard.network/downloads/"
        "Most-Recent-Cohorts-Institution_11022026.zip",
    "SFA2223.zip":
        "https://nces.ed.gov/ipeds/datacenter/data/SFA2223.zip",
}

# Scorecard column -> (universities column, type, description)
SCORECARD_FIELDS = {
    "UNITID": ("unitid", "INTEGER", "IPEDS institution ID (join key)"),
    "INSTNM": ("name", "TEXT", "Institution name"),
    "CITY": ("city", "TEXT", "City"),
    "STABBR": ("state", "TEXT", "State abbreviation"),
    "INSTURL": ("website", "TEXT", "Institution website"),
    "CONTROL": ("control", "INTEGER", "1=public 2=private nonprofit 3=private for-profit"),
    "PREDDEG": ("predominant_degree", "INTEGER", "Predominant degree (3=bachelor's)"),
    "HIGHDEG": ("highest_degree", "INTEGER", "Highest degree offered"),
    "CURROPER": ("currently_operating", "INTEGER", "1 if currently operating"),
    "ICLEVEL": ("institution_level", "INTEGER", "1=four-year 2=two-year 3=less-than-two-year"),
    "DISTANCEONLY": ("distance_only", "INTEGER", "1 if distance-education only"),
    "LOCALE": ("locale", "INTEGER", "IPEDS locale code (11=large city ... 43=rural remote)"),
    "ADM_RATE": ("admit_rate", "REAL", "Admission rate, overall (not international-specific)"),
    "SATVR25": ("sat_reading_25", "INTEGER", "SAT Evidence-Based Reading 25th pct, admitted"),
    "SATVR75": ("sat_reading_75", "INTEGER", "SAT Evidence-Based Reading 75th pct, admitted"),
    "SATMT25": ("sat_math_25", "INTEGER", "SAT Math 25th pct, admitted"),
    "SATMT75": ("sat_math_75", "INTEGER", "SAT Math 75th pct, admitted"),
    "SAT_AVG": ("sat_avg", "INTEGER", "Average SAT total of admitted students"),
    "ACTCM25": ("act_25", "INTEGER", "ACT composite 25th pct, admitted"),
    "ACTCM75": ("act_75", "INTEGER", "ACT composite 75th pct, admitted"),
    "ACTCMMID": ("act_mid", "INTEGER", "ACT composite midpoint, admitted"),
    "UGDS": ("undergrad_enrollment", "INTEGER", "Degree-seeking undergraduate enrollment"),
    "UGDS_NRA": ("intl_share", "REAL", "Share of undergrads who are nonresident aliens"),
    "UGDS_ASIAN": ("asian_share", "REAL", "Share of undergrads who are Asian (context only)"),
    "COSTT4_A": ("cost_of_attendance", "INTEGER", "Avg annual cost of attendance, academic-year institutions"),
    "TUITIONFEE_IN": ("tuition_in_state", "INTEGER", "Tuition + fees, in-state"),
    "TUITIONFEE_OUT": ("tuition_out_state", "INTEGER", "Tuition + fees, out-of-state (what internationals pay at publics)"),
    "NPT4_PUB": ("net_price_public", "INTEGER", "Avg net price, public (federal-aid recipients only; NOT international)"),
    "NPT4_PRIV": ("net_price_private", "INTEGER", "Avg net price, private (federal-aid recipients only; NOT international)"),
    "PCTPELL": ("pell_share", "REAL", "Share of undergrads receiving Pell (domestic need proxy)"),
    "C150_4": ("grad_rate_150", "REAL", "Completion rate within 150% of normal time, 4-year"),
    "C150_4_NRA": ("grad_rate_intl", "REAL", "Completion rate 150%, nonresident alien cohort"),
    "RET_FT4": ("retention_rate", "REAL", "Full-time retention rate, 4-year"),
    "MD_EARN_WNE_P10": ("median_earnings_10yr", "INTEGER", "Median earnings 10 yrs after entry (federal-aid cohort)"),
    "GRAD_DEBT_MDN": ("median_grad_debt", "INTEGER", "Median debt of graduates (federal-aid cohort)"),
}

# IPEDS SFA2223 column -> (universities column, type, description)
# NOTE: IPEDS SFA does NOT break grant aid out for nonresident aliens.
# These are full-time first-time (FTFT) figures dominated by domestic
# students; the app must label aid estimates derived from them as
# low-confidence proxies. See SPEC.md "Honesty rules".
SFA_FIELDS = {
    "IGRNT_P": ("inst_grant_pct", "REAL", "% FTFT awarded institutional grant aid (IPEDS SFA2223)"),
    "IGRNT_A": ("inst_grant_avg", "INTEGER", "Avg institutional grant amount to recipients (IPEDS SFA2223)"),
    "UAGRNTP": ("any_grant_pct", "REAL", "% FTFT awarded any grant aid (IPEDS SFA2223)"),
    "UAGRNTA": ("any_grant_avg", "INTEGER", "Avg grant amount, all sources (IPEDS SFA2223)"),
}

MISSING = {"", "NULL", "PrivacySuppressed", "NA", "."}


def clean(value, typ):
    if value is None:
        return None
    value = value.strip()
    if value in MISSING:
        return None
    try:
        if typ == "INTEGER":
            return int(float(value))
        if typ == "REAL":
            return float(value)
    except ValueError:
        return None
    return value


def download():
    os.makedirs(RAW, exist_ok=True)
    for fname, url in DOWNLOADS.items():
        dest = os.path.join(RAW, fname)
        print(f"Downloading {url}")
        urllib.request.urlretrieve(url, dest)
        with zipfile.ZipFile(dest) as z:
            z.extractall(RAW)
    print("Downloads complete.")


def read_csv_rows(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        yield from csv.DictReader(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true", help="fetch fresh source files first")
    args = ap.parse_args()
    if args.download:
        download()

    scorecard_csv = os.path.join(RAW, "Most-Recent-Cohorts-Institution.csv")
    sfa_csv = os.path.join(RAW, "sfa2223.csv")
    for p in (scorecard_csv, sfa_csv):
        if not os.path.exists(p):
            sys.exit(f"Missing {p}. Run with --download first.")

    # --- Load IPEDS SFA aid indicators keyed by UNITID -------------------
    aid = {}
    for row in read_csv_rows(sfa_csv):
        uid = clean(row.get("UNITID"), "INTEGER")
        if uid is None:
            continue
        aid[uid] = {dst: clean(row.get(src), typ)
                    for src, (dst, typ, _d) in SFA_FIELDS.items()}

    # --- Build universities rows from Scorecard --------------------------
    rows = []
    for row in read_csv_rows(scorecard_csv):
        rec = {dst: clean(row.get(src), typ)
               for src, (dst, typ, _d) in SCORECARD_FIELDS.items()}
        if rec["unitid"] is None or not rec["name"]:
            continue
        # Derived: SAT total range (reading + math), the number students know.
        if rec["sat_reading_25"] and rec["sat_math_25"]:
            rec["sat_total_25"] = rec["sat_reading_25"] + rec["sat_math_25"]
        else:
            rec["sat_total_25"] = None
        if rec["sat_reading_75"] and rec["sat_math_75"]:
            rec["sat_total_75"] = rec["sat_reading_75"] + rec["sat_math_75"]
        else:
            rec["sat_total_75"] = None
        # Derived: sticker cost an international student actually faces.
        # Publics charge internationals the out-of-state rate; privates
        # charge everyone the same. COSTT4_A already includes living
        # costs but is built on in-state tuition for publics, so adjust.
        coa, t_in, t_out = (rec["cost_of_attendance"], rec["tuition_in_state"],
                            rec["tuition_out_state"])
        if coa and rec["control"] == 1 and t_in and t_out:
            rec["intl_sticker_cost"] = coa - t_in + t_out
        else:
            rec["intl_sticker_cost"] = coa
        rec.update(aid.get(rec["unitid"], {dst: None for dst, _t, _d in SFA_FIELDS.values()}))
        rows.append(rec)

    # --- Write SQLite -----------------------------------------------------
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    con = sqlite3.connect(DB_PATH)
    cols = ([(dst, typ) for dst, typ, _d in SCORECARD_FIELDS.values()]
            + [("sat_total_25", "INTEGER"), ("sat_total_75", "INTEGER"),
               ("intl_sticker_cost", "INTEGER")]
            + [(dst, typ) for dst, typ, _d in SFA_FIELDS.values()])
    col_sql = ", ".join(f"{c} {t}" for c, t in cols)
    con.execute(f"CREATE TABLE universities ({col_sql}, PRIMARY KEY (unitid))")
    names = [c for c, _t in cols]
    con.executemany(
        f"INSERT INTO universities ({', '.join(names)}) "
        f"VALUES ({', '.join('?' * len(names))})",
        [[r.get(n) for n in names] for r in rows],
    )

    # --- Coverage documentation ------------------------------------------
    con.execute("""CREATE TABLE field_coverage (
        field TEXT, source TEXT, description TEXT,
        non_null INTEGER, total INTEGER, pct_non_null REAL)""")
    sources = {}
    for src, (dst, _t, desc) in SCORECARD_FIELDS.items():
        sources[dst] = (f"College Scorecard {src}", desc)
    for src, (dst, _t, desc) in SFA_FIELDS.items():
        sources[dst] = (f"IPEDS SFA2223 {src}", desc)
    sources["sat_total_25"] = ("derived", "SAT reading 25th + math 25th")
    sources["sat_total_75"] = ("derived", "SAT reading 75th + math 75th")
    sources["intl_sticker_cost"] = ("derived",
        "Cost of attendance adjusted to out-of-state tuition for publics")
    total = len(rows)
    for name in names:
        non_null = sum(1 for r in rows if r.get(name) is not None)
        src, desc = sources[name]
        con.execute("INSERT INTO field_coverage VALUES (?,?,?,?,?,?)",
                    (name, src, desc, non_null, total,
                     round(100.0 * non_null / total, 1) if total else 0))
    con.commit()

    # --- Report ------------------------------------------------------------
    print(f"universities rows: {total}")
    print(f"{'field':<26} {'% non-null':>10}  source")
    for name, src, _d, _nn, _t, pct in con.execute(
            "SELECT * FROM field_coverage ORDER BY pct_non_null DESC"):
        print(f"{name:<26} {pct:>9}%  {src}")
    # The app's universe: ALL qualifying four-year schools (see
    # export_web.py for the full rule + exclusions). Community
    # colleges / two-year schools are not listed yet.
    n = con.execute("""SELECT COUNT(*) FROM universities
        WHERE currently_operating=1 AND institution_level=1
          AND predominant_degree=3 AND highest_degree>=3
          AND distance_only=0
          AND (intl_sticker_cost IS NOT NULL
               OR tuition_out_state IS NOT NULL)
        """).fetchone()[0]
    print(f"\nFour-year universe (before service-academy exclusion): {n}")
    con.close()
    print(f"Wrote {DB_PATH}")


if __name__ == "__main__":
    main()
