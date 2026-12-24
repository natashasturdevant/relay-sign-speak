# Relay · Sign-Speak

Relay is a tablet app for emergency rooms. It lets a Deaf patient and a hearing doctor talk to each other in real time, without waiting for an interpreter to arrive.

**Live demo:** https://natashasturdevant.github.io/relay-sign-speak/ (use Chrome, and allow the camera and microphone). It opens on a 3D model of the two-sided Relay tablet stand. Drag to turn it, then tap **Start as Samantha** to enter the patient side. To skip the 3D intro, add `?skipintro` to the address.

## The problem

In an ER, a Deaf patient often waits a long time for an in-person ASL interpreter. Meanwhile the conversation happens through scribbled notes or lip-reading. Relay keeps the conversation going until the interpreter arrives, and it can order the interpreter or start a video interpreter (VRI) call.

**Who it's for:** Deaf and hard-of-hearing patients who use ASL, including those who are less comfortable reading English, and the doctors and nurses who treat them.

## What Sign-Speak does in Relay (new for this hackathon)

| Feature | Sign-Speak API | Where in the app |
|---|---|---|
| **The patient signs and the doctor reads English.** The front camera streams to Sign-Speak, and the English appears in the patient's message box as she signs. She checks it, then sends it, and the tablet speaks it aloud. | `POST /v1/realtime/client_secrets` and `POST /v1/realtime/calls` (WebRTC), with **IRIS 5** (`iris.5.glance`, and `iris.5.glimpse` for live interim text). Events arrive on the `sign-speak-events` data channel. | Patient → Live Conversation → the hand button, then **Start signing** / **Done signing** |
| **Backup when live recognition can't run.** Relay records the signing as a clip and sends it for translation. | `POST /v1/sign/translations` (`iris.5.glance`, with a `hint` about the ER visit), then `GET /v1/sign/translations/{id}` until it's done | Same button. It switches over by itself if the real-time call fails. |
| **The doctor speaks or types, and Samantha sees ASL.** The doctor's words become a Sign-Speak avatar video that plays on the patient side. | `POST /v1/sign/generations` (`slg.3.md`, avatar `v2-subject-1`, solid background), then `GET /v1/sign/generations/{id}` until it's done | Provider → Talk to Samantha. Under each message the doctor sees "ASL video ready for Samantha". |
| **The "What is this?" page signs itself.** When a patient reaches the page that explains Relay's three features, a Sign-Speak avatar explains each one in ASL and the matching card lights up. | `POST /v1/sign/generations`, rendered once and saved in `ss/` | Patient → after setup → What is this? |
| **Instructions in ASL.** Each step of the on-screen guide is explained by the Sign-Speak avatar, for patients who don't read English well. | `POST /v1/sign/generations`. The 26 fixed lines (the walkthrough steps, the doctor's scripted lines and the quick-action replies) were rendered once and saved in `ss/` with a `manifest.json`, so a visit doesn't spend credits on them. | The guide opens after setup and from the **?** help button. |

The doctor's speech is turned into text by Chrome's built-in speech recognition, and the patient's English is spoken by the browser.

### How it's built
- Everything runs in the browser and talks to Sign-Speak directly, which its CORS rules allow, using a **publishable key** (`s8k_pk_…`) set in `config.js`. You can also add `?key=s8k_pk_…` to the URL to use a different key.
- **Live recognition:** Relay gets a short-lived client secret, sets up the video connection with an audio slot first and the camera second (Sign-Speak reads the first media slot as audio and the second as video), then reads `slr.transcript.delta` and `slr.transcript.done` as they arrive. It asks for the preview sign-activity detection first, so signing is caught automatically, and falls back to manual Start/Done if that isn't available.
- **Two-pass recognition:** the live model (`iris.5.glance`, with `iris.5.glimpse` for interim text) fills in the English as Samantha signs. Relay also records the same signing, and when she finishes it sends that clip to `/sign/translations` with the more accurate `iris.5.view` and a `hint` about the ER visit. If the result differs, it replaces the draft before she sends it. She can also edit the English herself.
- **Avatar videos:** each one is requested with an `Idempotency-Key` built from its text, so a retry doesn't render and bill the same sentence twice. The finished video is downloaded right away so its link can't expire mid-visit.
- **When Sign-Speak isn't available** (no key, out of credits, network trouble), Relay says so in the "Sign-Speak" status in the top bar and switches to its earlier offline demo, so the visit can still go on.

The Sign-Speak code is in `src/signspeak.js`. `build.py` puts it into `index.html`.

## Guided demo and a doctor who answers
A first-time visitor is guided step by step: setup, the ASL "What is this?" page, a four-step walkthrough (Live Conversation, Quick Actions, Video Remote Interpreter, interpreter tracker), then opening **Live Conversation**. Dr. Cain introduces himself, the guide suggests tapping **"I don't understand"**, and then it asks you to **sign your question**. Whatever you sign, IRIS 5 turns into English, and Dr. Cain answers. Relay matches the English to about 20 common ER topics (why blood is drawn, pain, wait time, eating and drinking, the bathroom, family, going home, medicine, allergies, breathing, and more) and plays the answer in ASL with the Sign-Speak avatar. Every answer was rendered ahead of time, so it plays right away. Add `?noguide` to the address to turn the guide off.

## What was built before the hackathon (prior work)
- The Relay concept, user research and Figma design system, made for an ADES 5420 course project.
- The clickable tablet prototype: patient and provider flows, setup, quick actions, interpreter ordering, the VRI screen, the on-screen keyboard and display settings.
- The offline demo signer: 761 sign clips strung together from **ASL Signbank** (Hochgesang, Crasborn & Lillo-Martin; CC BY-NC-SA 4.0), fingerspelling handshape drawings from Wikimedia Commons (public domain), and recorded voices made with **Kokoro-82M** (Apache-2.0).

## Run it yourself
Serve the folder over https or `localhost` (the camera needs one of those), for example with `python3 -m http.server`, then open it in Chrome. Put your own publishable key in `config.js`, and give that key a credit limit in the Sign-Speak dashboard, because anyone who opens the page can read it.
