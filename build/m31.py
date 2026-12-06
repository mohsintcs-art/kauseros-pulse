"""Model 3.1 goes live: edits applied to the built page after patch.py's 2.2 edits.
Signed off by Mohsin on 6 Dec 2026. Every edit must match the expected number of times, or the build stops.
"""
import json, re

SINCE = '6 Dec 2026'

# plain English for the 23 scored tests, in T1..T23 order: id, short name, what it measures, why it matters, amber, red
GL31 = [
    ('A1', 'Receivable days', 'How long customers take to pay, on gross receivables, latest quarter against a year earlier', 'Rising days can mean sales booked early or to customers who cannot pay', '+10%', '+25%'),
    ('A2', 'Shrinking bad-debt cover', 'Receivable days rising while the bad-debt allowance shrinks as a share of receivables', 'Less provision against slower payers lifts profit', 'Days +10%', 'Days +25%'),
    ('A3', 'Deferred revenue days', 'Cash collected in advance for future work, in days of revenue', 'Falling days can mean future revenue pulled into today', '−10%', '−25%'),
    ('A4', 'Pull-forward pattern', 'Receivable days up and deferred revenue days down together', 'The classic pattern of revenue pulled forward', '', 'Both'),
    ('A5', 'Inventory against margin', 'Inventory days against a year earlier, with gross margin', 'Stock piling up while margin rises can mean costs parked on the balance sheet', '+15%', '+15% and margin up'),
    ('A6', 'Payable days', 'How long the company takes to pay its suppliers', 'Paying suppliers later flatters operating cash flow', '+25%', '+50%'),
    ('A14', 'Customer prepayments', 'Rise in deferred revenue as a share of operating cash flow', 'Cash flow propped up by customers paying early', '15%', '30%'),
    ('A8', 'Working-capital accruals', 'Change in non-cash working capital over assets, ranked across the universe', 'Profit tied up in receivables and stock tends to reverse (Sloan 1996)', '70th percentile', '90th percentile'),
    ('A9', 'Discretionary accruals', 'Accruals that sales growth, property and profitability do not explain, ranked across the universe', 'The part of accruals management chooses. Growth alone does not trigger it', '70th percentile', '90th percentile'),
    ('A13', 'Profit up, cash down', 'Quarters, of the last eight, where profit rose and operating cash fell against the same quarter a year earlier', 'Profit running ahead of cash is the red flag CFOs rank first', '4 quarters', '6 quarters'),
    ('A18', 'Far from peers', 'Receivable days, accruals, depreciation and inventory against sector medians', 'A ratio far from similar companies needs an explanation', '1 ratio', '2 ratios'),
    ('A12', 'Non-core income', 'Profit from investment gains, asset sales, currency and one-offs, against core earnings', 'Non-core income does not repeat (Rouen, So and Wang 2021)', '15%', '35%'),
    ('A17', 'Supplier finance', 'Supplier finance programmes as a share of payables', 'Banks paying suppliers early moves debt into payables', '25%', '50%'),
    ('A24', 'Cash lift from supplier finance', 'Growth in supplier finance over the year, as a share of operating cash flow', 'Operating cash flow rises without the business improving', '5%', '10%'),
    ('A7', 'Depreciation rate', 'Depreciation as a share of gross property, against the year before', 'A falling rate writes assets off more slowly and lifts profit', '−10%', '−20%'),
    ('A15', 'Goodwill jump', 'Growth in goodwill on the prior fiscal year', 'A recent deal gives room to reset reserves and flatter later profit', '+25%', '+50%'),
    ('A10', 'Beneish M-score', 'An eight-ratio model built from past earnings manipulators, extreme ratios capped', 'Above −1.78 matches the profile of known manipulators', '−2.22', '−1.78'),
    ('A23', 'Dechow F-score', 'A seven-input model built from SEC enforcement cases', '1 is an average firm\'s risk. 1.85 is substantial (Dechow et al. 2011)', '1.00', '1.85'),
    ('A16', 'Revised figures', 'Revenue, profit or cash flow changed by over 2% between first and latest filing, or an 8-K Item 4.02', 'Past revisions are the strongest single warning in the back-test', '1 revision', '3, or a 4.02'),
    ('A21', 'Auditor change', 'An 8-K Item 4.01 auditor change in the last 24 months', 'Auditor changes cluster before restatements', 'Yes', ''),
    ('A20', 'Profit just above zero', 'Return on equity between 0% and 1%', 'Companies bunch just above zero to avoid reporting a loss', 'Yes', ''),
    ('A19', 'Unusually smooth profit', 'Volatility of quarterly profit against quarterly cash flow, bottom tenth of the universe', 'Profit much smoother than cash can mean reserves used as a cushion', 'Under 0.35', 'Under 0.20'),
    ('A22', 'Serial restructuring', 'Restructuring charges above 0.5% of revenue in each of the last three years', 'One-off charges every year are not one-off', '3 of 3 years', ''),
]
PCT = {'A1', 'A3', 'A5', 'A6', 'A7', 'A12', 'A14', 'A15', 'A17', 'A24'}


