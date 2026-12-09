import subprocess
from unittest.mock import patch

import pytest

from scope_recon.enumerate import parse_subfinder_output, run_subfinder


def test_parse_multiline_output():
    output = "  api.example.test\t\r\n\r\n  \nwww.example.test\napi.example.test"

    assert parse_subfinder_output(output) == [
        "api.example.test",
        "www.example.test",
        "api.example.test",
    ]


@pytest.mark.parametrize("output", ["", "  \n\t\r\n"])
def test_parse_empty_output(output):
    assert parse_subfinder_output(output) == []


def _completed(stdout="", returncode=0):
    return subprocess.CompletedProcess(
        args=["subfinder"], returncode=returncode, stdout=stdout, stderr=""
    )


def test_run_subfinder_success_parses_hosts():
    with patch("scope_recon.enumerate.subprocess.run") as run:
        run.return_value = _completed(stdout="api.example.test\nwww.example.test\n")
        assert run_subfinder("example.test") == [
            "api.example.test",
            "www.example.test",
        ]


def test_run_subfinder_nonzero_exit_returns_empty():
    with patch("scope_recon.enumerate.subprocess.run") as run:
        run.return_value = _completed(stdout="api.example.test\n", returncode=1)
        assert run_subfinder("example.test") == []


def test_run_subfinder_not_installed_returns_empty():
    with patch("scope_recon.enumerate.subprocess.run", side_effect=FileNotFoundError):
        assert run_subfinder("example.test") == []


def test_run_subfinder_timeout_returns_empty():
    with patch(
        "scope_recon.enumerate.subprocess.run",
        side_effect=subprocess.TimeoutExpired(cmd="subfinder", timeout=60),
    ):
        assert run_subfinder("example.test") == []
