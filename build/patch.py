"""Build the page from the 2.1.1 template: release 2.2 edits, then model 3.1 (m31.py) when its layer exists. Every edit must match exactly once."""
import json, os, re, sys
# usage: python3 build/patch.py build/page.html OUT.html DATA.json [prod|staging]
TPL, OUT, DATA = sys.argv[1], sys.argv[2], sys.argv[3]
STAGING = (sys.argv[4] if len(sys.argv) > 4 else 'staging') == 'staging'
s = open(TPL).read()
B = os.path.dirname(os.path.abspath(__file__)) + '/'
# model 3.1 is live once the mode's data folder holds its layer (repo data/ for prod, staging/data/ for staging)
S3P = B + ('../staging/data/scores3.json' if STAGING else '../data/scores3.json')
S3J = json.load(open(S3P)) if os.path.exists(S3P) else None
# release 2.4 layout and model tab: needs the validation layer beside scores3 in the mode's data folder
VP = B + ('../staging/data/validation.json' if STAGING else '../data/validation.json')
V24 = open(VP).read() if (S3J and os.path.exists(VP)) else None


def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, f'expected {n} match, found {c}: {a[:90]!r}'
    s = s.replace(a, b)


def between(start, end, new, keep_end=True):
    """Replace text from start (inclusive) to end (exclusive if keep_end)."""
    global s
    i = s.index(start)
    j = s.index(end, i)
    assert s.count(start) == 1, start[:60]
    s = s[:i] + new + (s[j:] if keep_end else s[j + len(end):])


# ---------------- head, title, robots, CSS ----------------
rep('<title>AI Supply Chain Pulse · KauserOS</title>',
    ('<title>AI Supply Chain Pulse 2.2 (staging) · KauserOS</title><meta name="robots" content="noindex,nofollow">' if STAGING
     else '<title>AI Supply Chain Pulse · KauserOS</title>'))
rep('#clocks .stale,#clocks .stale b{color:#FFA028}\n</style>',
    '#clocks .stale,#clocks .stale b{color:#FFA028}\n' + open(B + 'v22.css').read() + (open(B + 'v24.css').read() if V24 else '') + '</style>')
# ---------------- header: staging bar, display mode ----------------
rep('</style></head><body>\n<header class="hdr">',
    '</style></head><body>\n' + ('<div class="stagebar">STAGING · model 3.1 release · not the published page · <a href="https://www.kauseros.com/market-research" target="_top">Published version</a></div>\n' if STAGING else '') + '<header class="hdr">')
rep('<div class="actions"><button class="btn" id="bAll" disabled>Refresh to today</button>',
    '<div class="actions"><div class="modebar" role="group" aria-label="Display"><button type="button" data-mode="guided" aria-pressed="true" title="Plain-English notes on every view">Guided</button><button type="button" data-mode="pro" aria-pressed="false" title="Denser tables, notes hidden">Professional</button></div><button class="btn" id="bAll" disabled>Refresh to today</button>')
# ---------------- overview: four questions ----------------
between('<!-- ============ OVERVIEW ============ -->', '<!-- ============ SCREENER ============ -->', open(B + 'frag_overview.html').read() + '\n')
# ---------------- screener ----------------
rep('<p class="lead">Elevated opens first. Tap a company to open its research panel. Tap a column header to sort inside each band. Tests shows how many of the 13 tests had the data to run.</p>',
    '<p class="lead">Pick a workspace for the columns you need. Elevated opens first. Tap a company to open its page, tick up to four to compare, or star one to follow it. Filters, sort and workspace stay in the link, so a view can be shared.</p>\n'
    '<div class="wsbar" role="group" aria-label="Workspaces">' + ''.join(f'<button type="button" data-ws="{k}" aria-pressed="false">{l}</button>' for k, l in [('accounting', 'Accounting'), ('market', 'Market'), ('financing', 'Financing'), ('valuation', 'Valuation'), ('changes', 'Changes')]) + '</div><p class="wsdesc" id="wsDesc"></p>')
