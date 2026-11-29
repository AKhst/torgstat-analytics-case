# Git Cheat Sheet

Run commands from the repository root. Replace the example branch, remote and
file names when needed.

## Start a work session

```bash
git status --short --branch
git branch -vv
git fetch origin
git log --oneline --left-right HEAD...@{upstream}
```

In the last command, lines marked `<` are local-only and `>` are
upstream-only. The command requires the current branch to have an upstream.
For a clean branch that should advance to its upstream:

```bash
git pull --ff-only
```

If Git reports divergence, inspect both sides before integrating. In Windows,
close Power BI Desktop before switching branches or pulling.

## Make a focused change

```bash
git switch main
git pull --ff-only
git switch -c docs/portfolio-review
```

When working on an existing ticket, switch to its feature branch instead.
To get an existing remote branch for the first time:

```bash
git fetch origin
git switch --track origin/fix/pbi-core-metrics
```

## Inspect, stage and commit

```bash
git diff --stat
git diff --check
git diff -- README.md
git add README.md
git diff --cached --check
git diff --cached
git commit -m "docs: clarify the portfolio walkthrough"
git push -u origin HEAD
```

Use `git diff` for working-copy edits and `git diff --cached` for the next
commit. If you staged a file by mistake, `git restore --staged -- README.md`
keeps the file edits. Before staging Power BI changes, inspect the server
parameter and exclude machine-specific settings.

## Save an unstaged draft before restoring files

```bash
git diff --binary --output=../torgstat-draft.patch
git apply --reverse --check ../torgstat-draft.patch
```

The reverse check verifies that the patch covers edits still present. On the
matching clean base, use `git apply --check ../torgstat-draft.patch` before
reapplying it. Check staged and untracked files separately in `git status`.

To undo a published change while keeping the published history, create a new
`git revert` commit for the specific change and review the result.
