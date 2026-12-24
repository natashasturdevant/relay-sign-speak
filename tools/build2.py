# second set of changes, applied after build.py: iPad only, 3D intro, ASL on the "What is this?" page
import re
s=open('index.html').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:90],s.count(old)); s=s.replace(old,new)
# ---- iPad only ----
s=re.sub(r'\n    <div class="vseg" role="radiogroup" aria-label="Screen shape">.*?</div>','',s,count=1,flags=re.S)
assert 'id="arT"' not in s
rep("function setAspect(ipad){ STAGE_H=ipad?1334:1200; $('#stage').classList.toggle('ipad',ipad); $('#arT').classList.toggle('on',!ipad); $('#arI').classList.toggle('on',ipad); $('#arT').setAttribute('aria-checked',String(!ipad)); $('#arI').setAttribute('aria-checked',String(ipad)); try{ localStorage.setItem('relay-aspect',ipad?'ipad':'tab'); }catch(e){} fit(); }",
    "function setAspect(ipad){ STAGE_H=ipad?1334:1200; $('#stage').classList.toggle('ipad',ipad); fit(); }")
rep("{ let ip=/[?&#]ipad\\b/.test(location.search+location.hash); try{ if(!ip&&localStorage.getItem('relay-aspect')==='ipad') ip=true; }catch(e){} if(ip) setAspect(true); }","setAspect(true);")

# ---- Samantha's setup answers come pre-filled ----
rep("opts:['Deaf','Hard of Hearing','Late-deafened','Hearing loss'],sel:[]","opts:['Deaf','Hard of Hearing','Late-deafened','Hearing loss'],sel:['Deaf']")
rep("'Hearing aid / cochlear implant'],sel:[]","'Hearing aid / cochlear implant'],sel:['I cannot hear at all']")
rep("'Family member / partner','Lip Reading'],sel:[]","'Family member / partner','Lip Reading'],sel:['ASL','In-person interpreter','Written English']")
rep("'Stand where I can see you'],sel:[]","'Stand where I can see you'],sel:['Wave','Tap my shoulder']")
rep('<input id="critInp" placeholder="ex. Severe allergies or pacemakers">','<input id="critInp" placeholder="ex. Severe allergies or pacemakers" value="Penicillin allergy">')
rep('<input id="elseInp" placeholder="“Look at me when you speak”">','<input id="elseInp" placeholder="“Look at me when you speak”" value="Look at me when you speak. Please don’t use my family to interpret.">')

# ---- 3D intro ----
rep('<div id="tcur" aria-hidden="true"></div>','''<div id="tcur" aria-hidden="true"></div>
  <div class="intro" id="intro">
    <iframe id="introFrame" src="intro/model.html" title="Relay in 3D: drag to turn the tablet stand"></iframe>
    <div class="intro-copy">
      <div class="intro-logo" id="introLogo"></div>
      <h1>A two-sided tablet for the ER</h1>
      <p>Samantha, who is Deaf, uses one side. Her care team uses the other. Relay turns her signing into English and the doctor’s words into ASL, powered by Sign-Speak.</p>
      <button class="intro-go" id="introGo">Start as Samantha<span class="ms">arrow_forward</span></button>
      <div class="intro-cap"><small>Use Chrome and allow the camera and microphone</small>
      <small class="intro-consent">By tapping Start, you agree that your signing and voice are sent to <span style="white-space:nowrap">Sign-Speak</span> to be translated, and may be kept under their <a href="https://sign-speak.com/legal/customer" target="_blank" rel="noopener">Terms</a> and <a href="https://sign-speak.com/legal/privacy" target="_blank" rel="noopener">Privacy Policy</a>. Rather not? You can type instead.</small></div>
    </div>
  </div>
  <div class="story" id="story" hidden role="status" aria-live="polite"><p class="s-eye">2:00 AM · Emergency department</p><p class="s-main">You walk up to the front desk at the ER.<br>They hand you this tablet.</p><span class="s-tap">Tap to continue</span></div>''')
