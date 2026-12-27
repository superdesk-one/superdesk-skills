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
        self.assertRegex(out(desk.spikes, None), r"UTC \| \w+ \| .+ \| [+-][\d.]+% \| [\d.]+x")


if __name__ == "__main__":
    unittest.main()
