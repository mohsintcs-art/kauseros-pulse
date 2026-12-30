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
    if(q4&&head)head.after(q4);if(q2&&q4)q4.after(q2);if(q1&&q2)q2.after(q1);if(q3&&q1)q1.after(q3);
    qa('.band.guide',ov).forEach(b=>fold(b,{preview:false}));
    const br=q('#brief');if(br){const w=br.parentElement;const h4=[...w.querySelectorAll('h4')].find(x=>/Daily brief/.test(x.textContent));
      const part=[h4,h4&&h4.nextElementSibling&&h4.nextElementSibling.tagName==='P'?h4.nextElementSibling:null,br,q('#wlBox',w)].filter(Boolean);
      const d=el('details','v24tools');d.innerHTML='<summary>Daily brief and your watchlist</summary>';part[0].before(d);part.forEach(c=>d.append(c))}}
  // Signals: fold the reference table and the long M-score table
  if(qual){qa('.band',qual).forEach(b=>{const h=b.querySelector('h3.sech,h2');if(h&&/23 tests in plain English/.test(h.textContent))fold(b)});
    const tg=q('.tgrid',qual);if(tg){const f=el('div','v24fig1');f.id='v24rangeBox';tg.after(f)}}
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
    w.append(el('div','v24m','<div id="v24head"></div><div class="grid2b v24g"><div id="v24c1"></div><div id="v24c2"></div></div><div id="v24c3"></div><div class="grid2b v24g"><div id="v24c4"></div><div id="v24c5"></div></div><div class="grid2b v24g"><div id="v24c6"></div><div id="v24c7"></div></div>'),full)}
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

/* ---- release 2.4 charts: model tab and evidence range, drawn in the page's own chart style ---- */
const V24K={red:'#FF433D',amb:'#FFA028',grn:'#4AF6C3',or:'#FB8B1E',mute:'#ABABAB',line:'#2E2E2E',blue:'#4AA8FF',ink:'#E6E6E6',dim:'#5A5A5A'};
const v24asof=()=>'Back-test run '+fmtDay(V24.asOf)+' on corrected labels';
function v24fig(id,kicker,title,sub,body,src){return`<figure class="chart v24fig"><p class="ctitle">${esc(kicker)}</p><h3>${title}</h3><p class="sub">${esc(sub)}</p><div id="${id}">${body}</div><p class="src">${esc(src)}</p><div class="cmeta" data-for="${id}"></div></figure>`}
function v24svg(w,h,inner,label){return`<svg class="minichart" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(label)}">${inner}</svg>`}
const v24t=(x,y,t,o={})=>`<text x="${x}" y="${y}" fill="${o.c||V24K.mute}" font-size="${o.s||11}" text-anchor="${o.a||'start'}" ${o.w?`font-weight="${o.w}"`:''} font-family="IBM Plex Mono,monospace">${esc(String(t))}</text>`;
const v24SRC='SEC EDGAR XBRL filings, 2017 to 2026. KauserOS back-test, branch cto-remediation, commit 7259568.';

