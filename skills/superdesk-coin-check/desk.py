#!/usr/bin/env python3
"""Reads the open pages of superdesk.one and does the position maths. Python 3.8+, nothing to install.

  desk.py coin PUMP ENA      what the desk shows on each coin (up to 10)
  desk.py market             the market regime, Bitcoin and Ether
  desk.py spikes [PUMP]      latest volume spikes, delayed for guests
  desk.py size --account 1000 --entry 0.06 --stop 0.054 [--risk 1] [--fee 0.1]

Sends nothing but the page address: no account, no key, no file is written.
The page text is printed as the page has it, so a redesign cannot turn into a wrong number.
"""
import argparse
import datetime as dt
import html
import re
import sys
import time
import urllib.error
import urllib.request

SITE = "https://superdesk.one"
AGENT = "superdesk-skills/1.0 (bot; +https://superdesk.one)"
BLOCKS = r"</?(?:tr|p|div|h\d|li|section|table|br|dt|dd|article|header|footer)\b[^>]*>"
NOISE = re.compile(r'superdesk-|sd-bar:|->|aria-|^[★?×↑/·\-]$|^(Docs|Sort|Choose a column|Read more|Copy|Favorites only|Favorite)$')


def get(path):
    request = urllib.request.Request(SITE + path, headers={"User-Agent": AGENT, "Accept-Language": "en"})
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(request, timeout=25) as answer:
                return answer.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            if attempt == 2:
                raise SystemExit(f"superdesk.one answered {error.code} for {path}. No data: say so, do not guess.")
        except OSError as error:
            if attempt == 2:
                raise SystemExit(f"superdesk.one did not answer for {path} ({error}). No data: say so, do not guess.")
        time.sleep(1)


def lines(page):
    """The main part of the page as text, a table row or a paragraph per line."""
    start, end = page.find("<main"), page.find("</main>")
    text = page[start:end] if 0 <= start < end else page
    text = re.sub(r"(?is)<(script|style|svg|template|dialog)\b.*?</\1>", " ", text)
    text = re.sub(r"(?i)</t[dh]>", " | ", text)
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub("(?i)" + BLOCKS, "\n", text)))
    out = []
    for line in text.split("\n"):
        line = re.sub(r"[\s\u2060]+", " ", line).strip(" |")
        if line and not NOISE.search(line) and (not out or out[-1] != line):
            out.append(line)
    return out


def between(rows, first, last):
    """Rows from the one that starts with `first` to the one before `last`. A marker the page lost: all the rows."""
    start = next((i for i, row in enumerate(rows) if row.startswith(first)), None)
    if start is None:
        return rows
    end = next((i for i, row in enumerate(rows[start:], start) if row.startswith(last)), len(rows))
    return rows[start:end]


def price_age(rows, now):
    for row in rows:
        found = re.search(r"price at (\d\d):(\d\d) UTC", row)
        if found:
            at = now.replace(hour=int(found[1]), minute=int(found[2]), second=0, microsecond=0)
            minutes = int((now - (at if at <= now else at - dt.timedelta(days=1))).total_seconds() // 60)
            return f"PRICE AGE: {minutes // 60} h {minutes % 60} min" + (" - OLD: get a fresh price before you quote it" if minutes > 60 else "")
    return "PRICE AGE: unknown - check the price elsewhere"


def link(path, campaign):
    return f"{SITE}{path}?utm_source=claude&utm_medium=skill&utm_campaign={campaign}"


def coin(tickers):
    now = dt.datetime.now(dt.timezone.utc)
    for ticker in dict.fromkeys(t.strip("$ ").lower() for t in tickers[:10]):
        print(f"\n=== {ticker.upper()} ===")
        if not re.fullmatch(r"[a-z0-9.\-]{1,20}", ticker):
            print("Not a ticker. Ask for the short name, like SOL.")
            continue
        path = f"/coins/{ticker}/"
        page = get(path)
        if page is None:
            print("NO PAGE: Superdesk does not track this coin. That is not a verdict: nothing is known here.")
            continue
        rows = lines(page)
        body = between(rows, "Price", "Links and contracts")
        if body != rows:
            radar = between(rows, "Where ", "Keep ")
            body += radar if radar != rows else []
        print("NAME:", next((r for r in rows if "·" in r and len(r) < 60), ticker.upper()))
        print(price_age(rows, now))
        print("\n".join(body))
        print("PAGE:", link(path, "coin"))


def market():
    rows = lines(get("/radar/market-regime/") or "")
    print("=== MARKET REGIME ===")
    print("\n".join(between(rows, "Now:", "The index and the market")[:12]))
    print("\n".join(between(rows, "How to read the zones", "Pearson")[:12]))
    print("PAGE:", link("/radar/market-regime/", "market"))
    coin(["btc", "eth"])


def spikes(ticker):
    rows = lines(get("/radar/spikes/") or "")
    feed = between(rows, "History of spikes", "\0")
    feed = feed[next((i for i, r in enumerate(feed) if re.match(r"\d+ \w{3} \d\d:\d\d UTC", r)), 0):]
    items = [feed[i:i + 5] for i, r in enumerate(feed) if re.match(r"\d+ \w{3} \d\d:\d\d UTC", r)]
    if ticker:
        items = [i for i in items if len(i) > 1 and i[1].upper() == ticker.strip("$ ").upper()]
    print("=== VOLUME SPIKES: time | coin | venue | price move | volume against usual. Newer ones are not shown to guests ===")
    print("\n".join(" | ".join(i) for i in items[:20]) or "None in the open part of the feed. That does not prove there was no spike.")
    print("PAGE:", link("/radar/spikes/", "spikes"))


def size(account, risk, entry, stop, fee):
    if min(account, entry, stop) <= 0 or not 0 < risk <= 100 or fee < 0:
        raise SystemExit("Account, entry and stop must be above 0, risk between 0 and 100.")
    if entry == stop:
        raise SystemExit("The stop is at the entry: there is no distance to size from.")
    distance = abs(entry - stop) / entry
    planned = account * risk / 100
    position = planned / (distance + 2 * fee / 100)
    capped = min(position, account)
    loss = capped * (distance + 2 * fee / 100)
    print(f"SIDE: {'long' if stop < entry else 'short'}\nSTOP DISTANCE: {distance:.2%}\nPOSITION: ${capped:,.2f} = {capped / entry:,.6g} coins")
    print(f"LOSS AT THE STOP, FEES IN: ${loss:,.2f} = {loss / account:.2%} of the account")
    print("LEVERAGE NEEDED: none" + ("; the position was cut to the size of the account" if position > account else ""))
    for x in (3, 5, 10, 20):
        print(f"AT {x}x a move of about {1 / x:.1%} against you takes the whole margin" + (" - before or at your stop" if 0.9 / x <= distance else ""))
    print("An exchange closes the position a little earlier than that.")
    print("A fast market can fill the stop at a worse price. Funding on futures is extra.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("coin").add_argument("tickers", nargs="+")
    sub.add_parser("market")
    sub.add_parser("spikes").add_argument("ticker", nargs="?")
    maths = sub.add_parser("size")
    for name, default in (("account", None), ("entry", None), ("stop", None), ("risk", 1.0), ("fee", 0.1)):
        maths.add_argument(f"--{name}", type=float, required=default is None, default=default)
    a = parser.parse_args()
    if a.command == "coin":
        coin(a.tickers)
    elif a.command == "market":
        market()
    elif a.command == "spikes":
        spikes(a.ticker)
    else:
        size(a.account, a.risk, a.entry, a.stop, a.fee)


if __name__ == "__main__":
    sys.exit(main())
