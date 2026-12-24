/* ==========================================================================
   Sign-Speak integration (new for the Sign-Speak hackathon, Dec 2026)
   - Patient signs to the front camera  -> IRIS 5 real-time recognition (WebRTC) -> English draft
     (fallback: record a clip -> POST /sign/translations with iris.5.glance -> poll)
   - Doctor speaks or types              -> POST /sign/generations (slg.3.md avatar) -> ASL video for Samantha
   - Walkthrough + fixed lines           -> Sign-Speak avatar videos (pre-rendered in ss/, or rendered on demand)
   Docs: https://docs.sign-speak.com
   ========================================================================== */
const SS_API='https://api.sign-speak.com/v1';
const SS_KEY=(()=>{ let k=''; try{ const q=new URLSearchParams(location.search).get('key'); if(q){ localStorage.setItem('relay.ssKey',q); } k=localStorage.getItem('relay.ssKey')||''; }catch(e){}
  return k||((window.RELAY_CONFIG&&window.RELAY_CONFIG.signSpeakKey)||''); })();
const SS_CFG=Object.assign({recognitionModel:'iris.5.glance',interimModel:'iris.5.glimpse',avatarModel:'slg.3.md',avatar:'v2-subject-1',background:'#137077',
  refineModel:'iris.5.view',hint:'Emergency room visit. A Deaf patient talks with her doctor about chest pain, drawing blood for a blood test (troponin), an ECG, pain, medicine, eating and drinking, and waiting for results.'},window.RELAY_CONFIG||{});
const SS={on:!!SS_KEY,state:'off',note:'',pc:null,dc:null,cs:null,callUrl:null,mode:'rt',rtFailed:false,ev:0,gen:{},done:{},pregen:{},rec:null,chunks:[],credits:true};

/* ---- helpers ---- */
async function ssFetch(path,opts){ opts=opts||{};
  const r=await fetch(SS_API+path,Object.assign({},opts,{headers:Object.assign({Authorization:'Bearer '+SS_KEY},opts.headers||{})}));
  let body=null; try{ body=await r.json(); }catch(e){}
  if(!r.ok){ const e=new Error((body&&body.error&&body.error.message)||('HTTP '+r.status)); e.status=r.status; e.code=body&&body.error&&body.error.code; if(r.status===402){ SS.credits=false; ssPill('err'); } throw e; }
  return body; }
function ssProblem(e){ if(!e) return 'Sign-Speak is unavailable';
  if(e.status===402) return 'Sign-Speak is out of credits'; if(e.status===401||e.status===403) return 'Sign-Speak key was not accepted';
  if(e.status===429) return 'Sign-Speak is busy · try again'; if(e.message==='camera') return 'Camera is off'; return 'Sign-Speak is unavailable'; }
function ssNorm(t){ return String(t||'').replace(/\s+/g,' ').trim(); }
function aslText(asl){ return ssNorm((asl||[]).map(x=>x.s).join(' ')); }
async function ssHash(t){ try{ const b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(t)); return [...new Uint8Array(b)].slice(0,12).map(x=>x.toString(16).padStart(2,'0')).join(''); }catch(e){ return String(Date.now()); } }
/* The status pill stays hidden unless the account is out of credits. */
function ssPill(state,msg){ const p=$('#ssPill'); if(!p) return; if(/out of credits/i.test(msg||'')) SS.credits=false;
  const out=SS.credits===false; p.hidden=!out; if(!out) return;
  const t='Out of Sign-Speak credits · playing pre-loaded ASL videos'; p.dataset.s='err'; p.title=t; $('#ssPillT').textContent=t; }

/* ---- pre-rendered avatar videos (ss/manifest.json: {"English text":"file.mp4"}) ---- */
fetch('ss/manifest.json',{cache:'no-cache'}).then(r=>r.ok?r.json():{}).then(m=>{ for(const k in m) SS.pregen[ssNorm(k)]='ss/'+m[k]; }).catch(()=>{});
if(SS.on){ ssPill('ok','Sign-Speak'); fetch(SS_API+'/models',{headers:{Authorization:'Bearer '+SS_KEY}}).then(r=>{ if(r.status===401||r.status===403) ssPill('err','Sign-Speak key was not accepted'); }).catch(()=>ssPill('err','Sign-Speak is unreachable')); }
else ssPill('off','Sign-Speak off · demo mode');