function v24model(){if(!document.getElementById('v24head'))return;const V=V24,S=V.sample,M=V.models,by=id=>M.find(m=>m.id===id),live=by('v31');
  // event rate by band
  const nE=live.elev_n,eE=Math.round(live.elev_prec*nE),nMp=live.mon_n,eMp=Math.round(live.mon_prec*nMp),nM=nMp-nE,eM=eMp-eE,nL=S.company_years-nMp,eL=S.events-eMp;
  const rows=[['Elevated',eE,nE,'R'],['Monitor',eM,nM,'A'],['Lower',eL,nL,'G']].map(([b,e,n,c])=>({b,e,n,c,r:e/n}));
  const mx=Math.max(...rows.map(r=>r.r))*1.15,base=S.events/S.company_years,ratio=rows[0].r/rows[2].r;
  document.getElementById('v24head').innerHTML=`<p class="lead2">Tested on <b>${S.company_years}</b> company-years, Elevated companies went on to restate, revise or write down <b>${ratio.toFixed(1)} times</b> as often as Lower ones. The live model ranks risk better than the one it replaced, AUC <b>${live.auc.toFixed(3)}</b> against <b>${by('v2').auc.toFixed(3)}</b>.</p>
<div class="kgrid"><div><b>${live.auc.toFixed(3)}</b><span>AUC, live model. 0.5 is a coin toss</span></div><div><b>${v24pc(rows[0].r)}</b><span>Elevated with a later event, 24 months</span></div><div><b>${v24pc(live.mon_rec)}</b><span>Of all events, share flagged Monitor or above</span></div><div><b>${S.events}</b><span>Events across ${S.company_years} company-years</span></div></div>`;
  const rateBars=`<div class="bars v24bars"><div class="r sm mute"><span>Band at scoring</span><span>Share with a later event</span><span class="num">Rate</span><span class="num">Events</span></div>`+rows.map(r=>`<div class="r"><span>${r.b}</span><span class="t" style="position:relative"><i class="${r.c}" style="width:${(r.r/mx*100).toFixed(1)}%"></i><u class="v24base" style="left:${(base/mx*100).toFixed(1)}%"></u></span><span class="num">${v24pc(r.r)}</span><span class="num">${r.e}/${r.n}</span></div>`).join('')+`</div><p class="sm mute">The white tick marks the ${v24pc(base)} average across all company-years.</p>`;
  document.getElementById('v24c1').innerHTML=v24fig('v24rate','Event rate by band',`Elevated companies had a later event ${v24pc(rows[0].r)} of the time, against ${v24pc(rows[2].r)} for Lower`,'Share of company-years in each band that restated, revised prior-year profit or wrote down assets within 24 months of scoring.',rateBars,v24SRC);
  // AUC by model
  const order=['v31','v32a','v30','v31s','v2'],lo=.5,hi=.75;
  const aucBars=`<div class="bars v24bars"><div class="r sm mute"><span>Model</span><span>AUC, from 0.5 (coin toss)</span><span class="num">AUC</span><span class="num">Top 10%</span></div>`+order.map(id=>{const m=by(id);return`<div class="r"><span>${esc(m.name.replace(', all correctness fixes',''))}</span><span class="t"><i style="width:${((m.auc-lo)/(hi-lo)*100).toFixed(1)}%;background:${id==='v31'?V24K.or:id==='v2'?V24K.dim:'#8C8C8C'}"></i></span><span class="num">${m.auc.toFixed(3)}</span><span class="num">${v24pc(m.top10,0)}</span></div>`}).join('')+`</div>`;
  document.getElementById('v24c2').innerHTML=v24fig('v24auc','Accuracy by model',`The live model scores ${live.auc.toFixed(3)}. 3.2A edges it at ${by('v32a').auc.toFixed(3)}, within noise`,'AUC is the chance a company that later had an event ranks above one that did not. Top 10% is the event rate among the highest-scored tenth.',aucBars,v24SRC);
  // AUC by year
  const yrs=Object.keys(live.years),W=1100,H=300,m={l:44,r:112,t:14,b:28},xs=i=>m.l+i*(W-m.l-m.r)/(yrs.length-1),ys=v=>m.t+(1-(v-.4)/(.9-.4))*(H-m.t-m.b);
  let g='';[.4,.5,.6,.7,.8,.9].forEach(v=>{g+=`<line x1="${m.l}" x2="${W-m.r}" y1="${ys(v)}" y2="${ys(v)}" stroke="${v===.5?'#8C8C8C':V24K.line}" ${v===.5?'stroke-dasharray="4 4"':''}/>`+v24t(m.l-6,ys(v)+4,v.toFixed(1),{a:'end'})});
  g+=v24t(W-m.r+4,ys(.5)+4,'coin toss',{s:10});
  yrs.forEach((y,i)=>g+=v24t(xs(i),H-8,y,{a:'middle'}));
  const ends=[];[['v2',V24K.dim,'2.1'],['v30',V24K.blue,'3.0'],['v31',V24K.or,'3.1 live']].forEach(([id,c,lab])=>{const ys2=yrs.map(y=>by(id).years[y]);
    g+=`<polyline fill="none" stroke="${c}" stroke-width="${id==='v31'?2.5:1.6}" points="${ys2.map((v,i)=>xs(i)+','+ys(v)).join(' ')}"/>`+ys2.map((v,i)=>`<circle cx="${xs(i)}" cy="${ys(v)}" r="${id==='v31'?3.5:2.5}" fill="${c}"><title>${lab} ${yrs[i]}: ${v.toFixed(3)}</title></circle>`).join('');ends.push({y:ys(ys2[ys2.length-1]),lab:lab+' '+ys2[ys2.length-1].toFixed(2),c})});
  ends.sort((a,b)=>a.y-b.y);for(let i=1;i<ends.length;i++)if(ends[i].y-ends[i-1].y<14)ends[i].y=ends[i-1].y+14;ends.forEach(e=>g+=v24t(W-m.r+6,e.y+4,e.lab,{c:e.c,w:600}));
  const beat=yrs.filter(y=>live.years[y]>by('v2').years[y]).length,low=yrs.reduce((a,y)=>live.years[y]<live.years[a]?y:a,yrs[0]);
  document.getElementById('v24c3').innerHTML=v24fig('v24year','Accuracy by scoring year',`3.1 beat the retired model in ${beat} of ${yrs.length} scoring years. Its weak year was ${low}, at ${live.years[low].toFixed(2)}`,'AUC for companies scored each 1 December, judged on events in the following 24 months.',v24svg(W,H,g,'AUC by scoring year for models 2.1, 3.0 and 3.1'),v24SRC);
  // accuracy by outcome: dot plot
  const T=V.bytype,W2=560,rh=46,H2=40+T.length*rh,xl=.5,xh=.85,px=v=>170+(v-xl)/(xh-xl)*(W2-190);let d='';
  [.5,.6,.7,.8].forEach(v=>{d+=`<line x1="${px(v)}" x2="${px(v)}" y1="18" y2="${H2-20}" stroke="${v===.5?'#8C8C8C':V24K.line}" ${v===.5?'stroke-dasharray="4 4"':''}/>`+v24t(px(v),H2-6,v.toFixed(1),{a:'middle'})});
  T.forEach((t,i)=>{const y=34+i*rh,lab=t.type.split(',')[0].replace('Prior-year net income revised','Profit revised').replace('Impairment over 5% of assets','Impairment');
    d+=v24t(0,y+4,lab,{c:V24K.ink,s:12})+v24t(0,y+18,t.events+' events',{s:10});
    const vs=[t.v2,t.v30,t.v31];d+=`<line x1="${px(Math.min(...vs))}" x2="${px(Math.max(...vs))}" y1="${y}" y2="${y}" stroke="${V24K.dim}" stroke-width="2"/>`;
    [['v2',V24K.dim],['v30',V24K.blue],['v31',V24K.or]].forEach(([k,c])=>d+=`<circle cx="${px(t[k])}" cy="${y}" r="${k==='v31'?6:4.5}" fill="${c}"><title>${k} ${t[k].toFixed(3)}</title></circle>`);
    d+=v24t(px(t.v31),y-10,t.v31.toFixed(2),{c:V24K.or,a:'middle',w:600})});
  const best=T.reduce((a,b)=>b.v31>a.v31?b:a),worst=T.reduce((a,b)=>b.v31<a.v31?b:a);
  document.getElementById('v24c4').innerHTML=v24fig('v24type','Accuracy by outcome',`Strongest on ${best.type.split(',')[0].toLowerCase()}s (${best.v31.toFixed(2)}), weakest on ${worst.type.split(' ')[0].toLowerCase()}s (${worst.v31.toFixed(2)})`,'AUC for each kind of event. Orange is the live model, blue 3.0, grey the retired 2.1.',`<div class="legend sm"><span><i style="background:${V24K.or}"></i>3.1 live</span><span><i style="background:${V24K.blue}"></i>3.0</span><span><i style="background:${V24K.dim}"></i>2.1</span></div>`+v24svg(W2,H2,d,'AUC by outcome type for three models'),v24SRC);
  // challengers: forest plot of AUC change against live
  const c=V.ci,F=[['Caps set point in time',by('v31p').auc-live.auc,c.v31p_auc],['3.1.1, all correctness fixes',by('v31s').auc-live.auc,c.v31s_auc],['3.2A challenger',by('v32a').auc-live.auc,c.v32a_auc]];
  const W3=560,H3=40+F.length*44,fl=-.04,fh=.02,fx=v=>200+(v-fl)/(fh-fl)*(W3-220);let f='';
  [-.04,-.02,0,.02].forEach(v=>{f+=`<line x1="${fx(v)}" x2="${fx(v)}" y1="14" y2="${H3-22}" stroke="${v===0?'#8C8C8C':V24K.line}" ${v===0?'stroke-dasharray="4 4"':''}/>`+v24t(fx(v),H3-6,(v>0?'+':'')+v.toFixed(2),{a:'middle'})});
  F.forEach(([lab,pt,[a,b]],i)=>{const y=32+i*44,col=b<0?V24K.red:a>0?V24K.grn:V24K.mute;f+=v24t(0,y+4,lab,{c:V24K.ink,s:12})+`<line x1="${fx(a)}" x2="${fx(b)}" y1="${y}" y2="${y}" stroke="${col}" stroke-width="3"/><circle cx="${fx(pt)}" cy="${y}" r="5" fill="${col}"/>`+v24t(fx(pt),y-10,(pt>=0?'+':'')+pt.toFixed(3),{a:'middle',c:col})});
  document.getElementById('v24c5').innerHTML=v24fig('v24chal','Challengers against the live model','Only the full set of correctness fixes moves accuracy clearly, and it lowers it','Change in AUC against live 3.1, with the 90% range from a company-clustered bootstrap. A range that crosses zero is noise. Challengers are scored monthly and not published per company.',v24svg(W3,H3,f,'Change in AUC for each challenger against the live model'),v24SRC);
  v24track();v24gov();
  Object.assign(CM,{
    v24rate:['Event rate by band','Do companies in higher bands go on to have more accounting events?','% of company-years with an event within 24 months',()=>`${S.company_years} company-years, ${S.events} events`,v24SRC,v24asof,'Events come from XBRL tags, not a reading of every filing. Unknown histories are left out.'],
    v24auc:['Accuracy by model','How well does each model rank companies that later had an event?','AUC, 0.5 to 1; top-decile event rate',()=>`${S.company_years} company-years`,v24SRC,v24asof,'The universe was chosen in 2026, so the back-test carries survivorship.'],
    v24year:['Accuracy by scoring year','Is the edge stable from year to year?','AUC per 1 December scoring date',()=>`8 scoring dates, ${S.company_years} company-years`,v24SRC,v24asof,'About 85 companies a year, so one year moves on a few events.'],
    v24type:['Accuracy by outcome','Which kinds of event does the score catch?','AUC per outcome type',()=>T.map(t=>t.events).reduce((a,b)=>a+b,0)+' events by type',v24SRC,v24asof,'A company-year can carry more than one kind of event.'],
    v24chal:['Challengers against the live model','Do the corrections or the 3.2A variant beat the live model?','Change in AUC, 90% bootstrap range',()=>'3 challengers',v24SRC,v24asof,'Ranges are clustered by company. Ranking accuracy is not the only test of a correction.']})}
