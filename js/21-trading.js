"use strict";
/* ---------- Trading ---------- */
function spark(eq){if(!eq||eq.length<2)return"";const v=eq.map(e=>e[1]),mn=Math.min(...v),mx=Math.max(...v),w=600,h=90,
  p=v.map((y,i)=>`${(i/(v.length-1)*w).toFixed(1)},${(h-((y-mn)/((mx-mn)||1))*(h-8)-4).toFixed(1)}`).join(" ");
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:90px;margin-top:10px" role="img" aria-label="Kontoverlauf"><polyline points="${p}" fill="none" stroke="var(--red)" stroke-width="2.5"/></svg>`}
const RFARB={"Sniper":"#2ecc71","Runner":"#ff9f1c","Grad Watch":"#f1c40f","Momentum":"#9b59b6","Dip Buyer":"#3498db","Trending":"#e74c3c"};
function royaleChart(R){const eq=R.equity||[],names=Object.keys(R.bots||{});if(eq.length<2)return"";
  const all=eq.flatMap(e=>e.slice(1)),mx=Math.max(...all,1),w=600,h=110,x=i=>(i/(eq.length-1)*w).toFixed(1),y=v=>(h-v/mx*(h-8)-4).toFixed(1);
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:110px;margin-top:8px" role="img" aria-label="Verlauf der 6 Bots">${names.map((n,j)=>
    `<polyline points="${eq.map((e,i)=>x(i)+","+y(e[j+1])).join(" ")}" fill="none" stroke="${RFARB[n]||"#aaa"}" stroke-width="2"/>`).join("")}</svg>`}
function renderRoyale(){const R=D.royale;if(!R||!R.bots){return R&&R.history&&R.history.length?`<div class="panel"><h3>🎰 Royale</h3><p class="muted small">Nächstes Royale startet um 9:00.</p></div>`:""}
  const rows=Object.entries(R.bots).sort((a,b)=>(b[1].alive-a[1].alive)||(b[1].value-a[1].value)),diff=(R.value||0)-(R.start||300),
    next=[10,11,12,13,14].find(h=>!(R.cuts||[]).some(c=>c.hour===h)),st=R.phase==="läuft"?`${rows.filter(r=>r[1].alive).length} übrig · ${next?"nächster Rauswurf "+next+":00":"Ende 18:30"}`:R.phase==="vorbei"?`vorbei · Sieger ${esc(R.winner||"")}`:"wartet auf 9:00";
  return `<div class="panel" id="royale"><h3>🎰 Royale · 6 Bots × 50 € (${esc(R.day||"")})</h3><div class="big">${eur(R.value)}</div>
   <span class="${diff>=0?"pos":"neg"}">${diff>=0?"+":""}${eur(diff)} seit 9:00</span> <span class="muted small">· ${st}${R.updated?" · "+ago(R.updated):""}</span>
   ${royaleChart(R)}<table>${rows.map(([n,b],i)=>`<tr style="${b.alive?"":"opacity:.45"}"><td><b style="color:${RFARB[n]||"inherit"}">●</b> ${esc(n)}${n===R.leader&&b.alive?" 👑":""}<div class="muted small">${b.alive?esc(b.info):"raus um "+b.out?.hour+":00 → "+esc(b.out?.to||"")}</div></td><td class="r">${b.alive?eur(b.value):eur(b.out?.value)}</td><td class="r muted small">${Object.keys(b.open||{}).length} offen</td></tr>`).join("")}</table>
   ${(R.log||[]).length?`<h3 style="margin-top:12px">Royale-Log</h3><table>${R.log.slice(0,6).map(l=>`<tr><td>${esc(l.bot)} · ${esc(l.kind)} ${l.kind==="Rausgeflogen"?"":esc(l.sym)}<div class="muted small">${esc(l.note)}</div></td><td class="r ${l.pnl>0?"pos":l.pnl<0?"neg":""}">${l.pnl!=null?(l.pnl>=0?"+":"")+eur(l.pnl):eur(l.eur)}</td><td class="r muted small">${ago(l.t)}</td></tr>`).join("")}</table>`:""}
   ${(R.history||[]).length?`<p class="muted small">Letzte Royales: ${R.history.slice(0,5).map(x=>`${esc(x.day.slice(5))} ${esc(x.winner)} ${eur(x.value)}`).join(" · ")}</p>`:""}</div>`}
function renderTrading(){
  const P=D.paper,A=D.agents;let h=renderRoyale();
  if(P){const g=P.gate||{},n=g.need||{wr:80,value:3500,trades:100},diff=P.value-P.start,open=Object.entries(P.open||{});
    h+=`<div class="panel"><h3>Trader Toni · Krypto (Kraken)</h3><div class="big">${eur(P.value)}</div>
     <span class="${diff>=0?"pos":"neg"}">${diff>=0?"+":""}${eur(diff)} seit Start</span> <span class="muted small">· aktualisiert ${ago(P.updated)}</span>
     ${spark(P.equity)}<p class="small muted">${esc(P.strategy)}</p>
     <h3 style="margin-top:14px">Weg zum Echtgeld</h3><div class="gate">
      <div><div class="row" style="justify-content:space-between"><span>Gewinn-Trades</span><span>${(g.wr||0).toFixed(0)} % von ${n.wr} %</span></div><div class="bar"><i style="width:${Math.min(100,(g.wr||0)/n.wr*100)}%"></i></div></div>
      <div><div class="row" style="justify-content:space-between"><span>Kontostand</span><span>${eur(P.value)} von ${eur(n.value)}</span></div><div class="bar"><i style="width:${Math.min(100,(P.value-P.start)/(n.value-P.start)*100)}%"></i></div></div>
      <div><div class="row" style="justify-content:space-between"><span>Trades</span><span>${g.trades||0} von ${n.trades}</span></div><div class="bar"><i style="width:${Math.min(100,(g.trades||0)/n.trades*100)}%"></i></div></div></div>
     <h3 style="margin-top:16px">Offen (${open.length})</h3>${open.length?`<table>${open.map(([k,o])=>`<tr><td>${esc(k)}</td><td class="r">${eur(o.cost)}</td><td class="r muted">${ago(o.t)}</td></tr>`).join("")}</table>`:`<p class="muted small">Toni wartet auf einen Kursrutsch zum Einsteigen.</p>`}
     ${(P.closed||[]).length?`<h3 style="margin-top:16px">Letzte Trades</h3><table>${P.closed.slice(-8).reverse().map(c=>`<tr><td>${esc(c.pair)}</td><td class="r ${c.pnl>=0?"pos":"neg"}">${c.pnl>=0?"+":""}${eur(c.pnl)}</td><td class="r muted">${esc(c.why)}</td></tr>`).join("")}</table>`:""}</div>`}
  if(A){const val=(A.equity?.at(-1)||[0,A.cash])[1],diff=val-A.start,cl=A.closed||[],wins=cl.filter(c=>c.pnl>0).length;
    h+=`<div class="panel"><h3>Meme-Makler Max · Solana-Memecoins</h3><div class="big">${eur(val)}</div>
     <span class="${diff>=0?"pos":"neg"}">${diff>=0?"+":""}${eur(diff)} seit Start</span> <span class="muted small">· ${cl.length} Trades, ${cl.length?Math.round(wins/cl.length*100):0} % Gewinner</span>
     ${spark(A.equity)}<table>${(A.activity||[]).slice(0,8).map(a=>`<tr><td>${esc(a.kind)} ${esc(a.sym)}</td><td class="r ${a.pnl>0?"pos":a.pnl<0?"neg":""}">${a.pnl!=null?(a.pnl>=0?"+":"")+eur(a.pnl):eur(a.eur)}</td><td class="r muted">${ago(a.t)}</td></tr>`).join("")}</table></div>`}
  h+=`<p class="muted small">Alle Bots handeln nur mit Spielgeld. Echtes Geld erst nach deinem ausdrücklichen Ja (≥ 80 % Gewinn-Trades und ≥ 3.500 €).</p>`;
  $("#trading").innerHTML=h;
}