/* ---- English -> ASL avatar video ---- */
function ssReady(text){ text=ssNorm(text); if(SS.pregen[text]) return SS.pregen[text]; const d=SS.done[text]; if(d&&d.exp&&Date.now()/1000>d.exp-90){ delete SS.done[text]; return null; } return d?d.url:null; }
function ssGenerate(text){ text=ssNorm(text);
  if(!text) return Promise.reject(new Error('empty'));
  if(ssReady(text)) return Promise.resolve(ssReady(text));
  if(!SS.on) return Promise.reject(new Error('off'));
  if(SS.gen[text]) return SS.gen[text];
  const p=(async()=>{
    let job=await ssFetch('/sign/generations',{method:'POST',headers:{'Content-Type':'application/json','Idempotency-Key':'relay-'+await ssHash(SS_CFG.avatar+'|'+text)},
      body:JSON.stringify({model:SS_CFG.avatarModel,input:{text},avatar:SS_CFG.avatar,background:'solid',background_color:SS_CFG.background,metadata:{app:'relay'}})});
    const t0=Date.now();
    while(!['completed','failed','canceled'].includes(job.status)){
      if(Date.now()-t0>150000) throw new Error('timeout');
      await wait(job.status==='queued'?1500:1000); job=await ssFetch('/sign/generations/'+job.id); }
    if(job.status!=='completed'||!job.output||!job.output.url) throw new Error((job.error&&job.error.message)||'generation failed');
    let url=job.output.url, exp=job.output.expires_at||0; try{ const b=await (await fetch(url)).blob(); url=URL.createObjectURL(b); exp=0; }catch(e){ /* storage has no CORS: keep the presigned URL until it expires */ }
    SS.done[text]={url,exp}; return url; })();
  SS.gen[text]=p; p.catch(e=>{ delete SS.gen[text]; ssPill('err',ssProblem(e)); });
  return p; }
function ssWarm(text){ if(SS.on&&text&&!ssReady(text)) ssGenerate(text).catch(()=>{}); }

/* plays one or more Sign-Speak videos in the avatar stage; captions follow along by sentence */
function avatarPlayVideo(items,id){
  avStop(); const tok=AV.token, vids=avVids(); let k=0;
  const all=items.flatMap(x=>x.asl);
  S.av={asl:all,si:0,gi:-1,id:id||null,playing:true,ss:true}; renderAvatar(); renderMsgs();
  $('#astage').style.backgroundColor=SS_CFG.background; $('#astage').classList.add('ssv');
  const base=n=>items.slice(0,n).reduce((a,x)=>a+x.asl.length,0);
  const done=()=>{ if(tok!==AV.token) return; S.av.playing=false; S.av.gi=-1; S.av.si=Math.max(0,all.length-1); renderAvatar(); renderMsgs(); };
  const next=()=>{ if(tok!==AV.token) return; if(k>=items.length){ done(); return; }
    const it=items[k], off=base(k); k++;
    const v=vids[1-AV.front]; v.onended=null; avLoad(v,it.url,''); try{ v.currentTime=0; }catch(e){}
    const lens=it.asl.map(x=>Math.max(1,x.s.length)), tot=lens.reduce((a,b)=>a+b,0);
    v.ontimeupdate=()=>{ if(tok!==AV.token||!v.duration) return; let f=v.currentTime/v.duration*tot, si=0; while(si<lens.length-1&&f>lens[si]){ f-=lens[si]; si++; } if(S.av.si!==off+si){ S.av.si=off+si; renderAvatar(); } };
    const go=()=>{ if(tok!==AV.token) return; v.oncanplay=null; avShow(vids.indexOf(v)); v.playbackRate=S.slow?0.8:1; v.play().catch(()=>{}); vids.forEach(o=>{ if(o!==v) try{ o.pause(); }catch(e){} }); };
    v.onended=()=>{ v.onended=null; v.ontimeupdate=null; next(); };
    v.onerror=()=>{ v.onerror=null; if(tok===AV.token) next(); };
    if(v.readyState>=3) go(); else v.oncanplay=go; };
  next(); }

