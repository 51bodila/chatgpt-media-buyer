"""Run: python -m unittest discover tests"""
import contextlib, csv, datetime as dt, io, json, re, sys, tempfile, unittest, zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import media_buyer as mb

TODAY = dt.date(2026, 12, 15)
HEAD = ["Reporting starts", "Reporting ends", "Campaign name", "Ad set name", "Ad name", "Ad delivery", "Ad set budget",
        "Ad set budget type", "Amount spent (USD)", "Impressions", "Reach", "Link clicks", "Purchases"]
BASE = {"currency": "USD", "goal": "sales", "order_value": 60, "profit_before_ads_percent": 40,
        "target_cost_per_result": 18, "weekly_budget": 700}


def ad(name, spend, sales, status="active", adset="S", budget=50, views=10000, reach=8000, clicks=100,
       first="2026-12-08", last="2026-12-14"):
    return [first, last, "C", adset, name, status, budget, "Daily", spend, views, reach, clicks, sales or ""]


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)

    def profile(self, **kw):
        f = self.dir / "business.json"
        f.write_text(json.dumps({**BASE, **kw}), encoding="utf-8")
        return mb.load_profile(f)

    def file(self, rows, head=HEAD, name="a.csv", sep=",", enc="utf-8"):
        f = self.dir / name
        with f.open("w", newline="", encoding=enc) as h:
            w = csv.writer(h, delimiter=sep)
            w.writerow(head)
            w.writerows(rows)
        return f

    def week(self, rows, old=None, orders=None, **kw):
        p = self.profile(**kw)
        now = mb.collect(self.file(rows), p, {}, TODAY)
        before = mb.collect(self.file(old, name="b.csv"), p, {}, TODAY) if old else None
        return mb.decide_week(now, before, p, orders)

    def verdict(self, rows, **kw):
        return {a["ad"]: a["verdict"] for a in self.week(rows, **kw)["now"]["ads"]}


class Money(Base):
    def test_break_even(self):
        self.assertEqual(self.profile()["breakeven"], 24)
        self.assertEqual(self.profile(goal="leads", lead_to_customer_percent=25, target_cost_per_result=5)["breakeven"], 6)

    def test_target_above_break_even_stops(self):
        with self.assertRaises(mb.Problem):
            self.profile(target_cost_per_result=30)

    def test_numbers(self):
        for raw, want in {"1,234.50": 1234.5, "1.234,50": 1234.5, "12,5": 12.5, "1,234": 1234, "$40": 40, "": None,
                          "Using campaign budget": None}.items():
            self.assertEqual(mb.number(raw), want, raw)

        self.assertEqual(mb.number("1.200", whole=True), 1200)
        self.assertEqual((mb.number("1.200", euro=True), mb.number("1,5", euro=True), mb.number("1.25", euro=True)), (1200, 1.5, 1.25))

    def test_other_currency_stops(self):
        with self.assertRaises(mb.Problem):
            self.week([ad("x", 10, 1)], currency="EUR")


class Verdicts(Base):
    def test_pause_only_when_luck_is_unlikely(self):
        v = self.verdict([ad("zero72", 72, 0), ad("zero71", 71, 0), ad("one80", 80, 1), ad("one120", 120, 1), ad("good", 100, 9)])
        self.assertEqual(v, {"zero72": "PAUSE", "zero71": "WATCH", "one80": "WATCH", "one120": "PAUSE", "good": "KEEP"})

    def test_winner_needs_ten_results(self):
        self.assertEqual(self.verdict([ad("nine", 60, 9), ad("ten", 90, 10)]), {"nine": "KEEP", "ten": "WINNER"})

    def test_wait(self):
        self.assertEqual(self.verdict([ad("x", 200, 0, status="learning"), ad("y", 50, 3)])["x"], "WAIT")
        self.assertEqual(self.verdict([ad("x", 200, 0, first="2026-12-12"), ad("y", 50, 3, first="2026-12-12")]), {"x": "WAIT", "y": "WAIT"})

    def test_today_is_not_a_full_day(self):
        self.assertEqual(self.verdict([ad("x", 200, 1, first="2026-12-09", last="2026-12-15")])["x"], "WAIT")

    def test_switched_off_ads_are_left_out(self):
        self.assertEqual(self.week([ad("x", 200, 0, status="inactive"), ad("y", 50, 3)])["todo"], [])

    def test_other_statuses(self):
        v = self.verdict([ad("a", 200, 0, status="Ad set off"), ad("b", 200, 0, status="In review"), ad("c", 50, 3)])
        self.assertEqual(v, {"a": "OFF", "b": "WAIT", "c": "KEEP"})

    def test_refresh(self):
        r = self.week([ad("x", 110, 5, reach=3500, clicks=80)],
                      [ad("x", 100, 6, reach=5000, clicks=140, first="2026-12-01", last="2026-12-07")])
        self.assertEqual(r["todo"][0]["do"], "REFRESH")

    def test_overlapping_weeks_stop(self):
        with self.assertRaises(mb.Problem):
            self.week([ad("x", 110, 5)], [ad("x", 100, 6, first="2026-12-05", last="2026-12-11")])


