import typer

import aelab

app = typer.Typer()


@app.command()
def version():
    """Print aelab version."""
    typer.echo(aelab.__version__)


if __name__ == "__main__":
    app()
