"""Enforce the pull request rules of CONTRIBUTING.md.

Two ways to run it, both through .github/workflows/pr-rules.yml:

- without arguments, on pull_request: it checks the pull request of the event and fails the job
  when a rule is broken. For a pull request from a fork the token can only read.
- with --close, on a schedule: it looks at every open pull request and closes those that break a
  rule, but only when their author cannot write to the repository (see `trusted`).

It talks to the GitHub API with GITHUB_TOKEN and needs only the standard library.
With DRY_RUN=1 nothing is written. pull_request_target would allow closing at once, but GitHub
blocks it in public repositories unless a policy allows it.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

ORG = "BloodApps"
RULES_URL = f"https://github.com/{ORG}/.github/blob/main/CONTRIBUTING.md"
GRACE = timedelta(minutes=15)
TITLE = re.compile(
    r"^(feat|fix|build|chore|ci|docs|perf|refactor|revert|style|test)(\([^()]+\))?!?: \S")
# The headings of the two sections that every description needs. Repositories with their own
# template word them differently.
SECTIONS = {
    "What changed": r"What(?: changed| changes| and why)?",
    "How it was tested": r"How (?:it was tested|it was checked|I checked it|I tested it|checked)"
                         r"|Check(?:ed|s)|Test(?:s|ing)?",
}
# "Closes #12", "Part of Owner/repo#3" or "Fixes https://github.com/Owner/repo/issues/4"
LINK = re.compile(
    r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|part of)\b[*_]*:?[*_]*\s+\[?"
    r"(?:(?:https://github\.com/)?(?P<repo>[\w.-]+/[\w.-]+?))?(?:#|/issues/)(?P<number>\d{1,9})\b",
    re.IGNORECASE | re.ASCII)
MAX_LOOKUPS = 5  # every link costs one API call, and the quota is shared by the repository


def visible(body):
    """The description without what a reader does not see as text: code and HTML comments."""
    body = (body or "").replace("\r\n", "\n")  # the web editor of GitHub sends CRLF
    # one pass, so that "<!--" inside code does not swallow the rest of the description
    return re.sub(r"^ {0,3}(```|~~~).*?(^ {0,3}\1|\Z)|`[^`\n]*`|<!--.*?(-->|\Z)",
                  lambda m: "code" if m[0].startswith("`") and not m[0].startswith("```") else "",
                  body, flags=re.MULTILINE | re.DOTALL)


def section(body, headings):
    """The text under a heading that matches, up to the next heading of the same or a higher level.

    Code blocks count as content. Empty table rows, table headers, list markers and empty
    check boxes do not.
    """
    body = (body or "").replace("\r\n", "\n")
    # comments go, code stays, also when it mentions "<!--"
    body = re.sub(r"(```.*?```|`[^`\n]*`)|<!--.*?(?:-->|\Z)", lambda m: m[1] or "", body,
                  flags=re.DOTALL)
    # a "# comment" in a code block is not a heading
    body = re.sub(r"^ {0,3}(```|~~~).*?(^ {0,3}\1|\Z)", lambda m: m[0].replace("#", "+"), body,
                  flags=re.MULTILINE | re.DOTALL)
    match = re.search(rf"^(#{{1,6}})[ \t]*[*_]*(?:{headings})[ \t:?*_]*$", body,
                      re.IGNORECASE | re.MULTILINE)
    if not match:
        return ""
    text = body[match.end():]
    text = re.split(rf"^#{{1,{len(match[1])}}}[ \t]", text, maxsplit=1, flags=re.MULTILINE)[0]
    text = re.sub(r"^#.*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\|.*\n\|[ \t:|-]+\|[ \t]*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[[ xX]?\]", "", text)
    return text.strip() if re.search(r"\w", text) else ""


def links(body, repo):
    """The issues of the organization that the description links, as (repository, number)."""
    found = [(m["repo"] or repo, int(m["number"])) for m in LINK.finditer(visible(body))]
    ours = [(r, n) for r, n in dict.fromkeys(found) if r.split("/")[0].lower() == ORG.lower()]
    return ours[:MAX_LOOKUPS]


def problems(title, body, repo, is_open_issue):
    """Every broken rule as a sentence. An empty list means the pull request is fine."""
    found = []
    if not any(is_open_issue(r, n) for r, n in links(body, repo)):
        found.append(f"The description links no open issue of {ORG}. Add `Closes #<number>`, "
                     "or `Part of #<number>` if more pull requests follow.")
    if not TITLE.match(title) or len(title) > 72 or title.endswith("."):
        found.append("The title does not follow Conventional Commits: `<type>(<part>): <what>`, "
                     "at most 72 characters, no period at the end.")
    for heading, accepted in SECTIONS.items():
        if not section(body, accepted):
            found.append(f'The section "## {heading}" is missing or empty.')
    return found


def api(method, path, data=None):
    """One call of the GitHub REST API, returning the decoded answer."""
    request = urllib.request.Request(
        os.environ.get("GITHUB_API_URL", "https://api.github.com") + path,
        method=method,
        data=None if data is None else json.dumps(data).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                 "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def is_open_issue(repo, number, since=None):
    """Whether repo#number is an issue, not a pull request, that is open.

    An issue that was closed after `since`, when the pull request was opened, counts too: closing
    it must not get a pull request closed that was fine before.
    """
    try:
        issue = api("GET", f"/repos/{repo}/issues/{number}")
    except urllib.error.HTTPError as error:
        if error.code in (404, 410):
            return False
        raise
    # both times are ISO 8601 in UTC, so they compare as text
    still_counts = issue["state"] == "open" or bool(since) and issue["closed_at"] > since
    return still_counts and "pull_request" not in issue


def trusted(pull, repo, login, permission):
    """Whether this person or bot must never have a pull request closed.

    author_association is not used: for members who hide their membership it says CONTRIBUTOR.
    When the permission cannot be read, the answer is yes, so that nothing is closed by mistake.
    """
    head = (pull.get("head") or {}).get("repo") or {}
    if head.get("full_name") == repo or login.endswith("[bot]"):
        return True
    try:
        return permission(repo, login) in ("admin", "maintain", "write")
    except urllib.error.URLError:
        return True


def permission(repo, login):
    """The repository permission of a user: admin, write, read or none."""
    return api("GET", f"/repos/{repo}/collaborators/{login}/permission")["permission"]


def check(repo, pull):
    """The broken rules of one pull request. Dependabot is exempt."""
    if pull["user"]["login"] == "dependabot[bot]":
        return []
    return problems(pull["title"], pull["body"], repo,
                    lambda r, n: is_open_issue(r, n, pull.get("created_at")))


def pages(path):
    """All entries of a list of the API."""
    number = 1
    while True:
        batch = api("GET", f"{path}{'&' if '?' in path else '?'}per_page=100&page={number}")
        yield from batch
        if len(batch) < 100:
            return
        number += 1


def reopened_by_team(repo, number):
    """Whether someone with write access reopened the pull request last, which overrules the check."""
    actors = [e["actor"]["login"] for e in pages(f"/repos/{repo}/issues/{number}/events")
              if e["event"] == "reopened" and e.get("actor")]
    return bool(actors) and trusted({}, repo, actors[-1], permission)


def young(pull):
    """Whether the pull request is so new that its author may still be writing the description."""
    opened = pull.get("created_at")
    if not opened:
        return False
    age = datetime.now(timezone.utc) - datetime.fromisoformat(opened.replace("Z", "+00:00"))
    return age < GRACE


def close(repo, number, found):
    """Close the pull request and say why."""
    text = "\n".join(f"- {problem}" for problem in found)
    comment = (f"Thank you. This pull request is closed because it does not "
               f"follow the [contribution rules]({RULES_URL}):\n\n{text}\n\n"
               "Please fix this and open a new pull request.")
    api("PATCH", f"/repos/{repo}/pulls/{number}", {"state": "closed"})
    api("POST", f"/repos/{repo}/issues/{number}/comments", {"body": comment})


def sweep(repo):
    """Close the open pull requests from outside that break a rule. Returns the exit code.

    One pull request that cannot be checked does not stop the others.
    """
    failed = 0
    for listed in list(pages(f"/repos/{repo}/pulls?state=open")):
        number = listed["number"]
        try:
            if young(listed) or trusted(listed, repo, listed["user"]["login"], permission):
                continue
            # read again right before closing: the list may be minutes old
            pull = api("GET", f"/repos/{repo}/pulls/{number}")
            found = check(repo, pull)
            if not found or pull.get("state", "open") != "open" or reopened_by_team(repo, number):
                continue
            if os.environ.get("DRY_RUN"):
                print(f"#{number}: would be closed (dry run)")
            else:
                close(repo, number, found)
                print(f"#{number}: closed")
        except Exception as error:  # a timeout too: go on with the next one
            print(f"#{number}: could not be checked: {error}")
            failed = 1
    return failed


def main(arguments):
    """Returns the exit code of the job."""
    if "--close" in arguments:
        return sweep(os.environ["GITHUB_REPOSITORY"])
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as file:
        event = json.load(file)
    repo = event["repository"]["full_name"]
    # read again: a re-run repeats the old event, and the description may be fixed by now
    found = check(repo, api("GET", f"/repos/{repo}/pulls/{event['pull_request']['number']}"))
    if not found:
        print("The pull request follows the rules.")
        return 0
    text = "\n".join(f"- {problem}" for problem in found)
    print(f"{text}\n\nRules: {RULES_URL}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
