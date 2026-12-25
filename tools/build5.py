# fifth set: guardrails everywhere + an embed mode (?embed) that shows only the Live Conversation,
# used by the standalone Live Conversation demo (live-conversation-relay-signspeak).
import re
s=open('index.html').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:90],s.count(old)); s=s.replace(old,new)
guard=open('src/guard.js').read()

# ---- CSS: guard note + embed look (tablet casing with rubber corners, like the 3D model) ----
rep('''@media (prefers-reduced-motion: reduce){ .bars.live i''','''.gnote{position:fixed;left:50%;top:18px;transform:translateX(-50%);z-index:9000;max-width:min(560px,calc(100% - 32px));padding:12px 18px;border-radius:14px;background:#fff8e6;border:1px solid #f0d9a0;color:#5c4400;font:500 15px/1.4 var(--font);box-shadow:0 10px 30px rgba(0,0,0,.18);text-align:center}
.gnote[hidden]{display:none}
html.embed,body.embed{background:transparent!important}
body.embed .bar,body.embed #fb,body.embed #intro,body.embed #story{display:none!important}
body.embed .stage-area{padding:0}
body.embed .device{position:relative;padding:clamp(10px,2vw,20px);border-radius:clamp(24px,4.4vw,44px);background:linear-gradient(155deg,#c2c3be 0%,#a3a49f 40%,#8e8f8a 100%);box-shadow:0 22px 50px rgba(2,29,46,.28),inset 0 1px 0 rgba(255,255,255,.55),inset 0 -2px 0 rgba(0,0,0,.18)}
body.embed .stage-box{border:clamp(5px,1vw,10px) solid #0c0c0d;border-radius:clamp(14px,2.4vw,24px)}
body.embed .bump{position:absolute;width:clamp(52px,11vw,112px);height:clamp(52px,11vw,112px);--bw:clamp(11px,2.2vw,22px);--br:clamp(26px,5.2vw,52px);--bo:clamp(-7px,-.7vw,-3px);border:0 solid #1e1f21;pointer-events:none;background:none;filter:drop-shadow(0 2px 3px rgba(0,0,0,.3))}
body.embed .bump.tl{left:var(--bo);top:var(--bo);border-top-width:var(--bw);border-left-width:var(--bw);border-top-left-radius:var(--br)}
body.embed .bump.tr{right:var(--bo);top:var(--bo);border-top-width:var(--bw);border-right-width:var(--bw);border-top-right-radius:var(--br)}
body.embed .bump.bl{left:var(--bo);bottom:var(--bo);border-bottom-width:var(--bw);border-left-width:var(--bw);border-bottom-left-radius:var(--br)}
body.embed .bump.br{right:var(--bo);bottom:var(--bo);border-bottom-width:var(--bw);border-right-width:var(--bw);border-bottom-right-radius:var(--br)}
body.embed #acol [data-a="go-home"]{visibility:hidden}
@media (prefers-reduced-motion: reduce){ .bars.live i''')
rep('<div id="app">','<script>window.RELAY_EMBED=/[?&]embed\\b/.test(location.search); if(window.RELAY_EMBED) document.documentElement.classList.add(\'embed\');</script>\n<div class="gnote" id="gnote" role="status" aria-live="polite" hidden></div>\n<div id="app">')

# ---- guardrails (src/guard.js) inside the app script ----
rep("let S;", guard+"""
function guardNote(t){ const n=$('#gnote'); n.textContent=t; n.hidden=false; clearTimeout(guardNote.t); guardNote.t=setTimeout(()=>{ n.hidden=true; },7000); }
let S;""")
rep("""  const d=$('#draft'); const text=d.value.trim(); if(!text||S.signing) return;""",
"""  const d=$('#draft'); const text=d.value.trim(); if(!text||S.signing) return;
  { const g=Guard.check(text); if(!g.ok){ guardNote(g.note); return; } }""")
rep("""  const inp=$('#vInput'), text=inp.value.trim(); if(!text) return;""",
"""  const inp=$('#vInput'), text=inp.value.trim(); if(!text) return;
  { const g=Guard.check(text); if(!g.ok){ guardNote(g.note); inp.value=''; PV.base=''; PV.final=''; PV.partial=''; return; } }""")