function v24track(){const box=document.getElementById('v24c6');if(!box)return;
  if(window.TRK===undefined){window.TRK=null;getJ('data/track.json').then(t=>{window.TRK=t;v24track()}).catch(()=>{window.TRK=false;v24track()});return}
  if(window.TRK===null)return;if(!TRK&&(typeof S31==='undefined'||!S31))return;
  const T=V24.track,start=TRK?TRK.start:T.start;
  const bands=[['Elevated','R'],['Monitor','A'],['Lower','G']];const st={};bands.forEach(([b])=>st[b]={n:0,w:0,names:[]});
  if(TRK){const wt=new Set((TRK.warnings||[]).filter(f=>f.filed>start).map(f=>f.t));Object.entries(TRK.bands||{}).forEach(([t,b])=>{if(!st[b])return;st[b].n++;if(wt.has(t)){st[b].w++;st[b].names.push(t)}})}
  else D.forEach(r=>{const x=S31[r.t];if(!x||!x.b||!st[x.b])return;st[x.b].n++;if((r.sec||[]).some(f=>f.filed>start&&(/^NT/.test(f.form)||/\/A$/.test(f.form)))){st[x.b].w++;st[x.b].names.push(r.t)}});
  const tot=bands.reduce((a,[b])=>a+st[b].w,0),mx=Math.max(...bands.map(([b])=>st[b].n));
  const bars=`<div class="bars v24bars"><div class="r sm mute"><span>Band on ${esc(fmtDay(start))}</span><span>Companies, with early warnings in white</span><span class="num">Count</span><span class="num">Warned</span></div>`+bands.map(([b,c])=>`<div class="r"><span>${b}</span><span class="t"><i class="${c}" style="width:${(st[b].n/mx*100).toFixed(1)}%;position:relative">${st[b].w?`<b class="v24warn" style="width:${(st[b].w/st[b].n*100).toFixed(1)}%"></b>`:''}</i></span><span class="num">${st[b].n}</span><span class="num">${st[b].w}</span></div>`).join('')+`</div>${tot?`<p class="sm mute">Warned: ${bands.map(([b])=>st[b].names.join(', ')).filter(Boolean).join('; ')}.</p>`:''}`;
  box.innerHTML=v24fig('v24track','Track record, out of sample',tot?`${tot} early warning${tot>1?'s':''} since ${esc(fmtDay(start))}`:`No early warnings yet since ${esc(fmtDay(start))}. A fair read needs ${T.horizon_months} months`,'Each month\'s bands are logged and checked against what happens next. Early warnings are late-filing notices and amended reports from the daily filing scan.',bars,'SEC EDGAR daily filing scan. KauserOS bands from 1 Dec 2026.');
  CM.v24track=['Track record, out of sample','Do the bands called today see more trouble later?','Companies per band; late-filing notices and amended reports since the snapshot',()=>`${bands.reduce((a,[b])=>a+st[b].n,0)} companies banded on ${fmtDay(start)}`,'SEC EDGAR submissions API, daily',()=>'Filing scan through '+((window.TRK&&TRK.asOf)||secThrough||'the last run'),'Early warnings are not the labelled outcomes; those need the full window.']}
