# AssemblyAI take-home: Forward Deployed Engineer, Partnerships

Aman Goyal

## What's here

| Scenario | Deliverable | File |
| - | - | - |
| 1. Onboarding Relay | Integration guide for Relay's engineers | [scenario-1/INTEGRATION_GUIDE.md](scenario-1/INTEGRATION_GUIDE.md) |
| | Reference implementation: streaming STT + TTS | [scenario-1/voice_loop.py](scenario-1/voice_loop.py) |
| | Small entity-accuracy check | [scenario-1/entity_eval.py](scenario-1/entity_eval.py) |
| 2. Becoming Cadence's default | 90-day plan, one page | [scenario-2/1-90-day-plan.md](scenario-2/1-90-day-plan.md) |
| | Proposal for Cadence's head of product | [scenario-2/2-proposal-for-head-of-product.md](scenario-2/2-proposal-for-head-of-product.md) |
| | First outreach message | [scenario-2/3-first-outreach.md](scenario-2/3-first-outreach.md) |

The proposal is written as it would be sent in week 4, after a month of research with Cadence. Cadence is fictional, so the research findings, targets and revenue figures in it are illustrative. The Discord thread counts in the first outreach are the same illustrative figures. That covers the Discord thread counts, the 500-call test and its error rates, the key term, language and go-live figures, and the assumptions behind the revenue numbers (300 new healthcare agents a month, $1,500 a month per live agent, STT cost at list price). The customer results from Super, Siro and CallRail are real and linked.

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

On a free AssemblyAI account you can start 5 new sessions a minute, and each run uses 3, so wait a minute between repeated runs.

## A small accuracy check on hard entities

Voice agents fail on names, addresses and numbers. `entity_eval.py` checks ten such phrases in my own voice, transcribed with and without key terms. This is the result of one run:

```bash
python entity_eval.py record    # read ten phrases into your microphone
python entity_eval.py run       # transcribe and score them
```

| Entity | No key terms | With key terms |
| - | - | - |
| County Road 3S | ❌ The park is on County Road Three S. | ✅ The park is on County Road 3S. |
| Farm to Market 1488 | ✅ I— it's just off Farm to Market 1488. | ✅ I— it's just off Farm to Market 1488. |
| 936-555-0142 | ✅ My call number is 936-555-0142. | ✅ My call number is 936-555-0142. |
| 14207 Kuykendahl | ❌ The address is 14207 Kai Kendall Road. | ✅ The address is 14207 Kuykendahl Road. |
| Siobhan Nguyen | ✅ My name is Siobhan Nguyen. | ✅ My name is Siobhan Nguyen. |
| Waxahachie | ✅ The lot is in Waxahachie, Texas. | ✅ The lot is in Waxahachie, Texas. |
| Pecan Grove | ✅ It's the Pecan Grove Mobile Home Park. | ✅ It's the Pecan Grove Mobile Home Park. |
| 3B, not 3D | ✅ I am in unit 3B, not 3D. | ✅ I am in unit 3B, not 3D. |
| metoprolol | ✅ I take metoprolol every morning. | ✅ I take metoprolol every morning. |
| j.okafor82@gmail.com | ❌ Email me at j.oka482@gmail.com. | ❌ Email me at j.oka482@gmail.com. |
| **Correct** | **7/10** | **9/10** |

What it shows:

- **With no setup, the model got 7 of 10**, including the phone number, the medication and an uncommon name.
- **Seven key terms took it to 9 of 10.** They fixed an unusual street name ("Kai Kendall" to "Kuykendahl") and made "Three S" come out as "3S", which was heard correctly but written differently.
- **The email address was wrong both times.** Key terms do not help there. An agent should read an email or number back and ask the caller to confirm it.

Limits: ten phrases, one speaker, laptop microphone instead of phone audio. It shows the method I would run on a partner's own calls. It is not a benchmark.

## Design choices in the code

- **One short file.** A partner engineer should be able to read all of it in five minutes and lift the two functions, `transcribe()` and `speak()`, into their own adapters.
- **Official Python SDK, async.** Relay runs its own Python orchestration, and a voice backend is async.
- **Telephony audio from the start.** 70% of Relay's calls are Twilio, so the example uses 8 kHz mu-law in both directions with no transcoding.
- **`mode="manual"`** because Relay runs its own VAD and turn detection.
- **No language setting on STT.** The model handles English and Spanish on its own and reports which one it heard.

## How I used AI tools

I used Claude Code throughout.

**Where it helped**

- Reading AssemblyAI's docs and the Python SDK source, and pulling out the facts the guide depends on: manual mode, the new-sessions-per-minute limit, billing by session time.
- Drafting the reference code, the accuracy check and the written deliverables.

**Where I had to step in**

- **Running it for real.** The AI's sandbox could not open WebSockets, so nothing was verified against the live API until I ran it on my machine.
- **A wrong result.** The first accuracy run scored 0 out of 10. The cause was the recording script the AI wrote, which put the clips out of step with the phrases, not the model. I re-recorded with a fixed script before trusting any number.
- **A hidden bug.** A crash on a 16.7 ms audio message showed that the reference code could also fail at random, because AssemblyAI rejects messages under 20 ms. Both scripts now pad the audio.
- **Simplicity.** I asked for one short file I could explain line by line, instead of a larger framework-style example.
- **Experience the AI did not have.** The per-call key terms recommendation, the turn-timing and spoken-text warnings, and the "I have been Cadence's customer" framing come from a voice agent I built and run.
