# Relay × AssemblyAI: integration guide

For Relay's engineering team. Goal: AssemblyAI speech-to-text (STT) and text-to-speech (TTS) selectable in Relay, live in two weeks with three engineers.

Working code for everything below is in [`voice_loop.py`](voice_loop.py). It runs one phone-call turn end to end in one short file.

## In short

- **Your turn detection works as is.** Connect with `mode=manual` and send `ForceEndpoint` when your detector fires.
- **Twilio audio needs no conversion.** Send and receive 8 kHz mu-law directly.
- **English and Spanish need no setting.** The model detects the language on each turn.
- **Concurrency is a limit on new sessions per minute**, shared across your customers because you use one API key. Send me your peak and I will raise it before launch.
- **Expose three settings at launch:** language, key terms and voice.

| If you want | Go to |
| - | - |
| Answers to what you asked | [Your four questions, answered](#your-four-questions-answered) |
| The call flow and message names | [How it fits your stack](#how-it-fits-your-stack) |
| Code to copy | [The code you need](#the-code-you-need) |
| What to decide, with my recommendation | [Decisions you need to make](#decisions-you-need-to-make) |
| What to build now and what can wait | [Launch versus later](#launch-versus-later) |
| Who does what in the two weeks | [Two-week plan for three engineers](#two-week-plan-for-three-engineers) |
| What goes wrong in production | [Things that will bite you](#things-that-will-bite-you) and [Lessons from running my own voice agent](#lessons-from-running-my-own-voice-agent) |
| How to know you are ready | [Launch checklist](#launch-checklist) |

## Your four questions, answered

**1. "We run our own VAD and turn detection. Does your model support that?"**
Yes. Connect with `mode=manual` and our turn detection is switched off. When your detector decides the caller is done, send `{"type": "ForceEndpoint"}` and you get the final transcript back right away. Partial transcripts keep arriving while the caller speaks, so your detector can use the text too.

**2. "How do you handle concurrency?"**
There is no cap on open sessions. The limit is on **new sessions per minute**: 200 on a paid account, and it grows by 10% each minute you use 80% or more of it. STT and TTS are counted separately, with the same numbers. Because you resell on one API key, all your customers share this one limit, so tell me your expected peak of new calls per minute and I will get the starting limit raised before launch at no cost.

**3. "English, plus a growing Spanish segment?"**
Works with no configuration. The STT model follows English and Spanish, including mid-sentence switches, and reports the language of each turn. TTS speaks both.

**4. "What can we let users configure?"**
Three settings at launch: language, key terms, and voice. The full list is in [Launch versus later](#launch-versus-later).

## How it fits your stack

One STT session and one TTS session per call. Both are WebSockets, opened when the call starts and closed when it ends. Relay sits in the middle of everything: AssemblyAI never talks to the caller or to your LLM directly.

```mermaid
sequenceDiagram
    participant C as Caller
    participant R as Relay backend
    participant S as AssemblyAI STT
    participant L as Your LLM
    participant T as AssemblyAI TTS

    C->>R: 1. Caller audio
    R->>S: 2. Audio in 50–100 ms messages
    S-->>R: 3. Partial transcripts
    Note over R: 4. Your turn detector ends the turn
    R->>S: 5. ForceEndpoint
    S-->>R: 6. Final transcript (Turn, end_of_turn = true)
    R->>L: 7. Final transcript
    L-->>R: 8. Reply text
    R->>T: 9. Reply text (Generate, then Flush)
    T-->>R: 10. Reply audio
    R->>C: 11. Reply audio
```

The same flow as a list, with the exact message names:

| Step | From → to | What is sent |
| - | - | - |
| 1 | Caller → Relay | Audio from Twilio or the browser. |
| 2 | Relay → STT | The same audio, in binary messages of 50–100 ms each. |
| 3 | STT → Relay | `Turn` messages with `end_of_turn: false`. These are partial transcripts. |
| 4 | Inside Relay | Your VAD and turn detector decide the caller has finished. |
| 5 | Relay → STT | `{"type": "ForceEndpoint"}` |
| 6 | STT → Relay | One `Turn` message with `end_of_turn: true`. This is the final transcript. |
| 7 | Relay → LLM | The final transcript only, never the partials. |
| 8 | LLM → Relay | Reply text. |
| 9 | Relay → TTS | `Generate` with the text, then `Flush`. |
| 10 | TTS → Relay | Reply audio, as binary messages. |
| 11 | Relay → Caller | The same audio, back to Twilio or the browser. |

**Barge-in:** if the caller starts speaking during steps 10–11, send `Cancel` to TTS and `clear` to Twilio, then carry on from step 2.

| | Twilio calls (70%) | Browser WebRTC calls (30%) |
| - | - | - |
| Audio to STT | `encoding=pcm_mulaw`, `sample_rate=8000`. Forward Twilio's audio as is, no transcoding. | `encoding=opus` if your media server gives you raw Opus packets (one packet per message). Otherwise `pcm_s16le` at 16 kHz. |
| Audio from TTS | `encoding=pcm_mulaw`, `sample_rate=8000`. Send straight back to Twilio. | `pcm_s16le` at 24 or 48 kHz, then encode to Opus as you do today. |

## The code you need

Both adapters use the official Python SDK (`pip install assemblyai`). These are the calls from [`voice_loop.py`](voice_loop.py), which runs as is.

**STT: one session per call**

```python
from assemblyai.streaming.v3 import (
    AsyncRealTimeTranscriber, Encoding, RealTimeEvents, RealTimeParameters,
)

stt = AsyncRealTimeTranscriber(api_key=API_KEY)
stt.on(RealTimeEvents.Turn, on_turn)   # turn.end_of_turn is True on the final

await stt.connect(
    RealTimeParameters(
        speech_model="assemblyai-stt-3-7-realtime-agent",
        encoding=Encoding.pcm_mulaw,   # Twilio audio, as is
        sample_rate=8000,
        mode="manual",                 # your turn detector is in charge
        language_detection=True,       # reports the language of each turn
    )
)

await stt.stream(audio_chunk)          # 50-100 ms of audio per call
await stt.force_endpoint()             # your turn detector fired: get the final now
await stt.disconnect(terminate=True)   # on hangup, always
```

**TTS: one session per call**

```python
import assemblyai as aai

config = aai.TTSConfig(
    language="english",                # or "spanish", from the turn's language
    encoding=aai.TTSEncoding.pcm_mulaw,
    sample_rate=8000,
)
async with aai.AsyncTTSSession(config, api_key=API_KEY) as tts:
    async for chunk in tts.speak(reply_text):
        send_to_caller(chunk)          # play each chunk as it arrives
    # on barge-in: await tts.cancel()
```

## Decisions you need to make

| # | Decision | My recommendation |
| - | - | - |
| 1 | **Whose turn detection?** Yours (`mode=manual`) or ours (`mode=balanced`). | **Launch on yours.** It changes nothing in your orchestration. After launch, offer ours as a per-agent option: it holds a turn open while a caller reads out a phone number or email, which is where most turn-detection errors happen. |
| 2 | **Which STT model?** | `assemblyai-stt-3-7-realtime-agent`. It is our voice-agent model and the only one that supports `mode=manual`. |
| 3 | **How to handle language?** Auto-detect, or let the customer pick. | **Default to auto** (send no `language_codes`). Let customers pin one language, for example `["es"]`, when they know it. Do not send two codes such as `["en","es"]`: it can transcribe speech in the wrong language. |
| 4 | **TTS over WebSocket or HTTP?** | **WebSocket, one session per call.** Text can be streamed in as your LLM writes it, and `Cancel` stops speech for barge-in. Opening a connection per sentence is slower and burns your new-session limit. |
| 5 | **What do users configure at launch?** | Language, key terms, voice. See the next section. |
| 6 | **How do you meter customers for resale?** | Record two numbers per call against your customer ID: `session_duration_seconds` from the STT `Termination` message and `total_input_char_length` from the TTS `Termination` message. These are exactly what we bill you on. |
| 7 | **What starting rate limit do you need?** | Send me your peak new calls per minute. I will have the limit set above it before launch. |

## Launch versus later

**Needed for launch**

- STT adapter: connect, stream audio, `ForceEndpoint` from your turn detector, handle the final `Turn`, `Terminate` on hangup.
- TTS adapter: one session per call, stream audio out, `Cancel` on barge-in.
- Both audio paths (Twilio mu-law, WebRTC).
- Three user settings:
  - **Language:** auto (default), English, or Spanish.
  - **Key terms** (`keyterms_prompt`): up to 100 terms of 50 characters or less each, for names, brands and product words. Start with none and add only what the model gets wrong. Let customers fill this per call from their own records, not only as one fixed list (see [Lessons](#lessons-from-running-my-own-voice-agent)).
  - **Voice** (`voice_id`): a short list of English and Spanish voices.
- Error handling and backoff (see [Things that will bite you](#things-that-will-bite-you)).
- Per-customer metering (decision 6).

**Can come later**

- AssemblyAI turn detection as a per-agent option (decision 1).
- Context prompt (`prompt`): one short description of the call, to improve accuracy.
- Changing settings mid-call with `UpdateConfiguration`, for example new key terms at each stage of a call flow.
- Voice Focus (background-noise suppression), PII redaction, and Medical Mode (a paid add-on for medication names).
- More languages: STT covers 32, TTS covers 25.
- EU data residency (`streaming.eu.assemblyai.com`, `tts.eu.assemblyai.com`).
- Cloned voices.

## Two-week plan for three engineers

| | Engineer A | Engineer B | Engineer C |
| - | - | - | - |
| **Week 1** | STT adapter with `mode=manual`, from `voice_loop.py` | TTS adapter with barge-in | Twilio audio path end to end |
| **Week 2** | WebRTC audio path | User settings and metering | Load test at peak new calls per minute, error handling, launch checklist |

I will join a daily 15-minute check-in for both weeks and review the adapter pull requests.

## Things that will bite you

| What goes wrong | Why | What to do |
| - | - | - |
| **A forgotten session is billed for 3 hours** | STT is billed for the time the socket is open, not for audio sent. A session left open closes itself after 3 hours. | Always send `Terminate` on hangup. |
| **The rate limit looks like an auth error** | STT closes with code `1008` and the text `Too many concurrent sessions`. TTS closes with `3009`. | Retry in the next minute, only for that exact text. Any other `1008` is a key or billing problem. |
| **Reconnect loops use up your limit** | Every connect counts against the new-session limit, even if the session then closes. | Back off between reconnects. Never retry in a tight loop. |
| **Audio messages are rejected as too short** | Twilio sends 20 ms frames. STT accepts 20 to 1000 ms per message and works best at 50 to 100 ms. | Send three to five Twilio frames together. |
| **TTS goes quiet mid-call** | A TTS session closes after 120 seconds with no messages, and after 1 hour in any case. | Send `KeepAlive` while a caller is on hold or talking at length. Reconnect on calls over an hour. |
| **The caller interrupts but the agent keeps talking** | Twilio has already buffered audio you sent. | Send `Cancel` to TTS and a `clear` message to Twilio. |
| **The LLM gets a wrong phone number** | Partials are revised as more audio arrives. In my test run a partial read `415-555-5555` before the final corrected it to `415-555-0134`. | Send finals to your LLM, never partials. |
| **A final arrives with no text** | `ForceEndpoint` was sent when nobody had spoken. | Ignore empty finals. |
| **Your turn detector never fires** | In manual mode the turn still ends after 10 seconds of silence (`max_turn_silence`) or 60 seconds of speech. | Treat this as a safety net, and log it when it happens. |

## Lessons from running my own voice agent

I build and run a production voice agent that takes inbound calls. These three cost me time, and none of them is in any API reference.

| What happened | What to do |
| - | - |
| **A 300 ms end-of-turn timer dropped one-word answers** like a quick "hello". | Check your turn detector against short answers before launch. |
| **A dash in a script made two phrases run together when spoken.** It was live for five days, because the tests checked the written text. | Test what the caller hears, not the text you sent. Listen to every scripted line once. |
| **Addresses were misheard.** What fixed it was building the key term list for each call from the street, city and property name on file for that caller. | Let customers fill key terms per call from their own data. |

## Launch checklist

- [ ] A Twilio call and a browser call each complete a full turn, in English and in Spanish.
- [ ] Barge-in stops the agent's speech within one sentence on both audio paths.
- [ ] One-word answers such as "yes" and "hello" are not dropped by your turn detector.
- [ ] Every session sends `Terminate` on hangup, including when the call drops.
- [ ] A load test at your peak new calls per minute passes with no `1008` or `3009` closes.
- [ ] Each call records `session_duration_seconds` and `total_input_char_length` against the right customer.
- [ ] Someone has listened to every scripted line the agent speaks.

## Reference

- STT WebSocket: `wss://streaming.assemblyai.com/v3/ws`
- TTS WebSocket: `wss://tts.us.assemblyai.com/v1/ws`
- Auth: your API key in the `Authorization` header. It stays on your servers.
- Python SDK: `pip install assemblyai`
- List prices: STT $0.45 per hour of session time, TTS $15 per million characters. Your partner agreement sets your actual rates.
- Docs: [turn detection](https://www.assemblyai.com/docs/streaming/turn-detection), [rate limits](https://www.assemblyai.com/docs/streaming/rate-limits), [multilingual](https://www.assemblyai.com/docs/streaming/multilingual-transcription), [TTS quickstart](https://www.assemblyai.com/docs/tts/getting-started/quickstart), [TTS limits](https://www.assemblyai.com/docs/tts/limits)
