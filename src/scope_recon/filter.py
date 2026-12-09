from scope_recon.scope import Scope


def filter_in_scope(hosts: list[str], scope: Scope) -> tuple[list[str], list[str]]:
    """列挙したホストを、範囲内（重複排除・順序安定）と落とした範囲外に分ける。"""
    in_scope: list[str] = []
    dropped: list[str] = []
    seen: set[str] = set()
    for host in hosts:
        if scope.is_in_scope(host):
            if host not in seen:
                seen.add(host)
                in_scope.append(host)
        else:
            dropped.append(host)
    return in_scope, dropped
