# Instructions for coding agents

This repository belongs to [BloodApps](https://bloodapps.org). Its way of working is written for Claude Code and holds for every other AI model and coding tool too.

BloodFlow is the single source of truth for project workflow and structure. It applies to every agent, not only Claude Code: Cursor, Claude, and any future agent. Before starting any work, every agent must read BloodFlow's instructions, status definitions, issue format, and delegation rules.

## Before you change anything

Questions that change nothing need none of this.

1. Read the [index of the shared instructions](https://github.com/BloodApps/BloodFlow/blob/main/instructions/INDEX.md). If they are not installed on this computer, clone [BloodFlow](https://github.com/BloodApps/BloodFlow) into a temporary folder outside this repository.
2. For each instruction that is on and matches your task, read `instructions/<name>/INSTRUCTIONS.md` and `config.json`. `.claude/instructions.json` in this repository, if present, overrides the defaults.
3. Read `README.md` and `CONTRIBUTING.md` of this repository, if present. They name the checks to run.

## Outside Claude Code

- Where the instructions say "Claude", they mean you.
- Where they need something your tool does not have, such as threads, subagents, skills or a Claude model, do that work yourself, one step after the other. Check the result against "Done when" in a separate pass.
- Where they wait for the go or the OK of the maintainer, wait too.

## If you cannot read the instructions

Say so, and keep to these rules:

- Everything in the repository is in English.
- Private data never gets into a file, a commit, an issue or a pull request: no keys, names of real people, mail addresses or paths of a computer.
- If `.githooks/install.sh` exists, run `sh .githooks/install.sh` once after cloning. Never use `--no-verify`.
- Commit messages and pull request titles follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).
- Changes reach `main` only through a small pull request. A pull request is merged only after the maintainer's OK, even when every check is green. After that OK, the maintainer or you may squash-merge, once CI is green.

## Issue rules

These rules apply in every BloodApps repository.

- Before any issue is delegated or work starts, it must have all seven fields filled: Agent, Model, Model effort, Priority, Verification, Area, and Labels. If any field is empty, complete the issue first and do not start.
- Before starting any issue, read Agent, Model, and Model effort and delegate exactly with those values. Sub-agents may delegate the same way. If the named model is unavailable, use the closest similar model and say which one. Workers read these fields and never write them.
- Types: Goal is a checklist that needs the maintainer's OK. Epic is a larger multi-step effort. Story is a smaller unit of work. Task is an actionable item. Bug, Idea, and Subtask keep their usual meaning. Keep this hierarchy in every BloodApps repository.
- A main issue body follows the BloodFlow structure: Goal, Context, Done when, Instructions, Skills, and Boundaries.

The Goal type can be ignored for now.

## Issue status

Quoted from BloodFlow `instructions/project-manager/INSTRUCTIONS.md`:

Use GitHub's own issue status, not the open or closed state alone.

| Status | Meaning |
|---|---|
| Backlog | Written down, but not ready: something blocks it, or a decision is missing |
| Todo | Ready to start: clear, and nothing blocks it |
| In progress | Someone works on it |
| In review | Its pull request waits for review or for my OK |
| Done, Not planned, Duplicate | Closed, with the reason |

BloodFlow does not define a status spelled `To-do`. It uses `Todo`.

BloodFlow does not give Done a separate definition from Not planned. Both are defined only as: Closed, with the reason.

BloodFlow does not give Not planned a separate definition from Done. Both are defined only as: Closed, with the reason.