def apply(s, rows, meta, staging, page_t=None):
    import os
    dry = os.environ.get('M31_DRY')
    def rep(a, b, n=1):
        nonlocal s
        c = s.count(a)
        if dry and c != n:
            print(f'M31 MISMATCH expected {n} found {c}: {a[:110]!r}'); s = s.replace(a, b); return
        assert c == n, f'm31: expected {n}, found {c}: {a[:100]!r}'
        s = s.replace(a, b)

    def between(start, end, new):
        nonlocal s
        assert s.count(start) == 1, f'm31 between start: {start[:60]!r}'
        i = s.index(start); j = s.index(end, i)
        s = s[:i] + new + s[j:]

    pr = [r for r in rows if page_t is None or r['t'] in page_t]
    cnt = {b: sum(1 for r in pr if r['b'] == b) for b in ('Elevated', 'Monitor', 'Lower')}
    ids = [t['id'] for t in meta['tests']]
    assert ids == [g[0] for g in GL31], 'm31: test order differs from the layer'
    W = [t['w'] for t in meta['tests']]
    base = {r['t']: dict(sc=r['sc'], conf=r['conf'], cov=r['cov'], eco=r['eco'], s=r['s'], v=r['v']) for r in rows}
    tmean = [round(x, 4) for x in meta['tmean']]

    # ---------- tests, weights, glossary and formats ----------
    i0 = s.index("const TN=['Receivable days'"); i1 = s.index("const COLS=['chYTD'")
    s = s[:i0] + ('const TN=' + json.dumps([g[1] for g in GL31]) + ';\nconst TID=' + json.dumps(ids) + ';\nconst GL=' +
                  json.dumps([[g[2], g[3], g[4], g[5], w] for g, w in zip(GL31, W)], ensure_ascii=False) + ';\n') + s[i1:]
    rep("const W=[10,6,6,6,6,6,10,6,10,8,6,10,10];", f"const W={json.dumps(W)},WSUM={sum(W)},TMEAN={json.dumps(tmean)};")
    rep("const MODEL='2.1',FIN_AT='1 Dec 2026';",
        "const MODEL='3.1',FIN_AT='1 Dec 2026',LE=24,LM=15;\nlet S31=" + json.dumps(base, separators=(',', ':')) + ",S31X={},S31M=null;")
    rep("/* ---------- model 2.1: the band rests on the accounting score alone ---------- */",
        "/* ---------- model 3.1, in force since " + SINCE + ": 23 tests, missing tests take the universe average, bands at 24 and 15 ---------- */")
    rep("function prep(rows){return rows.map(r=>{const x={...r};x.cmp=(x.ov!=null&&x.acc!=null&&x.comp!=null)?x.comp:null;x.comp=x.acc??null;\n"
        " x.tr=(x.s||[]).filter(v=>v!=null).length;x.wc=(x.s||[]).reduce((a,v,i)=>a+(v!=null?W[i]:0),0);x.prov=x.comp!=null&&x.tr<=7;return x})}",
        "function prep(rows){return rows.map(r=>{const x={...r},q=S31[x.t];x.acc21=x.s21?x.acc21:(x.acc??null);x.s21=x.s21||x.s||[];x.v21=x.v21||x.v||[];\n"
        " x.comp=q?q.sc:null;x.acc=x.comp;x.s=q?q.s:[];x.v=q?q.v:[];x.eco=q?q.eco:null;x.conf=q?q.conf:null;x.cmp=x.eco;\n"
        " x.tr=x.s.filter(v=>v!=null).length;x.wc=q?Math.round(q.cov*100):0;x.prov=x.comp!=null&&q.conf==='Low';return x})}")
    rep("const pts=r=>(r.s||[]).map((v,i)=>v==null||!r.wc?null:100*W[i]*v/(2*r.wc));",
        "const pts=r=>r.comp==null?[]:(r.s||[]).map((v,i)=>100*W[i]*(v??TMEAN[i])/(2*WSUM));")
    i0 = s.index('function fv(i,v){'); i1 = s.index('\n', i0)
    s = s[:i0] + ("function fv(i,v){const k=TID[i];if(v==null)return'n/a';if(" + json.dumps(sorted(PCT)) + ".includes(k))return pct(v*100,Math.abs(v)<.1?1:0);"
                  "if(k==='A8'||k==='A9')return v===0?'not positive':'rank '+Math.round(v*100)+'th';if(k==='A10'||k==='A23')return v.toFixed(2);"
                  "if(k==='A19')return'ratio '+v.toFixed(2);if(k==='A22')return v+' of 3 years';if(k==='A13')return v+' of 8 quarters';"
                  "if(['A2','A4','A20','A21'].includes(k))return v>0?'Yes':'No';return String(Math.round(v))}") + s[i1:]

    # ---------- the scores3 layer loads before prep(), so every view bands on 3.1 ----------
    rep(" const [mk,sc,fi,hi,fu,nw,fl]=await Promise.all([",
        " const s3=await getJ(LAYERS+(L.scores3?L.scores3.file:'scores3.json'));S31=Object.fromEntries(s3.rows.map(x=>[x.t,x]));S31X=S31;S31M=s3.meta;\n const [mk,sc,fi,hi,fu,nw,fl]=await Promise.all([")
    # ---------- remaining 2.1 wording ----------
    rep("[pr.length,'Provisional scores','Built on 7 or fewer of the 13 tests.']", "[pr.length,'Low confidence','Under 60% of the test weight has data.']")
    rep("['prov','Provisional scores',{fP:1}]", "['prov','Low confidence',{fP:1}]")
    rep("fP:'Provisional',", "fP:'Low confidence',")
    rep('<label><input type="checkbox" id="fP"> Provisional scores</label>', '<label><input type="checkbox" id="fP"> Low confidence</label>')
    rep("Elevated counts the companies at 40 or more.", "Elevated counts the companies at 24 or more.")
    rep("The red zone starts at 40.", "The red zone starts at 24.")
    rep('aria-label="Histogram of composite scores"', 'aria-label="Histogram of accounting scores"')
    rep("'Model 2.1 moved '+bc.length+' bands: '", "'Model '+MODEL+' moved '+bc.length+' bands: '")
    rep("`Elevated and provisional: ${pe.map(r=>r.t).join(', ')}.`", "`Elevated with low confidence: ${pe.map(r=>r.t).join(', ')}.`")
    rep("${np?` · ${np} provisional`:''}", "${np?` · ${np} low confidence`:''}")
    rep("['tests_run','Tests with the data to run, out of 13','SEC XBRL'],['weighted_coverage','Sum of the weights of the tests that ran, out of 100','SEC XBRL'],['provisional','1 if 7 or fewer tests ran','Model rule'],",
        "['tests_run','Tests with the data to run, out of 23','SEC XBRL'],['weighted_coverage','Share of the 148 weight points backed by data, %','SEC XBRL'],['low_confidence','1 if under 60% of the test weight has data','Model rule'],")
    rep("['composite_70_30','0.7 accounting plus 0.3 financing; blank unless both exist','Model rule'],", "['economic_risk','0 to 100 from XBRL financing tests and the hand read; never sets the band','SEC XBRL and filings read by hand'],")
    i0 = s.index("const rv=MAN.review;$('govProv').innerHTML=`"); i1 = s.index("\n", i0)
    s = s[:i0] + "$('govProv').innerHTML=`<p>Since model 3.1 a test with no data takes the universe average for that test, and every score shows its evidence confidence. ${D.filter(r=>r.conf==='Low').length} companies are Low, with under 60% of the test weight backed by data: ${esc(D.filter(r=>r.conf==='Low').map(r=>r.t).join(', ')||'none')}. ${D.filter(r=>r.conf==='Medium').length} are Medium and ${D.filter(r=>r.conf==='High').length} High.</p>`;" + s[i1:]
    # ---------- governance article ----------
    rep("<h3>Model integrity and governance · release 2.2</h3>", "<h3>Model integrity and governance · model 3.1</h3>")
    rep("<li><b>Financing concerns</b> come from the eight questions, the off-balance-sheet column and the capital-flow map. They sit beside the band and never change it.</li>",
        "<li><b>Financing concerns</b> come from the economic risk tests on XBRL, the eight questions, the off-balance-sheet column and the capital-flow map. They sit beside the band and never change it.</li>")
    rep('<p>A test with no data does not run, shows as "not run · missing data", and drops out of the score\'s denominator.',
        '<p>A test with no data shows as "no data · average used" and takes the universe\'s average signal for that test, so disclosing less neither clears nor condemns a company. Evidence confidence shows how much of the score rests on real data.')
    rep("<h4>Provisional policy review</h4>", "<h4>Evidence confidence</h4>")
    rep("Scores still use the latest filed values, as model 2.1 specifies. A back-test must use the first-filed values, or it will use information nobody had at the time.",
        "Live scores use the latest filed values. The back-test used only facts filed by each scoring date, so it carries no information nobody had at the time.")
    i0 = s.index("<h4>Back-testing and sensitivity plan</h4>"); i1 = s.index("<h4>The 200-day average check</h4>")
    s = s[:i0] + """<h4>Back-test and what is still to test</h4>
<p>Done for model 3.1: 691 company-years from 2017 to 2024, each scored only on facts filed by its date, against restatement filings, profit revisions over 5% and impairments over 5% of assets within 24 months. Ranking power rose from 0.619 under 2.1 to 0.694, and the gain held in both halves of the period. Methodology carries the full tables.</p>
<ol>
<li><b>Price outcomes.</b> Returns by band against sector, so the page can say whether flags lead prices.</li>
<li><b>Wider outcomes.</b> SEC comment letters on revenue or reserves, material weaknesses and enforcement releases.</li>
<li><b>A control set.</b> A broad sample of US non-financial filers, to test outside today's universe and reduce survivorship bias.</li>
<li><b>Sensitivity.</b> Each test dropped in turn, and the three receivables tests clustered, reporting how many bands move.</li>
<li><b>Out of sample.</b> Each monthly run from December 2026 is kept and judged against what happens next.</li>
</ol>
""" + s[i1:]
    rep("tr:r=>`<td>${r.comp==null?'–':r.tr+'/13'}</td>`", "tr:r=>`<td>${r.comp==null?'–':r.tr+'/23'}</td>`")
    rep("<div><dt>Tests</dt><dd>How many of the 13 tests had the data to run.</dd></div>", "<div><dt>Tests</dt><dd>How many of the 23 tests had the data to run.</dd></div>")
    i0 = s.index("<div><dt>Composite</dt><dd>70% accounting plus 30% financing"); i1 = s.index("</dd></div>", i0)
    s = s[:i0] + "<div><dt>Economic</dt><dd>Economic risk, 0 to 100: off-balance-sheet obligations, circular financing and the cash cost of share awards. It never sets the band." + s[i1:]
    rep("<th>Financing</th><th>Composite</th>", "<th>Financing</th><th>Economic risk</th>")
    rep("'Provisional scores are included; they rest on fewer tests.'", "'Low-confidence scores are included; less of their weight rests on data.'")
    rep("${r.prov?' · provisional':''}", "${r.prov?' · low confidence':''}")
    rep("(${b.fromV} composite to ${b.toV} accounting)", "(${b.fromV} to ${b.toV})")
    rep('<div class="dsec"><h3>All 13 tests</h3>', '<div class="dsec"><h3>All 23 tests</h3>')
    rep("is what tests T7 and T8 look for", "is what tests T8 to T10 look for")
    # band changes table: only the latest model run, as its heading says
    rep("$('histBc').innerHTML=HIST.bandChanges.length?`<thead><tr><th>Company</th><th>From</th><th>To</th><th>Banding score</th><th>Cause</th></tr></thead><tbody>${HIST.bandChanges.map(",
        "const BCL=HIST.bandChanges.length?HIST.bandChanges.filter(b=>b.d===HIST.bandChanges.map(x=>x.d).sort().pop()):[];$('histBc').innerHTML=BCL.length?`<thead><tr><th>Company</th><th>From</th><th>To</th><th>Banding score</th><th>Cause</th></tr></thead><tbody>${BCL.map(")
    rep("Companies per 5-point bin", "Companies per 3-point bin")
    rep("</style></head>", ".v3sec .ttab td:first-child,.v3sec .ttab th:first-child{white-space:normal;min-width:0}.v3sec .ttab td:last-child{white-space:nowrap}\n</style></head>")
    # ---------- band lines ----------
    for a, b in [('comp>=40', 'comp>=LE'), ('comp>=20', 'comp>=LM'), ('comp<20', 'comp<LM'), ('comp<40', 'comp<LE'),
                 ('x.av>=40', 'x.av>=LE'), ('x.av>=20', 'x.av>=LM')]:
        n = s.count(a); assert n >= 1, a
        s = s.replace(a, b)
    # score histogram in steps of 3, so the 15 and 24 lines fall on bin edges
    rep("bins=Array.from({length:20},()=>[]);\n for(const r of sc)bins[Math.min(19,Math.floor(r.comp/5))].push(r.t);",
        "bins=Array.from({length:20},()=>[]);\n for(const r of sc)bins[Math.min(19,Math.floor(r.comp/3))].push(r.t);")
    rep("const X=v=>L+(W-L-R)*v/100,Y=v=>Tp+(H-Tp-B)*(1-v/mx);\n let o=`<rect x=\"${X(40)}\" y=\"${Tp}\" width=\"${X(100)-X(40)}\"",
        "const X=v=>L+(W-L-R)*v/60,Y=v=>Tp+(H-Tp-B)*(1-v/mx);\n let o=`<rect x=\"${X(LE)}\" y=\"${Tp}\" width=\"${X(60)-X(LE)}\"")
    rep("bins.forEach((b,i)=>{if(!b.length)return;const lo=i*5,c=lo>=40?'R':lo>=20?'A':'G';o+=`<rect class=\"hot\" x=\"${X(lo)+1}\" y=\"${Y(b.length)}\" width=\"${X(5)-X(0)-2}\"",
        "bins.forEach((b,i)=>{if(!b.length)return;const lo=i*3,c=lo>=LE?'R':lo>=LM?'A':'G';o+=`<rect class=\"hot\" x=\"${X(lo)+1}\" y=\"${Y(b.length)}\" width=\"${X(3)-X(0)-2}\"")
    rep("data-tip=\"${esc(`Score ${lo} to ${lo+5}: ${b.length} companies", "data-tip=\"${esc(`Score ${lo} to ${lo+3}: ${b.length} companies")
    rep("for(const v of [0,20,40,60,80,100])o+=T(X(v),H-6,v,'text-anchor=\"middle\"');const m=med(", "for(const v of [0,15,24,40,60])o+=T(X(v),H-6,v,'text-anchor=\"middle\"');const m=med(")
    # research map and short-interest chart: score axis 0 to 60, zones at the 3.1 lines
    rep("const X=v=>L+(W-L-R)*v/100,Y=v=>T+(H-T-B)*(y1-Math.max(y0,Math.min(y1,v)))/(y1-y0);",
        "const X=v=>L+(W-L-R)*Math.min(v,60)/60,Y=v=>T+(H-T-B)*(y1-Math.max(y0,Math.min(y1,v)))/(y1-y0);")
    rep('let s=`<rect x="${X(20)}" y="${T}" width="${X(40)-X(20)}" height="${H-T-B}" fill="var(--card)"/><rect x="${X(40)}" y="${T}" width="${X(100)-X(40)}" height="${Y(0)-T}" fill="var(--red)" opacity=".08"/><rect x="${L}" y="${Y(0)}" width="${X(20)-L}"',
        'let s=`<rect x="${X(LM)}" y="${T}" width="${X(LE)-X(LM)}" height="${H-T-B}" fill="var(--card)"/><rect x="${X(LE)}" y="${T}" width="${X(60)-X(LE)}" height="${Y(0)-T}" fill="var(--red)" opacity=".08"/><rect x="${L}" y="${Y(0)}" width="${X(LM)-L}"')
    rep('for(const v of [0,20,40,60,80,100])s+=`<text x="${X(v)}" y="${H-B+16}"', 'for(const v of [0,15,24,40,60])s+=`<text x="${X(v)}" y="${H-B+16}"')
    rep('"Accounting score, 0 to 100 →"', '"Accounting score, axis to 60 →"')
    rep("const X=v=>L+(W-L-R)*v/100,Y=v=>Tp+(H-Tp-B)*(1-Math.min(ym,v)/ym);let o=`<rect x=\"${X(40)}\" y=\"${Tp}\" width=\"${X(100)-X(40)}\"",
        "const X=v=>L+(W-L-R)*Math.min(v,60)/60,Y=v=>Tp+(H-Tp-B)*(1-Math.min(ym,v)/ym);let o=`<rect x=\"${X(LE)}\" y=\"${Tp}\" width=\"${X(60)-X(LE)}\"")
    rep('<text x=\"${X(100)-4}\" y=\"${Tp+14}\" text-anchor=\"end\" fill=\"#FF5A54\"', '<text x=\"${X(60)-4}\" y=\"${Tp+14}\" text-anchor=\"end\" fill=\"#FF5A54\"')
    rep("for(const v of [0,20,40,60,80,100])o+=T(X(v),H-6,v,'text-anchor=\"middle\"');const lab=[];", "for(const v of [0,15,24,40,60])o+=T(X(v),H-6,v,'text-anchor=\"middle\"');const lab=[];")
    rep("'Score 0 to 100; short interest % of float'", "'Score, axis to 60; short interest % of float'")
    rep("companies score under 20. ${dg} score 40 or more.`", "companies score under ${LM}. ${dg} score ${LE} or more.`")
    rep("The other six score under 40.`:`${red.length} of the Magnificent 7 score 40 or more`",
        "The other six score under ${LE}.`:`${red.length} of the Magnificent 7 score ${LE} or more`")
    rep("Bars are full at a score of 60", "Bars are full at a score of 40")
    rep("width:${Math.min(100,x.av/60*100)}%", "width:${Math.min(100,x.av/40*100)}%")
    rep("How many companies sit at each accounting score, in steps of 5.", "How many companies sit at each accounting score, in steps of 3. The scale runs to 60.")

    # ---------- waterfall: real signals, then one bar for the tests with no data ----------
    i0 = s.index('function wf(r){'); i1 = s.index('function coPanel(r){')
    s = s[:i0] + r'''function wf(r){const p=pts(r);let items=p.map((v,i)=>({i,v,s:r.s[i]})).filter(x=>x.s!=null&&x.v>0).sort((a,b)=>b.v-a.v);
 const nd=p.reduce((a,v,i)=>a+(r.s[i]==null?v:0),0),ndn=r.s.filter(v=>v==null).length;if(nd>0)items.push({i:-1,v:nd,s:null});if(!items.length)return'<p class="q">No test adds points. Every test that ran passed.</p>';
 const n=items.length+1,Wd=Math.max(560,n*44),H=230,L=34,R=8,Tp=22,B=40,cw=(Wd-L-R)/n,mx=Math.max(LE,r.comp*1.15),Y=v=>Tp+(H-Tp-B)*(1-v/mx);let o='',cum=0;
 for(let v=0;v<=mx;v+=10)o+=`<line x1="${L}" x2="${Wd-R}" y1="${Y(v)}" y2="${Y(v)}" stroke="#262626"/><text x="${L-6}" y="${Y(v)+4}" fill="#9A9A9A" font-size="10.5" text-anchor="end">${v}</text>`;
 o+=`<line x1="${L}" x2="${Wd-R}" y1="${Y(LE)}" y2="${Y(LE)}" stroke="#FF433D" stroke-dasharray="4 3"/><line x1="${L}" x2="${Wd-R}" y1="${Y(LM)}" y2="${Y(LM)}" stroke="#FFA028" stroke-dasharray="4 3"/>`;
 items.forEach((x,k)=>{const x0=L+k*cw+3,w=cw-6,lab=x.i<0?'No data':'T'+(x.i+1),tip=x.i<0?`${ndn} tests had no data\nEach takes the universe average signal\nTogether they add ${x.v.toFixed(1)} points`:`T${x.i+1} ${TN[x.i]}\n${x.s===2?'Red':'Amber'}, adds ${x.v.toFixed(1)} points\nObserved ${fv(x.i,r.v[x.i])}`;
  o+=`<rect x="${x0}" y="${Y(cum+x.v)}" width="${w}" height="${Y(cum)-Y(cum+x.v)}" fill="${x.s===2?'#FF433D':x.s===1?'#FFA028':'#6B6B6B'}" data-tip="${esc(tip)}"/><text x="${x0+w/2}" y="${Y(cum+x.v)-4}" fill="#F2F2F2" font-size="10.5" text-anchor="middle">+${x.v.toFixed(1)}</text><text x="${x0+w/2}" y="${H-B+14}" fill="#B3B3B3" font-size="10.5" text-anchor="middle">${lab}</text>`;
  if(k<items.length-1)o+=`<line x1="${x0+w}" x2="${x0+cw+3}" y1="${Y(cum+x.v)}" y2="${Y(cum+x.v)}" stroke="#555" stroke-dasharray="2 2"/>`;cum+=x.v});
 const x0=L+items.length*cw+3,w=cw-6;o+=`<rect x="${x0}" y="${Y(r.comp)}" width="${w}" height="${Y(0)-Y(r.comp)}" fill="#D9D9D9"/><text x="${x0+w/2}" y="${Y(r.comp)-4}" fill="#fff" font-size="11" font-weight="700" text-anchor="middle">${f1(r.comp)}</text><text x="${x0+w/2}" y="${H-B+14}" fill="#B3B3B3" font-size="10.5" text-anchor="middle">Total</text>`;
 o+=`<text x="${L}" y="${H-6}" fill="#9A9A9A" font-size="10.5">Points per test, highest first. Red is a clear fail, amber borderline, grey the tests with no data. Dashed lines at ${LM} and ${LE}.</text>`;
 return `<div class="scroll"><svg class="wf" viewBox="0 0 ${Wd} ${H}" style="min-width:${Math.min(Wd,900)}px" role="img" aria-label="Score contribution by test">${o}</svg></div>`}
''' + s[i1:]

    # ---------- company page ----------
    rep("if(r.prov)unc.push(`Provisional. Only ${r.tr} of 13 tests could run, carrying ${r.wc} of 100 weight points.`);else if(notRun.length)unc.push(`${notRun.length} of 13 tests could not run for lack of data: ${notRun.map(i=>'T'+(i+1)).join(', ')}. Missing tests are not passes.`);",
        "if(notRun.length)unc.push(`${notRun.length} of 23 tests had no data: ${notRun.map(i=>'T'+(i+1)).join(', ')}. Each takes the universe's average signal, so missing data neither clears nor condemns. Evidence confidence ${r.conf}: ${r.wc}% of the test weight has data.`);", 2)
    rep("<p class=\"q\">Composite, for reference: ${f1(r.cmp)}. It does not set the band.</p>", "<p class=\"q\">The financing answers feed the economic risk score. They do not set the band.</p>", 2)
    rep("<p class=\"q\">Points per test = 100 × weight × signal ÷ (2 × ${r.wc}). They add up to the score. Formulas and thresholds are in the Methodology.</p>",
        "<p class=\"q\">Points per test = 100 × weight × signal ÷ (2 × ${WSUM}). A test with no data uses the universe average signal. The points add up to the score. Formulas and thresholds are in the Methodology.</p>")
    rep("<td>${r.s[i]==null?'<span class=\"na\">not run · missing data</span>':esc(fv(i,r.v[i]))}</td>", "<td>${r.s[i]==null?'<span class=\"na\">no data · average used</span>':esc(fv(i,r.v[i]))}</td>")
    rep("<b>${r.comp==null?'–':r.tr+'/13'}</b>", "<b>${r.comp==null?'–':r.tr+'/23'}</b>", 2)
    # ---------- definitions and tooltips ----------
    rep("acc:['Accounting score','0 to 100. The weighted share of the worst possible result across the 13 tests that had data. Higher means more tests flagged.'],",
        "acc:['Accounting score','0 to 100. The weighted share of the worst possible result across 23 tests. A test with no data takes the universe average. Higher means more tests flagged.'],")
    rep("band:['Signal band','Elevated is 40 and over, Monitor 20 to under 40, Lower under 20. Insufficient data means fewer than three fiscal years in XBRL.'],",
        "band:['Signal band','Elevated is 24 and over, Monitor 15 to under 24, Lower under 15. Insufficient data means fewer than three fiscal years in XBRL.'],")
    rep("provisional:['Provisional','A score built on 7 or fewer of the 13 tests. Treat it as a weaker read.'],",
        "provisional:['Low confidence','Under 60% of the test weight had data. Treat it as a weaker read.'],")
    rep("tests:['Tests run','How many of the 13 tests had the data to run. A test that cannot run is not a pass.'],",
        "tests:['Tests run','How many of the 23 tests had the data to run. A test with no data takes the universe average, not a pass.'],")
    rep("comp:['Composite','70% accounting plus 30% financing, for the assessed companies. Shown for reference. It does not set the band.'],",
        "comp:['Economic risk','Off-balance-sheet obligations, circular financing and the cash cost of share awards, from XBRL and the hand read. Shown beside the band. It never sets it.'],")
    rep("tr:'Tests that had the data to run, out of 13',wc:'Weighted coverage: weights of the tests that r", "tr:'Tests that had the data to run, out of 23',wc:'Weighted coverage: weights of the tests that r")
    rep("cmp:'70% accounting plus 30% financing, reference only',reds:", "cmp:'Economic risk, 0 to 100. Never sets the band',reds:")
    rep("['cmp','Composite',r=>r.cmp??-1]", "['cmp','Economic',r=>r.cmp??-1]")
    s = s.replace('title="Built on 7 or fewer of the 13 tests">Prov.</span>', 'title="Under 60% of the test weight had data">Low conf.</span>')
    rep("<span class=\"prov\">Provisional</span>", "<span class=\"prov\">Low confidence</span>")
    rep("['Elevated','R','Score 40 and over','Several tests flag. Read the filings first.'],['Monitor','A','Score 20 to under 40',",
        "['Elevated','R','Score 24 and over','Several tests flag. Read the filings first.'],['Monitor','A','Score 15 to under 24',")
    rep("'Score under 20','Few signals observed. Not an audited all-clear.'", "'Score under 15','Few signals observed. Not an audited all-clear.'")
    rep("[el.length,'Elevated, 40 and over',", "[el.length,'Elevated, 24 and over',")
    s = s.replace("'Monitor, 20 to under 40'", "'Monitor, 15 to under 24'").replace("'Lower, under 20'", "'Lower, under 15'")
    rep("scores are provisional, built on 7 or fewer of the 13 tests.`", "scores have low confidence, with under 60% of the test weight backed by data.`")
    rep("'Elevated and provisional'", "'Elevated, low confidence'")
    rep("'Few tests ran. Confirm the data before relying on the score.'", "'Under 60% of the test weight had data. Confirm the data before relying on the score.'")
    for a in ["<span><i class=\"dot R\"></i> Elevated, 40 and over</span><span><i class=\"dot A\"></i> Monitor, 20 to under 40</span><span><i class=\"dot G\"></i> Lower, under 20</span>"]:
        n = s.count(a); assert n >= 1, 'legend'
        s = s.replace(a, "<span><i class=\"dot R\"></i> Elevated, 24 and over</span><span><i class=\"dot A\"></i> Monitor, 15 to under 24</span><span><i class=\"dot G\"></i> Lower, under 15</span>")
    # ---------- overview and guide copy ----------
    for a, b in [("runs 13 forensic accounting tests", "runs 23 forensic accounting tests"),
                 ("Elevated is 40 and over, Monitor is 20 to under 40 and Lower is under 20. A provisional tag means 7 or fewer tests had the data to run. Every score shows how many tests ran.",
                  "Elevated is 24 and over, Monitor is 15 to under 24 and Lower is under 15. A low-confidence tag means under 60% of the test weight had data. Every score shows its evidence confidence."),
                 ("The screen has not been back-tested on this universe.", "Back-tested on 2017 to 2024, the Elevated band caught about one in six later restatements, profit revisions and large write-downs, at roughly twice the base rate."),
                 ("through 13 tests.", "through 23 tests."),
                 ("It is not evidence that one thing causes or predicts another. The screen has not been back-tested.'],", "It is not evidence that one thing causes or predicts another. The back-test covers accounting outcomes, not share prices.'],"),
                 ("It has not been back-tested, so it does not predict returns, fraud or failure.", "It has been back-tested against later restatements and write-downs, not against returns, so it does not predict share prices, fraud or failure.")]:
        n = s.count(a); assert n >= 1, a[:50]
        s = s.replace(a, b)
    rep("<h3 class=\"sech\">The 13 tests in plain English</h3>\n<p class=\"q\">Amber and red are the thresholds for a borderline and a clear fail. Weight sets how much each test counts. The weights add up to 100.</p>",
        "<h3 class=\"sech\">The 23 tests in plain English</h3>\n<p class=\"q\">Amber and red are the thresholds for a borderline and a clear fail. Weight sets how much each test counts. The weights add up to 148.</p>")
    rep("one of the 13 tests in this screen.", "one of the 23 tests in this screen.")
    rep("$('gloss').innerHTML=GL.map((g,i)=>`<tr><td data-l=\"Test\"><b>T${i+1} ${esc(TN[i])}</b></td>",
        "$('gloss').innerHTML=GL.map((g,i)=>`<tr><td data-l=\"Test\"><b>T${i+1} ${esc(TN[i])}</b></td>")
    # ---------- methodology ----------
    i0 = s.index('<article class="mart" id="m-quick">'); i1 = s.index('<article class="mart" id="m-dict">')
    s = s[:i0] + METHOD + s[i1:]
    rep("<dt>Accruals</dt><dd>Profit recorded before the cash arrives. Measured here as net income minus operating cash flow, scaled by total assets.</dd>",
        "<dt>Accruals</dt><dd>Profit recorded before the cash arrives. Working-capital accruals are the change in non-cash working capital. Discretionary accruals are the part that growth, property and profitability do not explain.</dd>")
    rep("<dt>Accounting score</dt><dd>The weighted share of the worst possible result across the tests that ran, from 0 to 100.</dd>",
        "<dt>Accounting score</dt><dd>The weighted share of the worst possible result across 23 tests, from 0 to 100. A test with no data takes the universe average.</dd>")
    rep("<dt>Provisional</dt><dd>A score built on 7 or fewer of the 13 tests.</dd>", "<dt>Evidence confidence</dt><dd>High when 80% or more of the test weight has data, Medium from 60%, Low below 60%.</dd>")
    rep("<dt>Composite</dt><dd>70% accounting plus 30% financing. Shown for the 14 assessed companies. It does not set the band.</dd>",
        "<dt>Economic risk</dt><dd>Guarantees, VIE exposure, purchase commitments, cash into strategic stakes and the cash cost of share awards, with the eight financing questions where read. It sits beside the band and never sets it.</dd>"
        "<dt>Trajectory</dt><dd>Whether a flag is isolated, recurring, reinforcing or acute, from the scores of the last four years.</dd>")
    rep("Sloan (1996), The Accounting Review. Beneish (1999), Financial Analysts Journal.",
        "Sloan (1996), The Accounting Review. Beneish (1999), Financial Analysts Journal. Dechow, Sloan and Sweeney (1995), The Accounting Review. Kothari, Leone and Wasley (2005), Journal of Accounting and Economics. Dechow, Ge, Larson and Sloan (2011), Contemporary Accounting Research. Dichev, Graham, Harvey and Rajgopal (2016), Financial Analysts Journal. Rouen, So and Wang (2021), Journal of Financial Economics. Schrand and Zechman (2012), Journal of Accounting and Economics.")
    # ---------- release log and governance ----------
    rep('<ol class="log">\n', '<ol class="log">\n<li><b>' + SINCE + ' · Model 3.1.</b> Twenty-three tests replace thirteen. Missing tests take the universe average instead of dropping out. Bands move to 24 and 15, set so the screen flags about as many companies as 2.1 did at 40 and 20. Financing exposure becomes a separate economic risk score that never sets the band. Back-tested on 691 company-years from 2017 to 2024: ranking power rose from 0.619 to 0.694. Of the ' + str(len(pr)) + ' scored companies on the page, ' + str(cnt['Elevated']) + ' are Elevated, ' + str(cnt['Monitor']) + ' Monitor and ' + str(cnt['Lower']) + ' Lower. See Methodology for the change list and the back-test.</li>\n')
    rep("<p>Release 2.2 changes no calculation. Model 2.1 stays in force: the same 13 tests, weights, thresholds and bands.",
        "<p>Model 3.1 has been in force since " + SINCE + ", after a written proposal, a back-test against 2.1, an outside methodology review and sign-off.")
    rep("<li><b>Accounting concerns</b> come only from the 13 tests on SEC filings. They set the band.</li>",
        "<li><b>Accounting concerns</b> come only from the 23 tests on SEC filings. They set the band.</li>")
    return s


