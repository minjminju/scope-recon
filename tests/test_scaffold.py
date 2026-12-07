from pathlib import Path
import subprocess

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_example_scope():
    example = yaml.safe_load((ROOT / "scope.example.yaml").read_text(encoding="utf-8"))

    assert example["in_scope"] == ["*.example.com", "example.com"]
    assert example["out_of_scope"] == ["legacy.example.com"]
    assert example["rate"]["requests_per_second"] == 5


@pytest.mark.parametrize("path", ["results/daily/report.md", "run.log"])
def test_repository_ignores_private_output(path):
    result = subprocess.run(
        ["git", "-c", "core.excludesFile=/dev/null", "check-ignore", "-v", "--", path],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, f"Git did not ignore {path}: {result.stderr}"
    assert result.stdout.startswith(".gitignore:")
