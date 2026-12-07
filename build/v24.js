/* ===== release 2.4 =====
   Five tabs (Sectors joins Signals, Filings joins Financing), results before controls,
   folded detail, one freshness pill, an evidence strip on each company page and a Model tab
   with the corrected back-test, challengers, track record and review register.
   Display only: no score, band line or test changes. */
const V24=__V24DATA__;
(function v24layout(){
  const q=(s,r)=>(r||document).querySelector(s),qa=(s,r)=>[...(r||document).querySelectorAll(s)];
  const el=(tag,cls,html)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;return e};
  // ---- tabs: 7 to 5 ----
  const tab=v=>q(`#tabs [data-view="${v}"]`);
  ['sectors','filings'].forEach(v=>{const b=tab(v);if(b){b.hidden=true;b.tabIndex=-1}});
  if(tab('quality'))tab('quality').textContent='Signals';
  if(tab('method'))tab('method').textContent='Model';
  const qual=q('#v-quality'),sec=q('#v-sectors'),fin=q('#v-financing'),fil=q('#v-filings'),meth=q('#v-method');
  // Signals = earnings quality, then sectors, then the reference tables folded
  if(qual&&sec){const first=qual.firstElementChild;const sub=el('div','band v24band','<div class="wrap"><span class="v24sub" id="sigSectors">Sectors and the supply chain</span></div>');
    first.after(sub);let at=sub;[...sec.children].forEach(c=>{at.after(c);at=c})}
  // Financing = capital flows, circular financing, the fund, then the filing scan
  if(fin&&fil){const sub=el('div','band v24band','<div class="wrap"><span class="v24sub" id="finFilings">Latest filings and changes</span></div>');fin.append(sub);[...fil.children].forEach(c=>fin.append(c))}
  const _sv=setView;
  setView=function(v,keep){let jump=null;if(v==='sectors'){v='quality';jump='sigSectors'}if(v==='filings'){v='financing';jump='finFilings'}
    _sv(v,keep);if(jump)setTimeout(()=>{const j=document.getElementById(jump);if(j)j.scrollIntoView({block:'start'})},60)};
  window.setView=setView;
  // ---- fold helper: wrap a band's content after its heading into details ----
  function fold(band,{open=false,preview=true,label}={}){if(!band||band.dataset.v24)return;band.dataset.v24='1';
    const wrap=band.querySelector('.wrap')||band;const h=wrap.querySelector('h2,h3');const k=wrap.querySelector('.kicker,.qnum');
    const d=el('details','v24f');d.open=open;const s=el('summary');
    const lead=preview?[...wrap.children].find(c=>c.tagName==='P'&&!c.classList.contains('kicker')&&c.textContent.trim().length>40):null;
    s.innerHTML=(k?`<span class="k">${esc(k.textContent.trim())}</span>`:'')+`<span class="q">${esc(label||(h?h.textContent.trim():'More'))}</span>`+(lead?`<span class="p">${esc(lead.textContent.trim())}</span>`:'');
    d.append(s);[...wrap.children].forEach(c=>{if(c!==k&&c!==h&&c!==lead)d.append(c)});if(k)k.remove();if(h)h.remove();if(lead)lead.remove();
    wrap.append(d);d.addEventListener('toggle',()=>{if(d.open)setTimeout(()=>dispatchEvent(new Event('resize')),30)});return d}
  // ---- overview: headline, where to look, what changed; market and concerns folded ----
  const ov=q('#v-overview');
  if(ov){const q1=q('#q1'),q2=q('#q2'),q3=q('#q3'),q4=q('#q4');const head=ov.firstElementChild;
    if(q4&&head)head.after(q4);if(q3&&q4)q4.after(q3);
    fold(q3);fold(q1);fold(q2);qa('.band.guide',ov).forEach(b=>fold(b,{preview:false}));
    const br=q('#brief');if(br){const w=br.parentElement;const h4=[...w.querySelectorAll('h4')].find(x=>/Daily brief/.test(x.textContent));
      const part=[h4,h4&&h4.nextElementSibling&&h4.nextElementSibling.tagName==='P'?h4.nextElementSibling:null,br,q('#wlBox',w)].filter(Boolean);
      const d=el('details','v24tools');d.innerHTML='<summary>Daily brief and your watchlist</summary>';part[0].before(d);part.forEach(c=>d.append(c))}}
  // Signals: fold the reference table and the long M-score table
  if(qual){qa('.band',qual).forEach(b=>{const h=b.querySelector('h3.sech,h2');if(h&&/23 tests in plain English/.test(h.textContent))fold(b)});
    const en=q('#enron');if(en){const t=en.querySelector('table.mtr');if(t){const sc=t.closest('.scroll')||t;const d=el('details','v24tools');d.innerHTML='<summary>Every company\'s M-score, year by year</summary>';sc.before(d);d.append(sc)}}}
  // Financing: the full relationship table folds; loops and the network stay open
  if(fin){qa('h3.sech',fin).filter(h=>/^Every relationship/.test(h.textContent.trim())).forEach(h=>{const p=h.nextElementSibling&&h.nextElementSibling.tagName==='P'?h.nextElementSibling:null;
    const sc=(p||h).nextElementSibling;const d=el('details','v24tools');d.innerHTML='<summary>Every relationship, largest first</summary>';h.before(d);[h,p,sc].filter(Boolean).forEach(c=>d.append(c))})}
  // ---- screener: results first, presets as one menu, tools in a drawer ----
  const scr=q('#v-screener .wrap');
  if(scr){const pre=q('#presets'),filters=q('.filters',scr),rc=q('#rcTop'),tray=q('#cmpTray'),out=q('#cmpOut'),tbl=q('.scroll',scr),scope=q('#scope');
    const lead=q('p.lead',scr);if(lead){lead.textContent='Tap a company to open its page. Tick up to four to compare.';}
    if(pre&&filters){const sel=el('select','v24quick');sel.setAttribute('aria-label','Quick view');
      const btns=qa('button',pre);btns.forEach((b,i)=>sel.append(new Option(b.textContent.trim(),String(i))));
      sel.addEventListener('change',()=>{const b=btns[+sel.value];if(b)b.click()});
      const sync=()=>{const i=btns.findIndex(b=>b.classList.contains('on')||b.getAttribute('aria-pressed')==='true');sel.value=String(Math.max(0,i))};
      new MutationObserver(sync).observe(pre,{subtree:true,attributes:true,attributeFilter:['class','aria-pressed']});sync();
      filters.prepend(sel);pre.classList.add('v24hide')}
    const tools=el('details','v24tools');tools.innerHTML='<summary>More filters, columns, saved views and export</summary>';
    ['#moreF','.tools','#saved','.colguide'].forEach(s=>{const x=q(s,scr);if(x)tools.append(x)});
    const moreF=q('#moreF',tools);if(moreF)moreF.open=true;
    if(filters)filters.after(tools);
    if(scope&&tools)tools.after(scope)}
  // ---- header: one freshness pill ----
  const clocks=q('#clocks');
  if(clocks){clocks.classList.add('v24fold');const pill=el('button','freshpill');pill.type='button';pill.setAttribute('aria-controls','clocks');pill.setAttribute('aria-expanded','false');
    clocks.before(pill);
    const upd=()=>{const n=qa('.lay.stale',clocks).length;pill.classList.toggle('stale',n>0);
      pill.innerHTML=`<i class="dot"></i>${n?`${n} data layer${n>1?'s':''} out of date`:'Data current'} · details`};
    pill.addEventListener('click',()=>{const o=!clocks.classList.contains('open');clocks.classList.toggle('open',o);pill.setAttribute('aria-expanded',String(o))});
    new MutationObserver(upd).observe(clocks,{subtree:true,childList:true,attributes:true,characterData:true});upd()}
  // ---- Model tab ----
  if(meth){const w=q('.wrap',meth);const k=q('.kicker',w),h=q('h2',w);if(k)k.textContent='Model';if(h)h.textContent='How good is the score, and what is being checked';
    const full=el('details','v24f');full.id='mfull';full.innerHTML='<summary><span class="k">Reference</span><span class="q">Full methodology</span><span class="p">Quick guide, analyst method, formulas, data dictionary, glossary, governance and sources.</span></summary>';
    [...w.children].forEach(c=>{if(c!==k&&c!==h)full.append(c)});
    w.append(el('div','v24m','<div id="v24score"></div><div id="v24type"></div><div id="v24chal"></div><div id="v24track"></div><div id="v24gov"></div>'),full)}
})();

