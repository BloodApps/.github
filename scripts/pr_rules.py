"""Enforce the pull request rules of CONTRIBUTING.md.

Run by .github/workflows/pr-rules.yml on pull_request_target. It reads the event from
GITHUB_EVENT_PATH and talks to the GitHub API with GITHUB_TOKEN. Only the standard library.

A pull request that breaks a rule fails the job. It is also closed, but only when its author
cannot write to the repository (see `trusted`). With DRY_RUN=1 nothing is written.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request

ORG = "BloodApps"
RULES_URL = f"https://github.com/{ORG}/.github/blob/main/CONTRIBUTING.md"
MARKER = "<!-- pr-rules -->"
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


def is_open_issue(repo, number):
    """Whether repo#number exists, is open and is an issue, not a pull request."""
    try:
        issue = api("GET", f"/repos/{repo}/issues/{number}")
    except urllib.error.HTTPError as error:
        if error.code in (404, 410):
            return False
        raise
    return issue["state"] == "open" and "pull_request" not in issue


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


def should_close(event, repo, permission_of=permission):
    """Close only a newly opened or reopened pull request, and only one from outside.

    A maintainer who reopens such a pull request overrules the check, and later edits or
    pushes do not close it again.
    """
    pull = event["pull_request"]
    if event["action"] not in ("opened", "reopened"):
        return False
    if trusted(pull, repo, pull["user"]["login"], permission_of):
        return False
    return event["action"] == "opened" or not trusted({}, repo, event["sender"]["login"],
                                                      permission_of)


def current(event, repo):
    """The event with the pull request as it is now, so a quick correction counts."""
    pull = api("GET", f"/repos/{repo}/pulls/{event['pull_request']['number']}")
    return {**event, "pull_request": pull}


def main():
    """Check the pull request of the event. Returns the exit code of the job."""
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as file:
        event = json.load(file)
    repo = event["repository"]["full_name"]
    event = current(event, repo)
    pull = event["pull_request"]
    if pull["user"]["login"] == "dependabot[bot]":
        return 0
    found = problems(pull["title"], pull["body"], repo, is_open_issue)
    if not found:
        print("The pull request follows the rules.")
        return 0
    text = "\n".join(f"- {problem}" for problem in found)
    print(f"{text}\n\nRules: {RULES_URL}")
    # A re-run repeats an old event: it must not close what was reopened in the meantime.
    first_run = os.environ.get("GITHUB_RUN_ATTEMPT", "1") == "1"
    if first_run and pull.get("state", "open") == "open" and should_close(event, repo):
        if os.environ.get("DRY_RUN"):
            print("Dry run: this pull request would be closed.")
        else:
            comment = (f"{MARKER}\nThank you. This pull request is closed because it does not "
                       f"follow the [contribution rules]({RULES_URL}):\n\n{text}\n\n"
                       "Please fix this and open a new pull request.")
            api("POST", f"/repos/{repo}/issues/{pull['number']}/comments", {"body": comment})
            api("PATCH", f"/repos/{repo}/pulls/{pull['number']}", {"state": "closed"})
    return 1


if __name__ == "__main__":
    sys.exit(main())