METHOD = '''<article class="mart" id="m-quick">
<h3>The 60-second guide</h3>
<p>The page covers 111 companies across the AI supply chain, from chip designers and memory makers to data-centre landlords, power producers and software.</p>
<p>For each one, 23 tests read the company's own SEC filings. Each test looks for one way reported profit can run ahead of the business. The results roll up into an accounting score from 0 to 100. Higher means more tests flagged.</p>
<p>The score sets a signal band. Elevated is 24 and over. Monitor is 15 to under 24. Lower is under 15. Insufficient data means fewer than three years of filings.</p>
<p>An economic risk score sits beside the band. It covers guarantees, off-balance-sheet vehicles, purchase commitments, cash put into customers and the cash cost of share awards. It never changes the band.</p>
<p>A score is a reason to read the filings first. It is not a finding of misconduct and it is not a share price forecast.</p>
</article>

<article class="mart" id="m-analyst">
<h3>Analyst methodology · model 3.1</h3>
<h4>The thesis</h4>
<p>The AI build-out is being paid for in ways that headline earnings can hide. Some suppliers fund their own customers, so their equity or loans come back to them as revenue. Others make accounting choices that move profit ahead of cash.</p>
<p>Both tend to show in the filings before they show in the results. The screen applies one forensic rulebook to the whole supply chain so a reader knows where to start reading.</p>
<h4>Five steps</h4>
<p><b>1. Score the books.</b> Twenty-three tests in eight groups: revenue and working capital, accruals and cash conversion, core earnings, cash flow classification, asset lives, acquisitions, two statistical models (Beneish and Dechow), and reporting history.</p>
<p><b>2. Score economic risk apart.</b> Guarantees, VIE exposure, purchase commitments, cash into strategic stakes and the cash cost of share awards, from XBRL. The eight circular-financing questions count half where they have been read.</p>
<p><b>3. Read the trajectory.</b> Scores from the last four years show whether a flag is isolated, recurring, reinforcing or acute.</p>
<p><b>4. Add the market context.</b> Price trend, drawdown and short interest sit beside the scores. They never change them.</p>
<p><b>5. Look off the balance sheet.</b> Leases signed but not started, guarantees and off-balance-sheet vehicles, read by hand from each company's latest filing.</p>
<h4>Assumptions and limits</h4>
<ul>
<li><b>Filings are taken as tagged.</b> Every input is the company's own XBRL as filed with the SEC. A tagging error flows into the score.</li>
<li><b>Missing is not clean.</b> A test with no data takes the universe's average signal for that test. A company that discloses less does not look cleaner, and evidence confidence is shown beside every score.</li>
<li><b>Peer-relative where it matters.</b> Accruals are ranked across the universe, and discretionary accruals strip out what sales growth, property and profitability explain, so fast growers are not flagged for growth alone. The other thresholds come from the course and the source papers.</li>
<li><b>Band lines are set by flag rate.</b> 24 and 15 flag about as many companies as 2.1 did at 40 and 20. They were not tuned to maximise the back-test.</li>
<li><b>Some tests overlap.</b> Three tests read receivables. Clustering them is the main candidate for the next model.</li>
<li><b>Back-tested, with limits.</b> 691 company-years from 2017 to 2024, 86 later restatements, profit revisions or large write-downs. The panel is today's universe, so it carries survivorship bias. No price outcome is tested yet.</li>
<li><b>Filings lag.</b> The latest quarter is the last 10-Q on file. A quarter announced but not yet filed is not in the score.</li>
<li><b>Market data is a snapshot.</b> Prices are as of the time in the header.</li>
<li><b>Out of scope.</b> Banks, insurers, brokers, private companies and companies that do not file with the SEC.</li>
</ul>
</article>

<article class="mart" id="m-tech">
<h3>Technical reference · model 3.1</h3>
<h4>Test signals</h4>
<p>Each test i gives a signal s<sub>i</sub> of 0 (pass), 1 (amber) or 2 (red) against the thresholds in the Earnings quality view. A test with missing inputs gives no signal.</p>
<h4>Accounting score</h4>
<div class="formula">A = 100 × Σ (w_i × ŝ_i) ÷ (2 × Σ w_i)        summed over all 23 tests
ŝ_i = s_i where the test ran, else the universe mean of s_i at the same run
weights: 8 4 6 6 6 4 6 · 10 8 10 6 · 10 · 6 6 · 6 · 6 · 8 8 · 8 4 4 4 4   (T1 to T23, total 148)
evidence confidence = Σ w_i over the tests that ran ÷ 148: High 80%+, Medium 60%+, Low under 60%</div>
<h4>Signal band</h4>
<div class="formula">Elevated            A ≥ 24
Monitor             15 ≤ A &lt; 24
Lower               A &lt; 15
Insufficient data   fewer than three fiscal years in XBRL
Lines chosen so 3.1 flags as many company-years as 2.1 did at 40 and 20, 2017 to 2024.</div>
<h4>Accruals</h4>
<div class="formula">working-capital accruals = Δ(current assets − cash − short-term investments) − Δ(current liabilities − short-term debt), over average assets
discretionary accruals: residual of (NI − CFO)/A[t−1] on 1/A[t−1], (ΔRevenue − ΔReceivables)/A[t−1], PP&amp;E/A[t−1] and ROA[t−1]
estimated across the universe at each run (Dechow, Sloan and Sweeney 1995; Kothari, Leone and Wasley 2005)
both ranked across the universe; only positive accruals can flag</div>
<h4>Statistical models</h4>
<div class="formula">Beneish M = −4.84 + 0.920 DSRI + 0.528 GMI + 0.404 AQI + 0.892 SGI + 0.115 DEPI − 0.172 SGAI + 4.679 TATA − 0.327 LVGI
indices capped at the 1st and 99th percentile of the 2017 to 2024 panel; a missing index is set to 1 and the score is marked partial
Dechow F: x = −7.893 + 0.790 RSST accruals + 2.518 ΔReceivables + 1.191 ΔInventory + 1.979 soft assets + 0.171 Δcash sales − 0.932 ΔROA + 1.029 issuance
F = (eˣ ÷ (1 + eˣ)) ÷ 0.0037</div>
<h4>Core earnings</h4>
<div class="formula">core = net income − discontinued operations − 0.79 × (investment gains + equity-method income + asset-sale gains + currency gains + litigation gains
       − restructuring − impairments − litigation costs − deal costs)
test value = (net income − core) ÷ core</div>
<h4>Economic risk</h4>
<div class="formula">groups: off-balance-sheet (guarantees, VIE maximum loss, purchase commitments) 10 · circular financing (strategic stakes ÷ CFO, plus the eight questions at half weight where read) 10 · share-award cash cost ÷ CFO 5
economic risk = 100 × Σ g_j × σ_j ÷ (2 × Σ g_j) over the groups with data. Never sets the band.</div>
<h4>Earnings forecast and trajectory</h4>
<div class="formula">next-year ROA = a + b_C × cash flow ÷ assets + b_A × accruals ÷ assets, pooled across the universe each run (Sloan 1996)
trajectory: acute (restatement-scale revisions or an Item 4.02), reinforcing (flagged before, rising, three groups flagging),
            recurring (flagged in one of the last three years), isolated, none</div>
<h4>Periods and data lineage</h4>
<p>Inputs are XBRL companyfacts from data.sec.gov and the EDGAR submissions index for 8-K items. Annual values come from 10-K and 20-F filings for the last three fiscal years. Twelve-month values are the last fiscal year plus the current year to date minus the prior year to date. Quarter tests compare each quarter with the same quarter a year earlier. Where a fact was restated, the latest filing wins, and the revision itself feeds T19.</p>
<h4>Refresh cadence</h4>
<p>The full re-score runs on the first business day of each month on GitHub Actions. Prices are captured at that run. The SEC filing scan runs daily. Price moves never change an accounting score.</p>
</article>

'''