rep('.stage-area{flex:1;','''.intro{position:fixed;inset:0;z-index:50;background:radial-gradient(120% 90% at 70% 45%,#0f3550 0%,#081520 62%);display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);align-items:center;transition:opacity .6s ease}
.intro.out{opacity:0;pointer-events:none}
.intro iframe{grid-column:2;grid-row:1;width:100%;height:100vh;border:0;background:transparent;color-scheme:dark}
.intro-copy{grid-column:1;grid-row:1;padding:0 24px 0 clamp(24px,6vw,96px);display:flex;flex-direction:column;gap:clamp(24px,3.6vh,40px);max-width:560px}
.intro-logo svg{width:150px;height:auto;display:block}
.intro h1{margin:0;font-size:clamp(32px,3.6vw,52px);line-height:1.05;font-weight:600;color:#fff;letter-spacing:-.01em}
.intro p{margin:0;font-size:18px;line-height:1.55;color:#c9d6df;max-width:46ch}
.intro-go{align-self:flex-start;margin-top:clamp(4px,1vh,12px);display:inline-flex;align-items:center;gap:10px;height:56px;padding:0 26px;border:0;border-radius:28px;background:#0f99d0;color:#fff;font:600 19px var(--font);cursor:pointer}
.intro-go:hover{background:#1aa9e2}.intro-go:focus-visible{outline:3px solid #fff;outline-offset:3px}
.intro small{color:#8fa6b6;font-size:14px}
.intro-cap{display:flex;flex-direction:column;gap:8px}
.intro .intro-consent{font-size:12.5px;line-height:1.5;color:#7f97a8;max-width:52ch}
.intro-consent a{color:#a9c6d8;text-decoration:underline}.intro-consent a:hover{color:#fff}
@media (max-width:820px){.intro{grid-template-columns:1fr;grid-template-rows:55vh auto;align-items:start}.intro iframe{grid-column:1;grid-row:1;height:55vh}.intro-copy{grid-row:2;padding:0 16px 24px}}
@media (prefers-reduced-motion:reduce){.intro{transition:none}}
.story{position:fixed;inset:0;z-index:55;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;padding:24px;text-align:center;background:radial-gradient(90% 80% at 50% 45%,#0a4a73 0%,#00314f 55%,#001f33 100%);opacity:0;transition:opacity .75s ease;cursor:pointer}
.story.in{opacity:1}.story.out{opacity:0;transition-duration:.95s;pointer-events:none}
.story p{margin:0}
.s-eye{color:#7fd3f5;font:600 17px var(--font);opacity:0;animation:sfade .8s .6s forwards}
.s-main{color:#fff;font:500 clamp(28px,3.6vw,48px)/1.25 var(--font);letter-spacing:-.01em;opacity:0;animation:sfade .9s 1.2s forwards}
.s-tap{color:#8fa6b6;font-size:14px;opacity:0;animation:sfade .6s 3s forwards}
@keyframes sfade{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.story{transition:none}.s-eye,.s-main,.s-tap{animation:none;opacity:1}}
.stage-area{flex:1;''')
rep("applyQaSize();\nsetAspect(true);","""applyQaSize();\nsetAspect(true);
/* 3D intro: the model flies into the patient screen, then the prototype takes over on the patient side */
(function(){ const it=$('#intro'); if(!it) return;
  if(/[?&]skipintro\\b/.test(location.search)){ it.remove(); $('#story').remove(); return; }
  const lg=document.querySelector('.bar .logo'); if(lg) $('#introLogo').appendChild(lg.cloneNode(true));
  let gone=false; const leave=()=>{ if(gone) return; gone=true; if(S.view!=='patient') act('view-patient');
    const sc=$('#story'); sc.hidden=false; requestAnimationFrame(()=>requestAnimationFrame(()=>sc.classList.add('in'))); setTimeout(()=>it.remove(),800);
    let done=false; const end=()=>{ if(done) return; done=true; sc.classList.add('out'); setTimeout(()=>sc.remove(),950); };
    sc.addEventListener('click',end); addEventListener('keydown',function k(e){ if(e.key==='Enter'||e.key===' '||e.key==='Escape'){ removeEventListener('keydown',k); end(); } }); setTimeout(end,6200); };
  addEventListener('message',e=>{ if(e.data&&e.data.type==='relay-entered') leave(); });
  $('#introGo').addEventListener('click',()=>{ try{ $('#introFrame').contentWindow.postMessage({type:'relay-enter'},'*'); }catch(e){} setTimeout(leave,2600); });
  $('#introGo').focus();
})();""")