function v24pc(x,d=1){return x==null?'–':(x*100).toFixed(d)+'%'}
function v24band(v){return v==null?null:v>=LE?'Elevated':v>=LM?'Monitor':'Lower'}
function v24evidence(t){if(typeof S31==='undefined'||!S31||!S31M||!S31[t])return null;const x=S31[t],T=S31M.tests;if(!x.s)return null;
  const WT=T.reduce((a,b)=>a+b.w,0);let obs=0,miss=0,run=0;T.forEach((k,i)=>{const s=x.s[i];if(s==null)miss+=k.w;else{obs+=k.w*s;run++}});
  const lo=100*obs/(2*WT),hi=lo+100*miss/WT;const E=S31M.egroups||[];const eg=x.eg||{};const have=E.filter(g=>eg[g.id]!=null);
  const EW=E.reduce((a,b)=>a+b.w,0),ew=have.reduce((a,b)=>a+b.w,0),ep=have.reduce((a,g)=>a+g.w*eg[g.id],0);
  return{sc:x.sc,run,n:T.length,cov:x.cov,conf:x.conf,lo,hi,blo:v24band(lo),bhi:v24band(hi),
    eco:x.eco,state:E.length?(ew===EW?'complete':ew?'partial':'none'):null,ehave:have.length,en:E.length,elo:EW?100*ep/(2*EW):null,ehi:EW?100*(ep+2*(EW-ew))/(2*EW):null}}
