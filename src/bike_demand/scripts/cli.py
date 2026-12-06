"""Run the shared analysis on a local CSV and write JSON to stdout."""

import json
from pathlib import Path

import click

from bike_demand.process import analyze_rentals


@click.command()
@click.option(
    "--input",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, readable=True, path_type=Path),
    help="Daily bike rental CSV.",
)
@click.version_option(package_name="bike-demand")
def main(input_path: Path) -> None:
    """Summarize daily bike rentals by weather and working day."""
    try:
        result = analyze_rentals(input_path)
    except (OSError, ValueError) as error:
        raise click.ClickException(str(error)) from error
    click.echo(json.dumps(result, indent=2))
