/* ==========================================================================
   Conversational doctor + guided demo for judges
   - Whatever Samantha signs or types, Dr. Cain answers (intent matching on the English that IRIS 5 returns),
     and the answer plays in ASL (Sign-Speak avatar videos, pre-rendered in ss/).
   - A guide walks a first-time visitor through setup, opening Live Conversation, "I don't understand",
     and signing a question.
   ========================================================================== */
const CONV=[
 {k:/\b(chest|heart)\b.*\b(help|helps|why|how)\b|\b(help|helps|how|why)\b.*\b(chest pain|my chest|my heart)\b/i,
  a:"Good question. Chest pain can come from the heart. When the heart is under strain, it releases a protein called troponin into your blood. This test shows us if your heart is okay."},
 {k:/\b(why|what for|reason)\b.*\b(blood|needle|draw|test|shot)\b|\b(blood|needle|draw|shot)\b.*\b(why|what for)\b|\btake .*blood\b|\bgrab .*blood\b/i,
  a:"We take a little blood to look for troponin. It shows us if your heart muscle is hurt. It only takes a minute."},
 {k:/\btroponin\b|\bwhat (is|are) (the|that|this) test\b|\bwhich test\b/i,
  a:"Troponin is a protein. When the heart is under strain, it shows up in the blood. This test tells us if your heart is okay."},
 {k:/\b(blood )?test\b.*\b(do|does|show|shows|tell|check|find|look)\b|\bwhat\b.*\btest\b.*\b(for|do)\b/i,
  a:"We take a little blood to look for troponin. It shows us if your heart muscle is hurt. It only takes a minute."},
 {k:/\b(heart attack|serious|die|dying|dangerous|scared|afraid|worried|nervous|fear)\b/i,
  a:"I know this is scary. Your ECG looks normal, and that is good news. We are checking everything to keep you safe."},
 {k:/\b(pain|hurt|hurts|hurting|ache|aching|sore)\b/i,
  a:"I'm sorry you are hurting. On a scale of one to ten, how bad is it? I can give you medicine for the pain."},
 {k:/\b(how long|when|results?|wait|waiting|time|hour)\b/i,
  a:"The blood test takes about one hour. I will come back and tell you the results."},
 {k:/\b(eat|drink|water|hungry|thirsty|food|snack)\b/i,
  a:"Please don't eat or drink until the test results come back. I can bring you some ice chips."},
 {k:/\b(bathroom|toilet|restroom|pee)\b/i,
  a:"Yes. The bathroom is down the hall. A nurse will walk with you."},
 {k:/\b(family|call|phone|husband|wife|mom|mother|dad|father|friend|partner|text)\b/i,
  a:"Yes, you can contact your family. I will ask a nurse to bring a tablet for a video call."},
 {k:/\b(home|leave|go|discharge)\b/i,
  a:"If your tests are normal, you may go home today. We will know more in about an hour."},
 {k:/\b(medicine|medication|pill|pills|aspirin|drug)\b/i,
  a:"We may give you aspirin. It is good for your heart. Do you take any medicine right now?"},
 {k:/\b(allergy|allergic|allergies)\b/i,
  a:"Thank you for telling me. I will add that to your chart so everyone on your team knows."},
 {k:/\binterpreter\b/i,
  a:"Your ASL interpreter is on the way. They will be here in about twelve minutes."},
 {k:/\b(ecg|ekg|electrocardiogram)\b/i,
  a:"The ECG shows your heart's rhythm. Yours looks normal so far."},
 {k:/\b(breathe|breath|breathing|air)\b/i,
  a:"Trouble breathing is important. I will check your oxygen right now. Tell me if it gets worse."},
 {k:/\b(dizzy|nausea|nauseous|sick|vomit|throw up)\b/i,
  a:"Thank you for telling me. I can give you medicine to help with that. Please tell me if it gets worse."},
 {k:/\b(cold|blanket|freezing)\b/i,
  a:"I will ask the nurse to bring you a warm blanket."},
 {k:/\b(what('s| is)? (happening|next)|what now|next)\b/i,
  a:"Next, a nurse will draw your blood. Then we wait about one hour for the results."},
 {k:/\b(who are you|your name|doctor)\b/i,
  a:"I'm Dr. Cain. I'm the emergency doctor taking care of you today."},
 {k:/\b(thank|thanks)\b/i,
  a:"You're welcome. I'm here to help."},
 {k:/^\s*(hi|hello|hey)\b/i,
  a:"Hello! How are you feeling right now?"},
 {k:/^\s*(no|nope|not really)\b/i,
  a:"Okay. Sign to me or tap a button any time you need something."},
 {k:/^\s*(yes|yeah|ok|okay|i understand|understand|got it|fine|good|sure)\b/i,
  a:"Good. Do you have any other questions?"}
];
const CONV_WHY="Good question. We are checking your heart to be safe. A small blood test tells us if your heart is okay.";
const CONV_Q="That's a good question. I will find out and come back with an answer in a few minutes.";
const CONV_S="Thank you for telling me. I will write that down for your care team.";
const CONV_TEXTS=[...CONV.map(x=>x.a),CONV_WHY,CONV_Q,CONV_S];
function convReply(said){
  const t=String(said||'').trim();
  for(const c of CONV) if(c.k.test(t)) return {text:c.a};
  if(/^\s*why\b/i.test(t)){ const last=[...S.messages].reverse().find(x=>x.from==='doctor'); if(last&&/blood|troponin|test/i.test(last.text)) return {text:CONV[0].a}; return {text:CONV_WHY}; }
  return {text:/\?\s*$/.test(t)||/^\s*(what|how|where|when|who|can|do|is|are|will)\b/i.test(t)?CONV_Q:CONV_S};
}

/* ---- guided demo ---- */
const G={on:!/[?&]noguide\b/.test(location.search),quick:false,sent:false,done:false,timer:null,key:''};
function guideReset(){ G.on=!/[?&]noguide\b/.test(location.search); G.quick=false; G.sent=false; G.done=false; G.key=''; }
function guideStep(){
  if(!G.on||G.done||WT.on||S.view!=='patient'||S.overlay||$('#intro')||$('#story')) return null;
  const helpIdx=S.qa.findIndex(q=>q.icon==='help');
  switch(S.p){
    case 'splash': return {t:'[data-a="p-yes"]',m:'You are Samantha, a Deaf patient in the ER. Tap <b>Yes</b> to begin.',side:'right'};
    case 'fix': return null;
    case 'setup1': return {t:'[data-a="s1-next"]',m:'Samantha’s answers are already filled in. Change anything you like, then tap <b>Next</b>. This is just a prototype, so <b>nothing you enter is saved</b>.'};
    case 'setup2': return {t:'[data-a="s2-next"]',m:'This is how Samantha likes to communicate. Change anything you like, then tap <b>Submit</b>.'};
    case 'onboard': return {t:'[data-a="onb-start"]',m:'A Sign-Speak avatar explains this page in ASL. Tap <b>Got it</b> when you are ready.'};
    case 'home': return {t:'#p-main .hh [data-a="open-live"]',m:'Dr. Cain is here. Tap <span class="ms">open_in_full</span> to open the <b>Live Conversation</b>.'};
    case 'live': {
      const busy=S.busy||S.replyPending||(S.av&&S.av.playing);
      if(!G.quick){
        if(S.step<3||busy) return {t:'#astage',m:'Dr. Cain is talking. His words play here in <b>ASL</b>, with captions.',side:'right',prog:'intro'};
        return {t:'#qaList .qab[data-q="'+Math.max(0,helpIdx)+'"]',m:'Didn’t follow all that? Tap <b>“I don’t understand.”</b> Relay says it out loud for you.'}; }
      if(!G.sent){
        if(busy) return {t:'#astage',m:'As Dr. Cain talks, an ASL avatar translates for him.',side:'right',prog:'reply'};
        const d=$('#draft');
        if(S.draftReady&&d.value.trim()) return {t:'#sendBtn',m:'Check the English. Fix it if you need to, then tap <b>send</b>. Relay reads it aloud.'};
        if(!S.signOn) return {t:'#signBtn',m:'Tap the hand to turn on <b>signing</b>.'};
        const go=$('#ssGo');
        if(go&&!go.hidden) return {t:'#ssGo',m:(SS.state==='signing'||SS.state==='rec')?'Sign now. Tap <b>Done signing</b> when you finish.':'Now ask Dr. Cain a question. Tap <b>Start signing</b> and sign it, or type it. Try “What is troponin?”, “What will the blood test show?” or “How does this help my chest pain?”',side:'right'};
        return {t:'#selfView',m:'Sign or type a question, like “What is troponin?”, “What will the blood test show?” or “How does this help my chest pain?”',side:'right'}; }
      if(busy) return {t:'#astage',m:'As Dr. Cain talks, an ASL avatar translates for him.',side:'right',prog:'reply'};
      return {t:null,m:'That’s Relay. Keep the conversation going: sign or type anything and Dr. Cain answers in ASL. To be the doctor, tap <b>Provider</b> at the top.',end:true}; }
  }
  return null;
}
/* how far the avatar is through what Dr. Cain is saying (0..1), or null when nothing is playing yet */
function avProgress(){ const A=S.av; if(!A||!A.playing) return null;
  if(A.ss){ const v=$('#astage video.on'); return v&&v.duration?Math.min(1,v.currentTime/v.duration):0; }
  const all=A.asl.flatMap((x,si)=>x.g.map((g,gi)=>si+':'+gi)); if(!all.length) return 0;
  const k=all.indexOf(A.si+':'+A.gi); return Math.max(0,k)/all.length; }
function guideProg(st,fresh){ const pb=$('#gdProg'); if(!st||!st.prog){ pb.hidden=true; return; } pb.hidden=false;
  if(fresh) G.pmax=0;
  const A=S.av, playing=!!(A&&A.playing); let p=avProgress();
  if(st.prog==='intro'){
    let idx=Math.min(S.step,3);
    if(playing&&A.id!=='live'){ const j=S.messages.filter(x=>x.from==='doctor').findIndex(x=>x.id===A.id); if(j>=0) idx=j; }
    p=Math.min(1,(Math.min(idx,3)+(playing?(p||0):0))/3); }
  else if(p==null) p=G.pmax>0?1:((S.busy||S.replyPending)?null:1);
  if(p!=null){ p=Math.max(G.pmax||0,p); G.pmax=p; }
  pb.classList.toggle('ind',p==null); pb.firstElementChild.style.width=p==null?'':(Math.round(p*1000)/10)+'%'; }
function guideTick(){
  const st=guideStep(), b=$('#gdBubble'), r=$('#gdRing');
  if(!st){ b.hidden=true; r.hidden=true; return; }
  const key=S.p+'|'+st.m; const el=st.t?$(st.t):null;
  if(st.t&&(!el||!el.offsetParent)){ b.hidden=true; r.hidden=true; return; }
  const fresh=key!==G.key;
  if(fresh){ G.key=key; $('#gdText').innerHTML=st.m; $('#gdDone').hidden=!st.end; $('#gdSkip').hidden=!!st.end; }
  guideProg(st,fresh);
  b.hidden=false;
  if(!el){ r.hidden=true; b.style.left=(960-b.offsetWidth/2)+'px'; b.style.top=($('#stage').offsetHeight-b.offsetHeight-60)+'px'; b.className='gd-bubble mid'; return; }
  const rc=stageRect(el), pad=10; r.hidden=false;
  Object.assign(r.style,{left:(rc.x-pad)+'px',top:(rc.y-pad)+'px',width:(rc.w+2*pad)+'px',height:(rc.h+2*pad)+'px'});
  const bw=b.offsetWidth, bh=b.offsetHeight, H=$('#stage').offsetHeight; let x,y,cls='';
  if(st.side==='right'&&rc.x+rc.w+pad+24+bw<1900){ x=rc.x+rc.w+pad+24; y=rc.y+rc.h/2-bh/2; cls='left'; }
  else if(rc.y-bh-pad-24>20){ x=rc.x+rc.w/2-bw/2; y=rc.y-bh-pad-24; cls='down'; }
  else { x=rc.x+rc.w/2-bw/2; y=rc.y+rc.h+pad+24; cls='up'; }
  x=Math.max(24,Math.min(1920-bw-24,x)); y=Math.max(24,Math.min(H-bh-24,y));
  b.style.left=x+'px'; b.style.top=y+'px'; b.className='gd-bubble '+cls;
}
