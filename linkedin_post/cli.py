"""Installer for the linkedin-post Claude Code skill."""

from __future__ import annotations

import argparse
import logging
import shutil
from collections.abc import Sequence
from pathlib import Path

logger = logging.getLogger(__name__)

SKILL_NAME = "linkedin-post"
SKILL_DIR = Path(__file__).resolve().parent / "skill"


def install(home: Path | None = None, copy: bool = False) -> Path:
    """Install the skill into ``~/.claude/skills`` and seed the private profile.

    By default the skill directory is symlinked to this package, so edits
    propagate without reinstalling. The private profile is created from the
    shipped example only when it does not exist yet, and is never overwritten.

    Args:
        home: Home directory to install into. Defaults to the current user's.
        copy: Copy the files instead of symlinking them.

    Returns:
        The path of the installed skill directory.

    Raises:
        FileExistsError: If a real (non-symlink) directory already sits at the
            target path.
    """
    home = home or Path.home()
    target = home / ".claude" / "skills" / SKILL_NAME
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.is_symlink():
        target.unlink()
    elif target.exists():
        raise FileExistsError(f"{target} exists and is not a symlink; remove it first")

    if copy:
        shutil.copytree(SKILL_DIR, target)
    else:
        target.symlink_to(SKILL_DIR, target_is_directory=True)

    profile = home / ".config" / SKILL_NAME / "profile.md"
    if not profile.exists():
        profile.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SKILL_DIR / "profile.example.md", profile)
        logger.info("created private profile at %s", profile)

    return target


def main(argv: Sequence[str] | None = None) -> int:
    """Run the ``linkedin-post-install`` command.

    Args:
        argv: Command line arguments. Defaults to ``sys.argv[1:]``.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(
        prog="linkedin-post-install",
        description="Install the linkedin-post skill for Claude Code.",
    )
    parser.add_argument("--copy", action="store_true", help="copy files instead of symlinking")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        target = install(copy=args.copy)
    except FileExistsError as exc:
        logger.error("%s", exc)
        return 1
    print(f"Installed: {target}")
    print(f"Edit your private profile: {Path.home() / '.config' / SKILL_NAME / 'profile.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
