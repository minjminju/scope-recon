def parse_subfinder_output(output: str) -> list[str]:
    """取得済みの標準出力から、空行を除いたホスト名を出力順に返す。"""
    hosts = []
    for line in output.splitlines():
        host = line.strip()
        if host:
            hosts.append(host)
    return hosts
