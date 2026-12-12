"""Enrich web/data.json with Carnegie class + program-mix shares from raw Scorecard CSV.
Honest derivations only: CCBASIC as-is; program shares are sums of PCIP degree shares."""
import csv, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
GROUPS = {  # field group -> PCIP codes (2-digit CIP families)
 "p_cs":[11], "p_eng":[14,15], "p_bus":[52], "p_math":[27],
 "p_sci":[26,40], "p_health":[51], "p_soc":[45,42], "p_hum":[23,38,39,50,54],
 "p_sport":[31],
}
def num(v):
    try:
        x=float(v); return x
    except: return None
raw={}
with open(ROOT/"pipeline/data/raw/Most-Recent-Cohorts-Institution.csv", newline='', encoding='utf-8', errors='ignore') as f:
    for r in csv.DictReader(f):
        raw[int(r['UNITID'])]=r
d=json.load(open(ROOT/"web/data.json"))
cols=d['meta']['cols']
EXTRA={'religious_affil':'RELAFFIL','pell_share':'PCTPELL','roomboard_on':'ROOMBOARD_ON','women_share':'UGDS_WOMEN','instr_spend':'INEXPFTE'}
new=['ccbasic']+list(GROUPS.keys())+list(EXTRA.keys())
for c in new:
    if c not in cols: cols.append(c)
idx={c:i for i,c in enumerate(cols)}
cov={c:0 for c in new}
for row in d['rows']:
    while len(row)<len(cols): row.append(None)
    r=raw.get(row[0],{})
    cc=num(r.get('CCBASIC')); row[idx['ccbasic']]=int(cc) if cc is not None and cc>0 else None
    if row[idx['ccbasic']] is not None: cov['ccbasic']+=1
    for g,codes in GROUPS.items():
        vals=[num(r.get(f'PCIP{c:02d}')) for c in codes]
        vals=[v for v in vals if v is not None]
        row[idx[g]]=round(sum(vals),3) if vals else None
        if vals: cov[g]+=1
for row in d['rows']:
    r=raw.get(row[0],{})
    for g,src in EXTRA.items():
        v=num(r.get(src))
        if g=='religious_affil': row[idx[g]]=1 if v else 0
        elif g in ('pell_share','women_share'): row[idx[g]]=round(v,3) if v is not None else None
        else: row[idx[g]]=int(v) if v is not None else None
        if row[idx[g]] is not None: cov[g]+=1
d['meta']['cols']=cols
d['meta']['source']='College Scorecard bulk release 2026-11-02 (incl. CCBASIC Carnegie class + PCIP program mix); IPEDS SFA 2022-23 grant aid'
json.dump(d, open(ROOT/"web/data.json","w"), separators=(',',':'))
n=len(d['rows'])
print("rows",n,"size", (ROOT/"web/data.json").stat().st_size)
for c in new: print(c, f"{cov[c]}/{n} = {cov[c]/n:.0%}")