rep('<label><input type="checkbox" id="fF"> SEC filing flags</label>',
    '<label><input type="checkbox" id="fF"> SEC filing flags</label>\n<label><input type="checkbox" id="fW"> Watchlist</label>')
rep('<button type="button" class="tbtn" id="csv">Export CSV</button></div>',
    '<button type="button" class="tbtn" id="csv">Export CSV</button></div>\n<div class="saved" id="saved"></div>')
rep('<div class="scroll"><table id="tbl" class="compact"><thead><tr id="th"></tr></thead><tbody id="tb"></tbody></table></div>\n<p class="sm mute" id="cnt"></p>',
    '<p id="rcTop" aria-live="polite"></p><div class="cmptray" id="cmpTray" hidden></div><div id="cmpOut"></div><div class="scroll"><table id="tbl"><thead><tr id="th"></tr></thead><tbody id="tb"></tbody></table></div>\n<p class="sm mute" id="cnt"></p>')
rep('<div><dt>SEC</dt><dd>New means a 10-Q or 10-K filed since scoring. Flag means an amended filing or a late notice.</dd></div>',
    '<div><dt>SEC</dt><dd>New means a 10-Q or 10-K filed since scoring. Flag means an amended filing or a late notice.</dd></div>'
    + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in [
        ('Coverage', 'Weights of the tests that ran, out of 100.'), ('M-score', 'Beneish M-score on the last fiscal year.'),
        ('Revisions', 'Figures that changed between the first filing and a later one, last six fiscal years.'),
        ('Relationships, Loop', 'Mapped capital-flow relationships, and whether the company sits in a vendor-financing loop.'),
        ('P/E, EV/Sales, EV/EBIT, P/FCF', 'Captured market value against SEC trailing-twelve-month figures. n/a for euro reporters.'),
        ('FCF margin, Op margin, Rev growth', 'From SEC filings: free cash flow and operating income over revenue, and last fiscal year growth.'),
        ('Net debt', 'Debt minus cash and short-term investments.'), ('Band change', 'Band moved at the last model run, with its cause.'),
        ('Data age', 'Months from the latest period scored to the score date.')]))
# ---------------- sectors and quality: chart scope ----------------
rep('<p class="lead">Each box is a company, sized by market value and grouped by its part of the AI supply chain. Switch the colour between the price move and the accounting score.</p>',
    '<p class="lead">Each box is a company, sized by market value and grouped by its part of the AI supply chain. Switch the colour between the price move and the accounting score.</p>\n<div class="scopebar"></div>')
rep('<p class="lead">How the scores are spread, which tests fire most, and how the signals sit against the price and short interest.</p>',
    '<p class="lead">How the scores are spread, which tests fire most, and how the signals sit against the price and short interest.</p>\n<div class="scopebar"></div>')
