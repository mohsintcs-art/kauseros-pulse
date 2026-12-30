"""Daily SEC filing scan for AI Supply Chain Pulse.

Reads data.json, asks SEC EDGAR which periodic reports each covered company has
filed since the books were scored, and writes the results back into data.json
under "sec" and "secThrough". The page shows them in the Filings tab and the
header clock. Prices and scores are not touched.

No keys needed. SEC asks for a declared User-Agent and at most 10 requests a second.
Usage: python3 scan_filings.py data.json
"""
import json, os, sys, time, urllib.request
from datetime import datetime, timezone

UA = os.environ.get("SEC_UA", "KauserOS research pulse https://www.kauseros.com")
FORMS = {"10-Q", "10-K", "10-Q/A", "10-K/A", "NT 10-Q", "NT 10-K", "20-F", "20-F/A", "40-F", "40-F/A"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def track_update(path, rows, subs):
    """Append late-filing notices and amendments filed after the ledger's start to data/track.json.
    The ledger's bands stay fixed at its start, so a monthly re-score cannot rewrite the track record."""
    tp = os.path.join(os.path.dirname(os.path.abspath(path)), "data", "track.json")
    if not os.path.exists(tp):
        return
    t = json.load(open(tp))
    start, seen = t.get("start", ""), {w["acc"] for w in t.get("warnings", [])}
    for tk, (cik, s) in subs.items():
        if tk not in t.get("bands", {}):
            continue
        for i, form in enumerate(s["form"]):
            filed, acc = s["filingDate"][i], s["accessionNumber"][i]
            if filed > start and acc not in seen and (form.startswith("NT 1") or (form in FORMS and form.endswith("/A"))):
                doc = s["primaryDocument"][i]
                t.setdefault("warnings", []).append({"t": tk, "form": form, "filed": filed, "acc": acc,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}"})
                seen.add(acc)
    t["warnings"] = sorted(t.get("warnings", []), key=lambda w: w["filed"])
    t["asOf"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    tmp = tp + ".tmp"
    json.dump(t, open(tmp, "w"), separators=(",", ":"))
    json.load(open(tmp))
    os.replace(tmp, tp)


def main(path):
    d = json.load(open(path))
    rows = d.get("rows") or []
    since = d.get("scoredAt")
    if not rows or not since:
        sys.exit("data.json has no rows or no scoredAt, so nothing to scan")
    found, ok, failed, subs = {}, 0, [], {}
    for r in rows:
        cik = int(r.get("cik") or 0)
        if not cik:
            continue
        for attempt in range(3):
            try:
                s = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")["filings"]["recent"]
                break
            except Exception as e:
                s = None
                time.sleep(1 + 2 * attempt)
        time.sleep(0.15)
        if s is None:
            failed.append(r["t"])
            continue
        ok += 1
        subs[r["t"]] = (cik, s)
        hits = []
        for i, form in enumerate(s["form"]):
            filed = s["filingDate"][i]
            if form in FORMS and filed >= since:  # the monthly pull runs before EDGAR opens, so same-day filings are new
                acc = s["accessionNumber"][i]
                doc = s["primaryDocument"][i]
                hits.append({"form": form, "filed": filed, "acc": acc,
                             "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}"})
        if hits:
            found[r["t"]] = sorted(hits, key=lambda h: h["filed"])
    asked = ok + len(failed)
    if asked == 0 or len(failed) > asked / 2:
        sys.exit(f"SEC answered for only {ok} of {asked} companies, so data.json was left unchanged")
    track_update(path, rows, subs)
    d["sec"] = found
    d["secThrough"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    d["secFailed"] = failed
    tmp = path + ".tmp"
    json.dump(d, open(tmp, "w"), separators=(",", ":"))
    json.load(open(tmp))  # must still parse
    os.replace(tmp, path)
    n = sum(len(v) for v in found.values())
    print(f"Scanned {ok} companies since {since}. {n} filings for {len(found)} companies. {len(failed)} failed: {', '.join(failed) or 'none'}.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data.json")
