"""Build the release 2.2 data layers from data.json.

usage: python3 build/layers.py data.json data [--release 2.2] [--filings ../data.json] [--financing-asof YYYY-MM-DD]

Reads   data.json (the monthly snapshot, also patched daily by the filing scan),
        OUT/fundamentals.json and OUT/network.json (built separately).
Writes  OUT/{market,scores,financing,history,manifest}.json.

History: the first run seeds the dated events since model 2.0. Every later run keeps the file
and, when data.json carries a newer scoredAt, appends that run's points, any band changes and one event.
The filings layer stays inside data.json because the daily EDGAR scan writes there; the manifest points at it.
"""
import argparse, datetime as dt, json, os, statistics as st

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--release", default="2.3")
ap.add_argument("--switch-model", default=None, help="one-off: record the move to model 3.1 on this date in the history layer")
ap.add_argument("--filings", default="../data.json", help="path to data.json relative to OUT")
ap.add_argument("--financing-asof", default=None)
a = ap.parse_args()
SRC, OUT = a.src, a.out
MODEL = "2.1"
d = json.load(open(SRC))
# model 3.1 is live when its layer sits in OUT; the band then comes from it, and scores.json carries the retired 2.1 for comparison
S3P = f"{OUT}/scores3.json"
S3 = json.load(open(S3P)) if os.path.exists(S3P) else None
S3R = {r["t"]: r for r in S3["rows"]} if S3 else {}
if S3:
    MODEL = "3.1"
LE, LM = (S3["meta"]["bands"]["elevated"], S3["meta"]["bands"]["monitor"]) if S3 else (40, 20)
rows = d["rows"]
W = [10, 6, 6, 6, 6, 6, 10, 6, 10, 8, 6, 10, 10]
cap = dt.datetime.utcfromtimestamp(d["mktAt"] / 1000)
mkt_iso = cap.strftime("%Y-%m-%dT%H:%MZ")
fund = json.load(open(f"{OUT}/fundamentals.json"))
net = json.load(open(f"{OUT}/network.json"))
old_man = json.load(open(f"{OUT}/manifest.json")) if os.path.exists(f"{OUT}/manifest.json") else {}
fin_asof = a.financing_asof or ((old_man.get("layers") or {}).get("financing") or {}).get("asOf") or "2026-12-01"
today = dt.datetime.utcnow().strftime("%Y-%m-%d")


def band(v):
    return None if v is None else "Elevated" if v >= LE else "Monitor" if v >= LM else "Lower"


def band21(v):
    return None if v is None else "Elevated" if v >= 40 else "Monitor" if v >= 20 else "Lower"


def live(r):
    """The banding score of the live model for row r."""
    if S3:
        x = S3R.get(r["t"])
        return x["sc"] if x else None
    return r.get("acc")


# last weekday before the capture day; US holidays are not modelled, so the page text does not name the date
sess = cap.date() - dt.timedelta(days=1)
while sess.weekday() >= 5:
    sess -= dt.timedelta(days=1)

market = {"layer": "market", "asOf": mkt_iso, "asOfMs": d["mktAt"], "tz": "UTC", "session": sess.isoformat(),
          "source": "StockAnalysis screener, shown with StockAnalysis's permission",
          "rows": [{"t": r["t"], "m": r["m"], "m0": r.get("m0")} for r in rows]}
scores = {"layer": "scores", "asOf": d["scoredAt"], "tz": "UTC", "model": "2.1", "source": "SEC EDGAR XBRL companyfacts",
          "rows": [{k: r.get(k) for k in ("t", "n", "cik", "sl", "salp", "acc", "s", "v", "note", "per", "cur", "mh", "mp")}
                   for r in rows]}
financing = {"layer": "financing", "asOf": fin_asof, "tz": "UTC",
             "source": "Company 10-Q, 10-K and 20-F notes read by hand, and dated research",
             "rows": [{"t": r["t"], "ov": r.get("ov"), "cmp": (r["comp"] if r.get("ov") is not None else None),
                       "fq": r.get("fq"), "fe": r.get("fe"), "ob": r.get("ob")} for r in rows]}

