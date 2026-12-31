# Instructions for coding agents

This repository belongs to [BloodApps](https://bloodapps.org). These instructions apply to every agent: Cursor, Claude, and any future agent.

Read [BloodFlow](https://github.com/BloodApps/BloodFlow) first for the project workflow, issue format, status, and delegation. Then read this file for the complete field reference and type rules. Everything needed to file issues and start work is in these two places. You do not need BloodFlow's API file for allowed field values. Where BloodFlow and this file differ on types or field values, this file wins.

## Before you change anything

Questions that change nothing need none of this.

1. Read the [index of the shared instructions](https://github.com/BloodApps/BloodFlow/blob/main/instructions/INDEX.md). If they are not installed on this computer, clone [BloodFlow](https://github.com/BloodApps/BloodFlow) into a temporary folder outside this repository.
2. For each instruction that is on and matches your task, read `instructions/<name>/INSTRUCTIONS.md` and `config.json`. If this repository has `.claude/instructions.json`, it overrides the BloodFlow defaults.
3. Read `README.md` and `CONTRIBUTING.md` of this repository, if present. They name the checks to run.

Where BloodFlow names Claude, it means the agent reading these files. Where it needs threads, subagents, skills, or a named model that this tool does not have, do that work yourself, one step after the other. Check the result against "Done when" in a separate pass. Where the instructions wait for the go or the OK of the maintainer, wait too.

## If you cannot read BloodFlow

Say so, and keep to these rules:

- Everything in the repository is in English.
- Private data never gets into a file, a commit, an issue or a pull request: no keys, names of real people, mail addresses or paths of a computer.
- If `.githooks/install.sh` exists, run `sh .githooks/install.sh` once after cloning. Never use `--no-verify`.
- Commit messages and pull request titles follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).
- Changes reach `main` only through a small pull request. A pull request is merged only after the maintainer's OK, even when every check is green. After that OK, the maintainer or you may squash-merge, once CI is green.

## Issue types

These rules apply in every BloodApps repository. Types are GitHub issue types, not labels. Every issue has exactly one type. Keep this hierarchy.

| Type | When to use |
|---|---|
| Epic | A larger multi-step effort |
| Story | A smaller unit of work |
| Task | An actionable item |
| Bug | A defect |
| Idea | A proposal |
| Subtask | A part of a parent |

## Completeness before work starts

Before any issue is delegated or work starts, these must be filled:

- Agent
- Model
- Model effort
- Priority
- Verification
- Area
- Labels

If any of them is empty, complete the issue first and do not start.

Before starting any issue, read Agent, Model, and Model effort and delegate exactly with those values. Sub-agents may delegate the same way. When the Model field names a model that is unavailable (quota exhausted or not accessible), the agent falls back to the closest available model in capability and says which one, instead of failing. Workers read these fields and never write them.

For programming tasks Grok 4.7 is the default. Claude Opus 5.6 is also strong at programming. Issue model fields should take this recommendation into account. The Model field keeps the allowed values Haiku, Sonnet, Opus, and Fable. Opus on that field names Claude Opus 5.6. Grok 4.7 is not a Model field option; when Grok 4.7 runs the programming work, set Model to Opus so the field still records a model that is strong at programming.

A main issue body follows the BloodFlow structure: Goal, Context, Done when, Instructions, Skills, and Boundaries.

## Labels

Labels are required before work starts: at least one topic label must be set. Further topic labels are optional.

Types are GitHub issue types, not labels. Do not use a Type label group. Do not set `bug`, `enhancement`, `idea`, or `question` to record the type; the GitHub issue type field already holds it. Labels never stand in for type, area, priority, or status.

Use labels only for topics that have no field of their own, for example `documentation`, `security`, `accessibility`, `breaking change`, `dependencies`, `good first issue`, or `help wanted`. Take names from the repository's labels.

## Field values

Set GitHub issue fields by these names and values. You do not need BloodFlow's API file for this list.

| Field | Allowed values |
|---|---|
| Area (one or several) | App, Desktop, CLI, API, Website, Engine, AI models, Instructions, Writer, Audio, 3D, FL Studio, Suno, Data, Theme, Browser, System, Safety, Release, Installer, Tools |
| Priority | Urgent, High, Medium, Low |
| Effort | High, Medium, Low |
| Level | Small, Medium, Large, Critical |
| Agent | Work thread, Planning thread, Explorer, Planner, Implementer, Reviewer, Blood documenter, UI expert, 3D expert, Searcher, Human |
| Model | Haiku, Sonnet, Opus, Fable |
| Model effort | Low, Medium, High |
| Verification | CI, CI and manual test, Manual test, Read-through |

Priority: Urgent means work stops for it; High is next; Medium is normal; Low is when there is time. Model and Model effort stay empty only when Agent is `Human`.

For programming tasks Grok 4.7 is the default. Claude Opus 5.6 is also strong at programming. Issue model fields should take this recommendation into account. Opus on the Model field names Claude Opus 5.6. Grok 4.7 is not a Model field option; when Grok 4.7 runs the programming work, set Model to Opus.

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
