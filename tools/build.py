import re, shutil, os
s=open('/home/claude/relay3/index.html').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:90],s.count(old)); s=s.replace(old,new)
# head: title + config
rep('<title>Relay Tablet Prototype</title>','<title>Relay · Sign-Speak</title><script src="config.js"></script>')
# avatar: original becomes the clip player
rep('function avatarPlay(asl,id){\n  avStop(); const tok=AV.token;','function avatarPlayClips(asl,id){\n  avStop(); const tok=AV.token;')
# insert Sign-Speak layer before let S;
ss=open('src/signspeak.js').read()
rep('\nlet S;\n','\n'+ss+'\nlet S;\n')
# provider: Chrome speech recognition when the Claude dictation capability isn't there
rep("  if(PV.dict) pvWire(); else PV.note='Voice input works in Chrome or the Claude app · type below';",
    "  await wait(0); if(!PV.dict) PV.dict=speechShim();\n  if(PV.dict) pvWire(); else PV.note='Voice input needs Chrome · type below';")
rep("  const m=commit({from:'doctor',kind:spoke?'spoken':'typed',text,live:true,pending:true}); const gen=S.gen; render();",
    "  const m=commit({from:'doctor',kind:spoke?'spoken':'typed',text,live:true,pending:true}); const gen=S.gen;\n  if(SS.on){ m.ss='pending'; ssGenerate(text).then(()=>{ m.ss='ready'; render(); }).catch(e=>{ m.ss='failed'; m.ssErr=ssProblem(e); render(); }); }\n  render();")
rep("function aslLine(m){\n  if(m.pending) return",
    "function aslLine(m){\n  if(m.ss==='pending') return '<div class=\"vasl wait\"><span class=\"ms\">sign_language</span>Sign-Speak is rendering the ASL video…</div>';\n  if(m.ss==='ready') return '<div class=\"vasl\"><span class=\"ms\">check_circle</span><span class=\"l\">ASL video ready for Samantha</span> <i>Sign-Speak avatar</i></div>';\n  if(m.pending) return")
rep("  return '<div class=\"vasl\"><span class=\"ms\">sign_language</span><span class=\"l\">Signed to Samantha:</span> '",
    "  return '<div class=\"vasl\"><span class=\"ms\">sign_language</span><span class=\"l\">'+(m.ss==='failed'?esc(m.ssErr)+' · signed with clips:':'Signed to Samantha:')+'</span> '")
rep("  avatarPlay(todo.flatMap(x=>aslOf(x)),todo[todo.length-1].id);","  ssPlayLive(todo,todo[todo.length-1].id);")
# signing
rep("""function toggleSign(){
  S.signOn=!S.signOn;""","""function toggleSign(){
  S.signOn=!S.signOn;
  if(SS.on&&!SS.rtFailed){ if(!S.signOn){ cancelSign(); render(); return; } render(); ssRtStart(); return; }""")
rep("""function cancelSign(){
""","""function cancelSign(){
  if(SS.pc||SS.state!=='off') ssRtStop();
""")
rep("""function maybeAutoSign(fromToggle){
""","""function maybeAutoSign(fromToggle){
  if(SS.on&&!SS.rtFailed) return;
""")
rep("  const m=commit({from:'patient',kind,text});","  const m=commit({from:'patient',kind,text});\n  if(kind==='signed'&&SS.on&&!SS.rtFailed){ if(SS.state==='ready') ssLabel(SS.auto?'Watching for signing…':'Tap Start, then sign'); }")
rep("  renderAvatar();\n}\n","  renderAvatar(); ssBtn();\n}\n")
rep("function restart(){ ","function restart(){ ssRtStop(); SS.ev++; $('#ssWait').hidden=true; ")
rep("    case 'sign': toggleSign(); break;","    case 'sign': toggleSign(); break;\n    case 'ss-go': ssGo(); break;")
# walkthrough tile: Sign-Speak video when available
rep("""function wtPlay(st){
  WT.tok++; const tok=WT.tok; clearTimeout(WT.timer);
  const tile=$('#wtTile'), vids=[...tile.querySelectorAll('video')], fs=tile.querySelector('.afs'); fs.hidden=true;""",
"""function wtPlay(st){
  WT.tok++; const tok=WT.tok; clearTimeout(WT.timer);
  const tile=$('#wtTile'), vids=[...tile.querySelectorAll('video')], fs=tile.querySelector('.afs'); fs.hidden=true;
  const sst=aslText(st.asl), ssu=ssReady(sst);
  if(ssu){ const v=vids[0]; vids.forEach(x=>x.classList.toggle('on',x===v)); WT.front=0; tile.style.backgroundColor=SS_CFG.background; tile.classList.add('ssv');
    if(v.dataset.src!==ssu){ v.dataset.src=ssu; v.src=ssu; v.load(); } v.dataset.g=''; v.playbackRate=S.slow?0.8:1; v.currentTime=0; wtText(st,-1,-1);
    v.onended=()=>{ v.onended=null; WT.timer=setTimeout(()=>{ if(tok===WT.tok&&WT.on) wtPlay(st); },2600); };
    v.play().catch(()=>{}); return; }
  tile.classList.remove('ssv');
  if(SS.on) ssGenerate(sst).then(()=>{ if(tok===WT.tok&&WT.on) wtPlay(st); }).catch(()=>{});""")
