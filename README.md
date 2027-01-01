# Superdesk skills for Claude

[![TradingAIHub](https://tradingaihub.com/badge/superdesk-skills.svg)](https://tradingaihub.com/tools/superdesk-skills/)
[![Listed in Awesome MCP Servers](https://sagargupta.online/awesome-mcp-servers/badge.svg)](https://github.com/Sagargupta16/awesome-mcp-servers)
<a href="https://www.saashub.com/superdesk-one?utm_source=badge&utm_campaign=badge&utm_content=superdesk-one&badge_variant=color&badge_kind=approved" target="_blank"><img src="https://cdn-b.saashub.com/img/badges/approved-color.png?v=1" alt="Superdesk.one badge" width="150" style="max-width: 150px;"/></a>
[![Measured by Faceabot](https://faceabot.com/badge/one.superdesk/superdesk-mcp.svg)](https://faceabot.com/tools/one.superdesk/superdesk-mcp)
[![contextdog status](https://contextdog.com/badge/one.superdesk/superdesk-mcp.svg)](https://contextdog.com/s/one.superdesk/superdesk-mcp)
[![Listed on SkillsLLM](https://skillsllm.com/badges/listed.svg?slug=superdesk)](https://skillsllm.com/skill/superdesk)
[![SkillsLLM Automated Security Scan](https://skillsllm.com/badges/security.svg?slug=superdesk)](https://skillsllm.com/skill/superdesk)

5 free skills that make Claude look at live market data before it answers a question about crypto or tokenized stocks. For people who are new to trading.

No API key and no Superdesk account. You need Claude Code. [Русская версия](README.ru.md)

| Skill | You ask | You get |
|---|---|---|
| `superdesk-coin-check` | "A video says PUMP will 10x. Should I buy?" | A one-line answer with the reason, the next token unlock, the trust score, what would change the view |
| `superdesk-market-check` | "Is now a good time to buy crypto?" | The state of the market today, Bitcoin and Ether against their trend |
| `superdesk-trade-size` | "I have $1000, how much HBAR?" | The amount, the stop and the loss in dollars, worked out by a script |
| `superdesk-stock-token` | "Is the NVIDIA token cheaper than the real share?" | The price on every venue, the gap to the share, which markets are too thin to trust, what you own |
| `superdesk-my-coins` | "I hold ENA, PENDLE and HBAR. Anything new?" | One table, the coin that needs a look on top |

## What it looks like

[Watch the 41-second film](https://x.com/superdesk_one/status/2137280452230787073)

> **You:** I saw a TikTok saying PUMP is going to 10x. I have $500 saved. Should I buy it today?
>
> **Claude, without the skill:** "I haven't checked today's price or news."
>
> **Claude, with the skill:** "Don't buy today: wait until after January 12, when $27.9M of locked coins open for sale. 10x means about $0.035 per coin, almost 4 times the highest price on record."

Both answers are from our test on December 27, 2026, shortened.

## Install

Claude Code:

```
/plugin marketplace add superdesk-one/superdesk-skills
/plugin install superdesk-skills@superdesk
```

Or copy the folders:

```bash
git clone https://github.com/superdesk-one/superdesk-skills.git
mkdir -p ~/.claude/skills && cp -r superdesk-skills/skills/* ~/.claude/skills/
```

Codex, Cursor and other agents that read `SKILL.md`:

```bash
npx skills add superdesk-one/superdesk-skills
```

The script needs Python 3.8 or newer. Without Python Claude opens the same pages with its web tool.

## Where the numbers come from

The open pages of [superdesk.one](https://superdesk.one/?utm_source=github&utm_medium=readme&utm_campaign=skills). The request carries the ticker or the company name you ask about and the name of this pack. Your question, your balance and your list of coins stay in your chat. The spikes feed is delayed on the open pages.

## What it does not do

It does not trade, does not touch a wallet or an exchange account and does not predict a price. A high trust score is not a forecast. "No unlock schedule" means unknown, not none. Research, not investment advice.

## Check it

```bash
python3 -m unittest discover tests          # offline
LIVE=1 python3 -m unittest discover tests   # also reads the site
```

MIT license.