/* the avatar entry point used everywhere: Sign-Speak video when one is ready, Signbank clips otherwise */
function avatarPlay(asl,id){
  const text=aslText(asl), url=text&&ssReady(text);
  $('#astage').classList.remove('ssv');
  if(url) return avatarPlayVideo([{url,asl}],id);
  ssWarm(text);
  return avatarPlayClips(asl,id); }
/* waits (with a status on the stage) for live messages the doctor just sent, then signs them */
async function ssPlayLive(msgs,id){
  const tok=++SS.ev, st=$('#astage'), w=$('#ssWait');
  if(SS.on&&msgs.some(m=>!ssReady(m.text))){
    w.hidden=false; $('#ssWaitT').textContent='Sign-Speak is preparing the ASL…';
    await Promise.race([Promise.allSettled(msgs.map(m=>ssGenerate(m.text))),wait(45000)]);
    w.hidden=true; if(tok!==SS.ev) return; }
  if(msgs.every(m=>ssReady(m.text))) avatarPlayVideo(msgs.map(m=>({url:ssReady(m.text),asl:aslOf(m)})),id);
  else avatarPlayClips(msgs.flatMap(m=>aslOf(m)),id); }

/* ---- ASL -> English: IRIS 5 real-time recognition from the front camera ---- */
function ssLabel(t){ const l=$('#selfView .you'); if(!l) return; l.classList.remove('gl'); l.textContent=t; }
function ssBtn(){ const b=$('#ssGo'); if(!b) return; const live=SS.on&&S.signOn&&!SS.rtFailed;
  b.hidden=!live||!['ready','signing','stopping','rec'].includes(SS.state);
  b.textContent=(SS.state==='signing'||SS.state==='rec')?'Done signing':(SS.state==='stopping'?'Translating…':'Start signing');
  b.disabled=SS.state==='stopping'; b.classList.toggle('on',SS.state==='signing'||SS.state==='rec'); }
function ssSet(state,label){ SS.state=state; if(label!=null) ssLabel(label); ssBtn(); }
function ssSend(type,extra){ if(!SS.dc||SS.dc.readyState!=='open') return false; SS.dc.send(JSON.stringify(Object.assign({type,event_id:'ev_'+Date.now()+'_'+(++SS.ev)},extra||{}))); return true; }
async function ssWaitCam(ms){ const t0=Date.now(); while(!camStream){ if(camDenied||Date.now()-t0>ms) return null; await wait(150); } return camStream; }
function iceDone(pc,ms){ return new Promise(res=>{ if(pc.iceGatheringState==='complete') return res(); const t=setTimeout(res,ms); pc.addEventListener('icegatheringstatechange',()=>{ if(pc.iceGatheringState==='complete'){ clearTimeout(t); res(); } }); }); }
async function ssMint(beta){
  const session={modalities:['slr'],slr:{model:SS_CFG.recognitionModel,interim:{model:SS_CFG.interimModel,rate_hz:4}}};
  if(beta) session.slr.sign_activity_detection={enabled:true,autotrigger:true};
  return ssFetch('/realtime/client_secrets',{method:'POST',headers:Object.assign({'Content-Type':'application/json'},beta?{'Sign-Speak-Beta':'sign-activity-detection'}:{}),body:JSON.stringify({expires_after_seconds:60,session})}); }
