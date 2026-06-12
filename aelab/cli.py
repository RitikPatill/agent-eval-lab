import typer

import aelab

app = typer.Typer()


@app.command()
def version():
    """Print aelab version."""
    typer.echo(aelab.__version__)


@app.command()
def run(
    dataset: str = typer.Argument(..., help="Path to dataset YAML file"),
    agent: str = typer.Option(..., "--agent", help="Path to agent module"),
):
    """Run evaluation pipeline on a dataset (stub — see M3)."""
    typer.echo("aelab run is not yet implemented. Use scripts/seed_demo.py for the demo.")
    raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