rep('The dot is today\'s price and the white tick', 'The dot is the captured price and the white tick')
# ---------------- financing: capital-flow network ----------------
NET_HTML = '''<div class="band"><div class="wrap">
<p class="kicker">Capital flows</p>
<h2>How capital moves through the AI supply chain</h2>
<p class="lead">Each relationship is a disclosed investment, warrant, loan, guarantee, purchase commitment, lease or joint venture, with its source, amount, date and how firm the evidence is. Most are ordinary business. The map shows where money from one company can come back to it as revenue, so the structure can be read before it is judged.</p>
<div class="kpis kpis-sm" id="nk"></div>
<div class="netctl" id="netCtl">
<fieldset><legend>Pattern</legend>''' + ''.join(f'<label><input type="checkbox" name="pt" value="{k}" checked><span class="evk pt-{k}">{l}</span></label>' for k, l in [('vendor-financing', 'vendor financing'), ('credit-support', 'credit support'), ('strategic-equity', 'strategic equity'), ('commercial', 'commercial'), ('jv', 'joint venture')]) + '''</fieldset>
<fieldset><legend>Evidence</legend>''' + ''.join(f'<label><input type="checkbox" name="ev" value="{k}" checked><span class="evk ev-{k}">{k}</span></label>' for k in ['filed', 'announced', 'reported', 'inferred']) + '''<button type="button" class="def" data-def="filed" aria-label="What the evidence classes mean" aria-expanded="false">?</button></fieldset>
<label><input type="checkbox" id="netSup"> Show superseded</label><span class="mute" id="netCnt"></span>
</div>
<div id="netWrap"><figure class="chart" style="border:0;padding:0;margin:0"><div class="netwrap"><div class="netscroll"><svg id="net" class="netsvg" viewBox="0 0 1000 700" role="img" aria-label="Network of capital-flow relationships between AI companies. The same data is in the table below."></svg></div><aside class="netside" id="netSide" aria-live="polite"></aside></div><div class="cmeta" data-for="net"></div></figure></div>
<h3 class="sech" style="margin-top:24px">Loops: where money can come back as revenue</h3>
<p class="q">Each loop pairs a financing link with a sale back to the financier. A loop is a structure to read about, not a finding of wrongdoing. Tap one to see it on the map.</p>
<div class="loops" id="loops"></div>
<h3 class="sech" style="margin-top:24px">Every relationship</h3>
<p class="q">Largest first. Superseded and overlapping records stay for the audit trail but never count in totals. Tap a row to see it on the map.</p>
<div class="scroll"><table class="nettab" id="netTab"></table></div>
</div></div>
'''
rep('<section class="view" id="v-financing" data-view="financing" hidden>\n<div class="band"><div class="wrap">\n<p class="kicker">Circular financing</p>',
    '<section class="view" id="v-financing" data-view="financing" hidden>\n' + NET_HTML + '<div class="band" style="border-top:1px solid var(--line)"><div class="wrap">\n<p class="kicker">Circular financing</p>')
# ---------------- filings: history and attribution ----------------
rep('<h3 class="sech" style="margin-top:26px">Release log</h3>',
    '''<h3 class="sech" style="margin-top:26px">Score history and attribution</h3>
<p class="q">Every change is tagged by its cause: new company data, a model change, a change in coverage or new research. A moved band can always be traced.</p>
<div id="histEv"></div>
<h4 class="h4">Band changes at the last model run</h4>
<div class="scroll"><table id="histBc"></table></div>
<h3 class="sech" style="margin-top:26px">Release log</h3>''')
rep('<li><b>2 Dec 2026 · Model 2.1.</b>',
    '<li><b>2 Dec 2026 · Release 2.2' + (' (staging)' if STAGING else '') + '.</b> Separate data layers with their own dates and sources, a four-question Overview, a full page per company with SEC financial statements, five screener workspaces, a capital-flow map with 67 sourced relationships, and this attribution log. No calculation changed. Model 2.1 stays in force.</li>\n<li><b>2 Dec 2026 · Model 2.1.</b>')
# ---------------- methodology: governance ----------------
rep('<button type="button" class="tbtn" data-jump="m-src">Sources and corrections</button></div>',
    '<button type="button" class="tbtn" data-jump="m-gov">Governance</button><button type="button" class="tbtn" data-jump="m-src">Sources and corrections</button></div>')
rep('<article class="mart" id="m-src">', open(B + 'frag_gov.html').read() + '\n<article class="mart" id="m-src">')
# ---------------- company page replaces the drawer ----------------
rep('<aside class="drawer" id="drawer" hidden role="dialog" aria-modal="true" aria-labelledby="dwT"><div class="dwin">',
    '<section class="drawer" id="drawer" hidden aria-labelledby="dwT"><div class="dwin">')
rep('<button type="button" class="tbtn" id="dwLink">Copy link</button><button type="button" class="tbtn" id="dwX">Close</button></div></div>\n<div id="dwB"></div>\n</div></aside>',
    '<button type="button" class="tbtn" id="dwLink">Copy link</button><button type="button" class="tbtn" id="dwX">Back</button></div></div>\n<div id="dwB"></div>\n</div></section>')
# ---------------- footer: drop the LinkedIn placeholder ----------------
rep('<a id="lnLi" href="__LINKEDIN__">RoSoft Ventures on LinkedIn</a>', '')  # no LinkedIn link in the footer, by Mohsin's decision