# ---- embed: the patient doesn't answer on the provider side; provider lines go to the page's "What your patient sees" ----
rep("""function tick(){
  if(S.busy""","""function tick(){
  if(window.RELAY_EMBED&&(S.view==='provider'||S.step>=3)) return;
  if(S.busy""")
rep("""  m.asl=asl; m.pending=false; sprNeed(asl); render(); pvAutoPlay();
}""","""  m.asl=asl; m.pending=false; sprNeed(asl); render(); pvAutoPlay();
}
function embedMirror(m){
  const send=url=>{ try{ parent.postMessage({type:'relay-avatar',text:m.text,url:url?new URL(url,location.href).href:null},'*'); }catch(e){} };
  m.signed=true;
  if(SS.on||ssReady(m.text)) ssGenerate(m.text).then(send).catch(()=>send(null)); else send(null); }""")
rep("""  const m=commit({from:'doctor',kind:spoke?'spoken':'typed',text,live:true,pending:true}); const gen=S.gen;""",
"""  const m=commit({from:'doctor',kind:spoke?'spoken':'typed',text,live:true,pending:true}); const gen=S.gen;
  if(window.RELAY_EMBED) embedMirror(m);""")

rep("const demo=S.live&&S.live.who==='doctor'&&S.view==='provider'","const demo=S.live&&S.live.who==='doctor'&&S.view==='provider'&&!window.RELAY_EMBED")
# fit leaves room for the casing in embed mode
rep("const aw=area.clientWidth-24, ah=area.clientHeight-24;","const pad=window.RELAY_EMBED?(()=>{ const d=getComputedStyle($('.device')), b=getComputedStyle(box); return 2*(parseFloat(d.paddingLeft)+parseFloat(b.borderLeftWidth))+28; })():24; const aw=area.clientWidth-pad, ah=area.clientHeight-pad;")

# ---- walkthrough: only Live Conversation, the Quick Actions panel, VRI and the interpreter tracker ----
rep("const WT={i:0,on:false,tok:0,timer:null,front:0};","""WT_STEPS.splice(0,WT_STEPS.length,...['.hconv','#qa','.vcard','.ireq'].map(t=>WT_STEPS.find(x=>x.t===t&&!x.sub)).filter(Boolean));
const WT={i:0,on:false,tok:0,timer:null,front:0};""")