function v24strip(){const d=document.getElementById('drawer');if(!d||d.hidden||!CUR)return;const old=d.querySelector('.evid');if(old)old.remove();
  const e=v24evidence(CUR);if(!e)return;const hd=d.querySelector('.dwhead');if(!hd)return;
  const pos=v=>Math.max(0,Math.min(100,v/60*100));const flip=e.blo!==e.bhi;
  const st={complete:'complete, every group has data',partial:`partial, ${e.ehave} of ${e.en} groups have data`,none:'not assessed, no group has data'}[e.state]||'not available';
  const box=document.createElement('div');box.className='evid';
  box.innerHTML=`<h4>Evidence behind this score</h4><div class="row">
<div><b>${e.run} of ${e.n} tests</b><span>${Math.round(e.cov*100)}% of test weight ran · ${esc(e.conf)} confidence</span></div>
<div><b>${e.lo.toFixed(1)} to ${e.hi.toFixed(1)}</b><span>Score if every missing test passed, or failed. Scored ${e.sc.toFixed(1)}</span></div>
<div><b class="${flip?'flip':''}">${flip?esc(e.blo)+' to '+esc(e.bhi):esc(e.blo)+' either way'}</b><span>${flip?'The missing tests could move the band':'The missing tests cannot move the band'}</span></div>
<div><b>${e.state==='complete'?'Complete':e.state==='partial'?'Partial':'Not assessed'}</b><span>Economic exposure: ${st}</span></div></div>
<div class="range" role="img" aria-label="Score range ${e.lo.toFixed(1)} to ${e.hi.toFixed(1)} against band lines ${LM} and ${LE}"><i style="left:${pos(e.lo)}%;width:${Math.max(.6,pos(e.hi)-pos(e.lo))}%"></i><u class="m" style="left:${pos(LM)}%"></u><u style="left:${pos(LE)}%"></u><s style="left:${pos(e.sc)}%"></s></div>
<p>The band uses the score, which fills each missing test with the universe average. The range shows how far missing evidence could move it. ${e.state!=='complete'?'Incomplete economic exposure is not the same as low exposure.':''}</p>`;
  hd.after(box)}
const _v24open=openCo;openCo=function(t){const r=_v24open.apply(this,arguments);try{v24strip();const nm={quality:'Signals',method:'Model',sectors:'Signals',filings:'Financing'};document.querySelectorAll('#drawer button').forEach(b=>{const m=b.textContent.match(/^Back to (Earnings quality|Methodology|Sectors|Filings)$/);if(m)b.textContent='Back to '+({'Earnings quality':'Signals',Methodology:'Model',Sectors:'Signals',Filings:'Financing'})[m[1]]})}catch(err){}return r};window.openCo=openCo;
(function(){const d=document.getElementById('drawer');if(!d)return;let busy=false;
  new MutationObserver(()=>{if(busy||d.hidden||!CUR||d.querySelector('.evid'))return;busy=true;try{v24strip()}catch(err){}busy=false}).observe(d,{childList:true,subtree:true})})();

