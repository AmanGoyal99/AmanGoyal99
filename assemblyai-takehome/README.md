<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/assemblyai-logo-dark.svg">
    <img src="assets/assemblyai-logo-light.svg" alt="AssemblyAI" width="320">
  </picture>
</p>

<h1 align="center">Forward Deployed Engineer, Partnerships: take-home</h1>

<p align="center">
  <b>Aman Goyal</b><br>
  <a href="https://www.linkedin.com/in/amangoyal99/"><img src="https://img.shields.io/badge/LinkedIn-amangoyal99-0A66C2?style=for-the-badge" alt="LinkedIn: amangoyal99"></a>
</p>

<p align="center">
  <a href="https://drive.google.com/file/d/1gT7D3TYBjEBbnbnYIAPYmKKo3jU71IYT/view?usp=sharing"><img src="assets/demo-video-placeholder.svg" alt="Demo video: 10-minute walkthrough" width="640"></a>
</p>

<p align="center"><b><a href="https://drive.google.com/file/d/1gT7D3TYBjEBbnbnYIAPYmKKo3jU71IYT/view?usp=sharing">▶ Watch the demo video</a></b> (10 minutes, with subtitles)</p>

## What's here

| | Deliverable | File |
| - | - | - |
| **Scenario 1: Relay** | Integration guide for Relay's engineers | [scenario-1/INTEGRATION_GUIDE.md](scenario-1/INTEGRATION_GUIDE.md) |
| | Reference implementation: streaming STT and TTS | [scenario-1/voice_loop.py](scenario-1/voice_loop.py) |
| | Extra: accuracy check on hard entities | [scenario-1/entity_eval.py](scenario-1/entity_eval.py) |
| **Scenario 2: Cadence** | 90-day plan, one page | [scenario-2/1-90-day-plan.md](scenario-2/1-90-day-plan.md) |
| | Proposal for Cadence's head of product | [scenario-2/2-proposal-for-head-of-product.md](scenario-2/2-proposal-for-head-of-product.md) |
| | First outreach message | [scenario-2/3-first-outreach.md](scenario-2/3-first-outreach.md) |

Cadence is fictional, so the research findings, targets and revenue figures in the proposal and the Discord counts in the outreach are illustrative. The customer results from Super, Siro, CallRail, Retell AI and LiveKit are real and linked.

## Scenario 1: what the code does

`voice_loop.py` runs one turn of a phone call from start to finish, with no microphone and no Twilio account.

```mermaid
flowchart LR
    A["<b>1. Caller speaks</b><br/>8 kHz mu-law,<br/>the format Twilio sends"] --> B["<b>2. AssemblyAI STT</b><br/>manual mode,<br/>partial transcripts"] --> C["<b>3. ForceEndpoint</b><br/>stands in for Relay's<br/>own turn detector"] --> D["<b>4. Reply text</b><br/>stubbed LLM"] --> E["<b>5. AssemblyAI TTS</b><br/>speaks in the<br/>caller's language"]
```

### Run it

You need Python 3.10 or later and an AssemblyAI API key. A free account is enough.

```bash
cd scenario-1
```

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

```bash
export ASSEMBLYAI_API_KEY=your-key
```

```bash
python voice_loop.py
```

```bash
python voice_loop.py spanish
```

It prints the partial and final transcripts and saves `caller.wav` and `reply.wav`, so you can hear both sides of the call.

A free AssemblyAI account can start 5 new sessions a minute, and each run uses 3. Wait a minute between runs.

### Design choices

| Choice | Why |
| - | - |
| One short file | A partner engineer can read it in five minutes and lift `transcribe()` and `speak()` into their own adapters. |
| Official Python SDK, async | Relay runs its own Python orchestration, and a voice backend is async. |
| 8 kHz mu-law in both directions | 70% of Relay's calls are Twilio. No transcoding is needed. |
| `mode="manual"` | Relay runs its own VAD and turn detection. |
| No language setting on STT | The model handles English and Spanish on its own and reports which one it heard. |

## Extra: an accuracy check on hard entities

Voice agents fail on names, addresses and numbers. `entity_eval.py` checks ten such phrases in my own voice, with and without key terms.

| | No key terms | With 7 key terms |
| - | - | - |
| **Correct** | **7 of 10** | **9 of 10** |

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

- **With no setup, the model got 7 of 10**, including the phone number, the medication and an uncommon name.
- **Seven key terms took it to 9 of 10.** They fixed an unusual street name and made "Three S" come out as "3S".
- **The email address was wrong both times.** Key terms do not help there. An agent should read an email back and ask the caller to confirm it.

Limits: ten phrases, one speaker, a laptop microphone instead of phone audio. It shows the method I would run on a partner's own calls. It is not a benchmark.

To run it yourself, with the same setup as above:

```bash
python entity_eval.py record
```

```bash
python entity_eval.py run
```

## Scenario 2: the plan in one picture

```mermaid
flowchart LR
    A["<b>Days 1–30</b><br/>Evidence on<br/>Cadence's own calls"] --> B["<b>Days 31–60</b><br/>Trial: default for healthcare<br/>and non-English agents"] --> C["<b>Days 61–90</b><br/>Segment default<br/>made permanent"] --> D["<b>Month 6</b><br/>Default for<br/>all new agents"]
```

The first outreach goes to Cadence's model ecosystem lead and asks for calls to test, not for the default. The proposal reaches the head of product in week 4, once there is evidence to show.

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
- **The direction of Scenario 2.** The first drafts of the plan and proposal read like a sales pitch. I reset them: a vision first, evidence before asking for the default, a result and a number for each stage, and Cadence's growth as the headline.
- **Experience the AI did not have.** The per-call key terms recommendation and the turn-timing and spoken-text warnings in the guide come from a voice agent I built and run.

## About me

I build and run a production voice agent that handles inbound calls for a real estate business, which is where the warnings in the integration guide come from.

I write on [LinkedIn](https://www.linkedin.com/in/amangoyal99/) for more than 25,000 followers, mostly founders and tech professionals, with at least 3 million impressions a year.
