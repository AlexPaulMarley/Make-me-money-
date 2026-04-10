"""CV rewrite pipeline: raw CV + target job advert -> tailored markdown CV.

Usage:
    python -m src.cv_rewrite --cv path/to/cv.txt --job path/to/job.txt
    python -m src.cv_rewrite --cv path/to/cv.txt --job path/to/job.txt --out output.md

If --out is omitted, the result is printed to stdout.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import click
from dotenv import load_dotenv

PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "cv_rewrite.md"
DEFAULT_MODEL = "claude-sonnet-4-6"


def _load_system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def _build_user_message(cv_text: str, job_text: str) -> str:
    return (
        "Please rewrite the following CV so it is tailored to the target job "
        "advert, following the rules in the system prompt.\n\n"
        "=== CLIENT'S EXISTING CV ===\n"
        f"{cv_text.strip()}\n\n"
        "=== TARGET JOB ADVERT ===\n"
        f"{job_text.strip()}\n"
    )


def rewrite_cv(cv_text: str, job_text: str, model: str | None = None) -> str:
    """Call Claude to rewrite the CV. Returns the markdown output."""
    # Imported here so that `--help` works even if the SDK isn't installed yet.
    from anthropic import Anthropic

    client = Anthropic()  # reads ANTHROPIC_API_KEY from env
    response = client.messages.create(
        model=model or os.environ.get("CLAUDE_MODEL", DEFAULT_MODEL),
        max_tokens=4096,
        system=_load_system_prompt(),
        messages=[{"role": "user", "content": _build_user_message(cv_text, job_text)}],
    )
    # Concatenate any text blocks in the response.
    return "".join(block.text for block in response.content if getattr(block, "type", None) == "text")


@click.command()
@click.option(
    "--cv",
    "cv_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the client's existing CV (plain text or markdown).",
)
@click.option(
    "--job",
    "job_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the target job advert (plain text).",
)
@click.option(
    "--out",
    "out_path",
    type=click.Path(dir_okay=False, path_type=Path),
    default=None,
    help="Where to write the rewritten CV. Defaults to stdout.",
)
@click.option(
    "--model",
    type=str,
    default=None,
    help="Override the Claude model (defaults to CLAUDE_MODEL env or claude-sonnet-4-6).",
)
def main(cv_path: Path, job_path: Path, out_path: Path | None, model: str | None) -> None:
    """Rewrite a CV to be tailored to a specific job advert using Claude."""
    load_dotenv()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        click.echo("ERROR: ANTHROPIC_API_KEY is not set. Copy .env.example to .env.", err=True)
        sys.exit(1)

    cv_text = cv_path.read_text(encoding="utf-8")
    job_text = job_path.read_text(encoding="utf-8")

    result = rewrite_cv(cv_text, job_text, model=model)

    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(result, encoding="utf-8")
        click.echo(f"Wrote tailored CV to {out_path}")
    else:
        click.echo(result)


if __name__ == "__main__":
    main()