# ================= script =================
rep("const DATA_URL=new URLSearchParams(location.search).get('data')||'data.json';",
    "const DATA_URL=new URLSearchParams(location.search).get('data')||(" + ('true' if STAGING else 'false') + "?'../data.json':'data.json');")
# clocks delegate to the layer-aware version
between('function clocks(){', 'function brief(){', 'function clocks(){clocks22()}\n')
# screener columns, header and table come from the module
between("const COLSPEC=[['t','Company'", "const cls=x=>", '')
between('function table(){const rows=filtered(),filt=anyFilter();', 'function scope(n){', '')
between('(function(){const st=document.createElement(\'style\');st.textContent=COMPACT_HIDE', '/* remember whether the reader hid the intro */', '')
rep("const FILTERS=['fP','fA','fO','fB','fD','fM','fS','fF'];", "const FILTERS=['fP','fA','fO','fB','fD','fM','fS','fF','fW'];")
rep("fS:'In the fund letter',fF:'SEC flags'};", "fS:'In the fund letter',fF:'SEC flags',fW:'Watchlist'};")
rep("&&(!c.fF||secFlag(r)))", "&&(!c.fF||secFlag(r))&&(!c.fW||WL.has(r.t)))")
rep("['draw','Lower, 30%+ below high',{fV:'Lower',fD:1}]];", "['draw','Lower, 30%+ below high',{fV:'Lower',fD:1}],['watch','Watchlist',{fW:1}]];")
# charts follow the scope switch (not the Enron tracker)
def scoped(a, b):
    global s
    i, j = s.index(a), s.index(b)
    seg = s[i:j]
    n = seg.count('D.filter(')
    s = s[:i] + seg.replace('D.filter(', 'SD().filter(') + s[j:]
    return n
n1 = scoped('function drawMap(){', 'const cls=x=>')
n2 = scoped('function c1(s){', '/* ---------- the Enron test')
n3 = scoped('function c9(s){', 'const CH={')
print('scoped D.filter calls:', n1, n2, n3)
# render hook
rep('function render(){head();actions();drawMap();bars();table();lanes();mtracker();fin();filings();dict();searchList();charts();mapSrc()}',
    'function render(){head();actions();drawMap();bars();table();lanes();mtracker();fin();filings();dict();searchList();charts();mapSrc();render22()}')
# views: leaving a tab closes the company page
rep("function setView(v,keep){if(!VIEWS.includes(v))v='overview';VIEW=v;",
    "function setView(v,keep){if(!VIEWS.includes(v))v='overview';VIEW=v;if($('drawer')&&!$('drawer').hidden){$('drawer').hidden=true;CUR=null}")
between('function setHash(){if(NAV)return;', 'addEventListener(\'popstate\'',
        "function setHash(){if(NAV)return;try{const p=[];if(VIEW!=='overview')p.push('tab='+VIEW);if(CUR)p.push('co='+encodeURIComponent(CUR));else if(VIEW==='screener')p.push(...stateParams());const h=p.length?'#'+p.join('&'):'';if(h===location.hash)return;history.pushState(null,'',h||location.pathname+location.search)}catch(e){}}\n"
        "function replHash(){if(NAV||VIEW!=='screener'||CUR)return;try{const p=['tab=screener',...stateParams()];const h='#'+p.join('&');if(h!==location.hash)history.replaceState(null,'',h)}catch(e){}}\n")
rep("setView(q.get('tab')||'overview',true);const co=q.get('co');if(co)openCo(co);else if(!$('drawer').hidden)closeCo()}finally{NAV=false}});",
    "setView(q.get('tab')||'overview',true);if((q.get('tab')||'')==='screener'){restoreState(q);table()}const co=q.get('co');if(co)openCo(co)}finally{NAV=false}});")
rep("['q','fSl','fV','fQ',...FILTERS].forEach(i=>$(i).addEventListener('input',()=>{GS={};PRESET='';markPreset();moreN();table()}));",
    "['q','fSl','fV','fQ',...FILTERS].forEach(i=>$(i).addEventListener('input',()=>{GS={};PRESET='';markPreset();moreN();table();replHash();if(CHSCOPE==='sel')setScope('sel')}));")
