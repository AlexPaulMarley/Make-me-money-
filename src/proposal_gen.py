"""Upwork proposal generator: job description -> tailored proposal.

Usage:
    python -m src.proposal_gen --job path/to/job.txt
    python -m src.proposal_gen --job path/to/job.txt --profile path/to/profile.txt
    cat job.txt | python -m src.proposal_gen -

Output is plain text, ready to paste into Upwork.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import click
from dotenv import load_dotenv

PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "proposal.md"
DEFAULT_MODEL = "claude-sonnet-4-6"


def _load_system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def _build_user_message(job_text: str, profile_text: str | None) -> str:
    parts = ["=== UPWORK JOB POST ===", job_text.strip()]
    if profile_text and profile_text.strip():
        parts += ["", "=== FREELANCER PROFILE BLURB ===", profile_text.strip()]
    parts += ["", "Write the proposal now."]
    return "\n".join(parts)


def generate_proposal(job_text: str, profile_text: str | None = None, model: str | None = None) -> str:
    """Call Claude to generate an Upwork proposal. Returns plain-text output."""
    from anthropic import Anthropic

    client = Anthropic()
    response = client.messages.create(
        model=model or os.environ.get("CLAUDE_MODEL", DEFAULT_MODEL),
        max_tokens=1024,
        system=_load_system_prompt(),
        messages=[{"role": "user", "content": _build_user_message(job_text, profile_text)}],
    )
    return "".join(block.text for block in response.content if getattr(block, "type", None) == "text").strip()


@click.command()
@click.option(
    "--job",
    "job_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Path to the Upwork job description (plain text). Use '-' or omit to read from stdin.",
)
@click.option(
    "--profile",
    "profile_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Optional path to a freelancer profile blurb to draw credibility from.",
)
@click.option(
    "--model",
    type=str,
    default=None,
    help="Override the Claude model (defaults to CLAUDE_MODEL env or claude-sonnet-4-6).",
)
def main(job_path: Path | None, profile_path: Path | None, model: str | None) -> None:
    """Generate an Upwork proposal tailored to a job post."""
    load_dotenv()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        click.echo("ERROR: ANTHROPIC_API_KEY is not set. Copy .env.example to .env.", err=True)
        sys.exit(1)

    if job_path is None:
        if sys.stdin.isatty():
            click.echo("ERROR: provide --job or pipe the job description on stdin.", err=True)
            sys.exit(1)
        job_text = sys.stdin.read()
    else:
        job_text = job_path.read_text(encoding="utf-8")

    profile_text = profile_path.read_text(encoding="utf-8") if profile_path else None

    proposal = generate_proposal(job_text, profile_text=profile_text, model=model)
    click.echo(proposal)


if __name__ == "__main__":
    main()
