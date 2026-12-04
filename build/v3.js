/* ---------- model 3.0 proposal: staging only (patch.py adds this file to staging builds, never to the published page) ---------- */
let S3=null,S3M=null;
const B3C={Elevated:'R',Monitor:'A',Lower:'G'};
const r3=t=>S3?S3[t]||null:null;
const P3=new Set(['A1','A3','A5','A6','A7','A12','A14','A15','A17','F1','F2','F3','F4','F5']);
function f3(id,v){if(v==null)return'–';if(P3.has(id))return(v*100).toFixed(Math.abs(v)<.1?1:0)+'%';
 if(id==='A8'||id==='A9')return v===0?'not positive':'rank '+Math.round(v*100)+'th';if(id==='A10'||id==='A11')return v.toFixed(2);
 if(id==='A19')return'ratio '+(-v).toFixed(2);if(['A2','A4','A20','A21'].includes(id))return v>0?'yes':'no';return String(Math.round(v))}
function th3(id,x){if(id==='A19')return'below '+(-x).toFixed(2);if(['A2','A4','A20','A21'].includes(id))return x>=9?'–':'yes';if(id==='A8'||id==='A9')return Math.round(x*100)+'th';return f3(id,x)}
const bn3=v=>v==null?'–':(Math.abs(v)>=1000?'$'+(v/1000).toFixed(1)+'bn':'$'+v.toFixed(0)+'m');
function v3Pill(b){return b?`<span class="pill ${B3C[b]}">${esc(b)}</span>`:'–'}
function v3Sec(r){const x=r3(r.t);if(!x||!S3M)return'';
 const rows=S3M.tests.map((t,i)=>`<tr><td><span class="s${x.s[i]??'x'}">●</span> ${t.id} ${esc(t.name)}</td><td>${x.s[i]==null?'<span class="na">not run · missing data</span>':esc(f3(t.id,x.v[i]))}</td><td>${esc(th3(t.id,t.amber))}</td><td>${esc(th3(t.id,t.red))}</td><td>${t.w}${x.per.includes(t.id)?' ×1.25':''}</td></tr>`).join('');
 const frows=S3M.ftests.map((t,i)=>`<tr><td><span class="s${x.fs[i]??'x'}">●</span> ${t.id} ${esc(t.name)}</td><td>${x.fs[i]==null?'<span class="na">not reported</span>':esc(f3(t.id,x.fv[i]))}</td><td>${esc(f3(t.id,t.amber))}</td><td>${esc(f3(t.id,t.red))}</td><td>${t.w}</td></tr>`).join('');
 const m=x.m?`<p><b>Beneish M</b> ${x.m.M.toFixed(2)}, probability ${(x.m.P*100).toFixed(1)}% · without growth ${x.m.Mx.toFixed(2)}, ${(x.m.Px*100).toFixed(1)}%.${x.m.partial.length?' Set to 1 for lack of data: '+esc(x.m.partial.join(', '))+'. Partial M-score.':''}</p>`:'';
 const c=x.core?`<p><b>Core earnings</b> ${bn3(x.core.core)} against net income of ${bn3(x.core.ni)}, ${esc(x.per_lbl)}. ${x.core.src==='itemised'?'Items taken out: '+Object.entries(x.core.items).filter(([k,v])=>v).map(([k,v])=>esc({g_inv:'investment gains',eqm:'equity-method income',g_sale:'asset-sale gains',restr:'restructuring',gw_imp:'goodwill impairment',ia_imp:'intangible impairment',ast_imp:'asset impairment'}[k]||k)+' '+bn3(v)).join(', ')+', after tax at 21%.':'No items tagged, so the non-operating line stands in.'}</p>`:'';
 const fc=x.fcf?`<p><b>Free cash flow three ways</b> reported ${bn3(x.fcf.rep)} · after net strategic stakes ${bn3(x.fcf.net_strat)} · after the cash cost of share awards ${bn3(x.fcf.adj)}.</p>`:'';
 const rv=x.rd.length?`<p><b>Revised in later filings</b> ${x.rd.map(esc).join(' · ')}.</p>`:'';
 const ev=x.ev&&(x.ev.e402.length||x.ev.e401.length)?`<p><b>8-K events</b> ${x.ev.e402.length?'Item 4.02 non-reliance filed '+esc(x.ev.e402.join(', '))+'. ':''}${x.ev.e401.length?'Item 4.01 auditor change filed '+esc(x.ev.e401.join(', '))+'.':''}</p>`:'';
 return`<div class="dsec v3sec" id="cs-v3"><h3>Model 3.0, proposed · ${f1(x.sc)} ${v3Pill(x.b)}</h3><p class="q">Proposal on staging, not in force. Live model 2.1 gives ${f1(r.comp)} ${esc(verdict(r))}.</p><p>${esc(x.why)}</p>
<p class="q">Accounting ${f1(x.acc)} on ${x.nt} of 21 tests, ${x.wcov}% of the weight. Financing ${x.fin==null?'not available':f1(x.fin)}${x.fin!=null?', weighted '+Math.round(x.wf*100)+'%':''}${x.ov!=null?' (half XBRL, half the hand-read eight questions)':''}.</p>
<div class="scroll"><table class="ttab"><thead><tr><th>Accounting test</th><th>Observed</th><th>Amber</th><th>Red</th><th>Wt</th></tr></thead><tbody>${rows}</tbody></table></div>
<div class="scroll" style="margin-top:10px"><table class="ttab"><thead><tr><th>Financing test, from XBRL</th><th>Observed</th><th>Amber</th><th>Red</th><th>Wt</th></tr></thead><tbody>${frows}</tbody></table></div>${m}${c}${fc}${rv}${ev}</div>`}
function v3Gov(){if(!S3M||$('m-v3'))return;const b=S3M.backtest,p=x=>x==null?'–':(x*100).toFixed(1)+'%',a=x=>x==null?'–':x.toFixed(3);
 const row=(l,k)=>`<tr><td style="text-align:left">${l}</td><td>${b['v2_'+k].n}</td><td>${p(b['v2_'+k].precision)}</td><td>${b['v3_'+k].n}</td><td>${p(b['v3_'+k].precision)}</td></tr>`;
 const lift=Object.entries(S3M.testLift).filter(([k,v])=>v.flagged>=10).map(([k,v])=>`<tr><td style="text-align:left">${k} ${esc((S3M.tests.concat(S3M.ftests).find(t=>t.id===k)||{}).name||'')}</td><td>${v.flagged}</td><td>${p(v.rate)}</td><td>${p(v.clean)}</td><td class="${v.lift>=1.5?'Rt':v.lift<1?'Gt':''}">${v.lift==null?'–':v.lift.toFixed(2)+'×'}</td></tr>`).join('');
 const bands=['Elevated','Monitor','Lower'],bm=S3M.bandMatrix;
 const mat=`<thead><tr><th>2.1 \\ 3.0</th>${bands.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${bands.concat(['Not scored']).map(f=>`<tr><td style="text-align:left"><b>${f}</b></td>${bands.map(t=>`<td>${bm[f+'|'+t]||0}</td>`).join('')}</tr>`).join('')}</tbody>`;
 const moved=Object.values(S3).filter(x=>x.v21!=null&&(x.v21>=40?'Elevated':x.v21>=20?'Monitor':'Lower')!==x.b).sort((x,y)=>(y.v21-y.sc)-(x.v21-x.sc));
 const mv=`<thead><tr><th>Company</th><th>2.1</th><th>3.0</th><th style="text-align:left">Why</th></tr></thead><tbody>${moved.map(x=>`<tr data-t="${esc(x.t)}" tabindex="0"><td class="nm"><b>${esc(x.t)}</b></td><td>${f1(x.v21)}</td><td>${f1(x.sc)}</td><td style="text-align:left;white-space:normal">${esc(x.why)}</td></tr>`).join('')}</tbody>`;
 const sp=S3M.split,bt=S3M.byType;
 const html=`<article class="mart gov" id="m-v3"><h3>Model 3.0 · proposal for sign-off</h3>
<p><b>Status.</b> ${esc(S3M.status)} Scored ${esc(S3M.asOf)} on the same SEC XBRL as 2.1. Today it puts ${S3M.counts.Elevated} companies in Elevated, ${S3M.counts.Monitor} in Monitor and ${S3M.counts.Lower} in Lower.</p>
<h4>What changes</h4>
<ol><li><b>Recalibrated tests.</b> Beneish indices are capped at the 1st and 99th percentile of a pooled point-in-time panel, as Beneish (1999) winsorised his sample, and the M-score is also shown as a probability. A missing index is marked as a partial M-score rather than quietly set to 1. Receivable days use gross receivables, with a check that the bad-debt allowance is not shrinking while days rise. Depreciation is measured on gross property. Accruals are split into working-capital and total, and ranked within the universe, as Sloan (1996) ranks into deciles, instead of a fixed 5% line.</li>
<li><b>New tests.</b> Non-core income share of earnings, after Rouen, So and Wang (2021). Quarters where earnings rose and cash fell, peer outliers, smoothness and small profits, after the CFO red flags in Dichev, Graham, Harvey and Rajgopal (2016). Restatements and revisions, using first-filed against latest XBRL values and 8-K Item 4.02. Auditor changes from 8-K Item 4.01. Supplier finance as a share of payables.</li>
<li><b>Financing from XBRL.</b> Five tests that need no hand-reading: cash cost of share awards, guarantees, VIE exposure, purchase commitments and cash into strategic stakes. Where the eight-question hand read exists it counts half. The financing view now feeds the score at 30%, less where few items are reported. This reverses a 2.1 rule: in 2.1 financing sits beside the band and never sets it.</li>
<li><b>Persistence.</b> An accrual or M-score flag weighs 25% more when it was also raised the year before.</li></ol>
<h4>Back-test</h4>
<p>Scores rebuilt on each 1 December from 2017 to 2024 using only facts filed by that day: ${b.n} company-years across ${b.companies} companies. Outcome within 24 months: an 8-K Item 4.02, a later 10-K that moves a prior year's net income by more than 5%, or impairments above 5% of assets in one year. ${b.events} company-years had one, a base rate of ${p(b.base)}. The hand-read overlay is left out of both models, because it was read in 2026.</p>
<div class="scroll"><table><thead><tr><th style="text-align:left">Measure</th><th>2.1 flagged</th><th>2.1 hit rate</th><th>3.0 flagged</th><th>3.0 hit rate</th></tr></thead><tbody>${row('Score 40 and over','ge40')}${row('Score 20 and over','ge20')}${row('Top 10% of scores','top10')}</tbody></table></div>
<p>Ranking power (AUC, 0.5 is a coin toss): 2.1 ${a(b.auc_v2)}, 3.0 ${a(b.auc_v3)}. The gain holds in both halves: ${a(sp['2017-2020'].v2)} to ${a(sp['2017-2020'].v3)} in 2017 to 2020 and ${a(sp['2021-2024'].v2)} to ${a(sp['2021-2024'].v3)} in 2021 to 2024. A company-level bootstrap puts the 90% range of the gain at ${a(b.auc_gain_ci90[0])} to ${a(b.auc_gain_ci90[1])}.</p>
<p>By outcome: impairments ${a(bt.I.v2)} to ${a(bt.I.v3)} (${bt.I.events} events), net income revisions ${a(bt.N.v2)} to ${a(bt.N.v3)} (${bt.N.events}), Item 4.02 ${a(bt.R.v2)} to ${a(bt.R.v3)} (${bt.R.events}). Most of the gain comes from impairments. On the 13 non-reliance filings 2.1 ranks slightly better, which is too few events to separate the models.</p>
<h4>Which tests carry signal</h4>
<p class="q">Event rate when the test flags against when it is clean, tests flagged at least 10 times. Lift above 1.5 in red, below 1 in green.</p>
<div class="scroll"><table><thead><tr><th style="text-align:left">Test</th><th>Flagged</th><th>Event rate flagged</th><th>Event rate clean</th><th>Lift</th></tr></thead><tbody>${lift}</tbody></table></div>
<p>Auditor change (3.8×), non-core income (2.8×) and past revisions (2.5×) carry the most. Two tests point the wrong way: smoothness (A19) and the M-score with growth (A10). Dropping both lifts the AUC in each half by about 0.015. That is a candidate for 3.1, not part of this proposal, because it was learned from the same sample.</p>
<h4>Band lines: decision needed</h4>
<p>3.0 spreads scores lower than 2.1, because 21 tests share the weight instead of 13. Kept at 40 and 20, the lines flag fewer companies with a better hit rate: ${S3M.counts.Elevated} Elevated today against 2.1's ${Object.values(S3).filter(x=>x.v21!=null&&x.v21>=40).length}.</p>
<p>Option two moves the lines to ${S3M.eqRate.elevated.cut} and ${S3M.eqRate.monitor.cut}, so 3.0 flags as many company-years as 2.1 did in the back-test. At that rate Elevated hits ${p(S3M.eqRate.elevated.prec3)} against ${p(S3M.eqRate.elevated.prec2)} for 2.1 and catches ${p(S3M.eqRate.elevated.rec3)} of events against ${p(S3M.eqRate.elevated.rec2)}. Monitor and above hits ${p(S3M.eqRate.monitor.prec3)} against ${p(S3M.eqRate.monitor.prec2)}. Today it would put ${S3M.eqRate.elevated.today} companies in Elevated and ${S3M.eqRate.monitor.today-S3M.eqRate.elevated.today} in Monitor. The screener here uses 40 and 20 until you choose.</p>
<h4>Band changes against 2.1, lines at 40 and 20</h4>
<div class="scroll"><table>${mat}</table></div>
<p class="q">Companies that change band, largest fall first. Click a row to open the company.</p>
<div class="scroll"><table id="v3moved">${mv}</table></div>
<h4>Limits</h4>
<ul><li>Survivorship. The panel is today's universe, so companies that failed or were bought before 2026 are missing, and recent listings such as CoreWeave enter late.</li>
<li>Small sample. ${b.events} events, 13 of them non-reliance filings. Precision figures move by several points with a handful of cases.</li>
<li>Outcome proxies. A net income revision can come from a new accounting standard applied in full, not an error. Impairments are a business outcome as much as an accounting one.</li>
<li>No price outcome. The back-test does not test returns, so it says nothing yet about alpha.</li>
<li>Core earnings uses XBRL tags and a 21% tax rate, a rough version of the item-by-item footnote reading in Rouen, So and Wang.</li></ul>
<h4>Sources</h4>
<p class="q">Beneish, M. D. (1999), The Detection of Earnings Manipulation, Financial Analysts Journal 55(5). Sloan, R. G. (1996), Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?, The Accounting Review 71(3). Dichev, I., Graham, J., Harvey, C. R. and Rajgopal, S. (2016), The Misrepresentation of Earnings, Financial Analysts Journal 72(1). Rouen, E., So, E. C. and Wang, C. C. Y. (2021), Core Earnings: New Data and Evidence, Journal of Financial Economics 142(3). Sapra, H., Financial Shenanigans, Chicago Booth teaching slides.</p></article>`;
 const g=$('m-gov');if(g)g.insertAdjacentHTML('afterend',html);
 const nav=document.querySelector('#v-method .mnav');if(nav&&!nav.querySelector('[data-jump="m-v3"]'))nav.insertAdjacentHTML('afterbegin','<button type="button" class="tbtn" data-jump="m-v3">Model 3.0 proposal</button>');
 const mt=$('v3moved');if(mt)mt.addEventListener('click',e=>{const tr=e.target.closest('tr[data-t]');if(tr&&typeof openCo==='function')openCo(tr.dataset.t)})}