# ---- one link, two demos: choice on the intro, a Home button, and a pointer to the Live Conversation demo at the end ----
LIVE='../live-conversation-relay-signspeak/'
rep('<button class="intro-go" id="introGo">Start as Samantha<span class="ms">arrow_forward</span></button>',
'<div class="intro-btns"><button class="intro-go" id="introGo"><span class="ib-t"><b>Try the guided demo</b><small>Walk through a night in the ER as Samantha</small></span><span class="ms" aria-hidden="true">arrow_forward</span></button>'
'<a class="intro-go alt" id="introLive" href="'+LIVE+'"><span class="ib-ic" aria-hidden="true"><span class="ms">sign_language</span></span><span class="ib-t"><b>Try just the Live Conversation</b><small>Sign-Speak turns the doctor’s speech into ASL, and your signing into speech</small></span></a></div>')
rep('By tapping Start, you agree','By starting either demo, you agree')
rep('.intro small{color:#8fa6b6;font-size:14px}','.intro small{color:#8fa6b6;font-size:14px}\n'
'.intro-btns{display:flex;flex-direction:column;align-items:stretch;gap:16px;margin-top:clamp(4px,1vh,12px);width:min(460px,100%)}\n'
# Relay Button, Large: radius 16, DM Sans Bold; on dark screens the main action is the white button (like "Got it, let's start")
'.intro .intro-go{align-self:stretch;height:auto;min-height:75px;margin-top:0;padding:12px 28px;gap:16px;justify-content:space-between;border-radius:16px;background:#fff;border:2px solid #e5eaed;color:#00314f;text-decoration:none;box-sizing:border-box}\n'
'.intro .intro-go:hover{background:#eff2f4}\n'
'.ib-t{display:flex;flex-direction:column;align-items:flex-start;gap:2px;text-align:left;flex:1}\n'
'.ib-t b{font:700 20px/1.3 var(--font)}\n'
'.intro .ib-t small{font:400 15px/1.3 var(--font);color:#065381}\n'
'.intro .intro-go .ms{font-size:26px}\n'
# accent: the "Watch this page in ASL" card style, action/primary #065381 with a white icon circle
'.intro .intro-go.alt{background:#065381;border:0;color:#fff;justify-content:flex-start;gap:18px;padding:14px 28px 14px 14px;border-radius:24px}\n'
'.intro .intro-go.alt:hover{background:#0a5f94}\n'
'.intro .intro-go.alt .ib-t small{color:rgba(255,255,255,.85)}\n'
'.ib-ic{flex:none;width:52px;height:52px;border-radius:26px;background:#fff;color:#065381;display:grid;place-items:center}\n'
'.intro .intro-go.alt .ib-ic .ms{font-size:28px}\n'
'.homebtn{display:inline-flex;align-items:center;gap:6px;height:40px;padding:0 16px 0 12px;border-radius:12px;background:rgba(255,255,255,.1);color:#fff;font:700 15px var(--font);text-decoration:none;margin-left:6px}\n'
'.homebtn:hover{background:rgba(255,255,255,.18)}.homebtn .ms{font-size:20px}\n'
# Relay Button, Primary: gradient #00314f -> #065381
'.gd-live{height:50px;padding:0 22px;font-size:17px;text-decoration:none;border:0;border-radius:16px;color:#fff;background:linear-gradient(90deg,#00314f,#065381)}')
rep('<button class="btn s gd-done" id="gdDone" data-a="gd-done" hidden>Done</button>',
'<a class="btn gd-live" id="gdLive" href="'+LIVE+'" hidden>Try the Live Conversation demo</a><button class="btn s gd-done" id="gdDone" data-a="gd-done" hidden>Done</button>')
rep("That’s Relay. Keep the conversation going: sign or type anything and Dr. Cain answers in ASL. To be the doctor, tap <b>Provider</b> at the top.",
"That’s Relay. Keep the conversation going: sign or type anything and Dr. Cain answers in ASL. Or play with both sides, patient and doctor, in the <b>Live Conversation demo</b>.")
rep("$('#gdDone').hidden=!st.end;","$('#gdDone').hidden=!st.end; $('#gdLive').hidden=!st.end;")
rep("setAspect(true); setInterval(guideTick,300);","setAspect(true); setInterval(guideTick,300);\n"
"{ const br=document.querySelector('.bar .brand'); if(br){ const h=document.createElement('a'); h.className='homebtn'; h.href='./'; h.title='Back to the start'; h.innerHTML='<span class=\"ms\" aria-hidden=\"true\">home</span><span>Home</span>'; br.appendChild(h); } }")

# ---- visible note on what AI translation is for (start page and walkthrough) ----
NOTE_WT='AI translation is for everyday conversation. For consent, diagnoses and medical decisions, use a certified interpreter.'
NOTE='AI translation is for everyday conversation, so patients always know what’s happening. For consent, diagnoses and medical decisions, always use a certified interpreter, in person or by video (VRI).'
rep('<span class="ib-t"><b>Try just the Live Conversation</b>','<span class="ib-t"><b>Try just the Live Conversation</b>')
rep('</small></span></a></div>','</small></span></a></div><p class="intro-note"><span class="ms" aria-hidden="true">info</span><span>'+NOTE+'</span></p>')
rep('<p class="wt-text" id="wtText" aria-live="polite"></p></div>','<p class="wt-text" id="wtText" aria-live="polite"></p><p class="wt-note"><span class="ms" aria-hidden="true">info</span><span>'+NOTE_WT+'</span></p></div>')
rep('.intro small{color:#8fa6b6;font-size:14px}','.intro small{color:#8fa6b6;font-size:14px}\n'
'.intro .intro-note{margin:4px 0 0;display:flex;gap:10px;align-items:flex-start;width:min(460px,100%);box-sizing:border-box;padding:2px 0 2px 14px;border-left:3px solid #7fd3f5;background:none;color:#c9d6df;font:400 15px/1.5 var(--font);max-width:none}\n'
'.intro-note .ms{display:none}\n'
'.wt-note{margin:0;display:flex;gap:10px;align-items:flex-start;padding:14px 16px;border-radius:14px;background:#eff2f4;color:#065381;font:500 18px/1.4 var(--font)}\n'
'.wt-note .ms{font-size:24px;flex:none}')

