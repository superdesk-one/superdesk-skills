"""python3 -m unittest discover tests   (from ops/claude-skills). Offline; LIVE=1 also reads superdesk.one."""
import contextlib
import datetime as dt
import importlib.util
import io
import os
import re
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted((ROOT / "skills").iterdir())
spec = importlib.util.spec_from_file_location("desk", SKILLS[0] / "desk.py")
desk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(desk)

COIN = """<html><nav>Menu</nav><main><h1>Test (TST) price</h1><p>TST · Launchpad</p><dl><dt>Price</dt><dd>$1.00</dd></dl>
<button data-action="click->superdesk-coin-page#press">x</button><h2>Unlocks</h2><p>Next unlock</p><p>January 12, 2027 in 16 days</p>
<p>Test price at 10:00 UTC : $1.00, 24h +2%. SuperTrend is up on 5 of 6 timeframes. SD Score 72 of 100.</p>
<h2>Links and contracts</h2><p>example.org</p><h2>Where TST stands in the Radar</h2><p>Toxicity</p><h2>Keep TST in view</h2><p>Sign up</p></main></html>"""


def out(call, *args):
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        call(*args)
    return text.getvalue()


class Coin(unittest.TestCase):
    def test_keeps_the_facts_and_drops_menu_links_and_sign_up(self):
        with mock.patch.object(desk, "get", return_value=COIN):
            text = out(desk.coin, ["$tst"])
        for kept in ("$1.00", "January 12, 2027 in 16 days", "SD Score 72 of 100", "Toxicity", "/coins/tst/?utm_source=claude"):
            self.assertIn(kept, text)
        for dropped in ("Menu", "example.org", "Sign up", "superdesk-coin-page#"):
            self.assertNotIn(dropped, text)

    def test_a_page_without_the_known_headings_is_printed_whole(self):
        with mock.patch.object(desk, "get", return_value="<main><p>New layout</p><p>Cost: $2</p></main>"):
            self.assertIn("Cost: $2", out(desk.coin, ["tst"]))

    def test_no_page_is_not_a_verdict(self):
        with mock.patch.object(desk, "get", return_value=None):
            self.assertIn("not a verdict", out(desk.coin, ["nope"]))

    def test_a_strange_ticker_is_never_requested(self):
        with mock.patch.object(desk, "get") as get:
            out(desk.coin, ["../account", "a b", "x" * 30])
        get.assert_not_called()

    def test_ten_coins_at_most(self):
        with mock.patch.object(desk, "get", return_value=None) as get:
            out(desk.coin, [f"c{i}" for i in range(30)])
        self.assertEqual(get.call_count, 10)

    def test_age_of_the_price(self):
        at = dt.datetime(2026, 12, 27, 18, 5, tzinfo=dt.timezone.utc)
        self.assertEqual(desk.price_age(["X price at 18:00 UTC : $1"], at), "PRICE AGE: 0 h 5 min")
        self.assertIn("OLD", desk.price_age(["X price at 07:02 UTC : $1"], at))
        self.assertIn("23 h", desk.price_age(["X price at 18:30 UTC : $1"], at))
        self.assertIn("unknown", desk.price_age([], at))


def market_row(venue, price, gap, thin, market="xyz:hyperliquid:xyz:TST", unit=""):
    return (f'<tr class="sd-rwa-mrow"{unit} data-market="{{&quot;id&quot;:&quot;{market}&quot;,&quot;thin&quot;:{thin}}}"><span class="sd-rwa-mprov">{venue}</span><span class="sd-rwa-msym">TSTx</span>'
            f'<td class="sd-rwa-c-num sd-rwa-c-stock"></td><td class="sd-rwa-c-num sd-rwa-c-token sd-num">{price}</td>'
            f'<td class="sd-rwa-c-num sd-rwa-c-gap"><span>{gap}</span></td>'
            f'<td class="sd-rwa-c-num sd-rwa-c-liq sd-num">$5M<span class="sd-rwa-sub-note">pool $1M</span></td></tr>')


BOARD = ('<main><p data-role="rwa-us-market"><span class="sd-rwa-dot x" aria-hidden="true"></span>Closed</p>'
         '<b data-role="rwa-as-of"><time datetime="2026-12-29T08:57:03Z">08:57</time></b><table><tbody data-ticker="TST"><tr >'
         '<a data-role="rwa-symbol-link" href="/symbols/TST/">Test &amp; Co</a><td class="sd-rwa-c-num sd-rwa-c-stock"><span>$10.00</span></td><td class="sd-rwa-c-num sd-rwa-c-token">$10.10</td></tr>'
         + market_row("Venue A", "$10.10", "+1.00%", "false") + market_row("Venue B", "$9.00", "−10.00%", "true", "xstocks:solana:Xs1")
         + market_row("Venue C", "$170.00", "—", "false", "io:hyperliquid:io:TST", ' title="another unit than one share"') + "</tbody></table></main>")
ABOUT = ("<main><h1>TST</h1><h3>A token of the share</h3><p>Venue A</p><p>$10.10</p><p>A token that follows the share price. It is not the share.</p>"
         "<h3>A perp on the price</h3><p>Nothing but a contract on the price.</p></main>")


