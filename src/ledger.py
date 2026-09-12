"""Ledger CLI for the Make-me-money- £50 experiment.

Single source of truth for ROI. Reads and writes `budget.yaml` at the repo root.

Usage:
    python -m src.ledger add-expense --amount 6 --note "Fiverr Seller Plus"
    python -m src.ledger add-income --amount 35 --hours 0.8 --note "Fiverr order #1"
    python -m src.ledger report
    python -m src.ledger list
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import click
import yaml

BUDGET_PATH = Path(__file__).resolve().parent.parent / "budget.yaml"


def _load() -> dict[str, Any]:
    with BUDGET_PATH.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _save(data: dict[str, Any]) -> None:
    with BUDGET_PATH.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)


def _append_transaction(entry: dict[str, Any]) -> None:
    data = _load()
    data.setdefault("transactions", []).append(entry)
    _save(data)


@dataclass
class Totals:
    starting_capital: float
    expenses: float
    income: float
    hours: float

    @property
    def net_profit(self) -> float:
        return self.income - self.expenses

    @property
    def remaining_capital(self) -> float:
        return self.starting_capital - self.expenses

    @property
    def hourly_rate(self) -> float | None:
        if self.hours <= 0:
            return None
        return self.net_profit / self.hours


def _totals(data: dict[str, Any]) -> Totals:
    starting = float(data.get("starting_capital_gbp", 0))
    expenses = 0.0
    income = 0.0
    hours = 0.0
    for tx in data.get("transactions", []) or []:
        amount = float(tx.get("amount_gbp", 0))
        if tx.get("type") == "expense":
            expenses += amount
        elif tx.get("type") == "income":
            income += amount
            hours += float(tx.get("hours_spent") or 0)
    return Totals(starting, expenses, income, hours)


@click.group()
def cli() -> None:
    """Ledger for the £50 make-money experiment."""


@cli.command("add-expense")
@click.option("--amount", type=float, required=True, help="Amount in GBP (positive).")
@click.option("--note", type=str, required=True, help="What the money was spent on.")
@click.option("--on", "tx_date", type=str, default=None, help="ISO date (YYYY-MM-DD). Defaults to today.")
def add_expense(amount: float, note: str, tx_date: str | None) -> None:
    """Record an expense."""
    if amount <= 0:
        raise click.BadParameter("Amount must be positive.")
    entry = {
        "date": tx_date or date.today().isoformat(),
        "type": "expense",
        "amount_gbp": round(amount, 2),
        "note": note,
    }
    _append_transaction(entry)
    click.echo(f"Logged expense: £{amount:.2f} — {note}")


@cli.command("add-income")
@click.option("--amount", type=float, required=True, help="Amount in GBP received (net of platform fees).")
@click.option("--note", type=str, required=True, help="Order description.")
@click.option("--hours", type=float, default=None, help="Hours spent delivering the order.")
@click.option("--on", "tx_date", type=str, default=None, help="ISO date (YYYY-MM-DD). Defaults to today.")
def add_income(amount: float, note: str, hours: float | None, tx_date: str | None) -> None:
    """Record income from a completed order."""
    if amount <= 0:
        raise click.BadParameter("Amount must be positive.")
    entry: dict[str, Any] = {
        "date": tx_date or date.today().isoformat(),
        "type": "income",
        "amount_gbp": round(amount, 2),
        "note": note,
    }
    if hours is not None:
        if hours < 0:
            raise click.BadParameter("Hours must be non-negative.")
        entry["hours_spent"] = round(hours, 2)
    _append_transaction(entry)
    click.echo(f"Logged income: £{amount:.2f} — {note}")


@cli.command("list")
def list_transactions() -> None:
    """List all transactions chronologically."""
    data = _load()
    txs = data.get("transactions", []) or []
    if not txs:
        click.echo("(no transactions yet)")
        return
    click.echo(f"{'Date':<12} {'Type':<8} {'Amount':>10}  Note")
    click.echo("-" * 60)
    for tx in txs:
        click.echo(
            f"{tx.get('date', ''):<12} "
            f"{tx.get('type', ''):<8} "
            f"£{float(tx.get('amount_gbp', 0)):>8.2f}  "
            f"{tx.get('note', '')}"
        )


@cli.command("report")
def report() -> None:
    """Show the P&L dashboard: spend, income, profit, hourly rate."""
    data = _load()
    t = _totals(data)
    click.echo("=" * 46)
    click.echo(" Make-me-money-  P&L report")
    click.echo("=" * 46)
    click.echo(f"  Starting capital   £{t.starting_capital:>8.2f}")
    click.echo(f"  Expenses           £{t.expenses:>8.2f}")
    click.echo(f"  Remaining capital  £{t.remaining_capital:>8.2f}")
    click.echo(f"  Income             £{t.income:>8.2f}")
    click.echo("-" * 46)
    click.echo(f"  Net profit         £{t.net_profit:>8.2f}")
    if t.hours > 0:
        assert t.hourly_rate is not None
        click.echo(f"  Hours logged         {t.hours:>8.2f}")
        click.echo(f"  Effective £/hour   £{t.hourly_rate:>8.2f}")
    else:
        click.echo("  Hours logged         (none yet)")
    click.echo("=" * 46)


if __name__ == "__main__":
    cli()
