import click

from myapp.core import convert_file


@click.group()
def main() -> None:
    pass


@main.command()
@click.argument("path", type=click.Path(exists=True))
def convert(path: str) -> None:
    click.echo(convert_file(path))
