from scope_recon.report import render_markdown
from scope_recon.triage import TriagedResult


def make(host, priority=0, reason="", status=200, title="", tech=None):
    return TriagedResult(host, status, title, tech or [], priority, reason)


def test_rows_keep_triage_order_and_show_details():
    out = render_markdown(
        [
            make("admin.example.com", 100, "admin", 403, "Login", ["nginx", "PHP"]),
            make("www.example.com"),
        ],
        [],
    )
    assert "| 優先度 | ホスト | status | title | tech | 理由 |" in out
    assert "| 100 | admin.example.com | 403 | Login | nginx, PHP | admin |" in out
    assert out.index("admin.example.com") < out.index("www.example.com")


def test_summary_counts_dropped_hosts():
    out = render_markdown([make("www.example.com")], ["evil.com", "other.com"])
    assert "範囲外として除外: 2件" in out


def test_no_live_hosts_says_so_instead_of_empty_table():
    out = render_markdown([], ["evil.com"])
    assert "生きているホストは見つかりませんでした" in out
    assert "| 優先度 |" not in out
    assert "範囲外として除外: 1件" in out


def test_hostile_title_cannot_break_table_or_inject_markup():
    title = "a | b\n# fake <script>x</script> ![p](http://evil.test/p)"
    out = render_markdown([make("www.example.com", title=title)], [])
    row = next(line for line in out.splitlines() if "www.example.com" in line)
    assert "a \\| b # fake" in row
    assert "<script>" not in out
    assert "![p](" not in out


def test_missing_status_and_title_are_shown_as_dash():
    out = render_markdown([make("www.example.com", status=None, title=None)], [])
    assert "| 0 | www.example.com | - | - | - | - |" in out