function v24model(){if(!document.getElementById('v24score'))return;const V=V24,S=V.sample,M=V.models,live=M.find(m=>m.id==='v31'),base=S.base;
  const lift=live.elev_prec/base;const mx=Math.max(...M.map(m=>m.auc));
  const row=m=>`<tr class="${m.role==='live'?'live':''}"><td>${esc(m.name)}</td><td>${m.auc.toFixed(3)}<span class="barc" style="width:${Math.round((m.auc-.5)/(mx-.5)*70)}px"></span></td><td>${v24pc(m.ap)}</td><td>${v24pc(m.top10)}</td><td>${v24pc(m.elev_prec)}</td><td>${m.auc_old==null?'–':m.auc_old.toFixed(3)}</td></tr>`;
  const order=['v31','v30','v32a','v31s','v2'];
  document.getElementById('v24score').innerHTML=`<span class="v24sub">Model scorecard · corrected labels</span>
<p class="lead2">Tested on <b>${S.company_years}</b> company-years from ${esc(S.years)}, the live model ranks a company that later restated, revised or wrote down above one that did not <b>${v24pc(live.auc)}</b> of the time. Elevated companies had such an event within ${S.window_months} months <b>${v24pc(live.elev_prec)}</b> of the time, <b>${lift.toFixed(1)} times</b> the ${v24pc(base)} base rate.</p>
<div class="kgrid"><div><b>${live.auc.toFixed(3)}</b><span>AUC, live model 3.1. 0.5 is a coin toss</span></div><div><b>${v24pc(live.elev_prec)}</b><span>Elevated band with a later event</span></div><div><b>${v24pc(live.mon_rec)}</b><span>Of all events, share flagged Monitor or above</span></div><div><b>${S.events}</b><span>Events in the test, ${v24pc(base)} of company-years</span></div></div>
<div class="scroll"><table><thead><tr><th>Model</th><th>AUC</th><th>Precision across the list</th><th>Hit rate, top 10%</th><th>Elevated with an event</th><th>AUC, old labels</th></tr></thead><tbody>${order.map(id=>row(M.find(m=>m.id===id))).join('')}</tbody></table></div>
<p class="note">3.0 ranks the very top of the list better: its average precision is ${v24pc(M.find(m=>m.id==='v30').ap)} against ${v24pc(live.ap)}. The labels were corrected after an outside review: revisions are judged against their stated materiality, impairments are dated by when they were filed, and missing history counts as unknown, not as no event. ${esc(V.status)}</p>`;
  const T=V.bytype;document.getElementById('v24type').innerHTML=`<span class="v24sub">Accuracy by outcome</span>
<p class="lead2">The score is strongest on restatements and weakest on impairments, which are more an economic event than a reporting one.</p>
<div class="scroll"><table><thead><tr><th>Outcome within 24 months</th><th>Events</th><th>Live 3.1</th><th>3.0</th><th>2.1, retired</th></tr></thead><tbody>${T.map(t=>`<tr><td>${esc(t.type)}</td><td>${t.events}</td><td><b>${t.v31.toFixed(3)}</b></td><td>${t.v30.toFixed(3)}</td><td>${t.v2.toFixed(3)}</td></tr>`).join('')}</tbody></table></div>`;
  const s=M.find(m=>m.id==='v31s'),a=M.find(m=>m.id==='v32a'),c=V.ci;
  document.getElementById('v24chal').innerHTML=`<span class="v24sub">Challengers</span>
<p class="lead2">Two challengers are scored each month beside the live model and are not published per company.</p>
<div class="scroll"><table><thead><tr><th>Challenger</th><th>AUC</th><th>Against live, 90% range</th><th>Reading</th></tr></thead><tbody>
<tr><td>${esc(s.name)}</td><td>${s.auc.toFixed(3)}</td><td>${c.v31s_auc[0].toFixed(3)} to ${c.v31s_auc[1].toFixed(3)}</td><td style="white-space:normal">Correct but costs accuracy, mostly from separating annual and trailing figures</td></tr>
<tr><td>${esc(a.name)}</td><td>${a.auc.toFixed(3)}</td><td>${c.v32a_auc[0].toFixed(3)} to +${c.v32a_auc[1].toFixed(3)}</td><td style="white-space:normal">Gain within noise</td></tr></tbody></table></div>
<p class="note">Earnings forecast check on ${V.forecast.n} company-years: average miss on next year's return on assets ${v24pc(V.forecast.sloan_mae,2)} for the accrual-aware forecast, ${v24pc(V.forecast.earn_mae,2)} for earnings alone and ${v24pc(V.forecast.naive_mae,2)} for "same as last year".</p>`;
  v24track();
  document.getElementById('v24gov').innerHTML=`<span class="v24sub">Review register</span>
<p class="lead2">An outside CTO review raised 12 findings. Every one is fixed in research or shown on this page. The live scores stay frozen until the corrected model has an independent review. The score ranks reporting risk. It is not a rule for excluding stocks.</p>
<div class="scroll"><table><thead><tr><th>Finding</th><th>Severity</th><th>Status</th><th>Effect</th></tr></thead><tbody>${V.governance.map(g=>`<tr><td style="white-space:normal"><span class="role">${g.id}</span> ${esc(g.finding)}</td><td><span class="sev ${g.severity[0].toLowerCase()}">${g.severity}</span></td><td style="white-space:normal">${esc(g.status)}</td><td style="white-space:normal">${esc(g.effect)}</td></tr>`).join('')}</tbody></table></div>
<p class="note">Source: ${esc(V.source)}, ${esc(fmtDay(V.asOf))}.</p>`}
function v24track(){const box=document.getElementById('v24track');if(!box||typeof S31==='undefined'||!S31)return;const T=V24.track,start=T.start;
  const bands=['Elevated','Monitor','Lower'];const st={};bands.forEach(b=>st[b]={n:0,w:0,names:[]});
  D.forEach(r=>{const x=S31[r.t];if(!x||!x.b||!st[x.b])return;st[x.b].n++;const hit=(r.sec||[]).some(f=>f.filed>start&&(/^NT/.test(f.form)||/\/A$/.test(f.form)));if(hit){st[x.b].w++;st[x.b].names.push(r.t)}});
  const tot=bands.reduce((a,b)=>a+st[b].w,0);
  box.innerHTML=`<span class="v24sub">Track record · out of sample from ${esc(fmtDay(start))}</span>
<p class="lead2">Bands are logged each month and checked against what happens next. Since ${esc(fmtDay(start))} the daily filing scan has found <b>${tot}</b> early warning${tot===1?'':'s'}: late-filing notices or amended reports.</p>
<div class="scroll"><table><thead><tr><th>Band on ${esc(fmtDay(start))}</th><th>Companies</th><th>With an early warning</th><th>Rate</th><th>Which</th></tr></thead><tbody>${bands.map(b=>`<tr><td>${b}</td><td>${st[b].n}</td><td>${st[b].w}</td><td>${st[b].n?v24pc(st[b].w/st[b].n):'–'}</td><td style="white-space:normal">${st[b].names.map(esc).join(', ')||'–'}</td></tr>`).join('')}</tbody></table></div>
<p class="note">${esc(T.note)} Read nothing into the first months: a fair test needs the full ${T.horizon_months}-month window.</p>`}
function v24trim(){document.querySelectorAll('.glance a *').forEach(e=>{if(e.children.length)return;const m=e.textContent.match(/^(.*?:\s*)((?:[A-Z][A-Z.]*,\s*){8,}[A-Z][A-Z.]*)\.?$/);if(!m)return;const L=m[2].split(/,\s*/);e.textContent=m[1]+L.slice(0,6).join(', ')+' and '+(L.length-6)+' more.'})}
const _v24render=render;render=function(){const r=_v24render.apply(this,arguments);try{v24trim();v24model();const g=document.getElementById('m-v3');if(g&&!g.querySelector('.v24old')){const p=document.createElement('p');p.className='note v24old';p.textContent='These back-test figures use the original event labels. The corrected figures are in the model scorecard at the top of this tab.';const h=g.querySelector('h3');(h||g).after(p)}}catch(err){}return r};
