/* Relay configuration.
   signSpeakKey: a Sign-Speak PUBLISHABLE key (s8k_pk_...). Publishable keys are meant for browsers;
   anyone can read it from this page, so give it a credit quota in the Sign-Speak dashboard.
   Leave it empty to run Relay as a demo without Sign-Speak. You can also pass ?key=s8k_pk_... in the URL. */
window.RELAY_CONFIG = {
  signSpeakKey: 's8k_pk_ccf7e12092de1b611ce33502b0415f17f5e4f81d7e41426d98c49e899b6e4030',
  recognitionModel: 'iris.5.glance',   // IRIS 5 for the final transcript
  interimModel: 'iris.5.glimpse',      // fast interim text while signing
  avatarModel: 'slg.3.md',             // Sign-Speak avatar model
  avatar: 'v2-subject-1',              // v2 avatars support a solid background
  background: '#137077',               // matches Relay's avatar stage
  feedbackEmail: 'natashasturdevant@gmail.com'      // where "Tell me what you think" sends feedback
};