# company page
between('function openCo(t){', '$(\'dwX\').addEventListener',
        "function openCo(t){const r=D.find(x=>x.t===t);if(!r)return;if(CUR==null)PREV_VIEW=VIEW;CUR=t;tt.style.opacity=0;hideDef();\n"
        " $('dwT').innerHTML=`${esc(r.t)} <span class=\"pill ${rag(r)}\" style=\"font-size:13px;vertical-align:middle\">${esc(verdict(r))}</span>${r.prov?' <span class=\"prov\">Provisional</span>':''} <button type=\"button\" class=\"star\" data-star=\"${esc(r.t)}\" aria-pressed=\"${WL.has(r.t)}\" aria-label=\"${WL.has(r.t)?'Remove '+esc(r.t)+' from':'Add '+esc(r.t)+' to'} watchlist\" style=\"font-size:22px\">★</button>`;\n"
        " $('dwS').textContent=`${r.n} · ${r.sl}${r.salp?' · named in the fund letter':''} · company research page`;$('dwB').innerHTML=coShell(r);\n"
        " document.querySelectorAll('.view').forEach(s=>s.hidden=true);document.querySelectorAll('#tabs [role=tab]').forEach(b=>b.setAttribute('aria-selected','false'));$('drawer').hidden=false;$('dwX').textContent='Back to '+({overview:'Overview',screener:'Screener',sectors:'Sectors',quality:'Earnings quality',financing:'Financing',filings:'Filings',method:'Methodology'}[PREV_VIEW]||'Overview');\n"
        " setHash();const tb=document.querySelector('.tabs');if(tb)tb.scrollIntoView({block:'start'});window.scrollTo&&window.scrollY>0&&tb&&tb.getBoundingClientRect().top>0&&window.scrollTo(0,0);$('dwX').focus({preventScroll:true});coFill(r);if(typeof postH==='function')setTimeout(postH,50)}\n"
        "function closeCo(){$('drawer').hidden=true;CUR=null;setView(PREV_VIEW||'overview')}\n")
# global click handler: let the module's controls through
rep("if(e.target.closest('a,#drawer,#tb tr.grp,#presets,#scope,#tabs'))return;",
    "if(e.target.closest('a,.dwhead,#tb tr.grp,#presets,#scope,#tabs,.cmpl,.star,.def,.defpop,.nn,.ne,.wsbar,.saved,.cmptray,.modebar,.scopebar,.cnav,#netCtl,[data-edgesel],[data-loop]'))return;")
# CSV: add valuation, network and change fields
rep("['scores_as_of','Date of the accounting score run','Pipeline'],",
    "['market_value_usd_bn','Market value, US$ billions','StockAnalysis'],['pe','Price over trailing earnings','StockAnalysis'],['ev_sales_ttm','Enterprise value over TTM revenue; blank for non-USD reporters','StockAnalysis and SEC XBRL'],['fcf_margin_ttm','TTM free cash flow over revenue','SEC XBRL'],['revenue_growth_fy','Last fiscal year revenue growth','SEC XBRL'],['revised_figures_6fy','Figures revised between first and latest filing','SEC XBRL'],['relationships_mapped','Capital-flow relationships in the network','KauserOS network layer'],['band_change_model_2_1','Band move at the 2.1 model change','History layer'],['scores_as_of','Date of the accounting score run','Pipeline'],")
rep("vs200(r),offH(r),r.m?.short,SCORED_AT,new Date(mktAt).toISOString(),MODEL]",
    "vs200(r),offH(r),r.m?.short,r.m?.mcap,val(r).pe,val(r).evs,val(r).fcfm,val(r).revg,FU[r.t]?FU[r.t].restated:null,nrel(r.t),bchg(r.t)?bchg(r.t).from+' to '+bchg(r.t).to:'',SCORED_AT,new Date(mktAt).toISOString(),MODEL]")
