import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, "skills", "unbot", "scripts", "unbot.py")
FIX = os.path.join(HERE, "fixtures")
sys.path.insert(0, os.path.dirname(SCRIPT))

import unbot  # noqa: E402

DASH = "—"

# One sentence that must trigger each per-hit rule.
RULE_SAMPLES = {
    "RES001": "Certainly! Here is the plan for next week.",
    "RES002": "Read the [report](https://example.com/a?utm_source=chatgpt.com) first.",
    "RES003": "Please contact [Your Name] before Friday.",
    "RES004": "In this article, we will explore how caching works.",
    "PHR001": "It's not just a database, it's a way of thinking.",
    "PHR002": "It's worth noting that the cache is cold on boot.",
    "PHR003": "In today's fast-paced world, every team needs backups.",
    "PHR004": "In conclusion, the migration went well.",
    "PHR005": "Let that sink in for a moment before we continue.",
    "PHR006": "Caching plays a pivotal role in our response times.",
    "PHR007": "The team shipped the fix in a day, highlighting its commitment to users.",
    "PHR008": "No setup. No config. Just results.",
    "PHR009": "We changed one header. The result? Pages load twice as fast.",
    "VOC001": "We delve into the scheduler internals below.",
    "VOC002": "The new API is robust and easy to call.",
    "VOC003": "The test passed. Moreover, it ran in two seconds.",
    "VOC004": "The results were truly surprising to the team.",
    "VOC005": "We added a flag in order to skip the slow tests.",
    "PUN001": "The fix was small " + DASH + " one line in the router.",
    "PUN004": "- ✅ Fast builds on every commit",
    "HYP001": "Our dashboard gives you unparalleled visibility into costs.",
    "HYP002": "Experts agree that tabs beat spaces in every editor.",
    "HYP003": "We are one of the leading suppliers in the region.",
}

CLEAN = [
    "We cut the build from nine minutes to four by caching the dependency layer.",
    "The parser reads 120 MB per second on a 2021 laptop.",
    "Sam bakes the first batch at 4am, before the ovens are needed for bread.",
    "Run the tests before you push. They take about two minutes.",
    "The underscore character separates words in identifiers.",
    "Release the mutex unlock before the channel send.",
    "Not only do we fix bugs here, but we also publish the roadmap.",
    "It searches many files at once, highlighting matches with color and full Unicode support.",
]


