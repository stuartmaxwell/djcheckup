"""Command line interface."""

from typing import Annotated

import rich
import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from djcheckup.check_defs import all_checks
from djcheckup.checks import CheckResult, SiteChecker, SiteCheckResult
from djcheckup.outputs import sitecheck_as_json

app = typer.Typer()

_RESULT_EMOJI: dict[CheckResult, str] = {
    CheckResult.SUCCESS: "🟢 ",
    CheckResult.FAILURE: "🔴 ",
    CheckResult.SKIPPED: "🟡 ",
    CheckResult.INFO: "🔵 ",
}


def rich_output(check_results: SiteCheckResult) -> None:
    """Display results using Rich."""
    console = Console()

    table = Table(title=f"DJ Checkup Results for {check_results.url}", show_lines=True)

    table.add_column("Check", justify="left")
    table.add_column("Result", justify="left")
    table.add_column("Message", justify="left")

    for result in check_results.check_results:
        display_result = _RESULT_EMOJI[result.result] + result.result.value.capitalize()
        table.add_row(result.name, display_result, Markdown(result.message))

    console.print(Panel(table))


@app.command()
def run_checks(
    url: Annotated[str, typer.Argument(help="The URL to check.")],
    *,
    output_json: Annotated[
        bool,
        typer.Option(help="Prints the results in JSON format."),
    ] = False,
    insecure: Annotated[
        bool,
        typer.Option(help="Ignore SSL errors."),
    ] = False,
) -> None:
    """Run the DJ Checkup tool against a specific URL."""
    with Progress(
        SpinnerColumn(),
        TextColumn(f"[bold green]Checking {url}..."),
        console=Console(),
        transient=True,
    ) as progress:
        task = progress.add_task("checking")
        with SiteChecker(url=url, verify=not insecure) as checker:
            results = checker.run_checks(all_checks)
        progress.update(task, completed=True)

    if output_json:
        rich.print_json(sitecheck_as_json(results))
    else:
        rich_output(results)
