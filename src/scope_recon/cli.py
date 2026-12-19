import typer

from scope_recon.scope import load_scope, ScopeError
from scope_recon.enumerate import run_subfinder

app = typer.Typer()


@app.command()
def main(domain: str, scope: str = "scope.yaml"):
    try:
        load_scope(scope)
    except ScopeError as exc:
        typer.echo(f"scope を読めません: {exc}", err=True)
        raise typer.Exit(code=1)

    hosts = run_subfinder(domain)
    typer.echo(f"{domain}: {len(hosts)} 件のホストを取得")
