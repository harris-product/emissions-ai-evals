import json

from emissions_evals.cli import main


def test_list(capsys):
    assert main(["list"]) == 0
    assert "classify" in capsys.readouterr().out


def test_run_and_compare(tmp_path, capsys):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    assert main(["run", "--model", "baseline", "--suite", "calculate", "--out", str(a)]) == 0
    assert main(["run", "--model", "reference", "--suite", "calculate", "--out", str(b)]) == 0
    assert json.loads(b.read_text())["suites"]["calculate"]["summary"]["within_1pct"] == 1.0
    capsys.readouterr()
    assert main(["compare", str(a), str(b)]) == 0
    out = capsys.readouterr().out
    assert "| reference |" in out and "100%" in out