function v24gov(){const box=document.getElementById('v24c7');if(!box)return;const G=V24.governance;
  const kind=g=>/^Fixed/.test(g.status)?'fixed':/^Shadow/.test(g.status)?'shadow':'shown',col={fixed:V24K.grn,shadow:V24K.amb,shown:V24K.blue},sev={Critical:V24K.red,High:V24K.amb,Medium:V24K.mute};
  const n=k=>G.filter(g=>kind(g)===k).length;
  const tiles=`<div class="v24tiles">${G.map(g=>`<div class="v24tile" style="border-top-color:${sev[g.severity]}" title="${esc(g.finding+'. '+g.status+'. '+g.effect)}"><span class="id">${g.id}</span><span class="st" style="color:${col[kind(g)]}">${kind(g)==='fixed'?'Fixed':kind(g)==='shadow'?'Shadow fix':'On page'}</span><span class="f">${esc(g.finding)}</span></div>`).join('')}</div>
<div class="legend sm"><span><i style="background:${V24K.red}"></i>Critical</span><span><i style="background:${V24K.amb}"></i>High</span><span><i style="background:${V24K.mute}"></i>Medium, by top edge</span></div>
<details class="v24tools"><summary>Status and effect of each finding</summary><div class="scroll"><table class="v24gt"><thead><tr><th>Finding</th><th>Status</th><th>Effect</th></tr></thead><tbody>${G.map(g=>`<tr><td><span class="role">${g.id}</span> ${esc(g.finding)}</td><td>${esc(g.status)}</td><td>${esc(g.effect)}</td></tr>`).join('')}</tbody></table></div></details>`;
  box.innerHTML=v24fig('v24gov','Review register',`12 review findings: ${n('fixed')} fixed, ${n('shadow')} as shadow fixes, ${n('shown')} shown on this page`,'An outside CTO review of model 3.1. The live scores stay frozen until the corrected model has an independent review. The score ranks reporting risk. It is not a rule for excluding stocks.',tiles,V24.source);
  CM.v24gov=['Review register','What did the outside review find, and where does each finding stand?','Findings by severity and status',()=>'12 findings','CTO review of model 3.1; '+V24.source,()=>fmtDay(V24.asOf),'Shadow fixes run beside the live model and do not change published scores.']}
