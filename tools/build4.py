# fourth set: "Tell me what you think" feedback button (Gmail compose + any email app)
import re
s=open('index.html').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:90],s.count(old)); s=s.replace(old,new)
rep('<div id="tcur" aria-hidden="true"></div>','''<div id="tcur" aria-hidden="true"></div>
  <div class="fb" id="fb">
    <div class="fb-card" id="fbCard" hidden role="dialog" aria-label="Send feedback">
      <b>Tell me what you think</b>
      <p>Your feedback shapes Relay. Honest is best, especially about the signing.</p>
      <a class="fb-go" id="fbGmail" target="_blank" rel="noopener"><span class="ms">mail</span>Open in Gmail</a>
      <a class="fb-alt" id="fbMail">Use another email app</a>
      <small id="fbAddr"></small>
    </div>
    <button class="fb-btn" id="fbBtn" aria-expanded="false" aria-controls="fbCard"><span class="ms">chat</span>Tell me what you think</button>
  </div>''')
rep('.stage-area{flex:1;','''.fb{position:fixed;right:20px;bottom:18px;z-index:70;display:flex;flex-direction:column;align-items:flex-end;gap:10px;font-family:var(--font)}
.fb-btn{display:inline-flex;align-items:center;gap:8px;height:44px;padding:0 18px 0 14px;border-radius:22px;border:1px solid rgba(255,255,255,.18);background:#0f99d0;color:#fff;font:600 15px var(--font);cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.3)}
.fb-btn:hover{background:#1aa9e2}.fb-btn:focus-visible,.fb-card a:focus-visible{outline:3px solid #fff;outline-offset:2px}
.fb-btn .ms,.fb-go .ms{font-size:20px}
.fb-card{width:300px;background:#fff;color:#00314f;border-radius:18px;padding:18px;box-shadow:0 14px 40px rgba(0,0,0,.35);display:flex;flex-direction:column;gap:10px}
.fb-card b{font-size:18px}.fb-card p{margin:0;font-size:14px;line-height:1.45;color:#575f65}
.fb-go{display:flex;align-items:center;justify-content:center;gap:8px;height:44px;border-radius:22px;background:#00314f;color:#fff;font-weight:600;text-decoration:none}
.fb-alt{text-align:center;color:#065381;font-size:14px;font-weight:600;text-decoration:underline;padding:4px}
.fb-card small{text-align:center;color:#8a959c;font-size:12px;user-select:all}
.stage-area{flex:1;''')
rep("applyQaSize();\nsetAspect(true);","""applyQaSize();
/* feedback: Gmail compose in a new tab, or the viewer's own email app */
(function(){ const to=(window.RELAY_CONFIG&&window.RELAY_CONFIG.feedbackEmail)||''; const fb=$('#fb'); if(!to){ fb.remove(); return; }
  const su='SignSpeak Relay Prototype: My Thoughts';
  const body='Hi Natasha,\\n\\nWhat worked well:\\n\\n\\nWhat felt confusing or off:\\n\\n\\nWas the ASL avatar clear and natural?\\n\\n\\nDid it understand your signing?\\n\\n\\nWould you trust this in a real ER? Why or why not?\\n\\n\\nCan I quote you in my hackathon submission? (Yes, with my name / Yes, anonymously / No)\\n\\n\\nThanks!\\n';
  const e=encodeURIComponent;
  $('#fbGmail').href='https://mail.google.com/mail/?view=cm&fs=1&to='+e(to)+'&su='+e(su)+'&body='+e(body);
  $('#fbMail').href='mailto:'+to+'?subject='+e(su)+'&body='+e(body);
  $('#fbAddr').textContent=to;
  const card=$('#fbCard'), btn=$('#fbBtn');
  const set=o=>{ card.hidden=!o; btn.setAttribute('aria-expanded',String(o)); };
  btn.addEventListener('click',e2=>{ e2.stopPropagation(); set(card.hidden); });
  document.addEventListener('click',e2=>{ if(!card.hidden&&!fb.contains(e2.target)) set(false); });
  document.addEventListener('keydown',e2=>{ if(e2.key==='Escape'&&!card.hidden){ set(false); btn.focus(); } });
})();
setAspect(true);""")
open('index.html','w').write(s)
open('/tmp/app5.js','w').write(max(re.findall(r'<script>(.*?)</script>',s,re.S),key=len))
print('ok',len(s))