rep("d:`Prices as of ${fmtD(mktAt)}.`","d:`Prices captured ${fmtUTC(mktAt)}.`")
rep("Price against the 200-day average from StockAnalysis, ${fmtD(mktAt)}.","Price against the 200-day average from StockAnalysis, captured ${fmtUTC(mktAt)}.")
rep("Tap a company to open its research panel.</p>`+G.map","Tap a company to open its page.</p>`+G.map")
# web loader: layers first, then the single-file snapshot, then the built-in copy
between('async function loadLatest(){', 'async function webRefresh(){',
        "async function loadLatest(){say('Loading the latest published data layers');\n"
        " try{await loadLayers();return MAN}catch(e){LAYERS_OK=false}\n"
        " const r=await fetch(DATA_URL+(DATA_URL.includes('?')?'&':'?')+'t='+Date.now(),{cache:'no-store'});\n"
        " if(!r.ok)throw new Error('the data file answered '+r.status);\n"
        " const j=await r.json();if(!j||!Array.isArray(j.rows)||!j.rows.length)throw new Error('the data file is empty');\n"
        " D=prep(j.rows).map(x=>({...x,m0:x.m0||(x.m?{...x.m}:null),sec:(j.sec&&j.sec[x.t])||[]}));\n"
        " if(j.mktAt)mktAt=j.mktAt;if(j.scoredAt)SCORED_AT=j.scoredAt;secThrough=j.secThrough||null;open=null;render();\n"
        " say('The layered data did not load, so this shows the single-file snapshot without fundamentals, history or capital flows.');return j}\n")
rep("try{const j=await loadLatest();say('')}", "try{const j=await loadLatest();if(LAYERS_OK)say('')}")
# initial state from the address bar
rep("(function(){const h=new URLSearchParams(location.hash.slice(1));setView(h.get('tab')||'overview',true);markPreset();if(h.get('co'))openCo(h.get('co'))})();",
    "(function(){const h=new URLSearchParams(location.hash.slice(1));restoreState(h);table();setView(h.get('tab')||'overview',true);markPreset();if(h.get('co'))openCo(h.get('co'))})();")
# insert the module before the first render
rep("if(!WEB)document.querySelectorAll('.owner').forEach(e=>e.hidden=false);\nrender();",
    open(B + 'v22.js').read().replace('__STAGING__', 'true' if STAGING else 'false') + ('\n' + open(B + 'v31.js').read() if S3J else '') + ('\n' + open(B + 'v24.js').read().replace('__V24DATA__', json.dumps(json.loads(V24), separators=(',', ':')).replace('</', '<\\/')) if V24 else '') + "\nif(!WEB)document.querySelectorAll('.owner').forEach(e=>e.hidden=false);\nrender();")
# data placeholders
d = json.load(open(DATA))
s = s.replace('__DATA__', json.dumps(d['rows'], separators=(',', ':')).replace('</', '<\\/'))
s = s.replace('__SCORED__', d['scoredAt']).replace('__MKTAT__', str(d['mktAt']))
s = s.replace('__SUBSTACK__', 'https://substack.com/@mohsintcs/notes').replace('__XURL__', 'https://x.com/mohsintcs')
# scrolling to the tab bar goes through toTabs(), which also works inside the kauseros.com frame
for a, b in [("const tb=document.querySelector('.tabs');if(tb&&tb.getBoundingClientRect().top<0)tb.scrollIntoView({block:'start'})", "toTabs(false)"),
             ("const tb=document.querySelector('.tabs');if(tb)tb.scrollIntoView({block:'start'});window.scrollTo&&window.scrollY>0&&tb&&tb.getBoundingClientRect().top>0&&window.scrollTo(0,0);", "toTabs(true);")]:
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
if S3J:
    import m31
    s = m31.apply(s, S3J['rows'], S3J['meta'], STAGING, {r['t'] for r in d['rows']})
    print('model 3.1 applied from', S3P)
assert '__' not in re.sub(r'__proto__', '', s.split('<script>')[0]), 'placeholder left in HTML'
open(OUT, 'w').write(s)
print('wrote', OUT, len(s))