async function ssRtStart(){
  if(!SS.on||SS.pc||SS.state==='connecting') return;
  ssSet('connecting','Connecting to Sign-Speak…'); const gen=S.gen;
  try{
    const stream=await ssWaitCam(15000); if(!stream) throw new Error('camera');
    let sec; try{ sec=await ssMint(true); SS.auto=true; }catch(e){ if(e.status!==400) throw e; sec=await ssMint(false); SS.auto=false; }
    if(gen!==S.gen||!S.signOn) return;
    const pc=new RTCPeerConnection({iceServers:sec.ice_servers||[]}); SS.pc=pc; SS.cs=sec.client_secret.value;
    const dc=pc.createDataChannel('sign-speak-events'); SS.dc=dc;
    dc.onmessage=e=>{ try{ ssEvent(JSON.parse(e.data)); }catch(err){} };
    pc.addTransceiver('audio',{direction:'sendonly'});           /* first media section is read as audio */
    stream.getVideoTracks().forEach(t=>pc.addTrack(t,stream));   /* second is the camera */
    pc.onconnectionstatechange=()=>{ if(['failed','closed'].includes(pc.connectionState)&&SS.pc===pc){ ssRtStop(); ssFallback('Connection lost'); } };
    await pc.setLocalDescription(await pc.createOffer()); await iceDone(pc,2500);
    const r=await fetch(SS_API+'/realtime/calls',{method:'POST',headers:{Authorization:'Bearer '+SS.cs,'Content-Type':'application/sdp'},body:pc.localDescription.sdp});
    if(r.status!==201){ let b=null; try{ b=await r.json(); }catch(e){} const e=new Error((b&&b.error&&b.error.message)||('HTTP '+r.status)); e.status=r.status; throw e; }
    SS.callUrl=r.headers.get('Location'); await pc.setRemoteDescription({type:'answer',sdp:await r.text()});
    ssSet('waiting','Waiting for Sign-Speak…'); ssPill('ok','Sign-Speak · live');
  }catch(e){ ssRtStop(); if(e.message==='camera'){ ssSet('off','Camera is off · allow it to sign'); return; } ssPill('err',ssProblem(e)); ssFallback(ssProblem(e),e); }
}
function ssEvent(ev){
  const d=$('#draft');
  switch(ev.type){
    case 'session.waiting': ssSet('waiting','Waiting for Sign-Speak · #'+(ev.queue_position||1)); break;
    case 'session.admitted': ssSet('ready',SS.auto?'Watching for signing…':'Tap Start, then sign'); break;
    case 'slr.started': ssRecStart(); if(SS.state!=='signing'){ S.signing=true; S.draftReady=false; S.draftKind='signed'; S.draftStep=null; d.value=''; autosize(); ssSet('signing','Reading signs…'); render(); } break;
    case 'slr.transcript.delta': if(SS.state==='ready'){ S.signing=true; S.draftKind='signed'; ssSet('signing','Reading signs…'); }
      d.value=ev.text||''; autosize(); renderLive(); break;
    case 'slr.transcript.done': d.value=ssNorm(ev.text); autosize(); S.signing=false; S.draftKind='signed'; S.draftStep=null; S.draftReady=!!d.value.trim();
      ssSet('ready',d.value.trim()?'Checking with IRIS 5…':'No signs caught · try again'); render(); ssRefine(d.value); break;
    case 'slr.stopped': if(SS.state==='stopping'&&!S.draftReady){ S.signing=false; ssSet('ready','Tap Start, then sign'); render(); } break;
    case 'session.ended': if(ev.reason==='quota_exceeded'){ SS.credits=false; ssPill('err'); } ssRtStop(); ssSet('off',({expired:'Session timed out · tap the hand to restart',quota_exceeded:'Sign-Speak is out of credits',waiting_timeout:'Sign-Speak is busy · try again'})[ev.reason]||'Signing session ended'); if(S.signOn){ S.signOn=false; render(); } break;
    case 'error': if(ev.fatal){ ssRtStop(); ssFallback((ev.error&&ev.error.message)||'Sign-Speak error'); } break;
  }
}
function ssRtStop(){ const pc=SS.pc; SS.pc=null; SS.dc=null;
  if(SS.callUrl&&SS.cs){ fetch(SS.callUrl.startsWith('http')?SS.callUrl:'https://api.sign-speak.com'+SS.callUrl,{method:'DELETE',headers:{Authorization:'Bearer '+SS.cs}}).catch(()=>{}); }
  SS.callUrl=null; SS.cs=null; try{ pc&&pc.close(); }catch(e){}
  if(SS.rec){ try{ SS.rec.stop(); }catch(e){} SS.rec=null; }
  if(SS.rtRec){ try{ SS.rtRec.stop(); }catch(e){} SS.rtRec=null; }
  if(SS.state!=='off') ssSet('off'); }
