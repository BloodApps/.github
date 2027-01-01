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

`.github/workflows/pr-rules.yml` runs `scripts/pr_rules.py`, which enforces the rules in `CONTRIBUTING.md`.
GitHub does not apply a workflow to other repositories by itself. A repository takes part with this file as
`.github/workflows/pr-rules-caller.yml`:

```yaml
name: PR rules
on:
  pull_request_target:
    types: [opened, reopened, edited, synchronize]
permissions:
  contents: read
  issues: read
  pull-requests: write
jobs:
  rules:
    uses: BloodApps/.github/.github/workflows/pr-rules.yml@main
```

Tests of the script: `python3 -B -m unittest discover -s scripts -v`

The rules for all apps are in the [guidelines](https://github.com/BloodApps/BloodApps.github.io/blob/main/GUIDELINES.md).

