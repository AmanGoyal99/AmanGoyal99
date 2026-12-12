# Cadence: 90-day plan

## Vision

In 90 days, AssemblyAI is the default speech-to-text for Cadence's new healthcare and non-English agents, and Cadence sends us 60K hours a month, up from 40K. Becoming the default for every new agent takes longer than 90 days. It is the six-month goal, and the proposal to the head of product asks for it.

## Where we stand

| | Share of Cadence's STT minutes | Hours a month |
| - | - | - |
| Deepgram (default since launch) | 70% | about 233K |
| AssemblyAI (one of five options) | 12% | about 40K |
| All providers | 100% | about 333K |

Cadence has about 2,000 paying customers and has just launched bundled inference, where the default provider carries most of the volume.

## Where we want to go

| | Hours a month | Share of Cadence's STT minutes |
| - | - | - |
| Today | 40K | 12% |
| Day 90 | 60K | 18% |
| Month 6 | 80K | 24% |

The team goal is to double partner revenue in six months. For Cadence that is 80K hours a month, and day 90 is the halfway point. The extra 20K hours is about 1 in 12 of the hours Deepgram carries today.

## Why this is realistic

Three AssemblyAI customers have published results from the same kind of change:

| Customer | What they did | Result |
| - | - | - |
| [Super](https://www.assemblyai.com/customers/super), a voice agent platform for real estate | Switched its phone agents to our streaming model for key term accuracy on names, addresses and contact details | About 30% lower STT cost. Integrated in about a day. |
| [Siro](https://www.assemblyai.com/customers/siro-customer-story), sales coaching | Replaced a legacy STT provider after support tickets built up and customers churned | 90% fewer customer complaints and support tickets |
| [CallRail](https://www.assemblyai.com/customers/callrail-customer-story), call tracking | Built its call transcription on AssemblyAI | Accuracy up by as much as 23%. Customers using its conversation intelligence product doubled. |

## The three phases

```mermaid
flowchart LR
    A["<b>Days 1–30</b><br/>Evidence"] --> B["<b>Days 31–60</b><br/>Trial"] --> C["<b>Days 61–90</b><br/>Segment default"] --> D["<b>Month 6</b><br/>Default for all new agents"]
```

### Days 1–30: evidence strong enough to win a trial

- **Who:** model ecosystem lead, integration engineer, a product manager, solutions team, growth team. Head of product in week 4.
- **We do:** test AssemblyAI against Deepgram on Cadence's own healthcare and non-English calls (phone numbers, names, medication names). Ask solutions and growth which deals and segments they lose to transcription errors.
- **We offer:** we do the testing. A tuned configuration. Early access to upcoming models.
- **Done when:** the head of product agrees to the trial, starting day 31.

### Days 31–60: prove it in production

- **Who:** head of product, solutions team, growth team.
- **We do:** run the trial with AssemblyAI as the default for new healthcare and non-English agents. Review the numbers with Cadence every week.
- **We offer:** volume discount tiers and revenue share. A one-page guide for the solutions team. Our engineer on their enterprise calls.
- **Done when:** entity-error complaints in the Discord fall for trial customers, and the solutions team recommends us on at least 3 deals.

### Days 61–90: make the segment default permanent

- **Who:** head of product, growth team, marketing, Cadence's developer community.
- **We do:** present the trial results and the six-month proposal for all new agents. Run a joint hackathon for healthcare and non-English builders with the growth team. Publish a case study.
- **We offer:** co-marketing budget. Early access to upcoming models, so Cadence launches them the day we do and not two weeks later.
- **A bonus:** I publish the eval results and the case study to my 25,000+ followers on [LinkedIn](https://www.linkedin.com/in/amangoyal99/), mostly founders and tech professionals, and keep posting through month 6.
- **Done when:** AssemblyAI stays the default for new healthcare and non-English agents, and Cadence sends us 60K hours a month.