# ---- a pop-up people must acknowledge before using Live Conversation, on each side ----
rep('<div class="gnote" id="gnote" role="status" aria-live="polite" hidden></div>',
'<div class="gnote" id="gnote" role="status" aria-live="polite" hidden></div>\n'
'<div class="pvack" id="pvAck" hidden><div class="pvack-card" role="alertdialog" aria-modal="true" aria-labelledby="pvAckT" aria-describedby="pvAckB">'
'<span class="pvack-ic ms" aria-hidden="true">warning</span><h2 id="pvAckT"></h2><div id="pvAckB"></div>'
'<button class="pvack-btn" id="pvAckBtn">I understand</button></div></div>')
rep('.gnote[hidden]{display:none}','.gnote[hidden]{display:none}\n'
'.pvack{position:fixed;inset:0;z-index:9500;display:grid;place-items:center;padding:24px;background:rgba(0,20,33,.6)}\n'
'.pvack[hidden]{display:none}\n'
'.pvack-card{width:min(560px,100%);box-sizing:border-box;padding:32px 34px 30px;border-radius:24px;background:#fff;color:#00314f;font-family:var(--font);box-shadow:0 24px 60px rgba(0,0,0,.35);display:flex;flex-direction:column;gap:14px}\n'
'.pvack-ic{width:56px;height:56px;border-radius:28px;background:#fdecea;color:#b3261e;display:grid;place-items:center;font-size:32px}\n'
'.pvack-card h2{margin:4px 0 4px;font:700 30px/1.2 var(--font);color:#b3261e}\n''.pvack-list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:12px}\n''.pvack-list li{display:flex;gap:12px;align-items:flex-start;font:400 18px/1.45 var(--font);color:#00314f}\n''.pvack-list .ms{font-size:26px;flex:none;margin-top:-1px}\n''.pvack-list .no .ms{color:#b3261e}.pvack-list .ok .ms{color:#1e7d4f}.pvack-list .wait{color:#065381}.pvack-list .wait .ms{color:#065381}\n'
'.pvack-card p{margin:0 0 10px;font:400 18px/1.5 var(--font);color:#065381}\n'
'.pvack-card p b{color:#00314f}\n'
'.pvack-btn{align-self:flex-end;margin-top:6px;height:52px;padding:0 30px;border:0;border-radius:16px;background:linear-gradient(90deg,#00314f,#065381);color:#fff;font:700 18px var(--font);cursor:pointer}\n'
'.pvack-btn:focus-visible{outline:3px solid #0f99d0;outline-offset:3px}')
rep("let S;","""const ACK={
  patient:{t:'Do not use this for consent or diagnosis',b:'<ul class="pvack-list"><li class="no"><span class="ms" aria-hidden="true">cancel</span><span><b>Don’t</b> use it to give consent, or for a diagnosis or treatment decision.</span></li><li class="ok"><span class="ms" aria-hidden="true">check_circle</span><span><b>Do</b> use it to follow what’s happening and ask questions, like “What is troponin?”, “What will the blood test show?” or “How does this help my chest pain?”</span></li><li class="wait"><span class="ms" aria-hidden="true">sign_language</span><span>For important decisions, wait for a certified interpreter, in person or by video (VRI). You have the right to one.</span></li></ul>'},
  provider:{t:'Do not use this for consent or diagnosis',b:'<ul class="pvack-list"><li class="no"><span class="ms" aria-hidden="true">cancel</span><span><b>Don’t</b> use it for consent, diagnoses or treatment decisions.</span></li><li class="ok"><span class="ms" aria-hidden="true">check_circle</span><span><b>Do</b> use it to keep Samantha informed: what’s happening, what’s next, and how long.</span></li><li class="wait"><span class="ms" aria-hidden="true">sign_language</span><span>For important decisions, wait for a certified interpreter, in person or by video (VRI).</span></li></ul>'}};
function ackOpen(){ return !$('#pvAck').hidden; }
function ackCheck(){
  const side=S.view==='provider'?(S.v==='live'?'provider':null):(S.p==='live'?'patient':null);
  const pa=$('#pvAck');
  if(!side||ACK[side].done){ if(ackOpen()) pa.hidden=true; return; }
  if(ackOpen()&&pa.dataset.side===side) return; pa.dataset.side=side; $('#pvAckT').textContent=ACK[side].t; $('#pvAckB').innerHTML=ACK[side].b;
  pa.hidden=false; setTimeout(()=>$('#pvAckBtn').focus(),30); }
let S;""")
rep('function show(){\n  $$(\'#stage>.screen\').forEach(e=>e.hidden=true);',
'function show(){\n  $$(\'#stage>.screen\').forEach(e=>e.hidden=true);\n  ackCheck();')
# Dr. Cain waits until the pop-up is acknowledged, and the guide bubble stays hidden behind it
rep("  if(S.busy||autoTimer||S.replyPending||S.wt||S.liveMode) return; const st=SCRIPT[S.step];","  if(S.busy||autoTimer||S.replyPending||S.wt||S.liveMode||(ackCheck(),ackOpen())||(S.view===\x27patient\x27&&!ACK.patient.done)) return; const st=SCRIPT[S.step];")
rep("  if(!G.on||G.done||WT.on||S.view!=='patient'||S.overlay||$('#intro')||$('#story')) return null;","  if(!G.on||G.done||WT.on||S.view!=='patient'||S.overlay||$('#intro')||$('#story')||ackOpen()) return null;")
rep("setAspect(true); setInterval(guideTick,300);","setAspect(true); setInterval(guideTick,300);\n"
"$('#pvAckBtn').addEventListener('click',()=>{ const pa=$('#pvAck'); ACK[pa.dataset.side].done=true; pa.hidden=true; if(document.activeElement) document.activeElement.blur(); tick(); });\n"
"$('#pvAck').addEventListener('keydown',e=>{ if(e.key==='Tab'){ e.preventDefault(); $('#pvAckBtn').focus(); } });")

