# linkedin-post

A [Claude Code](https://claude.com/claude-code) skill that answers LinkedIn inbox messages and threads, writes posts with cited AI insights and comments on posts for you, publishing through Chrome browser automation.

| Command | What it does |
| --- | --- |
| `/linkedin-post inbox, <name>` | Replies to an inbox message. |
| `/linkedin-post answer, <name>` | Answers a comment thread. |
| `/linkedin-post post` | Publishes a post of yours with an insight on AI trends, with sources. |
| `/linkedin-post comment` | Comments on a post by a senior researcher or recruiter. |

Examples:

```text
/linkedin-post inbox, Jane Doe
/linkedin-post answer, John Smith
/linkedin-post post
/linkedin-post comment
```

`answer, <name>` replaces the former `comment, <name>` and `post comment, <name>`.

## What it does

### `inbox` and `answer`

- Reads the message or thread from `<name>`.
- Replies in the interlocutor's language.
- For recruiters, checks five items: contract type, end client, budget, work model (remote or hybrid) and job description. It asks for what is missing.
- Declines politely when your private rules say so: low budget, weak match with your background, short term contract, relocation outside your allowed countries, or a company type you configured for silent decline.

### `post`

- Researches recent trends from leading AI researchers on X, papers on Google Scholar and discussions on Hacker News.
- Reads each source before citing it, and always ends the post with its sources and links.
- Never builds a new insight on a source it already used.

### `comment`

- Looks for a recent post by a senior AI researcher or recruiter based in the United States, Canada, Ireland, the United Kingdom or Australia.
- Publishes one short comment that responds to the post and invites a reply.
- Never comments twice on the same thread.

Every mode publishes without asking for confirmation, then re-reads the page to confirm the text was sent. It stops without publishing on a malformed command, when it cannot verify the target, or when it finds no fresh source or thread.

## History

`post` and `comment` record used sources and commented threads in `~/.config/linkedin-post/history.tsv`, through `linkedin_post/skill/history.py`. The helper normalizes common URL variants (X and Twitter, arXiv abstract and PDF, Reddit, LinkedIn permalinks), so the same item is recognized under a different link. Delete a line only if you want that source or thread to be eligible again.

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

`post` also uses a Google Scholar MCP server when one is configured, and falls back to Chrome. X and LinkedIn must be signed in on that Chrome.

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
  skill/history.py        used sources and commented threads
  skill/profile.example.md  private profile template
tests/test_cli.py         installer and skill file checks
tests/test_history.py     history helper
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
