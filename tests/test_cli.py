from pathlib import Path

from typer.testing import CliRunner

from scope_recon.cli import app
from scope_recon.probe import ProbeResult

runner = CliRunner()

SCOPE_YAML = """
in_scope:
  - "*.example.com"
out_of_scope:
  - secret.example.com
"""


def write_scope(tmp_path) -> Path:
    path = tmp_path / "scope.yaml"
    path.write_text(SCOPE_YAML, encoding="utf-8")
    return path


def test_cli_refuses_when_scope_missing(tmp_path, monkeypatch):
    # run_subfinder が呼ばれたら記録する「ニセモノ」に差し替える
    called = {"ran": False}

    def fake_run_subfinder(domain, timeout=60):
        called["ran"] = True
        return []

    monkeypatch.setattr("scope_recon.cli.run_subfinder", fake_run_subfinder)

    missing = tmp_path / "nope.yaml"   # 存在しない scope ファイル

    result = runner.invoke(app, ["example.com", "--scope", str(missing)])

    assert result.exit_code != 0       # 許可が無いので非ゼロ終了
    assert called["ran"] is False      # 列挙を一切走らせていない


def test_cli_writes_report_under_out_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "scope_recon.cli.run_subfinder",
        lambda domain, timeout=60: ["admin.example.com", "www.example.com"],
    )
    monkeypatch.setattr(
        "scope_recon.cli.probe_hosts",
        lambda hosts, rps=5: [ProbeResult(h, 200, "", []) for h in hosts],
    )

    out = tmp_path / "results"
    result = runner.invoke(
        app,
        ["example.com", "--scope", str(write_scope(tmp_path)), "--out", str(out)],
    )

    assert result.exit_code == 0
    written = list(out.glob("*.md"))
    assert len(written) == 1
    text = written[0].read_text(encoding="utf-8")
    assert "admin.example.com" in text
    assert text.index("admin.example.com") < text.index("www.example.com")


def test_cli_never_probes_out_of_scope_hosts(tmp_path, monkeypatch):
    """スコープ強制＝署名機能。範囲外ホストは probe に一切渡さない。"""
    monkeypatch.setattr(
        "scope_recon.cli.run_subfinder",
        lambda domain, timeout=60: [
            "www.example.com",
            "secret.example.com",   # out_of_scope
            "evil-example.com",     # サフィックス偽装
        ],
    )
    probed: list[list[str]] = []

    def fake_probe_hosts(hosts, rps=5):
        probed.append(list(hosts))
        return [ProbeResult(h, 200, "", []) for h in hosts]

    monkeypatch.setattr("scope_recon.cli.probe_hosts", fake_probe_hosts)

    out = tmp_path / "results"
    result = runner.invoke(
        app,
        ["example.com", "--scope", str(write_scope(tmp_path)), "--out", str(out)],
    )

    assert result.exit_code == 0
    assert probed == [["www.example.com"]]
    text = next(out.glob("*.md")).read_text(encoding="utf-8")
    assert "範囲外として除外: 2件" in text


def test_cli_passes_rate_limit_to_probe(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "scope_recon.cli.run_subfinder",
        lambda domain, timeout=60: ["www.example.com"],
    )
    seen = {}

    def fake_probe_hosts(hosts, rps=5):
        seen["rps"] = rps
        return []

    monkeypatch.setattr("scope_recon.cli.probe_hosts", fake_probe_hosts)

    result = runner.invoke(
        app,
        [
            "example.com",
            "--scope", str(write_scope(tmp_path)),
            "--out", str(tmp_path / "results"),
            "--rps", "2",
        ],
    )

    assert result.exit_code == 0
    assert seen["rps"] == 2