# ---- embed start-up ----
rep("setAspect(true); setInterval(guideTick,300);","""setAspect(true); setInterval(guideTick,300);
if(window.RELAY_EMBED){
  document.body.classList.add('embed'); G.on=false; G.done=true;
  ['#intro','#story','#fb'].forEach(q=>{ const e=$(q); if(e) e.remove(); });
  const dev=$('.device'); ['tl','tr','bl','br'].forEach(k=>{ const b=document.createElement('i'); b.className='bump '+k; b.setAttribute('aria-hidden','true'); dev.appendChild(b); });
  S.setupDone=true; S.started=true; S.v='live'; S.view='patient'; goP('live'); fit();
  addEventListener('message',e=>{ const d=e.data; if(!d||d.type!=='relay-view') return;
    if(d.view==='provider'){ S.v='live'; if(S.view!=='provider') setView('provider'); else show(); }
    else { S.liveMode=false; if(S.view!=='patient') setView('patient'); if(S.p!=='live') goP('live'); } });
  let credSent=false; setInterval(()=>{ if(!credSent&&SS.credits===false){ credSent=true; try{ parent.postMessage({type:'relay-credits'},'*'); }catch(e){} } },1000);
  try{ parent.postMessage({type:'relay-embed-ready'},'*'); }catch(e){}
}""")
open('index.html','w').write(s)
open('/tmp/app5.js','w').write(max(re.findall(r'<script>(.*?)</script>',s,re.S),key=len))
print('ok',len(s))
