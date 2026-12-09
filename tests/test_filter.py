from scope_recon.scope import Scope
from scope_recon.filter import filter_in_scope


def test_splits_in_and_out_of_scope():
    scope = Scope(("example.com",), ("secret.example.com",))
    hosts = ["www.example.com", "secret.example.com", "evil.com"]
    assert filter_in_scope(hosts, scope) == (
        ["www.example.com"],
        ["secret.example.com", "evil.com"],
    )


def test_deduplicates_in_scope_hosts():
    scope = Scope(("example.com",), ())
    hosts = ["api.example.com", "api.example.com", "www.example.com"]
    assert filter_in_scope(hosts, scope) == (
        ["api.example.com", "www.example.com"],
        [],
    )


def test_preserves_input_order():
    scope = Scope(("example.com",), ())
    hosts = ["z.example.com", "a.example.com", "m.example.com"]
    assert filter_in_scope(hosts, scope) == (
        ["z.example.com", "a.example.com", "m.example.com"],
        [],
    )