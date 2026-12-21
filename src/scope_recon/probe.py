from dataclasses import dataclass
import json
import subprocess


@dataclass
class ProbeResult:
  host: str
  status: int
  title: str
  tech: list[str]
def parse_httpx_json(output: str) -> list[ProbeResult]:
    results = []
    for line in output.splitlines():
        if not line.strip():
            continue
        data = json.loads(line)
        result = ProbeResult(
            host=data.get("input") or data.get("host"),
            status=data.get("status_code"),
            title=data.get("title", ""),
            tech=data.get("tech", [])
        )
        results.append(result)
    return results


def probe_hosts(hosts: list[str], rps: int = 5, timeout: int = 120) -> list[ProbeResult]:
    """httpx を subprocess で実行し、生きているホストの情報を返す。

    常に -rl <rps> でレート制限をかける（礼儀正しいスキャン=安全署名）。
    ホストは標準入力で渡す。

    失敗時は例外を投げず空リストを返す（呼び出し側はパイプラインを止めない）:
    - ホストが空 → そもそも起動しない
    - httpx 未インストール（FileNotFoundError / OSError）
    - タイムアウト（TimeoutExpired）→ 未完了の出力は破棄
    - 非ゼロ終了 → 途中出力を正常な結果として後段へ渡さない
    """
    if not hosts:
        return []
    try:
        result = subprocess.run(
            ["httpx", "-json", "-silent", "-rl", str(rps)],
            input="\n".join(hosts),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return []
    if result.returncode != 0:
        return []
    return parse_httpx_json(result.stdout)