import re

from scope_recon.triage import TriagedResult


def _cell(value) -> str:
    """表の1マス分の文字列を作る。title などは相手サーバーが決める値なので無害化する。"""
    text = " ".join(str(value).split()) if value is not None else ""
    if not text:
        return "-"
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_\[\]|])", r"\\\1", text)


def render_markdown(triaged: list[TriagedResult], dropped: list[str]) -> str:
    """優先度順の結果と、範囲外として落とした件数を markdown にする。"""
    lines = [
        "# 偵察レポート",
        "",
        f"- 生きているホスト: {len(triaged)}件",
        f"- 範囲外として除外: {len(dropped)}件",
        "",
        "## 今日はこれを掘れ",
        "",
    ]
    if not triaged:
        lines.append("生きているホストは見つかりませんでした。")
        return "\n".join(lines) + "\n"

    lines.append("| 優先度 | ホスト | status | title | tech | 理由 |")
    lines.append("| --- | --- | --- | --- | --- | --- |")
    for t in triaged:
        cells = [t.priority, t.host, t.status, t.title, ", ".join(t.tech or []), t.reason]
        lines.append("| " + " | ".join(_cell(c) for c in cells) + " |")
    return "\n".join(lines) + "\n"
