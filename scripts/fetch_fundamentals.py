#!/usr/bin/env python3
"""Pull reported financials and recent filings from SEC EDGAR for every company in data.json.

Writes data/fundamentals.json (one summary row per company) and
data/co/<TICKER>.json (full history for the company workspace).
usage: python3 scripts/fetch_fundamentals.py data.json data

Sources: SEC XBRL companyfacts API and submissions API. Public, no key.
Point in time: every annual value keeps the figure as first filed and as last filed,
with both accession numbers, so restatements and recasts stay visible.
"""
import json, os, sys, time, datetime as dt, urllib.request, urllib.error

UA = os.environ.get("SEC_UA", "KauserOS research pulse https://www.kauseros.com")
SRC = sys.argv[1] if len(sys.argv) > 1 else "data.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "data"
ANNUAL_FORMS = {"10-K", "10-K/A", "20-F", "20-F/A", "40-F", "40-F/A", "10-KT"}
FILING_FORMS = {"10-K", "10-K/A", "10-Q", "10-Q/A", "20-F", "20-F/A", "40-F", "6-K", "8-K", "8-K/A",
                "NT 10-K", "NT 10-Q", "NT 20-F", "DEF 14A", "S-1", "S-1/A", "F-1", "424B4", "10-KT"}

# concept lists, first match wins; (taxonomy, tag)
G, I = "us-gaap", "ifrs-full"
FLOW = {
    "rev": [(G, "RevenueFromContractWithCustomerExcludingAssessedTax"), (G, "Revenues"), (G, "SalesRevenueNet"),
            (G, "RevenueFromContractWithCustomerIncludingAssessedTax"), (G, "SalesRevenueGoodsNet"), (I, "Revenue"),
            (I, "RevenueFromContractsWithCustomers")],
    "cogs": [(G, "CostOfRevenue"), (G, "CostOfGoodsAndServicesSold"), (G, "CostOfGoodsSold"), (I, "CostOfSales")],
    "gp": [(G, "GrossProfit"), (I, "GrossProfit")],
    "rnd": [(G, "ResearchAndDevelopmentExpense"), (G, "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"),
            (I, "ResearchAndDevelopmentExpense")],
    "opi": [(G, "OperatingIncomeLoss"), (I, "ProfitLossFromOperatingActivities")],
    "ni": [(G, "NetIncomeLoss"), (G, "ProfitLoss"), (I, "ProfitLossAttributableToOwnersOfParent"), (I, "ProfitLoss")],
    "ocf": [(G, "NetCashProvidedByUsedInOperatingActivities"),
            (G, "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
            (I, "CashFlowsFromUsedInOperatingActivities")],
    "capex": [(G, "PaymentsToAcquirePropertyPlantAndEquipment"), (G, "PaymentsToAcquireProductiveAssets"),
              (I, "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"),
              (I, "PurchaseOfPropertyPlantAndEquipment")],
    "sbc": [(G, "ShareBasedCompensation"), (G, "AllocatedShareBasedCompensationExpense")],
    "da": [(G, "DepreciationDepletionAndAmortization"), (G, "DepreciationAndAmortization"),
           (G, "DepreciationAmortizationAndAccretionNet"), (I, "DepreciationAndAmortisationExpense")],
    "intx": [(G, "InterestExpense"), (G, "InterestExpenseNonoperating"), (G, "InterestExpenseDebt"), (I, "FinanceCosts")],
    "buyb": [(G, "PaymentsForRepurchaseOfCommonStock"), (I, "PaymentsToAcquireOrRedeemEntitysShares")],
    "div": [(G, "PaymentsOfDividendsCommonStock"), (G, "PaymentsOfDividends"), (I, "DividendsPaidClassifiedAsFinancingActivities")],
}
INST = {
    "cash": [(G, "CashAndCashEquivalentsAtCarryingValue"),
             (G, "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"), (I, "CashAndCashEquivalents")],
    "sti": [(G, "ShortTermInvestments"), (G, "MarketableSecuritiesCurrent"),
            (G, "AvailableForSaleSecuritiesDebtSecuritiesCurrent"), (I, "CurrentFinancialAssetsAtFairValueThroughProfitOrLoss")],
    "ltd": [(G, "LongTermDebtNoncurrent"), (G, "LongTermNotesPayable"), (G, "LongTermDebt"),
            (G, "LongTermDebtAndCapitalLeaseObligations"), (G, "SeniorNotesNoncurrent"), (G, "ConvertibleNotesPayableNoncurrent"),
            (I, "NoncurrentPortionOfNoncurrentBorrowings"), (I, "Borrowings")],
    "std": [(G, "LongTermDebtCurrent"), (G, "DebtCurrent"), (G, "NotesPayableCurrent"), (G, "ShortTermBorrowings"),
            (G, "CommercialPaper"), (I, "CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings")],
    "oll": [(G, "OperatingLeaseLiability"), (G, "OperatingLeaseLiabilityNoncurrent"), (I, "LeaseLiabilities")],
    "fll": [(G, "FinanceLeaseLiability"), (G, "FinanceLeaseLiabilityNoncurrent")],
    "eq": [(G, "StockholdersEquity"), (G, "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"),
           (I, "EquityAttributableToOwnersOfParent"), (I, "Equity")],
    "assets": [(G, "Assets"), (I, "Assets")],
    "ar": [(G, "AccountsReceivableNetCurrent"), (I, "TradeAndOtherCurrentReceivables")],
    "inv": [(G, "InventoryNet"), (I, "Inventories")],
    "ppe": [(G, "PropertyPlantAndEquipmentNet"), (I, "PropertyPlantAndEquipment")],
    "gw": [(G, "Goodwill"), (I, "Goodwill")],
}
SHARES = [("dei", "EntityCommonStockSharesOutstanding")]
DSHARES = [(G, "WeightedAverageNumberOfDilutedSharesOutstanding"),
           (I, "AdjustedWeightedAverageShares"), (I, "WeightedAverageShares")]


CACHE = os.environ.get("SEC_CACHE")


def get(url, tries=4):
    if CACHE:
        fn = os.path.join(CACHE, url.split("/")[-2] + "_" + url.rsplit("/", 1)[-1])
        if os.path.exists(fn):
            return json.load(open(fn))
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = json.load(r)
            if CACHE:
                os.makedirs(CACHE, exist_ok=True)
                json.dump(data, open(fn, "w"))
            return data
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(1.5 * (k + 1))
        except Exception:
            time.sleep(1.5 * (k + 1))
    return None


def days(a, b):
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days


def units(facts, tax, tag):
    node = facts.get(tax, {}).get(tag)
    if not node:
        return None, None
    u = node.get("units", {})
    for key in ("USD", "EUR", "TWD", "shares"):
        if key in u:
            return key, u[key]
    if u:
        k = next(iter(u))
        return k, u[k]
    return None, None


def pick(facts, cands):
    """Return (tag, unit, entries) for the first concept with any data, preferring one with recent annual data."""
    best = None
    for tax, tag in cands:
        unit, ent = units(facts, tax, tag)
        if not ent:
            continue
        last = max((e.get("end", "") for e in ent if e.get("form") in ANNUAL_FORMS), default="")
        if best is None or last > best[3]:
            best = (f"{tax}:{tag}", unit, ent, last)
    return best[:3] if best else (None, None, None)


def annual_flow(ent):
    """Annual values keyed by period end: first-filed and last-filed figures."""
    out = {}
    for e in ent:
        if e.get("form") not in ANNUAL_FORMS or not e.get("start"):
            continue
        d = days(e["start"], e["end"])
        if not 340 <= d <= 380:
            continue
        rec = out.setdefault(e["end"], [])
        rec.append(e)
    return {end: pv(v) for end, v in out.items()}


def annual_inst(ent, ends):
    out = {}
    for e in ent:
        if e.get("start") or e["end"] not in ends:
            continue
        if e.get("form") not in ANNUAL_FORMS and not str(e.get("form", "")).startswith("10-Q"):
            continue
        out.setdefault(e["end"], []).append(e)
    return {end: pv(v) for end, v in out.items()}


def pv(v):
    v = sorted(v, key=lambda e: (e.get("filed", ""), e.get("accn", "")))
    o, l = v[0], v[-1]
    return {"o": o["val"], "of": o.get("filed"), "oa": o.get("accn"), "l": l["val"], "lf": l.get("filed"), "la": l.get("accn")}


def quarters(ent):
    """Three-month values by period end (latest filed figure)."""
    q = {}
    for e in ent:
        if not e.get("start"):
            continue
        d = days(e["start"], e["end"])
        if 80 <= d <= 100:
            prev = q.get(e["end"])
            if not prev or e.get("filed", "") >= prev[1]:
                q[e["end"]] = (e["val"], e.get("filed", ""))
    return {k: v[0] for k, v in q.items()}


def ytd(ent):
    """Longest non-annual duration values from 10-Q filings, keyed by end, with duration in days."""
    y = {}
    for e in ent:
        if not e.get("start") or not str(e.get("form", "")).startswith("10-Q"):
            continue
        d = days(e["start"], e["end"])
        if 80 <= d <= 300:
            cur = y.get(e["end"])
            if not cur or d > cur[1] or (d == cur[1] and e.get("filed", "") >= cur[2]):
                y[e["end"]] = (e["val"], d, e.get("filed", ""))
    return y


def ttm(annual, ytds):
    """TTM = last FY + latest YTD - prior-year YTD of the same length (the screen's convention)."""
    if not annual:
        return None, None
    fy_end = max(annual)
    fy = annual[fy_end]["l"]
    later = sorted(k for k in ytds if k > fy_end)
    for end in reversed(later):
        val, d, _ = ytds[end]
        for pend, (pval, pd, _) in ytds.items():
            if abs(days(pend, end) - 365) <= 12 and abs(pd - d) <= 12:
                return fy + val - pval, end
    return fy, fy_end


def latest_inst(ent):
    best = None
    for e in ent:
        if e.get("start"):
            continue
        if best is None or (e["end"], e.get("filed", "")) > (best["end"], best.get("filed", "")):
            best = e
    return (best["val"], best["end"]) if best else (None, None)


def build(row):
    cik = int(row.get("cik") or 0)
    if not cik:
        return None, {"t": row["t"], "status": "no CIK"}
    facts = get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json")
    time.sleep(0.15)
    subs = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    time.sleep(0.15)
    if not facts:
        return None, {"t": row["t"], "status": "no XBRL facts"}
    f = facts.get("facts", {})
    co = {"t": row["t"], "cik": cik, "name": facts.get("entityName"), "tags": {}, "fy": {}, "q": {}, "ttm": {}, "bs": {}}
    cur = None
    fy_ends = set()
    for k, cands in FLOW.items():
        tag, unit, ent = pick(f, cands)
        if not ent:
            continue
        co["tags"][k] = tag
        if unit not in ("shares",):
            cur = cur or unit
        a = annual_flow(ent)
        keep = sorted(a)[-6:]
        for end in keep:
            co["fy"].setdefault(end, {})[k] = a[end]
        fy_ends.update(keep)
        if k in ("rev", "gp", "opi", "ni", "cogs"):
            qv = quarters(ent)
            for end in sorted(qv)[-9:]:
                co["q"].setdefault(end, {})[k] = qv[end]
        tv, tend = ttm(a, ytd(ent))
        if tv is not None:
            co["ttm"][k] = tv
            co["ttm"][k + "_end"] = tend
    for k, cands in INST.items():
        tag, unit, ent = pick(f, cands)
        if not ent:
            continue
        co["tags"][k] = tag
        a = annual_inst(ent, fy_ends)
        for end, v in a.items():
            co["fy"].setdefault(end, {})[k] = v
        lv, lend = latest_inst(ent)
        if lv is not None:
            co["bs"][k] = lv
            co["bs"][k + "_end"] = lend
    tag, unit, ent = pick(f, SHARES)
    if ent:
        lv, lend = latest_inst(ent)
        co["bs"]["sh"] = lv
        co["bs"]["sh_end"] = lend
    tag, unit, ent = pick(f, DSHARES)
    if ent:
        a = annual_flow(ent)
        for end in a:
            if end in co["fy"]:
                co["fy"][end]["dsh"] = a[end]
    # derive gross profit where only cost of revenue is tagged
    for end, v in co["fy"].items():
        if "gp" not in v and "rev" in v and "cogs" in v:
            v["gp"] = {"o": v["rev"]["o"] - v["cogs"]["o"], "l": v["rev"]["l"] - v["cogs"]["l"], "derived": 1}
    co["fy"] = dict(sorted(co["fy"].items())[-6:])
    co["q"] = dict(sorted(co["q"].items())[-9:])
    co["cur"] = cur or "USD"
    restated = []
    for end, v in co["fy"].items():
        for k, x in v.items():
            if k in ("dsh",):  # share counts move with splits; not a restatement signal
                continue
            if isinstance(x, dict) and "o" in x and x.get("o") not in (None, 0) and not x.get("derived"):
                if abs(x["l"] - x["o"]) / abs(x["o"]) > 0.005:
                    restated.append({"end": end, "k": k, "o": x["o"], "l": x["l"], "oa": x["oa"], "la": x["la"]})
    co["restated"] = restated
    if subs:
        co["sic"] = subs.get("sic")
        co["sicd"] = subs.get("sicDescription")
        co["inc"] = subs.get("stateOfIncorporation")
        co["fye"] = subs.get("fiscalYearEnd")
        co["ex"] = subs.get("exchanges")
        co["cat"] = subs.get("category")
        ba = (subs.get("addresses") or {}).get("business") or {}
        co["hq"] = ", ".join(x for x in [ba.get("city"), ba.get("stateOrCountryDescription")] if x)
        r = subs.get("filings", {}).get("recent", {})
        fl = []
        for i, form in enumerate(r.get("form", [])):
            if form not in FILING_FORMS:
                continue
            acc = r["accessionNumber"][i]
            doc = r["primaryDocument"][i]
            fl.append({"form": form, "filed": r["filingDate"][i], "rpt": r.get("reportDate", [""] * (i + 1))[i],
                       "items": (r.get("items") or [""] * (i + 1))[i],
                       "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}"})
            if len(fl) >= 20:
                break
        co["filings"] = fl
    # summary row for the screener
    t, b, fy = co["ttm"], co["bs"], co["fy"]
    ends = sorted(fy)
    def fyv(k, i):
        return fy[ends[i]][k]["l"] if len(ends) >= -i and k in fy[ends[i]] else None
    rev_g = None
    r1, r0 = fyv("rev", -1), fyv("rev", -2) if len(ends) > 1 else None
    if r1 and r0:
        rev_g = r1 / r0 - 1
    total_tags = ("us-gaap:LongTermDebt", "us-gaap:LongTermDebtAndCapitalLeaseObligations")
    cur_tags = ("us-gaap:LongTermDebtCurrent",)
    if co["tags"].get("ltd") in total_tags and co["tags"].get("std") in cur_tags:
        debt = b.get("ltd") or 0  # the total already includes the current portion
    else:
        debt = sum(x for x in [b.get("ltd"), b.get("std")] if x)
    cashi = sum(x for x in [b.get("cash"), b.get("sti")] if x)
    fcf = (t["ocf"] - t["capex"]) if "ocf" in t and "capex" in t else None
    summ = {
        "t": row["t"], "cur": co["cur"], "rev": t.get("rev"), "rev_end": t.get("rev_end"), "gp": t.get("gp"),
        "opi": t.get("opi"), "ni": t.get("ni"), "ocf": t.get("ocf"), "capex": t.get("capex"), "fcf": fcf,
        "sbc": t.get("sbc"), "rnd": t.get("rnd"), "debt": debt or None, "cash": cashi or None,
        "leases": sum(x for x in [b.get("oll"), b.get("fll")] if x) or None, "eq": b.get("eq"), "assets": b.get("assets"),
        "sh": b.get("sh"), "bs_end": b.get("assets_end") or b.get("cash_end"), "revg": rev_g,
        "fy_last": ends[-1] if ends else None, "nfy": len(ends), "restated": len(restated),
        "sicd": co.get("sicd"), "fye": co.get("fye"), "hq": co.get("hq"),
        "lastFiling": (co.get("filings") or [{}])[0],
    }
    return co, summ


def main():
    rows = json.load(open(SRC))["rows"]
    os.makedirs(f"{OUT}/co", exist_ok=True)
    summary, status = [], []
    for row in rows:
        try:
            co, summ = build(row)
        except Exception as e:  # keep going; one bad company must not stop the run
            co, summ = None, {"t": row["t"], "status": f"error: {e}"}
        if co:
            tmp = f"{OUT}/co/{row['t']}.json.tmp"
            json.dump(co, open(tmp, "w"), separators=(",", ":"))
            os.replace(tmp, f"{OUT}/co/{row['t']}.json")
            summary.append(summ)
            status.append({"t": row["t"], "status": "ok", "nfy": summ["nfy"]})
        else:
            status.append(summ)
        print(row["t"], status[-1]["status"], flush=True)
    ok = sum(1 for s in status if s["status"] == "ok")
    if ok < len([r for r in rows if r.get("cik")]) * 0.5:
        sys.exit(f"Only {ok} companies pulled; not writing the summary.")
    out = {"asOf": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "source": "SEC EDGAR XBRL companyfacts and submissions APIs",
           "rows": summary, "status": status}
    tmp = f"{OUT}/fundamentals.json.tmp"
    json.dump(out, open(tmp, "w"), separators=(",", ":"))
    os.replace(tmp, f"{OUT}/fundamentals.json")
    print(f"{ok} of {len(rows)} companies written")


if __name__ == "__main__":
    main()
