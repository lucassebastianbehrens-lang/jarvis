"use strict";
/* ---------- Automaton-Schwarm: Agenten mit eigener Wallet, EKG, Live-Feed, Notaus ---------- */
function ekg(puls,tot){const v=(puls||[]).slice(-24);if(v.length<2)v.unshift(v[0]||0);
  const max=Math.max(...v,1),w=120,h=28,step=w/(v.length-1);
  // Herzschlag-Zacken auf der Wallet-Linie; tot = Nulllinie
  const pts=tot?`0,${h-2} ${w},${h-2}`:v.map((x,i)=>{const y=h-3-(x/max)*(h-8);return i%4===2?`${i*step-3},${y} ${i*step-1},${y-6} ${i*step+1},${y+4} ${i*step+3},${y}`:`${i*step},${y}`}).join(" ");
  return `<svg class="ekg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" aria-hidden="true"><polyline fill="none" stroke="${tot?"#666":"#ff2e3a"}" stroke-width="1.6" points="${pts}"/></svg>`}
function renderSchwarm(){const el=$("#schwarm");if(!el)return;const S=D.schwarm;
  if(!S){el.innerHTML="";return}
  const st=S.statistik||{},ag=(S.agenten||[]).slice().sort((a,b)=>(a.status==="lebt"?0:1)-(b.status==="lebt"?0:1)||b.wallet-a.wallet);
  const phase={idee:"💡 sucht Idee",bauen:"🏗️ baut Shop",verkaufen:"🛒 verkauft"};
  el.innerHTML=`<div class="panel"><div class="row" style="justify-content:space-between"><h3>🧬 Automaton-Schwarm</h3><span class="chip">${S.pausiert?"⏸️ pausiert":`${st.lebend||0} leben · ${st.tot||0} tot`}</span></div>
   <div class="row" style="gap:14px;flex-wrap:wrap;margin:6px 0">
     <div><span class="muted small">Wallets</span><div class="big">${eur(st.wallets)}</div></div>
     <div><span class="muted small">Einnahmen</span><div><b>+${eur(st.einnahmen)}</b></div></div>
     <div><span class="muted small">Verbrauch</span><div><b>−${eur(st.verbrauch)}</b></div></div>
     <div><span class="muted small">Gewinn</span><div><b>${eur(st.gewinn)}</b></div></div>
     <div><span class="muted small">Shops</span><div><b>${st.shops||0}</b></div></div></div>
   <table>${ag.slice(0,10).map(a=>`<tr><td>${a.status==="lebt"?"🟢":"💀"} <b>${esc(a.name)}</b> <span class="muted small">${esc(a.id)}${a.eltern?` · Kind von ${esc(a.eltern)}`:""}</span><br>
     <span class="small">${a.status==="lebt"?esc(phase[a.phase]||a.phase):"Prozess beendet"}${a.idee?` · ${esc(a.idee.titel)}`:""}</span>
     ${a.shop?`<br><a class="small" href="${esc(a.shop.url)}" target="_blank" rel="noopener">🌐 ${esc(a.shop.name)}${a.shop.frei?"":" (Vorschau)"}</a>`:""}
     ${a.ledger?.[0]?`<br><span class="muted small mono">${esc(a.ledger[0].ep)} ${eur(a.ledger[0].eur)}</span>`:""}</td>
     <td class="r">${ekg(a.puls,a.status!=="lebt")}<br><b>${eur(a.wallet)}</b><br><span class="muted small">+${eur(a.einnahmen)} / −${eur(a.verbrauch)}</span></td></tr>`).join("")}</table>
   <h3 style="margin-top:12px">Live-Aktivität</h3>
   <div id="sFeed">${(S.feed||[]).slice(0,8).map(f=>`<p class="small"><b>${esc(f.a)}</b> ${esc(f.text)} <span class="muted">${ago(f.t)}</span></p>`).join("")||`<p class="muted small">Noch nichts – der erste Agent startet beim nächsten Lauf.</p>`}</div>
   <div class="row" style="margin-top:10px"><button class="btn" data-schwarm="neu">⚡ Neuer Agent</button>
     ${S.pausiert?`<button class="btn" data-schwarm="weiter">▶️ Weiter</button>`:`<button class="btn" data-schwarm="stopp">⏸️ Notaus</button>`}</div>
   ${S.paypal?"":`<p class="small muted">⚠️ PayPal noch nicht verbunden – Einnahmen werden erst gezählt, wenn die Schlüssel drin sind (Anleitung: docs/AUTOMATON.md).</p>`}
   <p class="muted small">Wallets sind reine Rechnung – kein echtes Geld wird bewegt. Shops bleiben Vorschau, bis du den Verkauf freischaltest.</p></div>`;
  $$("[data-schwarm]").forEach(b=>b.onclick=async()=>{const a=b.dataset.schwarm;
    try{await gh("/actions/workflows/schwarm.yml/dispatches",{ref:"main",inputs:{aktion:a}});
      toast({neu:"⚡ Neuer Agent startet gleich.",stopp:"⏸️ Notaus – alle Agenten pausieren.",weiter:"▶️ Schwarm läuft weiter."}[a])}
    catch(e){toast("Ging nicht: "+e.message)}})}
