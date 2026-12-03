"""Tests for the publish history that prevents reusing a source or a thread."""

from __future__ import annotations

import io
from pathlib import Path

import pytest

from linkedin_post.skill import history

ACTIVITY = "7123456789012345678"


@pytest.mark.parametrize(
    ("first", "second"),
    [
        (
            "https://x.com/someone/status/123?s=20",
            "https://twitter.com/Someone/status/123/photo/1",
        ),
        (
            "https://arxiv.org/abs/2401.01234",
            "http://www.arxiv.org/pdf/2401.01234v3.pdf",
        ),
        (
            "https://www.reddit.com/r/MachineLearning/comments/abc123/a_title/",
            "https://old.reddit.com/r/MachineLearning/comments/abc123/?utm_source=share",
        ),
        ("https://redd.it/abc123", "https://reddit.com/comments/abc123"),
        (
            f"https://www.linkedin.com/posts/jane_topic-activity-{ACTIVITY}-AbCd?trk=x",
            f"https://ie.linkedin.com/feed/update/urn:li:activity:{ACTIVITY}/",
        ),
        (
            "https://example.org/post/?utm_medium=social#top",
            "https://www.example.org/post",
        ),
    ],
)
def test_variants_of_one_url_share_a_key(first: str, second: str) -> None:
    assert history.canonical(first) == history.canonical(second)


def test_meaningful_query_parameters_keep_urls_apart() -> None:
    base = "https://scholar.google.com/citations?citation_for_view="

    assert history.canonical(base + "a") != history.canonical(base + "b")


@pytest.mark.parametrize(
    "bad", ["", "not a url", "ftp://example.org/a", "https://a.org/b c"]
)
def test_canonical_rejects_non_web_urls(bad: str) -> None:
    with pytest.raises(ValueError):
        history.canonical(bad)


def test_add_records_urls_once(tmp_path: Path) -> None:
    ledger = tmp_path / "sub" / "history.tsv"

    assert history.claim(ledger, "source", ["https://arxiv.org/abs/2401.01234"]) == []
    used = history.claim(ledger, "source", ["https://arxiv.org/pdf/2401.01234v2"])

    assert used == ["https://arxiv.org/pdf/2401.01234v2"]
    assert len(ledger.read_text(encoding="utf-8").splitlines()) == 1


def test_add_is_all_or_nothing(tmp_path: Path) -> None:
    ledger = tmp_path / "history.tsv"
    history.claim(ledger, "source", ["https://example.org/old"])

    history.claim(
        ledger, "source", ["https://example.org/new", "https://example.org/old"]
    )

    assert history.find_used(ledger, "source", ["https://example.org/new"]) == []


def test_kinds_are_independent(tmp_path: Path) -> None:
    ledger = tmp_path / "history.tsv"
    history.claim(ledger, "source", ["https://example.org/a"])

    assert history.find_used(ledger, "thread", ["https://example.org/a"]) == []


@pytest.mark.parametrize(
    ("command", "stdin", "code"),
    [
        ("check", "https://example.org/used\n", 1),
        ("check", "https://example.org/fresh\n", 0),
        ("add", "https://example.org/fresh\n", 0),
        ("check", "garbage\n", 2),
        ("add", "\n", 2),
    ],
)
def test_main_exit_codes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, command: str, stdin: str, code: int
) -> None:
    ledger = tmp_path / "history.tsv"
    history.claim(ledger, "thread", ["https://example.org/used"])
    monkeypatch.setattr("sys.stdin", io.StringIO(stdin))

    assert history.main([command, "thread", "--file", str(ledger)]) == code