# ---------------- history ----------------
hp = f"{OUT}/history.json"
if os.path.exists(hp):
    history = json.load(open(hp))
    by_t = {h["t"]: h for h in history["rows"]}
    last_d = max(p["d"] for h in history["rows"] for p in h["pts"])
    if a.switch_model and S3 and a.switch_model > last_d:
        changes = []
        for r in rows:
            acc = live(r)
            pt = {"d": a.switch_model, "acc": acc, "basis": acc, "band": band(acc), "model": "3.1"}
            h = by_t.get(r["t"])
            if h is None:
                history["rows"].append({"t": r["t"], "pts": [pt]}); continue
            prev = h["pts"][-1]; h["pts"].append(pt)
            if prev["band"] and pt["band"] and prev["band"] != pt["band"]:
                changes.append({"t": r["t"], "from": prev["band"], "to": pt["band"], "fromV": round(prev["acc"], 1), "toV": round(acc, 1),
                                "cause": "methodology", "why": "Model 3.1 replaced 2.1: 23 tests, missing data at the universe average, bands at 24 and 15",
                                "d": a.switch_model})
        history["bandChanges"] += changes
        history["events"].append({"d": a.switch_model, "kind": "methodology", "what": f"Model 3.1 replaced 2.1. {len(changes)} band changes: " + ", ".join(f"{c['t']} {c['from']} to {c['to']}" for c in changes) + "."})
        print("history: model switch recorded,", len(changes), "band changes")
    elif d["scoredAt"] > last_d:
        changes, moved = [], 0
        for r in rows:
            acc = live(r)
            pt = {"d": d["scoredAt"], "acc": acc, "basis": acc, "band": band(acc), "model": MODEL}
            h = by_t.get(r["t"])
            if h is None:
                history["rows"].append({"t": r["t"], "pts": [pt]})
                continue
            prev = h["pts"][-1]
            h["pts"].append(pt)
            if prev["acc"] is not None and acc is not None and abs(acc - prev["acc"]) >= 5:
                moved += 1
            if prev["band"] and pt["band"] and prev["band"] != pt["band"]:
                changes.append({"t": r["t"], "from": prev["band"], "to": pt["band"], "fromV": round(prev["acc"], 1),
                                "toV": round(acc, 1), "cause": "company data", "why": "New filings at the monthly re-score",
                                "d": d["scoredAt"]})
        history["bandChanges"] += changes
        what = f"Monthly re-score. {len(changes)} band change{'s' if len(changes) != 1 else ''}"
        what += (": " + ", ".join(f"{c['t']} {c['from']} to {c['to']}" for c in changes)) if changes else ""
        what += f". {moved} score{'s' if moved != 1 else ''} moved by 5 points or more."
        history["events"].append({"d": d["scoredAt"], "kind": "company data", "what": what})
        print("history: appended", d["scoredAt"], len(changes), "band changes")
    else:
        print("history: no new scoring date, kept as is")
    history["asOf"] = today
else:
    hist_rows, band_changes = [], []
    for r in rows:
        acc, comp = r.get("acc"), r.get("comp")
        b20 = band21(comp if r.get("ov") is not None else acc)  # model 2.0 banded on the 70/30 composite where assessed
        b21 = band21(acc)
        pts = [{"d": "2026-11-28", "acc": acc, "basis": comp if r.get("ov") is not None else acc, "band": b20, "model": "2.0"},
               {"d": "2026-12-01", "acc": acc, "basis": comp if r.get("ov") is not None else acc, "band": b20, "model": "2.0"},
               {"d": "2026-12-02", "acc": acc, "basis": acc, "band": b21, "model": "2.1"}]
        hist_rows.append({"t": r["t"], "pts": pts})
        if b20 != b21:
            band_changes.append({"t": r["t"], "from": b20, "to": b21, "fromV": round(comp, 1), "toV": round(acc, 1),
                                 "cause": "methodology", "why": "Model change: band on accounting score alone", "d": "2026-12-02"})
    sec = d.get("sec") or {}
    events = [
        {"d": "2026-11-28", "kind": "methodology", "what": "Model 2.0, first published release. 109 companies scored on 13 tests. Band set by the 70/30 composite where financing was assessed."},
        {"d": "2026-12-01", "kind": "company data", "what": "Monthly re-score. No new 10-Q or 10-K since 28 Nov, so no accounting score moved."},
        {"d": "2026-12-01", "kind": "research", "what": "Off-balance-sheet amounts read by hand for every company. Oracle's financing answer on leases not yet started moved from 0 to 2."},
        {"d": "2026-12-02", "kind": "methodology", "what": "Model 2.1. Band rests on the accounting score alone. " + ", ".join(f"{c['t']} {c['from']} to {c['to']}" for c in band_changes) + "."},
        {"d": "2026-12-02", "kind": "company data", "what": "Daily EDGAR scan: MRVL 10-Q filed 2026-12-01, CRNC 10-K filed 2026-12-01. Scores wait for the next monthly run."},
        {"d": "2026-12-02", "kind": "coverage", "what": f"Fundamentals layer added from SEC XBRL for {sum(1 for s in fund['status'] if s['status'] == 'ok')} of {len(rows)} companies. No score uses it."},
        {"d": "2026-12-02", "kind": "research", "what": f"Capital-flow database: {len(net['records'])} relationships, each with a source and an evidence class."},
        {"d": "2026-12-02", "kind": "release", "what": "Release 2.2 published: data layers, a page per company, screener workspaces and the capital-flow map. No score changed."},
    ]
    history = {"layer": "history", "asOf": today, "tz": "UTC", "events": events, "bandChanges": band_changes, "rows": hist_rows,
               "excluded": "Screens run on 20 and 21 Nov 2026 used an earlier method and StockAnalysis inputs, so they are not comparable and are left out."}
    print("history: seeded")

