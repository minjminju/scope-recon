import subprocess


def parse_subfinder_output(output: str) -> list[str]:
    """取得済みの標準出力から、空行を除いたホスト名を出力順に返す。"""
    hosts = []
    for line in output.splitlines():
        host = line.strip()
        if host:
            hosts.append(host)
    return hosts


def run_subfinder(domain: str, timeout: int = 60) -> list[str]:
    """subfinder を subprocess で実行し、ホスト名の一覧を返す。

    失敗時は例外を投げず空リストを返す（呼び出し側はパイプラインを止めない）:
    - subfinder 未インストール（FileNotFoundError / OSError）
    - タイムアウト（TimeoutExpired）→ 未完了の出力は破棄
    - 非ゼロ終了 → 途中出力を正常な結果として後段へ渡さない
    """
    try:
        result = subprocess.run(
            ["subfinder", "-silent", "-d", domain],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return []
    if result.returncode != 0:
        return []
    return parse_subfinder_output(result.stdout)