function v3Wire(){
 WSD.model3=['Model 3.0','Proposed model 3.0 next to the live 2.1 score. Staging only: the published page stays on 2.1 until sign-off.',['t','band','comp','v3s','v3b','v3d','v3acc','v3fin','v3why']];
 COLSPEC.push(['v3s','3.0 score',r=>r3(r.t)?.sc??-1],['v3b','3.0 band',r=>r3(r.t)?.sc??-1],['v3d','Change',r=>{const x=r3(r.t);return x&&r.comp!=null?x.sc-r.comp:null}],['v3acc','3.0 accounting',r=>r3(r.t)?.acc??-1],['v3fin','3.0 financing',r=>r3(r.t)?.fin??-1],['v3why','Why it moved',r=>r3(r.t)?.why||'']);
 Object.assign(CELL,{v3s:r=>`<td>${f1(r3(r.t)?.sc)}</td>`,v3b:r=>`<td>${v3Pill(r3(r.t)?.b)}</td>`,v3d:r=>{const x=r3(r.t),d=x&&r.comp!=null?x.sc-r.comp:null;return`<td class="${cls(d==null?null:-d)}">${d==null?'–':(d>0?'+':'')+d.toFixed(1)}</td>`},
  v3acc:r=>`<td>${f1(r3(r.t)?.acc)}</td>`,v3fin:r=>`<td>${f1(r3(r.t)?.fin)}</td>`,v3why:r=>`<td style="text-align:left;white-space:normal;min-width:320px;font-size:13px">${esc(r3(r.t)?.why||'')}</td>`});
 Object.assign(TT,{v3s:'Model 3.0 score, 0 to 100. Proposal, not in force',v3b:'Band under model 3.0, same 40 and 20 lines',v3d:'Model 3.0 score minus the live 2.1 score',v3acc:'Model 3.0 accounting score, 21 tests',v3fin:'Model 3.0 financing score: XBRL tests, half the hand read where one exists',v3why:'Which tests turned red or clean against 2.1'});
 const bar=document.querySelector('.wsbar');if(bar&&!bar.querySelector('[data-ws="model3"]'))bar.insertAdjacentHTML('beforeend','<button type="button" data-ws="model3" aria-pressed="false">Model 3.0</button>');
 const _cs=coShell;coShell=function(r){let h=_cs(r);const s=v3Sec(r);if(!s)return h;h=h.replace('<div class="dsec " id="cs-hist">',s+'<div class="dsec " id="cs-hist">');return h.replace('<button type="button" data-cjump="cs-fq">','<button type="button" data-cjump="cs-v3">Model 3.0</button><button type="button" data-cjump="cs-fq">')};
 v3Gov();table();refreshCo()}
async function v3Init(){for(let i=0;i<80&&!LAYERS_OK;i++)await new Promise(r=>setTimeout(r,250));if(!LAYERS_OK)return;
 try{const j=await getJ(LAYERS+'scores3.json');S3=Object.fromEntries(j.rows.map(x=>[x.t,x]));S3M=j.meta}catch(e){return}v3Wire()}
v3Init();
