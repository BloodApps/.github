# Contributing to BloodApps

Thank you for helping. These rules hold in every BloodApps repository. A repository can add rules of its own, but not drop any of these. The [guidelines for every app](https://github.com/BloodApps/BloodApps.github.io/blob/main/GUIDELINES.md) hold too, and so does the [way of working in BloodFlow](https://github.com/BloodApps/BloodFlow/blob/main/instructions/INDEX.md), for people and AI models alike.

> [!IMPORTANT]
> **Every pull request needs an issue.** A pull request from outside without an issue, or one that breaks the [rules below](#the-rules-the-check-enforces), is **closed automatically**, usually within about an hour.

## In short

1. Open or pick an issue. Search the open and closed ones first.
2. Wait until the maintainer agrees: the issue has the status **Todo**, or a maintainer says so in a comment.
3. Make a branch from the current `main`, called `issue-<number>-<short-name>`.
4. Change one thing, and run the checks that the repository names.
5. Open a pull request against `main` with `Closes #<number>`.

## Issues

Use the form that fits. A repository with forms of its own shows those instead:

| Form | Use it when |
|---|---|
| **Bug** | Something does not work as described or as you would expect |
| **Feature** | You want the app to do something, and can say what |
| **Idea** | You have a thought that still needs discussion before anyone could build it |
| **Task** | A piece of work that is already agreed, mostly used by maintainers and their agents |

- One problem or one wish per issue.
- A question is not an issue. Ask it in [Discussions](https://github.com/orgs/BloodApps/discussions).
- A new app is suggested in [BloodApps.github.io](https://github.com/BloodApps/BloodApps.github.io/issues/new/choose).
- **Never report a security problem in an issue or a pull request.** Use "Report a vulnerability" in the Security tab of the repository.
- Write in English, short and in your own words. Long generated text may be closed unread.

Want to take an issue? Comment on it first, so that nobody does the same work twice. Issues labelled `good first issue` or `help wanted` are a good start.

## Pull requests

- One topic per pull request. Several small ones are better than one large one.
- Use the template: say what changed and why, and how you checked it. For a change to what users see, add a screenshot or a video.
- Code is documented. A change that users notice adds a line to `CHANGELOG.md` under `Unreleased`, if the repository has one.
- You are responsible for every line, also when a tool or an AI wrote it. Be ready to explain it.
- CI must pass. A pull request is merged only after the maintainer's OK, and always as a squash.

## The rules the check enforces

| Rule | Example |
|---|---|
| The description links an **open issue** of BloodApps with `Closes #12` (also `Fixes` or `Resolves`), or `Part of #12` when more pull requests follow | `Closes #12`, `Part of BloodApps/BloodTheme#3` |
| The title follows [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), at most 72 characters, no period at the end | `fix(player): keep the volume after a restart` |
| "What changed" and "How it was tested" are filled in | |

What happens when a rule is broken:

- **You have no write access to the repository:** the pull request is closed with a comment (the check usually turns red first) that says what was missing. GitHub does not let you reopen it, so fix it and open a new one. If you think this was a mistake, say so in the closed pull request.
- **You have write access** (maintainers and the agents working for them), your branch is in the repository itself, or you are a bot: nothing is closed. The check stays red, and editing the title or the description runs it again.

Dependabot is exempt.

## Commits

Commit messages follow Conventional Commits too: `feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `build`, `ci`, `style`, `chore`, `revert`.

**Never commit private data:** no keys, names of real people, mail addresses or paths of a computer. Commit with your GitHub noreply address, shown in your [email settings](https://github.com/settings/emails). If the repository has `.githooks/install.sh`, run `sh .githooks/install.sh` once after cloning and never use `--no-verify`.

## License

By contributing you agree that your work is released under the license of the repository.
