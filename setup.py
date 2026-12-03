"""Packaging for the linkedin-post Claude Code skill."""

from pathlib import Path

from setuptools import find_packages, setup

ROOT = Path(__file__).parent

setup(
    name="linkedin-post",
    version="0.1.0",
    description="A Claude Code skill that replies, posts and comments on LinkedIn.",
    long_description=(ROOT / "README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    author="orenatobr",
    url="https://github.com/orenatobr/linkedin-post",
    license="MIT",
    packages=find_packages(exclude=["tests"]),
    package_data={"linkedin_post": ["skill/*.md", "skill/*.py"]},
    python_requires=">=3.9",
    extras_require={"dev": ["pytest", "pyyaml", "ruff", "mypy"]},
    entry_points={"console_scripts": ["linkedin-post-install=linkedin_post.cli:main"]},
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
    ],
)
