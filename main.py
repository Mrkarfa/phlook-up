#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════╗
║              📱  Phone Number Lookup Tool  📱           ║
║          Indian Mobile Number Information Finder         ║
║               (Truecaller-like Application)              ║
╚══════════════════════════════════════════════════════════╝

A CLI tool to look up information about Indian mobile numbers:
  • Country & Country Code
  • Carrier / Operator
  • SIM Registration Location
  • Registered Name (via Truecaller, if configured)

Usage:
    python main.py
    python main.py +919876543210
"""

import sys
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich import box

from phone_lookup import lookup, is_truecaller_configured

# ──────────────────────────────────────────────
# Console setup
# ──────────────────────────────────────────────
console = Console()

# ──────────────────────────────────────────────
# Banner
# ──────────────────────────────────────────────
BANNER = r"""
[bold cyan]  ╔══════════════════════════════════════════════════════╗[/]
[bold cyan]  ║[/] [bold yellow]  📱  Phone Number Lookup  📱[/]                        [bold cyan]║[/]
[bold cyan]  ║[/] [dim]  Indian Mobile Number Info Finder[/]                  [bold cyan]║[/]
[bold cyan]  ║[/] [dim]  Powered by phonenumbers & Truecaller[/]             [bold cyan]║[/]
[bold cyan]  ╚══════════════════════════════════════════════════════╝[/]
"""


def print_banner():
    """Display the application banner."""
    console.print(BANNER)


def display_result(info: dict):
    """Render the lookup result as a beautiful Rich table inside a panel."""

    table = Table(
        show_header=True,
        header_style="bold magenta",
        box=box.ROUNDED,
        border_style="cyan",
        title="[bold green]📋 Lookup Result[/]",
        title_style="bold green",
        min_width=50,
    )
    table.add_column("Field", style="bold white", width=22)
    table.add_column("Details", style="bold yellow", width=35)

    table.add_row("📞  Number", info["formatted_number"])
    table.add_row("🌍  Country", f'{info["country"]}  ({info["country_code"]})')
    table.add_row("👤  Registered Name", info["registered_name"])
    table.add_row("📡  Carrier / Operator", info["carrier"])
    table.add_row("📍  Location (SIM)", info["location"])
    table.add_row("🕐  Timezone", info["timezone"])

    console.print()
    console.print(table, justify="center")
    console.print()


def display_error(message: str):
    """Show an error panel."""
    console.print()
    console.print(
        Panel(
            f"[bold red]✘  {message}[/]",
            title="[red]Error[/]",
            border_style="red",
            box=box.HEAVY,
            padding=(1, 2),
        )
    )
    console.print()


def display_auth_notice():
    """Show a notice about Truecaller auth if not configured."""
    if not is_truecaller_configured():
        console.print(
            Panel(
                "[dim]💡 Truecaller authentication is not configured.\n"
                "   The 'Registered Name' field requires a Truecaller auth token.\n"
                "   To set it up, install truecallerpy globally and run:\n\n"
                "   [bold white]npm install -g truecallerpy[/]\n"
                "   [bold white]truecallerpy --login -n <your_phone_number>[/]\n\n"
                "   Then save the token — the app will pick it up automatically.[/]",
                title="[yellow]ℹ  Truecaller Setup (Optional)[/]",
                border_style="yellow",
                box=box.ROUNDED,
                padding=(1, 2),
            )
        )
        console.print()


def run_lookup(number: str):
    """Execute a single lookup and display the result."""
    with console.status("[bold cyan]🔍 Looking up number...[/]", spinner="dots"):
        try:
            info = lookup(number)
        except ValueError as e:
            display_error(str(e))
            return
        except Exception as e:
            display_error(f"An unexpected error occurred: {e}")
            return

    display_result(info)


def interactive_mode():
    """Run the app in interactive loop mode."""
    print_banner()
    display_auth_notice()

    console.print(
        "[dim]Enter an Indian mobile number to look up, or type [bold]quit[/bold] to exit.[/]\n"
    )

    while True:
        try:
            number = Prompt.ask("[bold cyan]📱 Enter phone number[/]")
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Goodbye! 👋[/]")
            break

        if number.lower() in ("quit", "exit", "q"):
            console.print("[dim]Goodbye! 👋[/]")
            break

        if not number.strip():
            console.print("[yellow]Please enter a valid number.[/]\n")
            continue

        run_lookup(number)


# ──────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Direct lookup from command line argument
        phone = " ".join(sys.argv[1:])
        print_banner()
        display_auth_notice()
        run_lookup(phone)
    else:
        # Interactive mode
        interactive_mode()
