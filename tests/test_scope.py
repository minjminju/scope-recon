import pytest

from scope_recon.scope import ScopeError, load_scope


@pytest.mark.parametrize(("rule", "host", "expected"), [
    ("*.example.com", "api.example.com", True),
    ("*.example.com", "v2.api.example.com", True),
    ("*.example.com", "example.com", False),
    ("example.com", "example.com", True),
    ("example.com", "www.example.com", True),
    ("example.com", "evil-example.com", False),
    ("*.example.com", "evil-example.com", False),
    ("example.com", "example.com.invalid", False),
    ("EXAMPLE.COM.", "WwW.Example.Com.", True),
    ("example.com", "https://outside.test/x.example.com", False),
])
def test_domain_boundary(tmp_path, rule, host, expected):
    path = tmp_path / "scope.yaml"
    path.write_text(f'in_scope: ["{rule}"]\n', encoding="utf-8")
    scope = load_scope(str(path))
    assert scope.is_in_scope(host) is expected


def test_exclusion_wins(tmp_path):
    path = tmp_path / "scope.yaml"
    path.write_text("in_scope: [example.com]\nout_of_scope: [legacy.example.com]\n", encoding="utf-8")
    scope = load_scope(str(path))
    assert scope.is_in_scope("legacy.example.com") is False
    assert scope.is_in_scope("api.legacy.example.com") is False
    assert scope.is_in_scope("api.example.com") is True


def test_missing_scope(tmp_path):
    with pytest.raises(ScopeError):
        load_scope(str(tmp_path / "missing.yaml"))


@pytest.mark.parametrize("contents", [
    "",
    "   \n",
    "in_scope: []",
    "in_scope: [",
    "in_scope: [example.com]\nout_of_scope: legacy.example.com",
    'in_scope: [example.com]\nout_of_scope: ["*example.com"]',
])
def test_invalid_scope(tmp_path, contents):
    path = tmp_path / "scope.yaml"
    path.write_text(contents, encoding="utf-8")
    with pytest.raises(ScopeError):
        load_scope(str(path))