/* second pass: the live model is fast; the same signing is also recorded and re-read by a more accurate IRIS 5 model with the visit's context as a hint */
function ssRecStart(){ if(SS.rtRec||!camStream||typeof MediaRecorder==='undefined') return;
  try{ const mt=['video/webm;codecs=vp8','video/webm','video/mp4'].find(t=>MediaRecorder.isTypeSupported&&MediaRecorder.isTypeSupported(t))||'';
    const rec=new MediaRecorder(new MediaStream(camStream.getVideoTracks()),mt?{mimeType:mt,videoBitsPerSecond:700000}:{videoBitsPerSecond:700000}); const ch=[];
    rec.ondataavailable=e=>{ if(e.data&&e.data.size) ch.push(e.data); }; rec.onstop=()=>{ rec._blob=new Blob(ch,{type:rec.mimeType||mt||'video/webm'}); rec._done&&rec._done(rec._blob); };
    rec.start(250); SS.rtRec=rec; }catch(e){ SS.rtRec=null; } }
function ssRecStop(){ const rec=SS.rtRec; SS.rtRec=null; if(!rec) return Promise.resolve(null); return new Promise(res=>{ rec._done=res; try{ rec.stop(); }catch(e){ res(null); } setTimeout(()=>res(rec._blob||null),1500); }); }
async function ssRefine(live){
  const blob=await ssRecStop(); const d=$('#draft'), gen=S.gen;
  const finish=t=>{ if(gen!==S.gen||SS.state!=='ready') return; ssLabel(d.value.trim()?'Check the English, then send':'No signs caught · try again'); };
  if(!blob||blob.size<2000||!live.trim()){ finish(); return; }
  try{
    const b64=await new Promise((res,rej)=>{ const fr=new FileReader(); fr.onload=()=>res(String(fr.result).split(',')[1]); fr.onerror=rej; fr.readAsDataURL(blob); });
    let job=await ssFetch('/sign/translations',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({model:SS_CFG.refineModel,input:{data:b64,mime_type:blob.type.split(';')[0]||'video/webm'},hint:SS_CFG.hint})});
    const t0=Date.now(); while(!['completed','failed','canceled'].includes(job.status)){ if(Date.now()-t0>30000) throw new Error('timeout'); await wait(800); job=await ssFetch('/sign/translations/'+job.id); }
    const better=ssNorm(job.text);
    if(gen===S.gen&&job.status==='completed'&&better&&d.value===live&&!S.signing){ d.value=better; autosize(); renderLive(); }
  }catch(e){ /* keep the live text */ }
  finish(); }
/* if real-time can't run, record clips and send them to the batch endpoint; if that can't either, the scripted demo takes over */
function ssFallback(why,err){
  if(err&&(err.status===402||err.status===401||err.status===403)){ SS.rtFailed=true; ssSet('off',why+' · demo mode'); ssBtn(); maybeAutoSign(true); return; }
  if(typeof MediaRecorder!=='undefined'&&camStream){ SS.mode='clip'; ssSet('ready','Tap Start, then sign'); return; }
  SS.rtFailed=true; ssSet('off',why+' · demo mode'); maybeAutoSign(true); }
function ssGo(){
  if(SS.mode==='clip') return ssClip();
  const d=$('#draft');
  if(SS.state==='ready'){ S.signing=true; S.draftReady=false; S.draftKind='signed'; S.draftStep=null; d.value=''; autosize(); ssSend('slr.start'); ssRecStart(); ssSet('signing','Reading signs…'); render(); }
  else if(SS.state==='signing'){ ssSend('slr.stop'); ssSet('stopping','Translating to English…'); } }
