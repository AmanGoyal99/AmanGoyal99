# AssemblyAI take-home: Forward Deployed Engineer, Partnerships

Aman Goyal

## What's here

| Scenario | Deliverable | File |
| - | - | - |
| 1. Onboarding Relay | Integration guide for Relay's engineers | [scenario-1/INTEGRATION_GUIDE.md](scenario-1/INTEGRATION_GUIDE.md) |
| | Reference implementation: streaming STT + TTS | [scenario-1/voice_loop.py](scenario-1/voice_loop.py) |
| 2. Becoming Cadence's default | 90-day plan, one page | [scenario-2/1-90-day-plan.md](scenario-2/1-90-day-plan.md) |
| | Proposal for Cadence's head of product | [scenario-2/2-proposal-for-head-of-product.md](scenario-2/2-proposal-for-head-of-product.md) |
| | First outreach message | [scenario-2/3-first-outreach.md](scenario-2/3-first-outreach.md) |

Video walkthrough: *[link]*

## Run the reference implementation

```bash
cd scenario-1
pip install -r requirements.txt
export ASSEMBLYAI_API_KEY=your-key
python voice_loop.py            # English caller
python voice_loop.py spanish    # Spanish caller
```

It simulates one turn of a phone call, with no microphone or Twilio account:

1. A caller line is synthesized as 8 kHz mu-law, the audio format Twilio sends.
2. The audio is streamed to AssemblyAI streaming STT in `manual` mode.
3. A `ForceEndpoint` message stands in for Relay's own turn detector and returns the final transcript.
4. A stubbed LLM reply is spoken by AssemblyAI TTS in the language the caller used.

It prints the transcript and saves `caller.wav` and `reply.wav` so you can hear both sides.

## Design choices in the code

- **One short file.** A partner engineer should be able to read all of it in five minutes and lift the two functions, `transcribe()` and `speak()`, into their own adapters.
- **Official Python SDK, async.** Relay runs its own Python orchestration, and a voice backend is async.
- **Telephony audio from the start.** 70% of Relay's calls are Twilio, so the example uses 8 kHz mu-law in both directions with no transcoding.
- **`mode="manual"`** because Relay runs its own VAD and turn detection.
- **No language setting on STT.** The model handles English and Spanish on its own and reports which one it heard.

## How I used AI tools

*[To complete before submitting.]*

- **Where they helped:** Claude Code read the AssemblyAI docs and Python SDK source, and drafted the reference code and the written deliverables.
- **Where I stepped in:** *[your own account of what you changed, rejected or decided]*
