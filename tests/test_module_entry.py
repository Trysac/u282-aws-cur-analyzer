"""`python -m` must run the command line, not only the installed script."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def _run(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "aws_cur_analyzer", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def test_module_run_succeeds(tmp_path: Path) -> None:
    (tmp_path / "cur.csv").write_text(
        "lineItem/LineItemType,lineItem/UsageStartDate,lineItem/UsageAccountId,lineItem/ProductCode,product/region,lineItem/UnblendedCost\nUsage,2026-10-01T00:00:00Z,111111111111,AmazonEC2,us-east-1,10.00\n",
        encoding="utf-8",
    )
    result = _run(tmp_path, *["cur.csv", "--by", "service"])
    assert result.returncode == 0, result.stderr
    assert "AmazonEC2" in result.stdout


def test_module_run_reports_errors(tmp_path: Path) -> None:
    result = _run(tmp_path, *["cur.csv"])
    assert result.returncode == 2
    assert "--by is required" in result.stderr
