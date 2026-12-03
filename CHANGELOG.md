# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- **Breaking:** `comment, <name>` and `post comment, <name>` are now `answer, <name>`. `post` and `comment` are modes of their own, and a malformed command publishes nothing.

### Fixed

- The writing style no longer asks for the sender's first name unconditionally: it applies only when rule 10 calls for a greeting.
- Replies were sent as one block of text. The skill now writes short paragraphs (greeting, one idea per paragraph, sign-off) and types line breaks as Shift+Enter in the composer.

### Added

- `post` mode: publishes a post with an insight on AI trends researched on X, Google Scholar and Hacker News, always citing the sources.
- `comment` mode: comments on a recent post by a senior researcher or recruiter in the United States, Canada, Ireland, the United Kingdom or Australia.
- `history.py`: records used sources and commented threads so neither is used twice.
- Mirroring rule (rule 10): the reply carries a greeting or a sign-off only when the interlocutor's last message does, in an equivalent form.
- CV rule (rule 9): when asked for the CV in an inbox thread, attach the latest en-US CV from `~/Documents/Carreira/Resume/`.

## [0.1.0] - 2026-12-02

### Added

- `linkedin-post` skill: answers a LinkedIn inbox message or post comment, invoked as `/linkedin-post [post] <inbox|comment>, <name>`.
- Recruiter analysis of contract type, end client, budget, work model and job description, asking for whatever is missing.
- Polite decline rules for low B2B budget, weak background match, silent decline origins, short term contracts and relocation outside an allowlist.
- Publishing through Chrome browser automation with target verification before sending and a re-read after sending.
- Private profile template, copied to `~/.config/linkedin-post/profile.md`, so rules and background never enter the repository.
- `linkedin-post-install` command and `setup.py` packaging, with symlink or copy install into `~/.claude/skills`.
- Tests for the installer, the skill frontmatter and the no em dash rule.
- `AGENTS.md` and `CLAUDE.md` for AI agents, plus branch protection on `main` (pull request with owner approval, owner can bypass).

[Unreleased]: https://github.com/orenatobr/linkedin-post/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/orenatobr/linkedin-post/releases/tag/v0.1.0
