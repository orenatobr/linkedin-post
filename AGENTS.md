# AGENTS.md

Instructions for AI agents working in this repository.

## What this repo is

A Claude Code skill (`/linkedin-post inbox, <name> | answer, <name> | post | comment`) plus a small Python installer. The skill is the product: `linkedin_post/skill/SKILL.md`.

## Layout

- `linkedin_post/skill/SKILL.md`: the skill. Frontmatter `description` must stay a quoted YAML string.
- `linkedin_post/skill/profile.example.md`: template of the private profile.
- `linkedin_post/skill/history.py`: stdlib only script that stops a post source or a commented thread from being used twice. Runs from the installed skill directory.
- `linkedin_post/cli.py`: `install()` symlinks or copies the skill into `~/.claude/skills/linkedin-post` and seeds `~/.config/linkedin-post/profile.md`.
- `setup.py`: packaging, console script `linkedin-post-install`.
- `tests/test_cli.py`: installer, frontmatter and dash checks.
- `tests/test_history.py`: URL normalization and history exit codes.

## Hard rules

1. All text is en-US: code, comments, docs, commits, PRs.
2. Never write an em dash or an en dash anywhere. A test enforces it.
3. This repo is public. Never commit personal data: names, emails, phone numbers, device ids, thresholds tied to a person, or real conversations. Private values belong in `~/.config/linkedin-post/profile.md`.
4. A decline reply must never reveal a private criterion (threshold, list, country, company type).
5. Browser automation uses Chrome (`mcp__claude-in-chrome__*`). Never Safari.

## Workflow

- Branch from `main`: `<type>/<short-kebab-description>`.
- Conventional Commits with a mandatory scope: `feat(skill): ...`, `fix(cli): ...`, `docs(readme): ...`.
- Do not add AI attribution lines to commits or PRs.
- `main` is protected. Open a pull request. The owner approves, or bypasses the approval as an admin.
- Update `CHANGELOG.md` under `[Unreleased]` for every user visible change.

## Checks before a PR

```bash
python3 -m pytest
ruff check .
mypy linkedin_post
```

Write the failing test first for any change to `cli.py` or `history.py`. Use `logging`, not `print`, except for the CLI's user facing output.
