from dataclasses import dataclass
from pathlib import Path
import re

import yaml


_LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
_HOST = re.compile(rf"{_LABEL}(?:\.{_LABEL})*", re.ASCII | re.IGNORECASE)


class ScopeError(ValueError):
    """スコープ設定を読み込めない場合に送出する。"""


def _is_hostname(name: str) -> bool:
    return len(name) <= 253 and _HOST.fullmatch(name) is not None


def _matches(host: str, rule: str) -> bool:
    if rule.startswith("*."):
        return host.endswith(rule[1:])
    return host == rule or host.endswith("." + rule)


@dataclass(frozen=True)
class Scope:
    in_scope: tuple[str, ...]
    out_of_scope: tuple[str, ...]

    def is_in_scope(self, host: str) -> bool:
        name = host.removesuffix(".")
        if not _is_hostname(name):
            return False
        name = name.lower()
        if any(_matches(name, rule) for rule in self.out_of_scope):
            return False
        return any(_matches(name, rule) for rule in self.in_scope)


def _read_rules(data: dict, key: str) -> tuple[str, ...]:
    rules = data.get(key, [])
    if not isinstance(rules, list):
        raise ScopeError(f"{key} にはリストを指定してください")
    normalized = []
    for rule in rules:
        if not isinstance(rule, str):
            raise ScopeError(f"{key} のルールには文字列を指定してください")
        rule = rule.removesuffix(".")
        if not _is_hostname(rule.removeprefix("*.")):
            raise ScopeError(f"{key} のドメイン形式が不正です: {rule!r}")
        normalized.append(rule.lower())
    return tuple(normalized)


def load_scope(path: str) -> Scope:
    try:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise ScopeError(f"スコープファイルを読み込めません: {path}") from exc
    if not isinstance(data, dict):
        raise ScopeError("スコープ設定には YAML のマッピングを指定してください")
    included = _read_rules(data, "in_scope")
    if not included:
        raise ScopeError("in_scope には少なくとも1件のルールが必要です")
    return Scope(included, _read_rules(data, "out_of_scope"))
