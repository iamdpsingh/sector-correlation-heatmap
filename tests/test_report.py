import csv
import io
import sys
from datetime import UTC, datetime
from pathlib import Path

from sector_correlation_heatmap.boundary import execute
from sector_correlation_heatmap.report import export_csv, main, render

NOW = datetime(2026, 12, 5, tzinfo=UTC)


def test_terminal_and_csv_preserve_na_and_same_output_hash(sample, policy):
    sample["options"]["window"] = 252
    result = execute(sample, policy, "researcher", now=NOW)
    before = render(result)
    assert "NA" in before and "insufficient common returns" in before
    assert "\x1b" not in before
    assert "\x1b" in render(result, color=True)
    table = list(csv.DictReader(io.StringIO(export_csv(result))))
    assert len(table) == 9
    assert all(row["pearson"] == "" for row in table)
    assert all(row["output_sha256"] == result["output_sha256"] for row in table)


def test_cli_success_output_and_access_denial(monkeypatch, capsys):
    base = Path(__file__).resolve().parents[1] / "examples"
    args = ["heatmap", "--file", str(base / "request.json"), "--policy", str(base / "policy.json")]
    monkeypatch.setattr(sys, "argv", args + ["--principal", "researcher", "--color", "never"])
    assert main() == 0
    text = capsys.readouterr().out
    assert "Pearson correlation" in text and "+1.00" in text
    assert "Aligned dates" in text
    monkeypatch.setattr(sys, "argv", args + ["--principal", "researcher", "--format", "csv"])
    assert main() == 0
    assert "left,right,pearson" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", args + ["--principal", "unknown"])
    assert main() == 2
    result = capsys.readouterr()
    assert result.out == "" and "unavailable" in result.err
