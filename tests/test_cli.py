from typer.testing import CliRunner

from scope_recon.cli import app

runner = CliRunner()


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