function v24range(){const box=document.getElementById('v24rangeBox');if(!box||typeof S31==='undefined'||!S31||!S31M)return;
  const rs=D.map(r=>({t:r.t,e:v24evidence(r.t)})).filter(x=>x.e&&x.e.sc!=null);const flip=rs.filter(x=>x.e.blo!==x.e.bhi).sort((a,b)=>b.e.sc-a.e.sc);
  const show=flip.slice(0,25),W=760,rh=22,m={l:92,r:60,t:22,b:26},H=m.t+m.b+show.length*rh,px=v=>m.l+Math.min(v,70)/70*(W-m.l-m.r);let g='';
  [0,15,24,40,60].forEach(v=>{const band=v===15||v===24;g+=`<line x1="${px(v)}" x2="${px(v)}" y1="${m.t-6}" y2="${H-m.b}" stroke="${v===24?V24K.red:v===15?V24K.amb:V24K.line}" ${band?'stroke-dasharray="4 4"':''}/>`+v24t(px(v),H-8,v,{a:'middle'})});
  show.forEach((x,i)=>{const y=m.t+i*rh+8,e=x.e,c=e.sc>=LE?V24K.red:e.sc>=LM?V24K.amb:V24K.grn;
    g+=v24t(0,y+4,x.t,{c:V24K.ink,w:600})+v24t(56,y+4,e.sc.toFixed(0),{})+`<line x1="${px(e.lo)}" x2="${px(e.hi)}" y1="${y}" y2="${y}" stroke="${V24K.dim}" stroke-width="5" stroke-linecap="round"><title>${x.t}: ${e.lo.toFixed(1)} to ${e.hi.toFixed(1)}</title></line><circle cx="${px(e.sc)}" cy="${y}" r="5" fill="${c}"/>`+v24t(W-m.r+6,y+4,`${e.run}/${e.n}`,{})});
  g+=v24t(W-m.r+6,m.t-8,'tests',{s:10})+v24t(px(15)+3,m.t-10,'Monitor 15',{c:V24K.amb,s:10})+v24t(px(24)+3,m.t-10,'Elevated 24',{c:V24K.red,s:10});
  box.innerHTML=`<figure class="chart v24fig" style="margin-top:24px">${''}<p class="ctitle">Evidence range</p><h3>${flip.length} of ${rs.length} scored companies could change band once their missing tests are known</h3><p class="sub">The grey line runs from the score with every missing test passed to the score with every one failed. The dot is the published score. Dashed lines are the band lines. ${show.length<flip.length?`Highest ${show.length} scores shown.`:''}</p><div id="v24range">${v24svg(W,H,g,'Score range for companies whose band depends on missing tests')}</div><p class="src">SEC EDGAR XBRL. KauserOS model 3.1, scores ${esc(fmtDay(S31M.asOf))}.</p><div class="cmeta" data-for="v24range"></div></figure>`;
  CM.v24range=['Evidence range','How far could missing evidence move each score?','Score 0 to 100, axis cut at 70',()=>`${flip.length} of ${rs.length} scored companies`,'SEC EDGAR XBRL',()=>fmtDay(S31M.asOf),'The published band uses the universe average for a missing test. The range is a bound, not a forecast.']}

function v24trim(){document.querySelectorAll('.glance a *').forEach(e=>{if(e.children.length)return;const m=e.textContent.match(/^(.*?:\s*)((?:[A-Z][A-Z.]*,\s*){8,}[A-Z][A-Z.]*)\.?$/);if(!m)return;const L=m[2].split(/,\s*/);e.textContent=m[1]+L.slice(0,6).join(', ')+' and '+(L.length-6)+' more.'})}
const _v24render=render;render=function(){const r=_v24render.apply(this,arguments);try{v24trim();v24model();v24range();if(typeof chartMeta==='function')chartMeta();const g=document.getElementById('m-v3');if(g&&!g.querySelector('.v24old')){const p=document.createElement('p');p.className='note v24old';p.textContent='These back-test figures use the original event labels. The corrected figures are in the model scorecard at the top of this tab.';const h=g.querySelector('h3');(h||g).after(p)}}catch(err){}return r};
