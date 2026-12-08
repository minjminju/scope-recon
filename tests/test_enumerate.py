import pytest

from scope_recon.enumerate import parse_subfinder_output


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
