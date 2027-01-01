# Навыки Superdesk для Claude

[![TradingAIHub](https://tradingaihub.com/badge/superdesk-skills.svg)](https://tradingaihub.com/tools/superdesk-skills/)
[![Listed in Awesome MCP Servers](https://sagargupta.online/awesome-mcp-servers/badge.svg)](https://github.com/Sagargupta16/awesome-mcp-servers)
<a href="https://www.saashub.com/superdesk-one?utm_source=badge&utm_campaign=badge&utm_content=superdesk-one&badge_variant=color&badge_kind=approved" target="_blank"><img src="https://cdn-b.saashub.com/img/badges/approved-color.png?v=1" alt="Superdesk.one badge" width="150" style="max-width: 150px;"/></a>
[![Measured by Faceabot](https://faceabot.com/badge/one.superdesk/superdesk-mcp.svg)](https://faceabot.com/tools/one.superdesk/superdesk-mcp)
[![contextdog status](https://contextdog.com/badge/one.superdesk/superdesk-mcp.svg)](https://contextdog.com/s/one.superdesk/superdesk-mcp)
[![Listed on SkillsLLM](https://skillsllm.com/badges/listed.svg?slug=superdesk)](https://skillsllm.com/skill/superdesk)
[![SkillsLLM Automated Security Scan](https://skillsllm.com/badges/security.svg?slug=superdesk)](https://skillsllm.com/skill/superdesk)

5 бесплатных навыков. С ними Claude сначала смотрит живые данные рынка, а потом отвечает на вопрос о крипте и токенизированных акциях. Для новичков.

Без API-ключа и без аккаунта Superdesk. Нужен Claude Code. [English](README.md)

| Навык | Вы спрашиваете | Вы получаете |
|---|---|---|
| `superdesk-coin-check` | «В чате советуют PENDLE на все 300 долларов. Брать?» | Ответ одной строкой с причиной, ближайший разлок, оценка доверия и что изменит мнение |
| `superdesk-market-check` | «Сейчас хорошее время покупать?» | Состояние рынка сегодня, Bitcoin и Ether относительно тренда |
| `superdesk-trade-size` | «У меня $1000, сколько HBAR взять?» | Сумма, стоп и убыток в долларах. Считает скрипт |
| `superdesk-stock-token` | «Токен NVIDIA дешевле самой акции?» | Цена на каждой площадке, разница с акцией, где почти не торгуют и что вы на самом деле покупаете |
| `superdesk-my-coins` | «Держу ENA, PENDLE и HBAR. Что нового?» | 1 таблица, сверху монета, на которую стоит посмотреть |

## Установка в Claude Code

```
/plugin marketplace add superdesk-one/superdesk-skills
/plugin install superdesk-skills@superdesk
```

Codex, Cursor и другие агенты: `npx skills add superdesk-one/superdesk-skills`.

Скрипту нужен Python 3.8 или новее. Без него Claude откроет те же страницы сам.

## Откуда числа

С открытых страниц [superdesk.one](https://superdesk.one/ru/?utm_source=github&utm_medium=readme&utm_campaign=skills). В запросе уходит только тикер или название компании и название набора. Ваш вопрос, сумма и список монет остаются в чате. Лента всплесков на открытых страницах идёт с задержкой.

## Чего навыки не делают

Не торгуют, не трогают кошелёк и биржу, не предсказывают цену. Это разбор, а не инвестиционный совет.

Лицензия MIT.