def slurp(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def fixture(name):
    return slurp(os.path.join(FIX, name))


def audit_text(text, kind="md", cfg=None):
    doc = unbot.Doc("t." + kind, text, kind)
    return doc, unbot.audit_doc(doc, cfg or unbot.Config())


def rules_in(text, kind="md"):
    return {f["rule"] for f in audit_text(text, kind)[1]}


def run_cli(*args, stdin=None):
    p = subprocess.run([sys.executable, SCRIPT, *args], input=stdin, capture_output=True, text=True,
                       encoding="utf-8", cwd=ROOT, env=dict(os.environ, NO_COLOR="1"))
    return p.returncode, p.stdout, p.stderr


class TestRules(unittest.TestCase):
    def test_every_hit_rule_has_a_sample(self):
        hit_rules = {r for r, v in unbot.RULES.items() if v[2] == "hit"}
        self.assertEqual(hit_rules, set(RULE_SAMPLES))

    def test_each_sample_fires_its_rule(self):
        for rule, text in RULE_SAMPLES.items():
            with self.subTest(rule=rule):
                self.assertIn(rule, rules_in(text))

    def test_clean_sentences_fire_nothing(self):
        for text in CLEAN:
            with self.subTest(text=text):
                self.assertEqual(rules_in(text), set())

    def test_rules_are_documented(self):
        with open(os.path.join(ROOT, "skills", "unbot", "references", "rules.md"), encoding="utf-8") as fh:
            doc = fh.read()
        for rule in unbot.RULES:
            with self.subTest(rule=rule):
                self.assertIn("### %s" % rule, doc)

    def test_curly_apostrophes(self):
        self.assertIn("PHR003", rules_in("In today’s fast-paced world, data matters."))

    def test_allow_words(self):
        cfg = unbot.Config({"allow_words": ["robust"]})
        _, fs = audit_text("The new API is robust and easy to call.", cfg=cfg)
        self.assertEqual(fs, [])

    def test_extra_words(self):
        cfg = unbot.Config({"extra_words": ["synergize"]})
        _, fs = audit_text("We synergize the teams every quarter.", cfg=cfg)
        self.assertEqual([f["rule"] for f in fs], ["VOC001"])

    def test_disable(self):
        cfg = unbot.Config({"disable": ["VOC002"]})
        _, fs = audit_text("The new API is robust and easy to call.", cfg=cfg)
        self.assertEqual(fs, [])


class TestMasking(unittest.TestCase):
    def test_code_urls_and_suppression_are_ignored(self):
        doc, fs = audit_text(fixture("code-readme.md"))
        self.assertEqual(fs, [], [f["rule"] for f in fs])

    def test_masked_text_keeps_offsets(self):
        text = fixture("ai-post.md")
        self.assertEqual(len(unbot.mask_markdown(text)), len(text))
        html = fixture("landing.html")
        self.assertEqual(len(unbot.mask_html(html)), len(html))

    def test_line_numbers(self):
        doc, fs = audit_text("Line one is fine.\n\nWe delve into it here.\n")
        self.assertEqual([(f["rule"], f["line"]) for f in fs], [("VOC001", 3)])

    def test_html_entities_and_script(self):
        text = fixture("landing.html")
        doc, fs = audit_text(text, "html")
        rules = {f["rule"] for f in fs}
        self.assertIn("PHR003", rules)
        self.assertIn("PUN001", rules)
        self.assertIn("PUN003", rules)
        for f in fs:
            self.assertNotIn("const msg", f["excerpt"])
        self.assertFalse(any("leverage" in f["match"] for f in fs))

    def test_disable_region(self):
        text = "<!-- unbot-disable -->\nWe delve here.\n<!-- unbot-enable -->\n\nWe delve again.\n"
        doc, fs = audit_text(text)
        self.assertEqual([f["line"] for f in fs], [5])

    def test_disable_file(self):
        self.assertEqual(audit_text("<!-- unbot-disable-file -->\nWe delve here.\n")[1], [])


class TestFalsePositives(unittest.TestCase):
    """Shapes that real, human-written READMEs use. None of these should drag a README below B."""

    SHORT_README = """# tinyq

A small job queue for Python.

## Install

Run pip install tinyq.

## Usage

Create a queue, then call put and get.

## Configuration

Set TINYQ_URL to your Redis address.

## Testing

Run pytest from the repo root.

## Contributing

Pull requests are welcome!

## Support

Open an issue if something breaks!

## License

MIT. Have fun!
"""

    def test_short_heading_heavy_readme(self):
        doc, fs = audit_text(self.SHORT_README)
        self.assertEqual([f["rule"] for f in fs], [])

    def test_doc_rules_need_a_real_sample(self):
        short = "\n\n".join(["The cache warms on boot and serves reads from memory."] * 6)
        rules = rules_in(short)
        for rule in ("STR002", "STR003", "STR005", "PUN007"):
            self.assertNotIn(rule, rules)

    def test_bold_link_resource_list(self):
        text = "\n".join("- **[Docs %d](https://example.com/%d)**: guides and reference." % (i, i) for i in range(5))
        self.assertNotIn("PUN003", rules_in(text))

    def test_three_bold_label_items_are_not_enough(self):
        text = "- **Speed:** fast builds.\n- **Safety:** no data races.\n- **Reach:** runs everywhere.\n"
        self.assertNotIn("PUN003", rules_in(text))

    def test_editorial_tails_with_lists_still_caught(self):
        self.assertIn("PHR007", rules_in("Our platform scales with you, fostering collaboration, transparency, and growth."))
        self.assertIn("PHR007", rules_in("Data is encrypted at rest, ensuring peace of mind."))


class TestScoring(unittest.TestCase):
    def report(self, name):
        cfg = unbot.Config()
        return unbot.run_audit([os.path.join(FIX, name)], cfg)

    def test_human_post_scores_a(self):
        r = self.report("human-post.md")
        self.assertGreaterEqual(r["summary"]["score"], 90)
        self.assertEqual(r["summary"]["grade"], "A")

    def test_ai_post_scores_f_and_is_gated(self):
        r = self.report("ai-post.md")
        self.assertEqual(r["summary"]["grade"], "F")
        self.assertTrue(r["summary"]["gated"])
        self.assertLessEqual(r["summary"]["score"], 20)
        rules = {f["rule"] for f in r["findings"]}
        for rule in ("RES001", "RES004", "PHR001", "PHR002", "PHR003", "PHR004", "PHR007", "PHR008",
                     "VOC001", "PUN003", "STR001", "STR006"):
            self.assertIn(rule, rules)

    def test_chat_paste_gates(self):
        r = self.report("chat-paste.md")
        rules = {f["rule"] for f in r["findings"]}
        self.assertTrue({"RES001", "RES002", "RES003"} <= rules)
        self.assertLessEqual(r["summary"]["score"], unbot.GATE_CAP)

    def test_score_is_monotonic(self):
        base = "We moved the build cache to the runner and cut CI time from nine minutes to four. " * 10
        clean = unbot.score_findings(audit_text(base)[1], audit_text(base)[0].words)["score"]
        dirty_text = base + " We leverage a robust, seamless pipeline. Moreover, it is truly transformative."
        d, fs = audit_text(dirty_text)
        dirty = unbot.score_findings(fs, d.words)["score"]
        self.assertGreater(clean, dirty)

    def test_doc_rules(self):
        para = "Short one. " + " ".join(["The build ran on the old runner and took nine minutes."] * 30)
        self.assertIn("STR002", rules_in(para))
        heads = "\n\n".join("## The Big Shiny Section Number %d\n\nA line." % i for i in range(4))
        self.assertIn("PUN006", rules_in(heads))
        dashes = " ".join(["It worked " + DASH + " mostly."] * 6)
        self.assertIn("PUN002", rules_in(dashes))


class TestFix(unittest.TestCase):
    def fix(self, text, kind="md"):
        doc = unbot.Doc("t." + kind, text, kind)
        return unbot.apply_edits(doc.text, unbot.plan_fixes(doc, unbot.Config()))

    def test_dash_contexts(self):
        self.assertEqual(self.fix("We fixed one thing " + DASH + " the cache."), "We fixed one thing: the cache.")
        self.assertEqual(self.fix("The cache " + DASH + " which was cold " + DASH + " failed first."),
                         "The cache, which was cold, failed first.")
        self.assertEqual(self.fix("It works " + DASH + " and it is fast on old laptops too."),
                         "It works, and it is fast on old laptops too.")
        self.assertEqual(self.fix("- **Speed** " + DASH + " pages load in under a second on 3G."),
                         "- **Speed**: pages load in under a second on 3G.")
        self.assertEqual(self.fix("<p>More than storage &mdash; a home.</p>", "html"), "<p>More than storage: a home.</p>")

    def test_dash_next_to_code_keeps_code(self):
        self.assertEqual(self.fix("Run `make` " + DASH + " it builds everything."), "Run `make`: it builds everything.")

    def test_throat_clearing_and_closers(self):
        self.assertEqual(self.fix("It's important to note that the cache is cold."), "The cache is cold.")
        self.assertEqual(self.fix("In conclusion, ship it."), "Ship it.")
        mid = "We ship today, and it's worth noting that tests pass."
        self.assertEqual(self.fix(mid), mid)

    def test_wordy(self):
        self.assertEqual(self.fix("We utilize caching in order to save time."), "We use caching to save time.")
        self.assertEqual(self.fix("Utilizing the cache helps."), "Using the cache helps.")

    def test_artifacts(self):
        out = self.fix(fixture("chat-paste.md"))
        self.assertNotIn("utm_source", out)
        self.assertIn("story/123?ref=home", out)
        self.assertNotIn("oaicite", out)
        self.assertIn("with 12 staff. Contact", out)

    def test_code_untouched_and_idempotent(self):
        text = fixture("code-readme.md")
        self.assertEqual(self.fix(text), text)
        once = self.fix(fixture("ai-post.md"))
        self.assertEqual(self.fix(once), once)

    def test_cli_write_keeps_crlf(self):
        tmp = tempfile.mkdtemp()
        try:
            p = os.path.join(tmp, "win.md")
            with open(p, "w", encoding="utf-8", newline="") as fh:
                fh.write("In conclusion, ship it.\r\n\r\nDone.\r\n")
            run_cli("fix", p, "--write")
            with open(p, "rb") as fh:
                self.assertEqual(fh.read(), b"Ship it.\r\n\r\nDone.\r\n")
        finally:
            shutil.rmtree(tmp)

    def test_cli_write(self):
        tmp = tempfile.mkdtemp()
        try:
            p = os.path.join(tmp, "post.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("It's important to note that we utilize caching " + DASH + " a lot.\n")
            code, out, _ = run_cli("fix", p)
            self.assertEqual(code, 0)
            self.assertIn("Dry run", out)
            self.assertIn(DASH, slurp(p))
            run_cli("fix", p, "--write")
            self.assertEqual(slurp(p), "We use caching: a lot.\n")
        finally:
            shutil.rmtree(tmp)


class TestCLI(unittest.TestCase):
    def test_version(self):
        code, out, _ = run_cli("--version")
        self.assertIn(unbot.VERSION, out)

    def test_text_report(self):
        code, out, _ = run_cli("audit", "tests/fixtures/human-post.md")
        self.assertEqual(code, 0)
        self.assertIn("Human score", out)
        self.assertIn("/100  A", out)

    def test_default_command_is_audit(self):
        code, out, _ = run_cli("tests/fixtures/human-post.md")
        self.assertIn("Human score", out)

    def test_fail_under(self):
        code, _, err = run_cli("audit", "tests/fixtures/ai-post.md", "--fail-under", "70")
        self.assertEqual(code, 1)
        self.assertIn("below", err)

    def test_json_and_sarif(self):
        _, out, _ = run_cli("audit", "tests/fixtures/*", "--format", "json")
        data = json.loads(out)
        self.assertEqual(data["summary"]["files"], 5)
        self.assertTrue(all("fix" in f for f in data["findings"]))
        _, out, _ = run_cli("audit", "tests/fixtures/ai-post.md", "--format", "sarif")
        sarif = json.loads(out)
        self.assertEqual(sarif["version"], "2.1.0")
        self.assertTrue(sarif["runs"][0]["results"])

    def test_markdown_and_github(self):
        _, out, _ = run_cli("audit", "tests/fixtures/ai-post.md", "--format", "md")
        self.assertTrue(out.startswith("## unbot:"))
        _, out, _ = run_cli("audit", "tests/fixtures/ai-post.md", "--format", "github")
        self.assertIn("::error file=tests/fixtures/ai-post.md", out)

    def test_stdin(self):
        code, out, _ = run_cli("audit", "--stdin", "--format", "json", stdin="We delve into it.\n")
        self.assertEqual(json.loads(out)["findings"][0]["rule"], "VOC001")

    def test_badge(self):
        _, out, _ = run_cli("badge", "tests/fixtures/human-post.md")
        self.assertRegex(out, r"^\[!\[unbot A \d+/100\]\(https://img\.shields\.io/badge/unbot-A%20\d+%2F100-2ea44f")

    def test_guard_insert_and_update(self):
        tmp = tempfile.mkdtemp()
        try:
            p = os.path.join(tmp, "AGENTS.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("# Agents\n\nUse tabs.\n")
            run_cli("guard", "--write", p)
            run_cli("guard", "--write", p)
            text = slurp(p)
            self.assertEqual(text.count(unbot.GUARD_START), 1)
            self.assertTrue(text.startswith("# Agents\n\nUse tabs.\n"))
        finally:
            shutil.rmtree(tmp)

    def test_explain_and_rules(self):
        code, out, _ = run_cli("explain", "pun001")
        self.assertEqual(code, 0)
        self.assertIn("Em dash", out)
        _, out, _ = run_cli("rules", "--format", "json")
        self.assertEqual(len(json.loads(out)), len(unbot.RULES))


class TestOwnDocs(unittest.TestCase):
    """unbot's own prose must pass unbot."""

    def test_readme_and_docs_score_a(self):
        paths = [os.path.join(ROOT, p) for p in ("README.md", "CONTRIBUTING.md", "skills/unbot/SKILL.md")]
        r = unbot.run_audit(paths, unbot.Config())
        self.assertGreaterEqual(r["summary"]["score"], 90, unbot.render_text(r, unbot.Color(False)))

    def test_no_em_dashes_in_prose_files(self):
        for root, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "fixtures", "examples", "__pycache__")]
            for fn in files:
                if fn.endswith((".md", ".yml", ".json", ".svg")):
                    with open(os.path.join(root, fn), encoding="utf-8") as fh:
                        self.assertNotIn(DASH, fh.read(), fn)


if __name__ == "__main__":
    unittest.main()
