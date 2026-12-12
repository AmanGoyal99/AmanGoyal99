# Proposal: make AssemblyAI the default speech-to-text in Cadence's bundle

**For:** Cadence's head of product
**Ask:** a 30-day test with AssemblyAI as the default for new healthcare and non-English agents, then the default for all new agents if it meets the bar below.

## Why revisit the default now

Your default STT provider was chosen at launch and has not been reviewed since. Three things have changed:

1. **Your customers are telling you what is wrong.** The recurring complaint in your Discord is agents getting phone numbers, names and medication names wrong. Those are the words a call exists to capture.
2. **Your growth is in healthcare and non-English markets,** where those errors cost the most.
3. **With bundled inference, STT is now your cost and your quality.** The default provider carries most of the bundle's volume, so this one setting drives both your margin and your customers' first impression.

## What Cadence gets

**1. Fewer errors on the things your customers complain about**

- On your own calls: *[result of the eval run with your model ecosystem team in days 1–30 goes here: entity error rate on phone numbers, names and medication names, AssemblyAI versus your current default, on the same audio.]*
- Phone numbers and IDs: the model keeps a turn open while a caller reads a number out in chunks, so the number arrives whole. Our published missed-entity rate on phone numbers is 1.7%.
- Medication names: Medical Mode is built for generic and brand-name medications, and we sign a BAA for PHI.
- Non-English: 32 languages, including callers who switch language mid-sentence, with no configuration.

**2. A better margin on every bundled minute**

- Volume discount tiers tied to the share of bundled minutes we carry. The more of the bundle we serve, the lower your cost per hour.
- Revenue share on bundled usage.

**3. Almost no engineering work, and no lock-in**

- We have been integrated for two years and your team ships our new models within two weeks.
- Changing the default is a configuration change. Deepgram and the other providers stay in the dropdown, and existing agents are untouched.

**4. Help selling**

- Early access to upcoming models, so Cadence can launch them the same day we do.
- Co-marketing: a joint case study, a launch announcement, and a joint hackathon for builders in healthcare and non-English markets.
- A named engineer (me) for your solutions team on enterprise deals.

## Others who made this change

| Company | What they did | Result |
| - | - | - |
| [Super](https://www.assemblyai.com/customers/super), a voice agent platform for real estate | Switched its phone agents to our streaming model for key term accuracy on names, addresses and contact details | About 30% lower STT cost. Integrated in about a day. |
| [Siro](https://www.assemblyai.com/customers/siro-customer-story), sales coaching | Replaced a legacy STT provider after support tickets built up and customers churned | 90% fewer customer complaints and support tickets |
| [CallRail](https://www.assemblyai.com/customers/callrail-customer-story), call tracking | Moved its call transcription to AssemblyAI | Accuracy up by as much as 23%. Customers using its conversation intelligence product doubled. |

## The test

| | |
| - | - |
| **Scope** | New agents in healthcare and non-English markets get AssemblyAI as the default. Everything else stays as it is. |
| **Length** | 30 days. |
| **Bar to pass** | Entity-error complaints and support tickets from test customers are lower than the comparison group, with no increase in response latency or provider switching. We agree the exact numbers before starting. |
| **If it passes** | AssemblyAI becomes the default for all new agents in the bundle, and we agree a six-month roadmap for the next domains to win together. |
| **If it fails** | You switch the default back the same day. We share what we learned. |

## What I need from you

A decision on running the test, and one person on your team to agree the pass bar with me.
