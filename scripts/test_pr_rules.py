"""Tests for pr_rules.py: python3 -B -m unittest discover -s scripts"""

import pathlib
import unittest
import urllib.error

import pr_rules

REPO = "BloodApps/BloodTheme"
GOOD = """Closes #12

## What changed
The volume is kept.

## How it was tested
| Step (command or click) | Result |
|-------------------------|--------|
| restart the app         | same volume |
"""
TEMPLATE = (pathlib.Path(__file__).parent.parent / ".github" / "pull_request_template.md")


def check(title="fix: keep the volume", body=GOOD, issues=((REPO, 12),)):
    return pr_rules.problems(title, body, REPO, lambda r, n: (r, n) in issues)


def event(action="opened", author="stranger", sender=None, head="stranger/BloodTheme"):
    return {"action": action, "sender": {"login": sender or author},
            "pull_request": {"user": {"login": author}, "head": {"repo": {"full_name": head}}}}


def rights(repo, login):
    return {"owner": "admin", "helper": "write"}.get(login, "read")


class Rules(unittest.TestCase):
    def test_good(self):
        self.assertEqual(check(), [])

    def test_the_empty_template_breaks_every_rule_but_the_title(self):
        self.assertEqual(len(check(body=TEMPLATE.read_text(encoding="utf-8"))), 3)

    def test_issue_links(self):
        for line in ("Part of #12", "fixes: #12", "**Closes** #12",
                     "Closes #99, closes [#12](https://github.com/x)", "`<!--` Closes #12",
                     "Closes https://github.com/BloodApps/BloodTheme/issues/12"):
            self.assertEqual(check(body=GOOD.replace("Closes #12", line)), [], line)

    def test_what_is_no_issue_link(self):
        for line in ("#12", "refs #12", "~~~\nCloses #12\n~~~", "Closes BloodApps/ä#1",
                     "Closes #" + "9" * 5000, "<!-- Closes #12 -->", "`Closes #12`", "Closes #99",
                     "Closes someone/else#12"):
            body = GOOD.replace("Closes #12", line)
            self.assertEqual(len(check(body=body, issues=((REPO, 12), ("someone/else", 12)))),
                             1, line)

    def test_no_description(self):
        self.assertEqual(len(check(body=None)), 3)

    def test_headings_of_other_templates_and_line_ends_of_the_web_editor(self):
        body = GOOD.replace("What changed", "What and why").replace("How it was tested",
                                                                  "How I checked it")
        self.assertEqual(check(body=body.replace("\n", "\r\n")), [])
        empty = TEMPLATE.read_text(encoding="utf-8").replace("\n", "\r\n")
        self.assertEqual(len(check(body=empty)), 3)
        self.assertEqual(len(check(body=GOOD.replace("What changed", "What I could not test"))), 1)

    def test_subheadings_and_punctuation(self):
        for heading in ("## What changed?", "## **What changed**", "# What changed",
                        "## What changed\n\n### Player"):
            self.assertEqual(check(body=GOOD.replace("## What changed", heading)), [], heading)

    def test_hidden_or_empty_sections(self):
        for text in ("-", "- [ ] ", "<!-- done -->"):
            self.assertEqual(len(check(body=GOOD.replace("The volume is kept.", text))), 1, text)
        self.assertEqual(len(check(body=f"<!--\n{GOOD}\n-->")), 3)

    def test_lookups_are_limited(self):
        calls = []
        body = "Closes #1 " * 9000 + " ".join(f"closes #{n}" for n in range(2, 50))
        pr_rules.problems("fix: x", body, REPO, lambda r, n: calls.append(n))
        self.assertEqual(len(calls), pr_rules.MAX_LOOKUPS)

    def test_titles(self):
        self.assertEqual(check(title="feat(ui)!: draw the frame"), [])
        for title in ("Update README", "fix: done.", "fix:", "fix: " + "x" * 70):
            self.assertEqual(len(check(title=title)), 1, title)


class Closing(unittest.TestCase):
    def close(self, **kwargs):
        return pr_rules.should_close(event(**kwargs), REPO, rights)

    def test_outside_pull_request_is_closed(self):
        self.assertTrue(self.close())
        self.assertTrue(self.close(action="reopened"))

    def test_team_and_bots_are_never_closed(self):
        self.assertFalse(self.close(author="owner"))
        self.assertFalse(self.close(author="helper"))
        self.assertFalse(self.close(author="claude[bot]"))
        self.assertFalse(self.close(head=REPO))

    def test_edits_and_pushes_never_close(self):
        self.assertFalse(self.close(action="edited"))
        self.assertFalse(self.close(action="synchronize"))

    def test_a_maintainer_can_overrule_by_reopening(self):
        self.assertFalse(self.close(action="reopened", sender="owner"))

    def test_unknown_permission_closes_nothing(self):
        def broken(repo, login):
            raise urllib.error.URLError("down")
        self.assertFalse(pr_rules.should_close(event(), REPO, broken))


if __name__ == "__main__":
    unittest.main()
