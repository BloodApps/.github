# .github

The organization's start page and the defaults for all BloodApps repositories.

| File | What it does |
|------|--------------|
| `profile/README.md` | The start page shown at https://github.com/BloodApps. Change it when an app is added or its status changes |
| `CONTRIBUTING.md` | The contribution rules |
| `.github/ISSUE_TEMPLATE/` | Issue forms "Bug", "Feature", "Idea" and "Task". Blank issues are off |
| `.github/pull_request_template.md` | Template for every pull request |

GitHub uses the rules and templates in every BloodApps repository that has no own file of the same kind.
A repository with its own `.github/ISSUE_TEMPLATE` folder does not show the forms from here.

## Pull request check

`scripts/pr_rules.py`, run through `.github/workflows/pr-rules.yml`, enforces the rules in `CONTRIBUTING.md`.
GitHub does not apply a workflow to other repositories by itself. A repository takes part with two files.

`.github/workflows/pr-rules-caller.yml` turns the check of a pull request red:

```yaml
name: PR rules
on:
  pull_request:
    types: [opened, reopened, edited, synchronize]
permissions:
  contents: read
  issues: read
  pull-requests: read
jobs:
  rules:
    uses: BloodApps/.github/.github/workflows/pr-rules.yml@main
```

`.github/workflows/pr-rules-close.yml` closes pull requests from outside that break a rule, once an hour:

```yaml
name: PR rules, close
on:
  schedule:
    - cron: "17 * * * *"
  workflow_dispatch:
permissions:
  contents: read
  issues: read
  pull-requests: write
jobs:
  rules:
    uses: BloodApps/.github/.github/workflows/pr-rules.yml@main
    with:
      close: true
```

GitHub may start a schedule late, and it stops one in a public repository after 60 days without activity.

## Shared CI workflows

Two more workflows are reusable, so that the apps do not each keep a copy. The comments at the top of each file say how to call it.

| Workflow | What it does |
|---|---|
| `.github/workflows/blood-check.yml` | Runs the `check.sh` of an app with the packages and caches it needs |
| `.github/workflows/private-data-check.yml` | Checks a pull request for private data and for the commit format |

Tests of the script: `python3 -B -m unittest discover -s scripts -v`

The rules for all apps are in the [guidelines](https://github.com/BloodApps/BloodApps.github.io/blob/main/GUIDELINES.md).