function ssClip(){
  const d=$('#draft');
  if(SS.state==='ready'){
    const mt=['video/webm;codecs=vp8','video/webm','video/mp4'].find(t=>MediaRecorder.isTypeSupported&&MediaRecorder.isTypeSupported(t))||'';
    const vs=new MediaStream(camStream.getVideoTracks());
    SS.chunks=[]; SS.rec=new MediaRecorder(vs,mt?{mimeType:mt,videoBitsPerSecond:700000}:{videoBitsPerSecond:700000});
    SS.rec.ondataavailable=e=>{ if(e.data&&e.data.size) SS.chunks.push(e.data); };
    SS.rec.onstop=()=>ssClipSend(new Blob(SS.chunks,{type:(SS.rec&&SS.rec.mimeType)||mt||'video/webm'}));
    SS.rec.start(250); S.signing=true; S.draftReady=false; S.draftKind='signed'; d.value=''; autosize(); ssSet('rec','Recording · sign now'); render(); }
  else if(SS.state==='rec'){ ssSet('stopping','Translating to English…'); try{ SS.rec.stop(); }catch(e){} } }
async function ssClipSend(blob){
  const d=$('#draft'); const gen=S.gen;
  try{
    const b64=await new Promise((res,rej)=>{ const fr=new FileReader(); fr.onload=()=>res(String(fr.result).split(',')[1]); fr.onerror=rej; fr.readAsDataURL(blob); });
    let job=await ssFetch('/sign/translations',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({model:SS_CFG.recognitionModel,input:{data:b64,mime_type:blob.type.split(';')[0]||'video/webm'},hint:SS_CFG.hint})});
    const t0=Date.now(); while(!['completed','failed','canceled'].includes(job.status)){ if(Date.now()-t0>90000) throw new Error('timeout'); await wait(1000); job=await ssFetch('/sign/translations/'+job.id); }
    if(gen!==S.gen) return; if(job.status!=='completed') throw new Error((job.error&&job.error.message)||'failed');
    d.value=ssNorm(job.text); autosize(); S.signing=false; S.draftReady=!!d.value; ssSet('ready',d.value?'Check the English, then send':'No signs caught · try again'); render();
  }catch(e){ if(gen!==S.gen) return; S.signing=false; ssPill('err',ssProblem(e)); ssFallback(ssProblem(e),e); render(); } }

/* ---- provider speech in a normal browser tab: Chrome's built-in speech recognition, same shape as the dictation capability ---- */
function speechShim(){ const SR=window.SpeechRecognition||window.webkitSpeechRecognition; if(!SR) return null;
  let rec=null, want=false; const h={};
  return { onPartial(f){ h.p=f; }, onFinal(f){ h.f=f; }, onState(f){ h.s=f; },
    start(){ return new Promise((res,rej)=>{ want=true; rec=new SR(); rec.lang='en-US'; rec.continuous=true; rec.interimResults=true;
      rec.onstart=()=>{ h.s&&h.s({state:'listening'}); res(); };
      rec.onresult=e=>{ let interim=''; for(let i=e.resultIndex;i<e.results.length;i++){ const r=e.results[i]; if(r.isFinal) h.f&&h.f({text:r[0].transcript}); else interim+=r[0].transcript; } if(interim) h.p&&h.p({text:interim}); };
      rec.onerror=ev=>{ if(ev.error==='not-allowed'||ev.error==='service-not-allowed'){ want=false; rej({code:'not_granted'}); } };
      rec.onend=()=>{ if(want){ try{ rec.start(); return; }catch(e){} } h.s&&h.s({state:'idle',reason:'stopped'}); };
      try{ rec.start(); }catch(e){ rej(e); } }); },
    stop(){ want=false; try{ rec&&rec.stop(); }catch(e){} return Promise.resolve(); } }; }