class Tracking(Base):
    def test_no_sales_anywhere(self):
        self.assertEqual([t["do"] for t in self.week([ad("x", 100, 0), ad("y", 90, 0)])["todo"]], ["CHECK TRACKING"])

    def test_more_sales_than_the_shop_had(self):
        self.assertEqual(self.week([ad("x", 100, 20)], orders=12)["todo"][0]["do"], "CHECK TRACKING")

    def test_clicks_are_not_sales(self):
        head = HEAD[:-1] + ["Results", "Result indicator"]
        rows = [ad("x", 100, 0)[:-1] + [300, "actions:link_click"],
                ad("y", 100, 0)[:-1] + [8, "actions:offsite_conversion.fb_pixel_purchase"]]
        p = self.profile()
        r = mb.decide_week(mb.collect(self.file(rows, head), p, {}, TODAY), None, p)
        self.assertEqual({a["ad"]: a["verdict"] for a in r["now"]["ads"]}, {"x": "CHECK TRACKING", "y": "KEEP"})
        self.assertEqual(r["results"], 8)


class Budget(Base):
    def raised(self, **kw):
        return [t for t in self.week([ad("x", 200, 20, budget=50)], **kw)["todo"] if t["do"] == "RAISE"]

    def test_raise_is_20_percent_at_most(self):
        self.assertIn("from 50.00 USD to 60.00 USD", self.raised()[0]["step"])

    def test_raise_stays_inside_the_weekly_budget(self):
        self.assertIn("to 55.00 USD", self.raised(weekly_budget=385)[0]["step"])
        self.assertEqual(self.raised(weekly_budget=200), [])

    def test_pausing_an_ad_does_not_free_budget(self):
        r = self.week([ad("bad", 300, 0, budget=100), ad("good", 400, 40, budget=100)])
        self.assertEqual([t["do"] for t in r["todo"]], ["PAUSE", "NEW VERSIONS"])

    def test_set_budgets_count_even_if_not_spent(self):
        rows = [ad(f"a{i}", 100, 12, adset=f"S{i}", budget=100) for i in range(3)]
        self.assertNotIn("RAISE", [t["do"] for t in self.week(rows)["todo"]])

    def test_five_decisions_at_most(self):
        rows = [ad(f"bad{i}", 100 + i, 0) for i in range(8)] + [ad("ok", 60, 4)]
        self.assertEqual(len(self.week(rows, weekly_budget=2000)["todo"]), 5)


