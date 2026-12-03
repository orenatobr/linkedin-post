"""Publish history: keeps the skill from reusing a post source or a commented thread.

URLs are read from stdin, one per line, so text copied from a web page never
reaches the shell command line.

Usage: ``python3 history.py <check|add> <source|thread> < urls``

Exit codes: 0 all URLs are new (``add`` also records them), 1 at least one was
already used (nothing is recorded), 2 invalid input.
"""

from __future__ import annotations

import argparse
import datetime
import logging
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

logger = logging.getLogger(__name__)

DEFAULT_FILE = Path.home() / ".config" / "linkedin-post" / "history.tsv"
SUBDOMAINS = re.compile(r"^(www|m|mobile|old|new)\.")
TRACKING = re.compile(
    r"^(utm_.*|trk|trackingid|refid|ref|ref_src|rcm|lipi|midtoken|fbclid|gclid|si|s|t|share_id)$"
)
# ponytail: LinkedIn may give one post an activity id and a different share or ugcPost id.
# The skill also checks the live thread for the user's own comment.
LINKEDIN_ID = re.compile(r"(?:activity|ugcPost|share)[-:](\d{15,})")


def canonical(url: str) -> str:
    """Reduce a URL to a key shared by its common variants.

    Args:
        url: An ``http`` or ``https`` URL.

    Returns:
        The key, without scheme, tracking parameters or fragment.

    Raises:
        ValueError: If ``url`` is not a web URL.
    """
    url = url.strip()
    parts = urlsplit(url)
    if (
        parts.scheme not in ("http", "https")
        or not parts.hostname
        or any(c.isspace() for c in url)
    ):
        raise ValueError(f"not a web URL: {url!r}")

    host = SUBDOMAINS.sub("", parts.hostname)
    path = parts.path.rstrip("/")
    if host.endswith("linkedin.com"):
        found = LINKEDIN_ID.search(url.replace("%3A", ":"))
        if found:
            return f"linkedin.com/{found.group(1)}"
        host = "linkedin.com"
    if host in ("x.com", "twitter.com"):
        status = re.search(r"/status/(\d+)", path)
        if status:
            return f"x.com/status/{status.group(1)}"
        host, path = "x.com", path.lower()
    if host == "arxiv.org":
        paper = re.match(r"/(?:abs|pdf|html)/(.+?)(?:v\d+)?(?:\.pdf)?$", path)
        if paper:
            return f"arxiv.org/abs/{paper.group(1)}"
    if host in ("reddit.com", "redd.it"):
        thread = (
            re.search(r"/comments/(\w+)", path)
            if host == "reddit.com"
            else re.match(r"/(\w+)", path)
        )
        if thread:
            return f"reddit.com/comments/{thread.group(1)}"

    query = urlencode(
        sorted(
            (k, v) for k, v in parse_qsl(parts.query) if not TRACKING.match(k.lower())
        )
    )
    return f"{host}{path}" + (f"?{query}" if query else "")


def find_used(ledger: Path, kind: str, urls: Sequence[str]) -> list[str]:
    """List the URLs already recorded under ``kind``.

    Args:
        ledger: History file. A missing file means nothing was used yet.
        kind: ``source`` or ``thread``.
        urls: Candidate URLs.

    Returns:
        The candidates that were already used.

    Raises:
        ValueError: If any candidate is not a web URL.
    """
    lines = ledger.read_text(encoding="utf-8").splitlines() if ledger.exists() else []
    seen = {tuple(line.split("\t")[1:3]) for line in lines}
    return [url for url in urls if (kind, canonical(url)) in seen]


def claim(ledger: Path, kind: str, urls: Sequence[str]) -> list[str]:
    """Record the URLs, only if none of them was used before.

    Args:
        ledger: History file, created when missing.
        kind: ``source`` or ``thread``.
        urls: URLs to record.

    Returns:
        The URLs that were already used. Empty means all were recorded.

    Raises:
        ValueError: If any URL is not a web URL.
    """
    # ponytail: no file lock, one user runs one session at a time.
    used = find_used(ledger, kind, urls)
    if not used:
        today = datetime.date.today().isoformat()
        ledger.parent.mkdir(parents=True, exist_ok=True)
        with ledger.open("a", encoding="utf-8") as handle:
            for key in dict.fromkeys(canonical(url) for url in urls):
                handle.write(f"{today}\t{kind}\t{key}\n")
    return used


def main(argv: Sequence[str] | None = None) -> int:
    """Run the history command.

    Args:
        argv: Command line arguments. Defaults to ``sys.argv[1:]``.

    Returns:
        Process exit code, as described in the module docstring.
    """
    parser = argparse.ArgumentParser(
        description="Track used post sources and commented threads."
    )
    parser.add_argument("command", choices=("check", "add"))
    parser.add_argument("kind", choices=("source", "thread"))
    parser.add_argument("--file", type=Path, default=DEFAULT_FILE, help="history file")
    args = parser.parse_args(argv)

    urls = [line.strip() for line in sys.stdin if line.strip()]
    try:
        if not urls:
            raise ValueError("no URL on stdin")
        action = claim if args.command == "add" else find_used
        used = action(args.file, args.kind, urls)
    except ValueError as exc:
        logger.error("%s", exc)
        return 2
    for url in used:
        print(f"already used: {url}")
    return 1 if used else 0


if __name__ == "__main__":
    raise SystemExit(main())