# ---------------- provisional policy review (proposal only; model 2.1 rule stays in force) ----------------
sc = [r for r in rows if live(r) is not None]
def tr(r): return sum(1 for v in r["s"] if v is not None)
def wc(r): return sum(W[i] for i, v in enumerate(r["s"]) if v is not None)
heavy = [i for i, w in enumerate(W) if w == 10]  # T1, T7, T9, T12, T13
cur_prov = {r["t"] for r in sc if tr(r) <= 7}
alt_prov = {r["t"] for r in sc if wc(r) < 60 or sum(1 for i in heavy if r["s"][i] is None) >= 2}
review = {"rule21": "7 or fewer of 13 tests ran", "proposal": "weighted coverage under 60, or two or more of the five 10-weight tests missing",
          "current": sorted(cur_prov), "proposed": sorted(alt_prov), "add": sorted(alt_prov - cur_prov),
          "drop": sorted(cur_prov - alt_prov),
          "wcDist": {"min": min(wc(r) for r in sc), "median": st.median(wc(r) for r in sc), "under60": sum(1 for r in sc if wc(r) < 60)}}

# ---------------- 200-day check ----------------
chk = []
for r in rows:
    m = r["m"]
    if not m.get("ma200"):
        chk.append({"t": r["t"], "issue": "no 200-day average (listed under 200 sessions ago)"})
        continue
    if not (m["l52"] * 0.999 <= m["ma200"] <= m["h52"] * 1.001):
        chk.append({"t": r["t"], "issue": "200-day average outside the 52-week range"})
    if m["h52"] / max(m["l52"], 1e-9) > 8:
        chk.append({"t": r["t"], "issue": f"52-week high is {m['h52'] / m['l52']:.0f}x the low; check for a listing or corporate action"})
d200 = [(r["m"]["p"] / r["m"]["ma200"] - 1) * 100 for r in rows if r["m"].get("ma200")]
el = [(r["m"]["p"] / r["m"]["ma200"] - 1) * 100 for r in sc if live(r) >= LE and r["m"].get("ma200")]
validation = {"d200": {"n": len(d200), "median": round(st.median(d200), 1), "elevatedMedian": round(st.median(el), 1) if el else None,
                       "above": sum(1 for v in d200 if v > 0), "checks": chk,
                       "convention": "Simple average of the last 200 daily closes, as published by StockAnalysis. Not recomputed here, because the page holds no daily price history."}}

manifest = {
    "release": a.release, "built": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "universe": len(rows), "scored": len(sc),
    "layers": {
        "market": {"file": "market.json", "asOf": mkt_iso, "tz": "UTC", "cadence": "Monthly, captured at the accounting run",
                   "source": "StockAnalysis screener", "staleAfterDays": 5,
                   "note": f"Captured prices, not live. The {cap:%H:%M} UTC capture on {cap.day} {cap:%b} carries closes from the previous US trading session.",
                   "licence": "Shown with StockAnalysis's permission"},
        "scores": {"file": "scores.json", "asOf": d["scoredAt"], "tz": "UTC", "cadence": "First business day of each month",
                   "source": "SEC EDGAR XBRL companyfacts", "staleAfterDays": 35, "model": "2.1" if S3 else MODEL,
                   **({"note": "Model 2.1, retired 6 Dec 2026. Kept for comparison and for company details."} if S3 else {})},
        **({"scores3": {"file": "scores3.json", "asOf": S3["asOf"], "tz": "UTC", "cadence": "First business day of each month",
                        "source": "SEC EDGAR XBRL companyfacts and submissions", "staleAfterDays": 35, "model": "3.1",
                        "bands": {"elevated": LE, "monitor": LM}}} if S3 else {}),
        "filings": {"file": a.filings, "keys": ["sec", "secThrough", "secFailed"], "tz": "UTC",
                    "cadence": "Weekdays at 03:37 UTC", "source": "SEC EDGAR submissions API", "staleAfterDays": 4},
        "fundamentals": {"file": "fundamentals.json", "asOf": fund["asOf"], "tz": "UTC", "cadence": "Monthly, on the 2nd",
                         "source": fund["source"], "staleAfterDays": 35, "perCompany": "co/{t}.json"},
        "financing": {"file": "financing.json", "asOf": fin_asof, "tz": "UTC", "cadence": "When new evidence is read",
                      "source": "Filings and dated research, read by hand", "staleAfterDays": 45},
        "network": {"file": "network.json", "asOf": net["asOf"], "tz": "UTC", "cadence": "When new deals are read",
                    "source": "Each record names its own source", "staleAfterDays": 45},
        "history": {"file": "history.json", "asOf": history["asOf"], "tz": "UTC", "cadence": "Each run", "source": "Pipeline run log"},
    },
    "review": review, "validation": validation,
}
for name, obj in [("market", market), ("scores", scores), ("financing", financing), ("history", history), ("manifest", manifest)]:
    tmp = f"{OUT}/{name}.json.tmp"
    json.dump(obj, open(tmp, "w"), separators=(",", ":"))
    os.replace(tmp, f"{OUT}/{name}.json")
print("layers written to", OUT, "release", a.release, "| provisional review add", review["add"], "| 200-day above", validation["d200"]["above"], "of", len(d200))