class Stock(unittest.TestCase):
    def ask(self, *names, board=BOARD):
        with mock.patch.object(desk, "get", side_effect=lambda path: ABOUT if path.startswith("/symbols/") else board) as get:
            return out(desk.stock, list(names)), get

    def test_every_venue_with_its_gap_and_the_real_share(self):
        text, _ = self.ask("tst")
        for kept in ("COMPANY: Test & Co (TST)", "REAL SHARE: $10.00", "MARKET: Closed", "2026-12-29T08:57:03Z",
                     "Venue A | TSTx | perp on hyperliquid | $10.10 | +1.00% | $5M\n", "Venue B | TSTx | token on solana", "It is not the share.", "utm_campaign=stock&q=TST"):
            self.assertIn(kept, text)
        self.assertRegex(text, r"Venue C .* DO NOT COMPARE with the share: another unit")

    def test_a_market_with_little_trade_is_marked(self):
        self.assertRegex(self.ask("TST")[0], r"Venue B .* THIN: little trade")

    def test_unknown_is_not_a_verdict(self):
        self.assertIn("does not prove", self.ask("nope", board="<main></main>")[0])

    def test_a_row_without_a_price_never_wins_over_one_that_trades(self):
        board = ('<main><tbody data-ticker="ABC"><tr ><td class="sd-rwa-c-num sd-rwa-c-token">$5.00</td></tr></tbody>'
                 '<tbody data-ticker="ACME"><tr ><td class="sd-rwa-c-num sd-rwa-c-token">—</td></tr></tbody></main>')
        self.assertIn("(ABC)", self.ask("acme", board=board)[0])

    def test_several_companies_are_asked_about_and_not_guessed(self):
        text, _ = self.ask("bank", board='<main><tbody data-ticker="BAC"></tbody><tbody data-ticker="JPM"></tbody></main>')
        self.assertIn("SEVERAL MATCH, ask which one: BAC, JPM", text)

    def test_a_strange_name_is_never_requested_and_five_at_most(self):
        self.ask("../x", "a<b")[1].assert_not_called()
        self.assertEqual(self.ask(*[f"T{i}" for i in range(9)], board="")[1].call_count, 5)


class Size(unittest.TestCase):
    def test_the_loss_at_the_stop_is_the_risk_with_fees_in(self):
        text = out(desk.size, 1000, 1, 0.06, 0.054, 0.1)
        self.assertIn("POSITION: $98.04", text)
        self.assertIn("$10.00 = 1.00%", text)
        self.assertRegex(text, r"AT 10x .* before or at your stop")
        self.assertNotRegex(text, r"AT 5x .* before or at your stop")

    def test_never_more_than_the_account(self):
        text = out(desk.size, 1000, 2, 100, 99.5, 0.1)
        self.assertIn("POSITION: $1,000.00", text)
        self.assertIn("cut to the size of the account", text)

    def test_a_stop_above_the_entry_is_a_short(self):
        self.assertIn("SIDE: short", out(desk.size, 1000, 1, 100, 110, 0.1))

    def test_bad_numbers_are_refused(self):
        for args in ((0, 1, 1, 0.9, 0.1), (100, 1, 1, 1, 0.1), (100, 0, 1, 0.9, 0.1), (100, 1, 1, 0.9, -1)):
            with self.assertRaises(SystemExit):
                desk.size(*args)


class Pack(unittest.TestCase):
    def test_every_skill_carries_the_same_script(self):
        self.assertEqual(len({(s / "desk.py").read_bytes() for s in SKILLS}), 1)

    def test_front_matter(self):
        for skill in SKILLS:
            head = (skill / "SKILL.md").read_text().split("---")[1]
            self.assertIn(f"name: {skill.name}\n", head)
            self.assertRegex(head, r"description: Use when ")
            self.assertLess(len(head), 1024)

    def test_nothing_private_and_no_promise_of_profit(self):
        for path in ROOT.rglob("*"):
            if path.suffix in (".md", ".py", ".json") and path != Path(__file__).resolve():
                text = path.read_text()
                self.assertNotRegex(text, r"(?i)sd_mcp_\w{6}|toptraders|/Users/|guaranteed profit|winning trades", path)

    def test_only_superdesk_is_called(self):
        hosts = set(re.findall(r"https?://([\w.]+)", (SKILLS[0] / "desk.py").read_text()))
        self.assertEqual(hosts, {"superdesk.one"})


@unittest.skipUnless(os.environ.get("LIVE"), "LIVE=1 reads the site")
class Live(unittest.TestCase):
    def test_the_open_pages_still_carry_what_the_skills_read(self):
        coin = out(desk.coin, ["pump"])
        for mark in ("SD Score", "In circulation", "SuperTrend is", "Next unlock", "Market cap"):
            self.assertIn(mark, coin)
        self.assertNotIn("Sign in", coin)
        self.assertRegex(out(desk.market), r"(?s)(On defence|Neutral|Can take risk).*BTC.*ETH")
        self.assertRegex(out(desk.stock, ["NVDA"]), r"(?s)REAL SHARE: \$\d.*trade\.xyz \| NVDA \| perp on hyperliquid \| \$[\d.,]+ \| [+−][\d.]+%.*WHAT YOU OWN")
        self.assertRegex(out(desk.spikes, None), r"UTC \| \w+ \| .+ \| [+-][\d.]+% \| [\d.]+x")


if __name__ == "__main__":
    unittest.main()