# ---- "What is this?" page: Sign-Speak ASL explainer that plays on arrival ----
rep('''        <button class="watch" data-a="onb-watch"><span class="pl"><span class="ms f">play_arrow</span></span><span><b>Watch this page in ASL</b><small>A signer explains each option · 0:45</small></span></button>''',
'''        <button class="watch" data-a="onb-watch"><span class="pl"><span class="ms f">play_arrow</span></span><span><b>Watch this page in ASL</b><small>A signer explains each option</small></span></button>
        <div class="onb-asl" id="onbAsl" hidden>
          <div class="oa-tile" id="oaTile"><video muted playsinline preload="auto"></video><span class="oa-wait" id="oaWait" hidden>Preparing ASL…</span><span class="oa-badge">Sign-Speak avatar</span></div>
          <div class="oa-side"><p class="oa-cap" id="oaCap"></p><div class="oa-dots" id="oaDots"></div>
            <div class="oa-btns"><button class="btn s" data-a="oa-replay"><span class="ms">replay</span>Replay</button><button class="btn s" data-a="oa-close">Hide</button></div></div>
        </div>''')
rep('.gotit{padding:23.5px 48px;font-size:22px;line-height:28px}','''.gotit{padding:23.5px 48px;font-size:22px;line-height:28px}
.feat{transition:background .25s,box-shadow .25s,transform .25s}
.feat.hl{background:rgba(255,255,255,.4);box-shadow:0 0 0 5px var(--accent);transform:translateY(-6px)}
.gotit.hl{box-shadow:0 0 0 5px var(--accent)}
.onb-asl{display:flex;gap:28px;align-items:stretch;background:var(--blue-800);border-radius:28px;padding:18px;width:1060px;box-sizing:border-box}
.oa-tile{position:relative;width:300px;height:244px;flex:none;border-radius:18px;overflow:hidden;background:#137077}
.oa-tile video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.oa-wait{position:absolute;inset:0;display:grid;place-items:center;color:#fff;font-size:20px;font-weight:600;background:rgba(0,49,79,.4)}
.oa-badge{position:absolute;left:8px;top:8px;font-size:12px;font-weight:500;color:rgba(255,255,255,.85);background:rgba(0,18,31,.35);border-radius:6px;padding:4px 6px}
.oa-side{flex:1;min-width:0;display:flex;flex-direction:column;gap:16px;padding:6px 4px}
.oa-cap{margin:0;font-size:28px;line-height:1.35;color:#fff;font-weight:500;min-height:114px}
.oa-dots{display:flex;gap:10px}.oa-dots i{width:12px;height:12px;border-radius:6px;background:rgba(255,255,255,.35)}.oa-dots i.on{background:#fff;width:32px}
.oa-btns{margin-top:auto;display:flex;gap:14px}.oa-btns .btn{height:56px;padding:0 26px;font-size:20px;display:inline-flex;align-items:center;gap:8px}''')
rep("    case 'onb-watch': break;","    case 'onb-watch': onbPlay(0); break;\n    case 'oa-replay': onbPlay(0); break;\n    case 'oa-close': onbStop(true); break;")
rep("function goP(p){ ","function goP(p){ if(p!=='onboard'&&S.p==='onboard') onbStop(true); if(p==='onboard') setTimeout(()=>{ if(S.p==='onboard'&&!ONB.closed) onbPlay(0); },700); ")
rep("\nlet S;\n","""
/* ASL explainer for the "What is this?" page: one Sign-Speak avatar video per part, the matching card lights up */
const ONB_STEPS=[
 {t:"This tablet stays with you during your care. Here are three things you can do.",hl:null},
 {t:"Order an interpreter. Ask for a certified ASL interpreter, and see when they will arrive.",hl:0},
 {t:"Live conversation. Your signing becomes text and speech, and the doctor's voice becomes captions. AI can make mistakes. For important decisions, use a certified interpreter.",hl:1},
 {t:"Video interpreter. Talk with a live ASL interpreter on video, usually in about one minute.",hl:2},
 {t:"When you are ready, tap Got it, let's start.",hl:'go'}];
const ONB={tok:0,closed:false};
function onbHL(h){ $$('#p-onboard .feat').forEach((f,i)=>f.classList.toggle('hl',h===i)); $('#p-onboard .gotit').classList.toggle('hl',h==='go'); }
function onbStop(close){ ONB.tok++; const v=$('#oaTile video'); try{ v.pause(); }catch(e){} onbHL(null); if(close){ ONB.closed=true; $('#onbAsl').hidden=true; $('#p-onboard .watch').hidden=false; } }
async function onbPlay(i){
  const tok=++ONB.tok; ONB.closed=false; $('#onbAsl').hidden=false; $('#p-onboard .watch').hidden=true;
  const v=$('#oaTile video'), st=ONB_STEPS[i];
  if(!st){ onbHL(null); return; }
  $('#oaCap').textContent=st.t; $('#oaDots').innerHTML=ONB_STEPS.map((x,k)=>'<i class="'+(k===i?'on':'')+'"></i>').join(''); onbHL(st.hl);
  let url=ssReady(st.t);
  if(!url&&SS.on){ $('#oaWait').hidden=false; try{ url=await ssGenerate(st.t); }catch(e){ url=null; } $('#oaWait').hidden=true; if(tok!==ONB.tok) return; }
  if(!url){ await wait(Math.max(2500,st.t.length*55)); if(tok===ONB.tok) onbPlay(i+1); return; }
  v.src=url; v.playbackRate=S.slow?0.8:1; v.onended=()=>{ if(tok===ONB.tok) setTimeout(()=>{ if(tok===ONB.tok) onbPlay(i+1); },500); };
  v.play().catch(()=>{ setTimeout(()=>{ if(tok===ONB.tok) onbPlay(i+1); },3000); });
}
$('#oaTile').addEventListener('click',()=>onbPlay(0));

let S;
""")
# live conversation opens with the ASL avatar and signing (camera) on
rep("started:false,setupDone:false,mode:'cap',","started:false,setupDone:false,mode:'av',")
rep("function goP(p){ ","function goP(p){ if(p==='live'&&S.p!=='live') setTimeout(()=>{ if(S.p==='live'&&S.view==='patient'&&!S.signOn) toggleSign(); },350); ")
# "Powered by Sign-Speak" next to the Live Conversation heading
rep("  else if(S.p==='live'){ t.textContent='Live Conversation'; t.dataset.k=''; }",
    "  else if(S.p==='live'){ if(t.dataset.k!=='live'){ t.innerHTML='Live Conversation<a class=\"ssby\" href=\"https://www.sign-speak.com\" target=\"_blank\" rel=\"noopener\"><span class=\"ms\">sign_language</span>Powered by Sign-Speak</a>'; t.dataset.k='live'; } }")
rep(".phead h1 b{font-weight:700;color:var(--blue-800);margin-left:.25em}",".phead h1 b{font-weight:700;color:var(--blue-800);margin-left:.25em}\n.phead h1 .ssby{display:inline-flex;align-items:center;gap:8px;margin-left:28px;height:44px;padding:0 18px 0 14px;border-radius:22px;background:var(--blue-50);border:1.5px solid #cfe9f7;color:var(--blue-800);font-size:20px;font-weight:600;text-decoration:none;letter-spacing:0;align-self:center}\n.phead h1 .ssby .ms{font-size:24px;color:var(--accent)}")
rep("  else t.textContent='Video Remote Interpreter';","  else { t.textContent='Video Remote Interpreter'; t.dataset.k=''; }")
rep("By Sign Language AI","By Sign-Speak")
open('index.html','w').write(s)
open('/tmp/app3.js','w').write(max(re.findall(r'<script>(.*?)</script>',s,re.S),key=len))
print('ok',len(s))
