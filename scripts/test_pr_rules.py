"""Tests for pr_rules.py: python3 -B -m unittest discover -s scripts"""

import contextlib
import io
import pathlib
import unittest
import urllib.error
from datetime import datetime, timezone
from unittest import mock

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


def pull(number=1, author="stranger", head="stranger/BloodTheme", body=""):
    return {"number": number, "title": "fix: x", "body": body, "user": {"login": author},
            "head": {"repo": {"full_name": head}}}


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

    def test_comments_in_code_blocks_are_no_headings(self):
        code = "```\n# run the tests\npytest\n```"
        body = GOOD.split("| Step")[0] + code
        self.assertEqual(check(body=body), [])
        self.assertEqual(len(check(body=f"Closes #12\n```\n{GOOD}\n```")), 2)

    def test_titles(self):
        self.assertEqual(check(title="feat(ui)!: draw the frame"), [])
        for title in ("Update README", "fix: done.", "fix:", "fix: " + "x" * 70):
            self.assertEqual(len(check(title=title)), 1, title)


class Closing(unittest.TestCase):
    def sweep(self, *pulls, events=()):
        """The writing calls that a sweep over these pull requests makes."""
        writes = []

        def api(method, path, data=None):
            if method != "GET":
                writes.append((method, path))
                return {}
            if "/events" in path:
                return list(events)
            if "/pulls?" in path:
                return list(pulls)
            for one in pulls:
                if path.endswith(f"/pulls/{one['number']}"):
                    return one
            raise urllib.error.HTTPError(path, 404, "no such issue", None, None)

        with mock.patch.object(pr_rules, "api", api), \
                mock.patch.object(pr_rules, "permission", rights), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(pr_rules.sweep(REPO), 0)
        return writes

    def test_outside_pull_request_is_closed_and_told_why(self):
        self.assertEqual(self.sweep(pull(7)),
                         [("PATCH", f"/repos/{REPO}/pulls/7"),
                          ("POST", f"/repos/{REPO}/issues/7/comments")])

    def test_team_and_bots_are_never_closed(self):
        self.assertEqual(self.sweep(pull(author="owner"), pull(author="helper"),
                                    pull(author="claude[bot]"), pull(head=REPO),
                                    pull(author="dependabot[bot]")), [])

    def test_a_maintainer_can_overrule_by_reopening(self):
        event = {"event": "reopened", "actor": {"login": "helper"}}
        self.assertEqual(self.sweep(pull(), events=[event]), [])

    def test_reopening_from_outside_does_not_protect(self):
        event = {"event": "reopened", "actor": {"login": "stranger"}}
        self.assertEqual(len(self.sweep(pull(), events=[event])), 2)

    def test_a_new_pull_request_has_time_to_be_finished(self):
        now = datetime.now(timezone.utc).isoformat()
        self.assertEqual(self.sweep({**pull(), "created_at": now}), [])

    def test_an_issue_closed_after_the_pull_request_was_opened_counts(self):
        issue = {"state": "closed", "closed_at": "2027-01-02T00:00:00Z"}
        with mock.patch.object(pr_rules, "api", lambda *a: issue):
            self.assertTrue(pr_rules.is_open_issue(REPO, 12, "2027-01-01T00:00:00Z"))
            self.assertFalse(pr_rules.is_open_issue(REPO, 12, "2027-01-03T00:00:00Z"))

    def test_unknown_permission_closes_nothing(self):
        def broken(repo, login):
            raise urllib.error.URLError("down")
        self.assertTrue(pr_rules.trusted(pull(), REPO, "stranger", broken))


if __name__ == "__main__":
    unittest.main()
