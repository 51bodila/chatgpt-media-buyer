# ChatGPT Media Buyer

**GPT-6.3 Astra just solved Meta Ads forever. Let your ChatGPT run your company's marketing and fire your media buyers.**

It plans your campaign, studies competitors, writes the ads, reads your numbers every week and tells you what to pause, what to keep and where to add money. You make the final call and press the button. Works with Claude too.

## Start

Paste this into Codex (GPT-6.3 Astra) or Claude Code:

```text
Get https://github.com/51bodila/chatgpt-media-buyer onto my computer, open that folder and read AGENTS.md.
You are my media buyer. Show me the demo first, then ask me what you need to know about my business.
Explain everything in simple words and run the commands yourself.
```

No ad account connection needed. One exported file is enough. More help: [START-HERE.md](START-HERE.md)

## What you get every week

From the demo shop (made-up numbers):

> **1. PAUSE: Plain product photo**
> Spent 96 USD, no sales. You break even at 24 USD. Chance that this is only bad luck: about 1.8%.
>
> **2. REFRESH: Customer unboxing**
> People see it more often (2.0 to 2.8 times), click less (1.40% to 0.80%) and a sale costs more (15.12 to 23.60 USD).
>
> **3. NEW VERSIONS: Desk mess before and after**
> 21 sales at 12 USD each, clearly under your target of 18 USD.

You answer yes or no. It writes down every answer and later shows what happened.

## What it does

| Job | Skill |
|---|---|
| Works out what one sale may cost you | [business-setup](.agents/skills/business-setup/SKILL.md) |
| Finds angles your competitors don't use | [competitor-research](.agents/skills/competitor-research/SKILL.md) |
| Writes the full campaign plan | [campaign-plan](.agents/skills/campaign-plan/SKILL.md) |
| Makes hooks, texts, picture and video briefs | [ad-creative](.agents/skills/ad-creative/SKILL.md) |
| Looks for rule problems before Meta does | [policy-check](.agents/skills/policy-check/SKILL.md) |
| Goes through the last check before you turn ads on | [launch-check](.agents/skills/launch-check/SKILL.md) |
| Gives up to 5 decisions a week | [weekly-decisions](.agents/skills/weekly-decisions/SKILL.md) |
| Checks if your sales are counted right | [tracking-check](.agents/skills/tracking-check/SKILL.md) |

## What you do

Export a report once a week, say yes or no, click in Ads Manager. That's it.

## Why you can give it your numbers

- It never publishes, pauses, changes or pays for anything.
- It doesn't call an ad bad when the data is too thin. A script does the math, not the model's gut.
- Every rule says if it comes from [Meta](rules/meta-official.md) or from [us](rules/rules-of-thumb.md).
- Your files stay in `my-business/`, and Git ignores that folder. The AI app you use still reads what you give it.
- It never asks for passwords, tokens or cards.

## How it connects

The exported file is the default. The look-only connection to Meta's own connector is the second mode, and it is optional. It follows Meta's official documentation, read on 20 Dec 2026.

| You use | Exported file | Look-only connector |
|---|---|---|
| Claude | Every plan | Plans with custom connectors: Free (one connector), Pro, Max, Ultra, Team, Enterprise per Claude's page. [Steps](connect/claude.md) |
| ChatGPT | Every plan | Business and Enterprise/Edu on web per OpenAI. Plus and Pro are not named, do not count on it. [Steps](connect/chatgpt.md) |
| Codex | Every plan | Advanced, sign-in problems reported. [Steps](connect/codex-advanced.md) |

Cost: Meta says there is no additional cost from Meta to connect, and your AI tool's own subscription terms still apply. Neither OpenAI's nor Claude's connector pages name a price. The exported file is free.

Look only, two locks. In Codex the [example config](connect/codex-config.example.toml) offers the agent read tools only. In Claude and ChatGPT the hard lock is Meta's own rule in Business Suite, which you turn on yourself. On top of that the agent follows [one allow list and one block list](connect/look-only-tools.json), and stops if it cannot confirm that write tools are blocked.

## Checked

- 37 of 37 automated checks pass, including messy exports, overlapping weeks and sales numbers that don't add up.
- First setup and weekly decisions were run live in Codex with GPT-6.3 Astra and in Claude Code on the demo shop.
- The account connection is built on Meta's own connector and its official documentation.

## What it can't do

It can't promise more sales than a human buyer. It can't see your stock, your bank account or why people buy, so tell it what changed. It isn't made by or linked to Meta, OpenAI or Anthropic.

## For the curious

`python scripts/media_buyer.py demo` runs the demo. Python 3.9 or newer, nothing to install. Tests: `python -m unittest discover tests`. All sources: [SOURCES.md](SOURCES.md). License: [MIT](LICENSE).
