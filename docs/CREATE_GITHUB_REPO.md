# Create GitHub repository (run after Git and GitHub CLI are installed)

## Prerequisites

1. [Git for Windows](https://git-scm.com/download/win)
2. [GitHub CLI](https://cli.github.com/) — `winget install GitHub.cli`
3. Authenticate: `gh auth login`

## Create the repository

From the project root:

```powershell
# Initialize local repository
git init
git add .
git commit -m "Initial commit: governance-aware currency agent for ANTS Platform"

# Create public repo under your account (change name/org as needed)
gh repo create governance-sample --public --source=. --remote=origin --push --description "Python sample agent instrumented for ANTS Platform AI Governance"
```

For an organization:

```powershell
gh repo create AgenticAnts/governance-sample --public --source=. --remote=origin --push
```

## Verify

```powershell
gh repo view --web
```