# HTML: self-view button, stage wait overlay, top bar pill
rep('<div class="selfv camslot" id="selfView"><span class="scan"></span><span class="you">Automatically detecting signing</span></div>',
    '<div class="selfv camslot" id="selfView"><span class="scan"></span><span class="you">Automatically detecting signing</span><button class="ssgo" id="ssGo" data-a="ss-go" hidden>Start signing</button></div>')
rep('<div class="afs" id="afs" hidden>','<div class="sswait" id="ssWait" hidden><span class="spin"></span><span id="ssWaitT">Sign-Speak is preparing the ASL…</span></div><div class="afs" id="afs" hidden>')
rep('<button class="tbtn ico" id="soundBtn"','<span class="sspill" id="ssPill" data-s="off" hidden role="status"><i></i><span id="ssPillT">Sign-Speak</span></span>\n    <button class="tbtn ico" id="soundBtn"')
# CSS
rep('.astage video.on{opacity:1}','''.astage video.on{opacity:1}
.astage.ssv video{height:100%;-webkit-mask-image:none;mask-image:none}
.wt-tile.ssv video{height:100%;-webkit-mask-image:none;mask-image:none}
.sswait{position:absolute;inset:0;z-index:3;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;color:#fff;font-size:20px;font-weight:600;background:rgba(0,49,79,.35);text-align:center;padding:20px}
.sswait .spin{width:44px;height:44px;border-radius:50%;border:4px solid rgba(255,255,255,.35);border-top-color:#fff;animation:ssspin .9s linear infinite}
@keyframes ssspin{to{transform:rotate(360deg)}}
.selfv .ssgo{position:absolute;right:9px;top:146px;z-index:2;height:40px;padding:0 16px;border:0;border-radius:20px;background:var(--accent);color:#fff;font:600 17px var(--font);cursor:pointer;box-shadow:0 2px 8px rgba(0,0,0,.25)}
.selfv .ssgo.on{background:var(--red)}
.selfv .ssgo:disabled{opacity:.7}
.selfv:has(.ssgo:not([hidden])) .you{max-width:150px;overflow:hidden;text-overflow:ellipsis}
.sspill{display:inline-flex;align-items:center;gap:8px;height:36px;padding:0 14px;border-radius:18px;background:rgba(255,255,255,.1);color:#fff;font:600 14px var(--font);max-width:480px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sspill[hidden]{display:none}
.sspill i{width:9px;height:9px;border-radius:50%;flex:none;background:#9aa6ae}
.sspill[data-s=ok] i{background:#3ddc84}.sspill[data-s=err] i{background:#ff6b6b}
@media (prefers-reduced-motion: reduce){.sswait .spin{animation:none}}''')
rep("window.__relay={act:(a,el)=>act(a,el),","window.__relay={ss:()=>({SS,ssEvent,ssGo}),act:(a,el)=>act(a,el),")
rep("  const lnk=$('#acredit'); const g=cur&&cur[0]; lnk.href=(g&&SIGNBANK[g])?'https://aslsignbank.com/dictionary/gloss/'+SIGNBANK[g]+'.html':'https://aslsignbank.com';",
 "  const lnk=$('#acredit'); const g=cur&&cur[0]; lnk.href=(g&&SIGNBANK[g])?'https://aslsignbank.com/dictionary/gloss/'+SIGNBANK[g]+'.html':'https://aslsignbank.com';\n  if(A.ss){ lnk.href='https://www.sign-speak.com'; lnk.textContent='Sign-Speak avatar'; } else lnk.textContent='ASL Signbank · CC BY-NC-SA';")
rep("window.__relay={ss:()=>({SS,ssEvent,ssGo}),","window.__relay={texts:()=>({script:SCRIPT.filter(x=>x.who==='doctor').map(x=>aslText(x.asl)),replies:Object.values(REPLIES).map(x=>aslText(x.asl)),free:FREE_LINES.map(x=>aslText(x.asl)),note:aslText(NOTE_ASL),wt:WT_STEPS.map(x=>aslText(x.asl))}),ss:()=>({SS,ssEvent,ssGo}),")
open('index.html','w').write(s)
import re as _r
open('/tmp/app2.js','w').write(max(_r.findall(r'<script>(.*?)</script>',s,_r.S),key=len))
print('ok', len(s))
