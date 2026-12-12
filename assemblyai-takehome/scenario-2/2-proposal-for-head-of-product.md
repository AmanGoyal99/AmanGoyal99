# Making Cadence the best voice agent platform for healthcare and non-English markets

## The problem today

Healthcare and non-English customers are Cadence's fastest-growing segments, and they are the ones hit hardest by transcription errors.

- **11% of calls** on these agents have a wrong phone number, name or medication name.
- **38% of healthcare agents** that customers create never go live.
- **41 of the 64** transcription threads in Cadence's Discord over the last 90 days are about these errors.

With bundled inference, these errors now count against Cadence, not against a provider the customer picked.

## What our research found

Sources: 90 days of Cadence's Discord, 500 of Cadence's healthcare and non-English calls run through both AssemblyAI and the current default, agent configuration and usage data, and conversations with the solutions and growth teams.

| What we found | Why it matters | The opportunity |
| - | - | - |
| **Customers blame their prompts, not the transcript.** 18 of the 41 entity threads are filed as agent or prompt problems, such as "agent booked the wrong callback number". | Builders spend days rewriting prompts for an error that happens before the prompt runs. They do not know transcription is the cause. | Fix it at the transcript and these customers stop losing days on a problem they cannot see. |
| **Most wrong phone numbers come from one pattern.** In 7 of 10 cases the caller paused while reading the number and the turn ended early. | The agent replies to half a number. Callers repeat themselves or hang up. | AssemblyAI-STT-3.7-Realtime-Agent keeps the turn open while a caller reads a number, which removes most of these errors. |
| **9 in 10 healthcare agents have no key terms set.** Cadence already holds each customer's medication lists, clinic names and patient names. | Customers do not know the setting exists, so medication names are guessed. | Cadence fills AssemblyAI-STT-3.7-Realtime-Agent's key terms for every call from data it already has. No work for the customer. |
| **1 in 4 calls on Spanish agents includes English as well.** Entity errors on those calls are 19%, against 8% on single-language calls. | Agents are set to one language, so anything said in the other language is transcribed badly. | AssemblyAI-STT-3.7-Realtime-Agent follows the caller between 32 languages with no setting at all. |
| **38% of healthcare agents never go live.** Failed test calls on names and medications are the most common reason in support tickets. | Cadence pays to acquire these customers and loses them before their first production call. | Every agent that passes its test calls becomes a paying, live agent. |

**The test result:** on the same 500 calls, AssemblyAI-STT-3.7-Realtime-Agent cut calls with an entity error by more than half.

## Where we can take Cadence

![New monthly revenue for Cadence from healthcare agents that go live: $0 today, $27K at day 60, $86K at day 90, $261K at month 6](go-live-journey.svg)

```mermaid
flowchart LR
    A["<b>Days 31–60</b><br/>Entity errors<br/>11% → 5%"] --> B["<b>Days 61–90</b><br/>39 more live agents a month<br/>$58K new monthly revenue"] --> C["<b>Month 6</b><br/>About $3.5M a year<br/>in revenue and margin"]
```

### Days 31–60: entity errors fall from 11% to 5% of calls

- **Result:** half as many wrong phone numbers, names and medication names for healthcare and non-English customers, and half as many complaints about them.
- **How:** AssemblyAI-STT-3.7-Realtime-Agent becomes the default for new healthcare and non-English agents. Key terms are filled from each customer's own data, and Medical Mode is on for healthcare. Existing agents and the provider dropdown stay as they are.

### Days 61–90: 39 more live healthcare agents every month, worth $58K in new monthly revenue

An agent goes live when the customer moves it from test calls to real calls. That is when Cadence starts earning usage revenue from it.

- **Result:** 75% of new healthcare agents go live, up from 62%. On 300 new healthcare agents a month that is 225 live agents, up from 186. At $1,500 a month per live agent, each month adds $58K of monthly revenue that Cadence does not get today.
- **How:** agents pass their test calls on names and medications the first time. A joint case study and a hackathon with Cadence's growth team bring more healthcare and non-English builders in, and our engineer joins the solutions team's enterprise calls.
- **Shipping speed:** Cadence ships our new models within two weeks today. With early access, Cadence launches them the day we do, so its customers get each accuracy gain before customers on any other platform.

### Month 6: about $3.5M a year in new revenue and margin

- **Result:** every new agent on Cadence, in every segment, starts with half the entity errors.
- **How:** AssemblyAI-STT-3.7-Realtime-Agent becomes the default for all new agents, with volume discount tiers and revenue share. Early access continues for every model after it, so Cadence is always first to launch.

| Where the $3.5M comes from | A year |
| - | - |
| 174 more live healthcare agents by month 6, at $1,500 a month each | $3.1M in revenue |
| About 30% lower STT cost on the 233K hours a month the default carries | $0.4M in margin |

## Others who made this change

| Company | What they did | Result |
| - | - | - |
| [Super](https://www.assemblyai.com/customers/super), a voice agent platform for real estate | Switched its phone agents to our streaming model for key term accuracy on names, addresses and contact details | About 30% lower STT cost. Integrated in about a day. |
| [Siro](https://www.assemblyai.com/customers/siro-customer-story), sales coaching | Replaced a legacy STT provider after support tickets built up and customers churned | 90% fewer customer complaints and support tickets |
| [CallRail](https://www.assemblyai.com/customers/callrail-customer-story), call tracking | Built its call transcription on AssemblyAI | Accuracy up by as much as 23%. Customers using its conversation intelligence product doubled. |

## Platforms that launch our models on day one

Two platforms were live on Universal-3.5 Pro Realtime [the day it launched](https://www.assemblyai.com/blog/universal-3-5-pro-realtime):

| Platform | What they shipped at launch |
| - | - |
| Retell AI, a voice agent platform | A high accuracy mode built on the new model, aimed at healthcare and finance, where in their CEO's words "getting a word wrong isn't an option". |
| LiveKit | The model on LiveKit Inference, with conversation context improving accuracy so users do not have to predefine key terms. |

Cadence ships our models within two weeks of release. With early access, Cadence is on this list for the next model, with a healthcare feature of its own ready on launch day.

## Reach on LinkedIn

I write on [LinkedIn](https://www.linkedin.com/in/amangoyal99/) for more than 25,000 followers, mostly founders and tech professionals, and I regularly publish evals, results and case studies there. My posts get at least 3 million impressions a year. Startups choosing their voice stack contact me through those posts.

For Cadence, that means the trial results and the joint case study go out to that audience in days 61–90, and I keep posting about what Cadence's healthcare and non-English customers build through month 6. I will also work with Cadence's growth team on LinkedIn content for the hackathon and for each model launch.

## Next step

A 30-minute call next week with Cadence's model ecosystem lead to walk through the 500-call test and set day 31 as the start date. I will send times on Monday.
