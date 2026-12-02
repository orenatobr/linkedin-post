"""Tests for the linkedin-post installer and the shipped skill files."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from linkedin_post import cli

REPO = Path(__file__).resolve().parent.parent
DASHES = (chr(0x2014), chr(0x2013))


def test_install_symlinks_skill_and_creates_profile(tmp_path: Path) -> None:
    target = cli.install(home=tmp_path)

    assert target == tmp_path / ".claude" / "skills" / "linkedin-post"
    assert target.is_symlink()
    assert (target / "SKILL.md").is_file()
    profile = tmp_path / ".config" / "linkedin-post" / "profile.md"
    assert profile.is_file()


def test_install_is_idempotent_and_keeps_existing_profile(tmp_path: Path) -> None:
    cli.install(home=tmp_path)
    profile = tmp_path / ".config" / "linkedin-post" / "profile.md"
    profile.write_text("custom", encoding="utf-8")

    cli.install(home=tmp_path)

    assert profile.read_text(encoding="utf-8") == "custom"


def test_install_copy_mode_makes_a_real_directory(tmp_path: Path) -> None:
    target = cli.install(home=tmp_path, copy=True)

    assert target.is_dir() and not target.is_symlink()
    assert (target / "SKILL.md").is_file()


def test_install_refuses_to_overwrite_a_real_directory(tmp_path: Path) -> None:
    existing = tmp_path / ".claude" / "skills" / "linkedin-post"
    existing.mkdir(parents=True)

    with pytest.raises(FileExistsError):
        cli.install(home=tmp_path)


def test_skill_frontmatter_is_valid_yaml() -> None:
    text = (REPO / "linkedin_post" / "skill" / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert match, "SKILL.md must start with YAML frontmatter"
    meta = yaml.safe_load(match.group(1))

    assert meta["name"] == "linkedin-post"
    assert isinstance(meta["description"], str) and meta["description"]
    assert meta["argument-hint"]


def test_no_em_or_en_dashes_in_text_files() -> None:
    offenders = []
    for path in REPO.rglob("*"):
        parts = set(path.relative_to(REPO).parts)
        if not path.is_file() or parts & {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache"}:
            continue
        if path.suffix in {".md", ".py", ".txt", ".cfg", ".toml", ""}:
            text = path.read_text(encoding="utf-8", errors="ignore")
            if any(d in text for d in DASHES):
                offenders.append(str(path.relative_to(REPO)))
    assert not offenders, f"em/en dashes found in: {offenders}"
