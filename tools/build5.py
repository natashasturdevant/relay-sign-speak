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
