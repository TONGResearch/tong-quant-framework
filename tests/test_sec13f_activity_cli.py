import json
import os
import runpy
import socket
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/inspect_sec13f_holdings.py"


def _run(args, cwd=None):
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd or ROOT,
                          env=env, capture_output=True, text=True, timeout=20)


def _inputs(tmp_path):
    script = runpy.run_path(str(SCRIPT))
    before, after, declarations = (tmp_path / name for name in (
        "old table.xml", "current table.xml", "declarations.json"))
    before.write_bytes(script["_demo_table"](400))
    after.write_bytes(script["_demo_table"](450))
    previous = {"manager_cik": "0000000001", "accession": "0000000001-26-000001",
                "report_period": "2026-06-30", "accepted_at": "2026-08-14T00:00:00+00:00",
                "captured_at": "2026-08-15T00:00:00+00:00", "form": "13F-HR"}
    current = previous | {"accession": "0000000001-26-000002", "report_period": "2026-09-30",
        "accepted_at": "2026-11-16T00:00:00+00:00", "captured_at": "2026-11-17T00:00:00+00:00"}
    declarations.write_text(json.dumps({"previous": previous, "current": current,
        "cusip": "000000AA1", "title_of_class": "COM", "as_of": "2026-11-17T00:00:00+00:00",
        "max_report_age_days": 120}))
    return ["--previous-table", str(before), "--current-table", str(after),
            "--declarations", str(declarations)]


def test_demo_never_reads_input_files_or_network(monkeypatch, capsys):
    script = runpy.run_path(str(SCRIPT))

    def forbidden(*args, **kwargs):
        pytest.fail("offline demo must not read files or connect")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    script["inspect"].__globals__["_read"] = forbidden
    script["main"](["--demo"])
    result = json.loads(capsys.readouterr().out)
    assert result["synthetic"] and not result["supplied_tables_used"]
    assert not result["real_market_data_verified"] and not result["execution_authorized"]
    assert result["comparison"]["reported_share_change"] == 50
    assert result["comparison"]["foreign_net_trade_status"] == "NOT_AVAILABLE_FROM_13F"


def test_explicit_files_are_unchanged_and_paths_not_echoed_from_outside_checkout(tmp_path):
    args = _inputs(tmp_path)
    original = {path: Path(path).read_bytes() for path in args[1::2]}
    result = _run(args, cwd=tmp_path)
    assert result.returncode == 0 and not result.stderr
    report = json.loads(result.stdout)
    assert not report["synthetic"] and report["supplied_tables_used"]
    assert report["comparison"]["reported_share_change"] == 50
    assert str(tmp_path) not in result.stdout
    assert original == {path: Path(path).read_bytes() for path in original}


@pytest.mark.parametrize("args", [[], ["--demo", "--previous-table", "missing.xml"],
                                  ["--current-table", "missing.xml"]])
def test_missing_or_mixed_modes_fail_without_traceback(args):
    result = _run(args)
    assert result.returncode == 2 and not result.stdout and "Traceback" not in result.stderr


@pytest.mark.parametrize("change", ["duplicate", "unknown", "naive", "future", "sensitive",
    "age_bool", "age_zero", "age_large", "nonfinite", "deep", "oversize", "symlink"])
def test_rejections_do_not_echo_input_or_credentials(tmp_path, change):
    args = _inputs(tmp_path)
    path = Path(args[-1])
    raw = path.read_text()
    data = json.loads(raw)
    if change == "duplicate":
        path.write_text(raw.replace('"cusip":', '"cusip":"000000BB2","cusip":'))
    elif change == "unknown":
        path.write_text(json.dumps(data | {"fallback": True}))
    elif change in {"naive", "future"}:
        data["as_of"] = "2026-11-17" if change == "naive" else "2026-11-16T00:00:00+00:00"
        path.write_text(json.dumps(data))
    elif change == "sensitive":
        Path(args[3]).write_bytes(b"<password>password=never-print-this</password>")
    elif change.startswith("age_"):
        data["max_report_age_days"] = {"age_bool": True, "age_zero": 0, "age_large": 3651}[change]
        path.write_text(json.dumps(data))
    elif change == "nonfinite":
        path.write_text(raw.replace("120", "NaN"))
    elif change == "deep":
        path.write_bytes(b"[" * 2000 + b"0" + b"]" * 2000)
    elif change == "oversize":
        path.write_bytes(b"x" * 65537)
    else:
        alias = tmp_path / "alias.json"
        try:
            alias.symlink_to(path)
        except OSError:
            pytest.skip("host does not permit creating test symlinks")
        args[-1] = str(alias)
    result = _run(args)
    assert result.returncode == 2 and not result.stdout
    assert "never-print-this" not in result.stderr and "Traceback" not in result.stderr


@pytest.mark.parametrize("replacement", ["symlink", "regular"])
def test_file_substitution_between_check_and_open_is_rejected_before_read(tmp_path, monkeypatch,
                                                                         replacement):
    script = runpy.run_path(str(SCRIPT))
    chosen, other = tmp_path / "chosen.xml", tmp_path / "other.xml"
    chosen.write_bytes(script["_demo_table"](400))
    other.write_bytes(script["_demo_table"](999))
    original_open = os.open

    def substituted(path, flags):
        if replacement == "symlink":
            chosen.unlink()
            try:
                chosen.symlink_to(other)
            except OSError:
                pytest.skip("host does not permit test symlinks")
        else:
            os.replace(other, chosen)
        return original_open(path, flags)

    def forbidden(*args):
        pytest.fail("substituted input must be rejected before any read")

    monkeypatch.setattr(os, "open", substituted)
    monkeypatch.setattr(os, "read", forbidden)
    with pytest.raises((ValueError, OSError)):
        script["_read"](chosen)


def test_content_change_during_descriptor_read_is_rejected(tmp_path, monkeypatch):
    script = runpy.run_path(str(SCRIPT))
    chosen = tmp_path / "chosen.xml"
    chosen.write_bytes(script["_demo_table"](400))
    original_read = os.read

    def changed(descriptor, count):
        result = original_read(descriptor, count)
        if result:
            chosen.write_bytes(b"changed")
        return result

    monkeypatch.setattr(os, "read", changed)
    with pytest.raises(ValueError):
        script["_read"](chosen)
