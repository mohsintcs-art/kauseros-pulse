/* ---------- model 3.1 proposal: staging only (patch.py adds this file to staging builds, never to the published page) ---------- */
let S3=null,S3M=null;
const B3C={Elevated:'R',Monitor:'A',Lower:'G'};
const r3=t=>S3?S3[t]||null:null;
const P3=new Set(['A1','A3','A5','A6','A7','A12','A14','A15','A17','A24','F1','F2','F3','F4','F5']);
function f3(id,v){if(v==null)return'–';if(P3.has(id))return(v*100).toFixed(Math.abs(v)<.1?1:0)+'%';
 if(id==='A8'||id==='A9')return v===0?'not positive':'rank '+Math.round(v*100)+'th';if(id==='A10'||id==='A11'||id==='A23')return v.toFixed(2);
 if(id==='A19')return'ratio '+v.toFixed(2);if(id==='A22')return v+' of 3 years';if(['A2','A4','A20','A21'].includes(id))return v>0?'yes':'no';return String(Math.round(v))}
function th3(id,x){if(id==='A19')return x===1?'bottom 10%, under 0.35':'bottom 10%, under 0.20';if(id==='A22')return x>=9?'–':'3 of 3';if(['A2','A4','A20','A21'].includes(id))return x>=9?'–':'yes';if(id==='A8'||id==='A9')return Math.round(x*100)+'th';return f3(id,x)}
const bn3=v=>v==null?'–':(Math.abs(v)>=1000?(v<0?'−':'')+'$'+(Math.abs(v)/1000).toFixed(1)+'bn':(v<0?'−':'')+'$'+Math.abs(v).toFixed(0)+'m');
const pc3=(x,d=1)=>x==null?'–':(x*100).toFixed(d)+'%';
function v3Pill(b){return b?`<span class="pill ${B3C[b]}">${esc(b)}</span>`:'–'}
const STG=['None','Isolated','Recurring','Reinforcing','Acute'];
function v3Sec(r){const x=r3(r.t);if(!x||!S3M)return'';const T=S3M.tests;
 const grp=S3M.groups.map(g=>`<tr><td style="text-align:left">${esc(g.name)}</td><td>${x.g[g.id]==null?'<span class="na">no data</span>':x.g[g.id].toFixed(2)+' of 2'}</td></tr>`).join('');
 const rows=T.map((t,i)=>`<tr><td><span class="s${x.s[i]??'x'}">●</span> ${t.id} ${esc(t.name)}</td><td>${x.s[i]==null?'<span class="na">no data · universe mean used</span>':esc(f3(t.id,x.v[i]))}</td><td>${esc(th3(t.id,t.amber))}</td><td>${esc(th3(t.id,t.red))}</td><td>${t.w}</td></tr>`).join('');
 const FN=['Cash cost of share awards, share of CFO','Guarantees to equity','VIE maximum loss to equity','Purchase commitments to revenue','Cash into strategic stakes, share of CFO'];
 const eco=FN.map((n,i)=>`<tr><td><span class="s${x.fs[i]??'x'}">●</span> F${i+1} ${n}</td><td>${x.fs[i]==null?'<span class="na">not reported</span>':esc(f3('F'+(i+1),x.fv[i]))}</td></tr>`).join('');
 const m=x.m?`<p><b>Beneish M</b> practical variant (indices capped, gaps set to 1) ${x.m.M.toFixed(2)}, probability ${pc3(x.m.P)}. Paper-faithful ${x.mp?x.mp.M.toFixed(2):'not computable: an index is missing'}.${x.fsc?` <b>Dechow F-score</b> ${x.fsc.F.toFixed(2)} (1 is the average firm's risk; ${x.fsc.F>=1.85?'substantial':x.fsc.F>=1?'above normal':'below normal'}).`:''}</p>`:'';
 const NM={g_inv:'investment gains',eqm:'equity-method income',g_sale:'asset-sale gains',fx:'currency gains',litig_gain:'litigation gains',restr:'restructuring',gw_imp:'goodwill impairment',ia_imp:'intangible impairment',ast_imp:'asset impairment',litig_exp:'litigation costs',acqc:'deal costs',disc:'discontinued operations'};
 const c=x.core?`<p><b>Core earnings</b> ${bn3(x.core.core)} against net income of ${bn3(x.core.ni)}, trailing 12 months, a gap of ${pc3(x.core.dist)} of assets. ${x.core.src==='itemised'?'Items: '+Object.entries(x.core.items).map(([k,v])=>esc(NM[k]||k)+' '+bn3(v)).join(', ')+'. Pre-tax items at 21% tax.':'No items tagged, so the non-operating line stands in.'}${r.m&&r.m.mcap&&x.core.core>0&&x.core.ni>0?` Core P/E ${(r.m.mcap*1000/x.core.core).toFixed(1)}×, against ${(r.m.mcap*1000/x.core.ni).toFixed(1)}× on reported earnings.`:''}</p>`:'';
 const fw=x.fcf?`<div class="scroll"><table class="ttab"><thead><tr><th>Free cash flow waterfall, trailing 12 months</th><th>US$</th></tr></thead><tbody><tr><td>1 Reported: operating cash flow less capex</td><td>${bn3(x.fcf.fcf1)}</td></tr><tr><td>2 Less supplier finance growth${x.fcf.d_sf==null?' (not reported)':''}</td><td>${bn3(x.fcf.fcf2)}</td></tr><tr><td>3 Less net cash into strategic stakes</td><td>${bn3(x.fcf.fcf3)}</td></tr><tr><td>4 Less cash cost of share awards</td><td>${bn3(x.fcf.fcf4)}</td></tr></tbody></table></div>`:'';
 const ed=x.ed?`<p><b>Debt, reported and lease-adjusted</b> borrowings ${bn3(x.ed.debt)}, plus lease liabilities ${bn3(x.ed.lease)}, less cash ${bn3(x.ed.cash)}: economic net debt ${bn3(x.ed.debt+x.ed.lease-x.ed.cash)}. Contingent, shown apart and never added: guarantees ${bn3(x.ed.guar)}, VIE maximum loss ${bn3(x.ed.vie)}, purchase commitments ${bn3(x.ed.pcom)}.</p>`:'';
 const ds=x.ds?`<p><b>Depreciation sensitivity</b> gross property over yearly depreciation implies ${x.ds.life.toFixed(1)} years on average, land and construction included. One year shorter adds ${bn3(x.ds.extra)} a year${x.ds.share!=null?', '+pc3(x.ds.share)+' of pre-tax profit':''}.</p>`:'';
 const fc=x.fc?`<p><b>Earnings forecast</b> return on assets ${pc3(x.fc.E)} last fiscal year. The accrual-aware forecast (Sloan, fitted on ${S3M.fit.n} company-years) gives ${pc3(x.fc.next)} next year, against ${pc3(x.fc.pers)} from earnings alone.</p>`:'';
 const tr=`<p><b>Trajectory</b> ${esc(STG[x.st[0]])}. ${esc(x.st[1])}. Scores one, two and three years ago: ${x.pr.map(p=>p==null?'–':p.toFixed(1)).join(', ')}.</p>`;
 const rv=x.rd.length?`<p><b>Revised in later filings</b> ${x.rd.map(esc).join(' · ')}.</p>`:'';
 const ev=x.ev&&(x.ev.e402.length||x.ev.e401.length)?`<p><b>8-K events</b> ${x.ev.e402.length?'Item 4.02 non-reliance filed '+esc(x.ev.e402.join(', '))+'. ':''}${x.ev.e401.length?'Item 4.01 auditor change filed '+esc(x.ev.e401.join(', '))+'.':''}</p>`:'';
 return`<div class="dsec v3sec" id="cs-v3"><h3>Model 3.1, proposed · ${f1(x.sc)} ${v3Pill(x.b)}</h3><p class="q">Proposal on staging, not in force. Live 2.1: ${f1(r.comp)} ${esc(verdict(r))}. Bands at ${S3M.bands.elevated} and ${S3M.bands.monitor}. Evidence confidence ${esc(x.conf)}: ${Math.round(x.cov*100)}% of test weight has data.</p><p>${esc(x.why)}</p>${tr}
<div class="scroll"><table class="ttab"><thead><tr><th>Factor group, for reading only</th><th>Signal</th></tr></thead><tbody>${grp}</tbody></table></div>
<div class="scroll" style="margin-top:10px"><table class="ttab"><thead><tr><th>Reporting test</th><th>Observed</th><th>Amber</th><th>Red</th><th>Wt</th></tr></thead><tbody>${rows}</tbody></table></div>
<p style="margin-top:12px"><b>Economic risk</b> ${x.eco==null?'not assessed':f1(x.eco)+' '+v3Pill(x.ecob)}. Shown beside the band, never part of it.</p>
<div class="scroll"><table class="ttab"><thead><tr><th>Economic test, from XBRL</th><th>Observed</th></tr></thead><tbody>${eco}</tbody></table></div>${m}${c}${fw}${ed}${ds}${fc}${rv}${ev}</div>`}
function v3Gov(){if(!S3M||$('m-v3'))return;const b=S3M.bt,p=x=>x==null?'–':(x*100).toFixed(1)+'%',a=x=>x==null?'–':x.toFixed(3),M=b.models;
 const ML={v2:'2.1 (live)',v30:'3.0 (first proposal)',v31:'3.1 with the review\'s factor-group weights',traj:'Same, plus trajectory',v31a:'3.1 as proposed'};
 const mt=['v2','v30','v31','traj','v31a'].map(k=>`<tr${k==='v31a'?' style="font-weight:700"':''}><td style="text-align:left">${ML[k]}</td><td>${a(M[k].auc)}</td><td>${a(M[k].early)}</td><td>${a(M[k].late)}</td><td>${p(M[k].top10)}</td></tr>`).join('');
 const g=b.gains,ci=k=>g[k]?`${a(g[k][0])} to ${a(g[k][1])}`:'–';
 const grp=S3M.groups.map(x=>{const s=b.groups[x.id]||{};return`<tr><td style="text-align:left">${esc(x.name)}</td><td>${x.w}</td><td>${s.n||0}</td><td>${a(s.auc)}</td><td>${p(s.rate_flag)}</td><td>${p(s.rate_clean)}</td></tr>`}).join('');
 const dep=S3M.deps.slice(0,8).map(d=>`<tr><td style="text-align:left">${d.a} and ${d.b}</td><td>${d.r.toFixed(2)}</td><td>${d.n}</td></tr>`).join('');
 const fcx=b.forecast,e=S3M.eq,bands=['Elevated','Monitor','Lower'],bm=S3M.bandMatrix;
 const mat=`<thead><tr><th>2.1 \\ 3.1</th>${bands.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${bands.concat(['Not scored']).map(f=>`<tr><td style="text-align:left"><b>${f}</b></td>${bands.map(t=>`<td>${bm[f+'|'+t]||0}</td>`).join('')}</tr>`).join('')}</tbody>`;
 const b21=v=>v==null?null:v>=40?'Elevated':v>=20?'Monitor':'Lower';
 const moved=Object.values(S3).filter(x=>x.v21!=null&&b21(x.v21)!==x.b).sort((x,y)=>bands.indexOf(x.b)-bands.indexOf(y.b)||y.sc-x.sc);
 const mv=`<thead><tr><th>Company</th><th>2.1</th><th>3.1</th><th>Trajectory</th><th style="text-align:left">Why</th></tr></thead><tbody>${moved.map(x=>`<tr data-t="${esc(x.t)}" tabindex="0"><td class="nm"><b>${esc(x.t)}</b></td><td>${f1(x.v21)} ${esc(b21(x.v21))}</td><td>${f1(x.sc)} ${esc(x.b)}</td><td>${esc(STG[x.st[0]])}</td><td style="text-align:left;white-space:normal">${esc(x.why)}</td></tr>`).join('')}</tbody>`;
 const html=`<article class="mart gov" id="m-v3"><h3>Model 3.1 · proposal for sign-off</h3>
<p><b>Status.</b> ${esc(S3M.status)} Scored ${esc(S3M.asOf)}. Today ${S3M.counts.Elevated} companies are Elevated, ${S3M.counts.Monitor} Monitor and ${S3M.counts.Lower} Lower.</p>
<p>3.1 is 3.0 after an outside methodology review. Each change follows a principle in that review or in the source papers. None was chosen because it scored well in the back-test. The one structure the back-test decided was the review's factor-group weighting, which was tested and not adopted.</p>
<h4>What changed from 3.0</h4>
<ol><li><b>Missing is not clean.</b> 3.0 dropped a missing test from the denominator, so a company that discloses less could look cleaner. 3.1 gives a missing test the universe's average signal and shows evidence confidence beside the score.</li>
<li><b>Reporting risk and economic risk kept apart.</b> Only accounting tests set the band. Guarantees, VIE exposure, purchase commitments, strategic stakes and share-award cash costs form a separate economic risk score.</li>
<li><b>Discretionary accruals.</b> Total accruals give way to Modified Jones residuals with a return-on-assets control (Dechow, Sloan and Sweeney 1995; Kothari, Leone and Wasley 2005), estimated across the universe each year. Fast growers no longer flag for growth alone.</li>
<li><b>Dechow F-score added</b> beside Beneish, with the paper's model 1 coefficients and its lines of 1.0 and 1.85.</li>
<li><b>Beneish split.</b> The capped practical variant scores. The paper-faithful version is shown where every index exists. The M-score without growth stays as a diagnostic at zero weight, because its thresholds were never validated.</li>
<li><b>Wider core earnings.</b> Currency gains, litigation, deal costs and discontinued operations join investment gains, equity-method income, restructuring and impairments. Pension items are not tagged in this universe.</li>
<li><b>No overlapping windows.</b> The earnings-up, cash-down test compares each of eight quarters with the same quarter a year earlier, instead of rolling twelve-month sums.</li>
<li><b>Smaller fixes.</b> Depreciation without amortisation where tagged. Smoothness flags only in the bottom tenth of the universe. New tests for serial restructuring and for cash flow lifted by growing supplier finance.</li>
<li><b>New outputs, never scored.</b> A free cash flow waterfall, lease-adjusted net debt with contingent items shown apart, depreciation sensitivity, a Sloan earnings forecast and a reporting trajectory after Schrand and Zechman.</li></ol>
<h4>Back-test</h4>
<p>Same design as for 3.0: ${b.n} company-years across ${b.companies} companies, scored on each 1 December from 2017 to 2024 with only facts filed by then. ${b.events} had an outcome within 24 months (Item 4.02, a net income revision over 5%, or impairments over 5% of assets), a base rate of ${p(b.base)}.</p>
<div class="scroll"><table><thead><tr><th style="text-align:left">Model</th><th>AUC</th><th>2017 to 2020</th><th>2021 to 2024</th><th>Hit rate, top 10%</th></tr></thead><tbody>${mt}</tbody></table></div>
<p>3.1 ranks best in both halves. Against 2.1 the 90% bootstrap range of its AUC gain is ${ci('gain_v2_v31a_ci90')}. Against 3.0 it is ${ci('gain_v30_v31a_ci90')}, so the gain over 3.0 is likely but not proven. The review's factor-group weights did worse than 3.0, because single-test groups gave weak tests such as depreciation a full tenth of the score.</p>
<h4>Band lines</h4>
<p>With more tests and missing data filled in, 3.1 scores sit lower. The lines are ${e.elevated.cut} and ${e.monitor.cut}, set so 3.1 flags about as many company-years as 2.1 did at 40 and 20. At those lines Elevated hits ${p(e.elevated.prec)} against ${p(e.elevated.prec2)} for 2.1 and catches ${p(e.elevated.rec)} of events against ${p(e.elevated.rec2)}. Monitor and above hits ${p(e.monitor.prec)} against ${p(e.monitor.prec2)} and catches ${p(e.monitor.rec)} against ${p(e.monitor.rec2)}.</p>
<h4>Earnings forecast</h4>
${fcx?`<p>Fitted on the universe, next year's return on assets loads ${S3M.fit.bC.toFixed(2)} on the cash part of earnings and ${S3M.fit.bA.toFixed(2)} on the accrual part: the pattern Sloan (1996) found at 0.855 and 0.765, with a wider gap. Fitted each year on data known then, over ${fcx.n} company-years, it misses next year's return on assets by ${p(fcx.mae_sloan)} on average, against ${p(fcx.mae_naive)} for "same as last year" and ${p(fcx.mae_pers)} for earnings alone. For the fifth of companies with the highest accruals, "same as last year" overstates next year by ${p(fcx.hiacc_bias_naive)} of assets; the accrual-aware forecast is off by ${p(fcx.hiacc_bias_sloan)}.</p>`:''}
<h4>Factor groups on their own</h4>
<p class="q">Each group's signal as a ranking on its own, and the event rate when the group flags against when it does not. The weights are the review's starting weights, shown for reference.</p>
<div class="scroll"><table><thead><tr><th style="text-align:left">Group</th><th>Review weight</th><th>Company-years</th><th>AUC</th><th>Event rate flagged</th><th>Clean</th></tr></thead><tbody>${grp}</tbody></table></div>
<h4>Overlapping tests</h4>
<p class="q">Test pairs whose signals move together across the panel, correlation 0.3 and above. A1 with A2 and A4 is the main overlap: three tests read receivables. Clustering them is a candidate for 3.2.</p>
<div class="scroll"><table><thead><tr><th style="text-align:left">Tests</th><th>Correlation</th><th>Company-years</th></tr></thead><tbody>${dep}</tbody></table></div>
<h4>Band changes against 2.1</h4>
<div class="scroll"><table>${mat}</table></div>
<p class="q">Companies that change band. Click a row to open the company.</p>
<div class="scroll"><table id="v3moved">${mv}</table></div>
<h4>Deferred: needs reading, not XBRL</h4>
<ul><li>Purchase price allocation revisions and acquired provisions, as in the Lenovo case.</li><li>Receivables factoring balances. Two companies in the universe tag them.</li><li>Funded-demand share of revenue and customer liquidity runways for circular financing.</li><li>Management pay targets, CFO turnover, material weaknesses and changes to non-GAAP definitions.</li><li>Server useful-life changes by asset class. XBRL gives only the blended life.</li></ul>
<h4>Limits</h4>
<ul><li>Survivorship: the panel is today's universe, and recent listings enter late.</li><li>${b.events} events, 13 of them Item 4.02. At the top of the range one company-year moves a hit rate by about two points.</li><li>The same panel judged 3.0 and the 3.1 variants, so the gap between them may shrink on new data. The next twelve monthly runs are the real test.</li><li>Outcome proxies: a net income revision can come from a new standard, and impairments are partly business outcomes.</li><li>No price outcome yet, so nothing here measures alpha.</li></ul>
<h4>Sources</h4>
<p class="q">Beneish (1999), FAJ 55(5). Sloan (1996), TAR 71(3). Dechow, Sloan and Sweeney (1995), TAR 70(2). Kothari, Leone and Wasley (2005), JAE 39(1). Dechow, Ge, Larson and Sloan (2011), Contemporary Accounting Research 28(1), Table 7 model 1. Dichev, Graham, Harvey and Rajgopal (2016), FAJ 72(1). Rouen, So and Wang (2021), JFE 142(3). Schrand and Zechman (2012), JAE 53(1-2). Sapra, Financial Shenanigans, Chicago Booth slides.</p></article>`;
 const gv=$('m-gov');if(gv)gv.insertAdjacentHTML('afterend',html);
 const nav=document.querySelector('#v-method .mnav');if(nav&&!nav.querySelector('[data-jump="m-v3"]'))nav.insertAdjacentHTML('afterbegin','<button type="button" class="tbtn" data-jump="m-v3">Model 3.1 proposal</button>');
 const mtb=$('v3moved');if(mtb)mtb.addEventListener('click',e=>{const tr=e.target.closest('tr[data-t]');if(tr&&typeof openCo==='function')openCo(tr.dataset.t)})}
function v3Wire(){
 WSD.model3=['Model 3.1','Proposed model 3.1 next to the live 2.1 score. Staging only: the published page stays on 2.1 until sign-off.',['t','band','comp','v3s','v3b','v3conf','v3eco','v3stg','v3why']];
 COLSPEC.push(['v3s','3.1 score',r=>r3(r.t)?.sc??-1],['v3b','3.1 band',r=>r3(r.t)?.sc??-1],['v3conf','Confidence',r=>r3(r.t)?.cov??-1],['v3eco','Economic risk',r=>r3(r.t)?.eco??-1],['v3stg','Trajectory',r=>r3(r.t)?.st[0]??-1],['v3why','Why it moved',r=>r3(r.t)?.why||'']);
 Object.assign(CELL,{v3s:r=>`<td>${f1(r3(r.t)?.sc)}</td>`,v3b:r=>`<td>${v3Pill(r3(r.t)?.b)}</td>`,v3conf:r=>{const x=r3(r.t);return`<td>${x?esc(x.conf)+' '+Math.round(x.cov*100)+'%':'–'}</td>`},
  v3eco:r=>{const x=r3(r.t);return`<td>${x&&x.eco!=null?f1(x.eco):'<span class="na">n/a</span>'}</td>`},v3stg:r=>{const x=r3(r.t);return`<td>${x?esc(STG[x.st[0]]):'–'}</td>`},
  v3why:r=>`<td style="text-align:left;white-space:normal;min-width:320px;font-size:13px">${esc(r3(r.t)?.why||'')}</td>`});
 Object.assign(TT,{v3s:'Model 3.1 reporting risk score. Proposal, not in force',v3b:'Band under model 3.1, lines at 24 and 15',v3conf:'Share of test weight with data. Missing tests take the universe average',v3eco:'Economic risk from XBRL financing tests and the hand read. Never sets the band',v3stg:'Reporting trajectory over four years',v3why:'Which tests turned red or clean against 2.1'});
 const bar=document.querySelector('.wsbar');if(bar&&!bar.querySelector('[data-ws="model3"]'))bar.insertAdjacentHTML('beforeend','<button type="button" data-ws="model3" aria-pressed="false">Model 3.1</button>');
 const _cs=coShell;coShell=function(r){let h=_cs(r);const s=v3Sec(r);if(!s)return h;h=h.replace('<div class="dsec " id="cs-hist">',s+'<div class="dsec " id="cs-hist">');return h.replace('<button type="button" data-cjump="cs-fq">','<button type="button" data-cjump="cs-v3">Model 3.1</button><button type="button" data-cjump="cs-fq">')};
 v3Gov();table();refreshCo()}
async function v3Init(){for(let i=0;i<80&&!LAYERS_OK;i++)await new Promise(r=>setTimeout(r,250));if(!LAYERS_OK)return;
 try{const j=await getJ(LAYERS+'scores3.json');S3=Object.fromEntries(j.rows.map(x=>[x.t,x]));S3M=j.meta}catch(e){return}v3Wire()}
v3Init();
