from __future__ import annotations
import typer

app = typer.Typer(
    name="datavein",
    help="datavein — open source data ecosystem on Apache Iceberg.",
    no_args_is_help=True,
)


@app.command()
def version():
    """Print the installed datavein version."""
    from datavein import __version__
    typer.echo(f"datavein {__version__}")


@app.command()
def info():
    """Show datavein runtime info."""
    import platform
    from datavein import __version__
    typer.echo(f"datavein  : {__version__}")
    typer.echo(f"python    : {platform.python_version()}")
    typer.echo(f"platform  : {platform.system()} {platform.release()}")


@app.command("list-tables")
def list_tables(
    namespace: str = typer.Argument("default", help="Iceberg namespace to inspect"),
    config: str = typer.Option("datavein.toml", "--config", "-c", help="Path to datavein.toml"),
):
    """List Iceberg tables in a namespace."""
    import toml
    from datavein.catalog import DataveinCatalog

    cfg = toml.load(config)
    catalog_cfg = cfg.get("catalog", {})
    catalog = DataveinCatalog(
        uri=catalog_cfg.get("uri", "sqlite:///datavein.db")
    ).connect()
    tables = catalog.list_tables(namespace)
    if not tables:
        typer.echo(f"No tables found in namespace '{namespace}'.")
    for t in tables:
        typer.echo(str(t))


@app.command("list-namespaces")
def list_namespaces(
    config: str = typer.Option("datavein.toml", "--config", "-c", help="Path to datavein.toml"),
):
    """List all namespaces in the catalog."""
    import toml
    from datavein.catalog import DataveinCatalog

    cfg = toml.load(config)
    catalog_cfg = cfg.get("catalog", {})
    catalog = DataveinCatalog(
        uri=catalog_cfg.get("uri", "sqlite:///datavein.db")
    ).connect()
    namespaces = catalog.list_namespaces()
    if not namespaces:
        typer.echo("No namespaces found.")
    for ns in namespaces:
        typer.echo(str(ns))


if __name__ == "__main__":
    app()