class Files(Base):
    def same(self, f):
        got = mb.collect(f, self.profile(), {}, TODAY)
        self.assertEqual([(a["ad"], a["spend"], a["results"]) for a in got["ads"]], [("x", 110, 5)])

    def test_semicolons_utf16_and_totals_row(self):
        total = ["2026-12-08", "2026-12-14", "", "", "", "", "", "", "110", "", "", "", "5"]
        self.same(self.file([total, ad("x", "110,00", 5)], sep=";"))
        self.same(self.file([ad("x", 110, 5)], sep="\t", enc="utf-16"))

    def test_european_file(self):
        f = self.file([ad("x", "1.200", "1.050", first="08.12.2026", last="14.12.2026")], sep=";")
        got = mb.collect(f, self.profile(), {}, TODAY)
        self.assertEqual((got["ads"][0]["spend"], got["ads"][0]["results"], got["days"]), (1200, 1050, 7))

    def test_total_row_with_a_name(self):
        self.same(self.file([ad("x", 110, 5), ad("Total", 110, 5)]))

    def test_dates_that_read_two_ways(self):
        both = self.file([ad("x", 10, 1, first="01/12/2026", last="07/12/2026")])
        self.assertEqual(mb.collect(both, self.profile(), {}, TODAY, True)["days"], 7)
        us = self.file([ad("x", 10, 1, first="12/08/2026", last="12/14/2026")])
        self.assertEqual(mb.collect(us, self.profile(), {}, TODAY)["days"], 7)

    def test_daily_rows_are_added_up(self):
        rows = [ad("x", 10, 1 if d < 5 else 0, first=f"2026-12-{8 + d:02d}", last=f"2026-12-{8 + d:02d}") for d in range(7)]
        got = mb.collect(self.file(rows), self.profile(), {}, TODAY)
        a = got["ads"][0]
        self.assertEqual((got["days"], a["spend"], a["results"], a["frequency"]), (7, 70, 5, None))

    def test_xlsx(self):
        def cell(c, r, v):
            ref = chr(65 + c) + str(r)
            if isinstance(v, (int, float)):
                return f'<c r="{ref}"><v>{v}</v></c>'
            return f'<c r="{ref}" t="inlineStr"><is><t>{v}</t></is></c>'
        rows = "".join(f'<row r="{i}">' + "".join(cell(c, i, v) for c, v in enumerate(r) if v != "") + "</row>"
                       for i, r in enumerate([HEAD, ad("x", 110, 5)], 1))
        f = self.dir / "a.xlsx"
        with zipfile.ZipFile(f, "w") as z:
            z.writestr("xl/worksheets/sheet1.xml", '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                       f"<sheetData>{rows}</sheetData></worksheet>")
        self.same(f)

    def test_missing_column_stops(self):
        with self.assertRaises(mb.Problem):
            mb.collect(self.file([["a", "b", "c"]], ["Campaign name", "Amount spent (USD)", "Results"]), self.profile(), {}, TODAY)


class Commands(Base):
    def run_cmd(self, *args):
        out = io.StringIO()
        argv = ["x", "--profile", str(self.dir / "business.json"), "--out", str(self.dir / "out"), *map(str, args)]
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            mb.main()
        return out.getvalue()

    def test_week_decide_history(self):
        self.profile()
        one = self.file([ad("=cmd|bad\nname", 96, 0), ad("ok", 100, 7)])
        self.assertIn("PAUSE: =cmd bad name", self.run_cmd("week", one, "--today", "2026-12-15"))
        self.run_cmd("decide", "20261214-1", "yes", "=1+1")
        with (self.dir / "out" / "journal.csv").open(encoding="utf-8", newline="") as h:
            row = list(csv.reader(h))[1]
        self.assertEqual((row[4][0], row[5][0]), ("'", "'"))
        self.assertIn("20261214_2-1", self.run_cmd("week", one, "--today", "2026-12-15"))  # answered reports stay
        two = self.file([ad("ok", 100, 7, first="2026-12-15", last="2026-12-21")], name="c.csv")
        self.run_cmd("week", two, "--today", "2026-12-22")
        self.assertIn("latest week: not in the file", self.run_cmd("history"))

    def test_demo_matches_readme(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.object(sys, "argv", ["x", "demo"]):
            mb.main()
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for line in ("PAUSE: Plain product photo", "REFRESH: Customer unboxing", "NEW VERSIONS: Desk mess before and after", "about 1.8%"):
            self.assertIn(line, out.getvalue())
            self.assertIn(line, readme)
        self.assertNotIn("RAISE:", out.getvalue())  # an ad name that gives orders is only a name


class LookOnly(unittest.TestCase):
    """The look-only connection: one allow list, one block list."""

    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "connect/look-only-tools.json").read_text(encoding="utf-8"))
        cls.allow = cls.data["allow"]
        cls.block = cls.data["block"]
        toml = (ROOT / "connect/codex-config.example.toml").read_text(encoding="utf-8")
        body = toml.split("enabled_tools", 1)[1]
        cls.toml_names = re.findall(r'"(ads_[a-z_]+)"', body)

    def test_toml_names_are_all_allowed(self):
        self.assertTrue(self.toml_names)
        self.assertEqual(sorted(self.toml_names), sorted(self.allow))

    def test_toml_has_no_token_and_says_untested(self):
        toml = (ROOT / "connect/codex-config.example.toml").read_text(encoding="utf-8")
        self.assertIn("NOT TESTED", toml)
        self.assertNotRegex(toml, r"(?i)bearer_token\s*=")

    def test_no_name_in_both_lists(self):
        self.assertEqual(set(self.allow) & set(self.block), set())
        self.assertEqual(len(self.allow), len(set(self.allow)))
        self.assertEqual(len(self.block), len(set(self.block)))

    def test_every_docs_tool_is_in_exactly_one_list(self):
        docs = self.data["meta_docs_tools"]
        self.assertGreater(len(docs), 50)
        for name in docs:
            self.assertEqual((name in self.allow) + (name in self.block), 1, name)
        self.assertEqual(set(docs), set(self.allow) | set(self.block))

    def test_known_write_tools_are_blocked(self):
        for name in ("ads_activate_entity", "ads_update_entity", "ads_boost_ig_post",
                     "ads_create_campaign", "ads_create_ad", "ads_delete_custom_audience"):
            self.assertIn(name, self.block)

    def test_allowed_names_have_no_action_words(self):
        bad = ("create", "update", "delete", "activate", "boost", "upload", "connect")
        for name in self.allow:
            self.assertFalse([w for w in bad if w in name], name)

    def test_docs_point_to_the_list(self):
        for f in ("connect/claude.md", "connect/chatgpt.md", "connect/codex-advanced.md"):
            text = (ROOT / f).read_text(encoding="utf-8")
            self.assertIn("look-only-tools.json", text, f)
            self.assertIn("stops", text, f)


class Repo(unittest.TestCase):
    def test_claude_and_codex_skills_are_the_same(self):
        a = {f.parent.name: f.read_bytes() for f in (ROOT / ".agents/skills").glob("*/SKILL.md")}
        b = {f.parent.name: f.read_bytes() for f in (ROOT / ".claude/skills").glob("*/SKILL.md")}
        self.assertEqual(len(a), 8)
        self.assertTrue(all(a.values()))
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
