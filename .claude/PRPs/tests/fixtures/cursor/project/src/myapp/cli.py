from pathlib import Path

import click

from myapp.core import count_words


@click.group()
def main() -> None:
    pass


@main.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
def count(path: Path) -> None:
    click.echo(count_words(path))
