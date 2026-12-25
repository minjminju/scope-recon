from datetime import datetime
from pathlib import Path

import typer

from scope_recon.scope import load_scope, ScopeError
from scope_recon.enumerate import run_subfinder
from scope_recon.filter import filter_in_scope
from scope_recon.probe import probe_hosts
from scope_recon.triage import prioritize
from scope_recon.report import render_markdown

app = typer.Typer()


@app.command()
def main(
    domain: str,
    scope: str = "scope.yaml",
    out: str = "results",
    rps: int = 5,
):
    """認可された範囲だけを偵察し、優先度つきレポートを results/ に書く。

    スコープを読めなければ、列挙も含めて一切実行しない（許可が先）。
    """
    try:
        allowed = load_scope(scope)
    except ScopeError as exc:
        typer.echo(f"scope を読めません: {exc}", err=True)
        raise typer.Exit(code=1)

    hosts = run_subfinder(domain)
    in_scope, dropped = filter_in_scope(hosts, allowed)
    typer.echo(f"{domain}: 列挙 {len(hosts)}件 → 範囲内 {len(in_scope)}件 / 除外 {len(dropped)}件")

    # 範囲内のホストだけを、レート制限つきで叩く
    triaged = prioritize(probe_hosts(in_scope, rps=rps))
    markdown = render_markdown(triaged, dropped)

    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{datetime.now():%Y%m%d-%H%M%S}.md"
    path.write_text(markdown, encoding="utf-8")
    typer.echo(f"レポート: {path}")
