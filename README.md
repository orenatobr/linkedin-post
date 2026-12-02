# linkedin-post

A [Claude Code](https://claude.com/claude-code) skill that answers LinkedIn inbox messages and post comments for you, and publishes the reply through Chrome browser automation.

```text
/linkedin-post [post] <inbox|comment>, <name>
```

Examples:

```text
/linkedin-post inbox, Jane Doe
/linkedin-post post comment, John Smith
```

## What it does

- Reads the thread or comment from `<name>`.
- Replies in the interlocutor's language.
- For recruiters, checks five items: contract type, end client, budget, work model (remote or hybrid) and job description. It asks for what is missing.
- Declines politely when your private rules say so: low budget, weak match with your background, short term contract, relocation outside your allowed countries, or a company type you configured for silent decline.
- Publishes the reply with Chrome browser automation, then re-reads the thread to confirm it was sent.

The skill stops without publishing in one case only: it cannot confirm that the thread or comment belongs to `<name>`.

## Install

Requires Python 3.9 or newer and Claude Code with the Claude in Chrome extension.

```bash
git clone https://github.com/orenatobr/linkedin-post.git
cd linkedin-post
python3 -m pip install -e .
linkedin-post-install
```

`linkedin-post-install` does two things:

1. Symlinks `~/.claude/skills/linkedin-post` to the skill in this repository, so edits take effect immediately. Use `--copy` to copy the files instead.
2. Creates `~/.config/linkedin-post/profile.md` from the template if it does not exist. An existing profile is never overwritten.

Without pip, run `python3 -m linkedin_post.cli` from the repository root.

## Configure

Edit `~/.config/linkedin-post/profile.md`. It is private and stays outside the repository.

| Setting | Meaning |
| --- | --- |
| `browser_device_id` | Chrome device id passed to `select_browser`. Optional. |
| `min_b2b_daily_rate_eur` | Decline when the stated B2B daily rate is lower. Default 450. |
| `short_term_contract_below_months` | Contracts shorter than this are declined. Default 12. |
| `relocation_allowlist` | Relocation to any other country is declined. |
| `silent_decline_origins` | Company types declined without ever mentioning the reason. |
| Background | Facts used to judge the match and to avoid claiming anything untrue. |
| `notes_dir` | Optional directory where each run appends a short note. |

Budgets are normalized to EUR per working day before the comparison. A decline never reveals a threshold or any private criterion.

## Repository layout

```text
linkedin_post/
  cli.py                  installer (linkedin-post-install)
  skill/SKILL.md          the skill itself
  skill/profile.example.md  private profile template
tests/test_cli.py         installer and skill file checks
AGENTS.md                 instructions for AI agents working on this repo
CHANGELOG.md
```

## Development

```bash
python3 -m pip install -e ".[dev]"
python3 -m pytest
ruff check .
mypy linkedin_post
```

`main` is protected: changes land through a pull request that needs the owner's approval. The owner can bypass the approval requirement. Use Conventional Commits with a scope, for example `feat(skill): add a relocation rule`.

## Privacy

This repository is public. It contains no personal data. Your rules, background and device id live only in `~/.config/linkedin-post/profile.md`.

## License

MIT
