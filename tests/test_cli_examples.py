import json
import subprocess
import sys

from chyls.cli import main


def test_cli_version(capsys):
    main(["--version"])

    assert capsys.readouterr().out.strip()


def test_cli_doctor(capsys):
    main(["doctor"])

    out = capsys.readouterr().out
    assert "chyls" in out
    assert "hy import hook: ok" in out


def test_echo_example_smoke():
    result = subprocess.run(
        [sys.executable, "-m", "hy", "examples/echo_server.hy", "--smoke"],
        check=True,
        text=True,
        capture_output=True,
    )

    payload = json.loads(result.stdout)
    assert payload["initialize"][0]["result"]["serverInfo"]["name"] == "chyls-echo"
    assert payload["command"][0]["result"]["arguments"] == ["one", "two"]


def test_todo_example_smoke():
    result = subprocess.run(
        [sys.executable, "-m", "hy", "examples/todo_diagnostics.hy", "--smoke"],
        check=True,
        text=True,
        capture_output=True,
    )

    payload = json.loads(result.stdout)
    diagnostics = payload[1]["params"]["diagnostics"]
    assert diagnostics[0]["message"] == "TODO marker"
