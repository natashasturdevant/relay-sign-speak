# third set: conversational doctor + guided demo for judges
import re
s=open('index.html').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:90],s.count(old)); s=s.replace(old,new)
rep('  <div id="wt" class="wt" hidden role="dialog" aria-label="Walkthrough">','''  <div class="gd-ring" id="gdRing" hidden></div>
  <div class="gd-bubble" id="gdBubble" hidden role="status" aria-live="polite"><p id="gdText"></p><div class="gd-prog" id="gdProg" hidden aria-hidden="true"><i></i></div><div class="gd-act"><button class="gd-skip" id="gdSkip" data-a="gd-skip">Skip guide</button><button class="btn s gd-done" id="gdDone" data-a="gd-done" hidden>Done</button></div></div>
  <div id="wt" class="wt" hidden role="dialog" aria-label="Walkthrough">''')
rep(".phead h1 b{font-weight:700;color:var(--blue-800);margin-left:.25em}",""".phead h1 b{font-weight:700;color:var(--blue-800);margin-left:.25em}
.gd-ring{position:absolute;z-index:60;border-radius:22px;border:4px solid #0f99d0;box-shadow:0 0 0 6px rgba(15,153,208,.25);pointer-events:none;animation:gdpulse 1.6s ease-in-out infinite}
@keyframes gdpulse{50%{box-shadow:0 0 0 16px rgba(15,153,208,0)}}
.gd-bubble{position:absolute;z-index:61;width:460px;background:#00314f;color:#fff;border-radius:22px;padding:22px 24px 16px;box-shadow:0 14px 40px rgba(0,25,45,.35);font-size:23px;line-height:1.4;pointer-events:auto}
.gd-bubble p{margin:0}.gd-bubble b{color:#7fd3f5;font-weight:700}.gd-bubble .ms{font-size:24px;vertical-align:-5px;color:#7fd3f5}
.gd-bubble::after{content:"";position:absolute;width:22px;height:22px;background:#00314f;transform:rotate(45deg)}
.gd-bubble.down::after{left:calc(50% - 11px);bottom:-10px}.gd-bubble.up::after{left:calc(50% - 11px);top:-10px}.gd-bubble.left::after{left:-10px;top:calc(50% - 11px)}.gd-bubble.mid::after{display:none}
.gd-bubble.mid{width:720px;text-align:center}
.gd-act{display:flex;justify-content:flex-end;gap:12px;margin-top:12px}.gd-bubble.mid .gd-act{justify-content:center}
.gd-skip{background:none;border:0;color:#9fc3d8;font:500 17px var(--font);cursor:pointer;padding:6px 4px}
.gd-done{height:50px;padding:0 28px;font-size:19px}
.gd-prog{height:8px;border-radius:4px;background:rgba(255,255,255,.2);margin-top:16px;overflow:hidden}
.gd-prog i{display:block;height:100%;width:0;border-radius:4px;background:#7fd3f5;transition:width .3s linear}
.gd-prog.ind i{width:30%;transition:none;animation:gdind 1.3s ease-in-out infinite}
@keyframes gdind{from{transform:translateX(-100%)}to{transform:translateX(340%)}}
@media (prefers-reduced-motion: reduce){.gd-ring,.gd-prog.ind i{animation:none}}""")
rep("\nlet S;\n","\n"+open('src/demo.js').read()+"\nlet S;\n")
rep("runDoctor(REPLIES.custom,true); },500); }\n    else if","runDoctor(convReply(text),true); },500); }\n    else if")
rep("runDoctor(REPLIES.custom,true); },500); }\n  });","runDoctor(convReply(text),true); },500); }\n  });")
rep("  const scripted=S.draftStep!=null&&S.draftStep===S.step&&!S.busy; if(scripted) S.step++;","  const scripted=S.draftStep!=null&&S.draftStep===S.step&&!S.busy; if(scripted) S.step++;\n  if(S.p==='live'&&G.quick) G.sent=true;")
rep("  const q=S.qa[i]; if(!q) return; const st=SCRIPT[S.step], gen=S.gen;","  const q=S.qa[i]; if(!q) return; const st=SCRIPT[S.step], gen=S.gen; if(q.icon==='help'&&S.p==='live') G.quick=true;")
rep("    case 'restart': restart(); break;","    case 'restart': restart(); guideReset(); break;\n    case 'gd-skip': case 'gd-done': G.on=false; guideTick(); break;")
rep("applyQaSize();\nsetAspect(true);","applyQaSize();\nsetAspect(true); setInterval(guideTick,300);")
rep("window.__relay={texts:()=>({","window.__relay={conv:()=>CONV_TEXTS,texts:()=>({")
s=re.sub(r"  say\(text,'patient',m\.id\)\.then\(\(\)=>\{ if\(gen!==S\.gen\|\|S\.liveMode\) return;\n.*?\n.*?\n  \}\);",
 "  say(text,'patient',m.id).then(async()=>{ if(gen!==S.gen||S.liveMode||scripted||S.view!=='patient') return;\n    await wait(500); while(S.busy){ await wait(300); if(gen!==S.gen) return; }\n    if(gen===S.gen&&S.view==='patient') runDoctor(convReply(text),true); });",s,count=1,flags=re.S)
assert "runDoctor(convReply(text),true); });" in s
open('index.html','w').write(s)
open('/tmp/app4.js','w').write(max(re.findall(r'<script>(.*?)</script>',s,re.S),key=len))
print('ok',len(s))
