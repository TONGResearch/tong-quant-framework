import json
import os
import runpy
import socket
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/inspect_market_activity.py"


def _run(args, cwd=None):
    python_path = os.pathsep.join(filter(None, (str(ROOT / "src"), os.environ.get("PYTHONPATH"))))
    env = {**os.environ, "PYTHONPATH": python_path}
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd or ROOT,
                          env=env, capture_output=True, text=True, timeout=20)


def test_offline_demo_is_explicit_and_never_reads_exports_or_connects(monkeypatch, capsys):
    script = runpy.run_path(str(SCRIPT))

    def forbidden(*args, **kwargs):
        pytest.fail("demo must not read retained exports or access network")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    script["inspect"].__globals__["_read"] = forbidden
    script["main"](["--demo"])
    result = json.loads(capsys.readouterr().out)
    assert result["synthetic"] and not result["supplied_export_used"]
    assert not result["real_market_data_verified"]
    assert not result["execution_authorized"]
    f = result["features"]
    assert f["activity_turnover_rank"] == 1
    assert f["activity_large_order_status"] == "POSITIVE_PROXY_NOT_IDENTITY"
    assert f["activity_institution_status"] == f["activity_foreign_status"] == "MISSING"
    assert not f["activity_market_wide_rank_qualified"] and not f["activity_strategy_admitted"]


def _real_args(tmp_path, content=None):
    path = tmp_path / "export with spaces.json"
    path.write_bytes(content or json.dumps([
        {"code": "US.AAA", "turnover": 100, "update_time": "2026-12-03 16:00:00"},
        {"code": "US.BBB", "turnover": 200, "update_time": "2026-12-03 16:00:00"},
    ]).encode())
    return ["--snapshot", str(path), "--symbols", "AAA", "BBB", "--symbol", "AAA",
            "--window-start", "2026-12-03T14:30:00+00:00",
            "--window-end", "2026-12-03T21:00:00+00:00",
            "--captured-at", "2026-12-03T21:00:01+00:00",
            "--as-of", "2026-12-03T21:00:01+00:00"]


def test_cli_explicit_export_from_another_directory_preserves_input(tmp_path):
    args = _real_args(tmp_path)
    original = Path(args[1]).read_bytes()
    result = _run(args, cwd=tmp_path)
    assert result.returncode == 0 and not result.stderr
    parsed = json.loads(result.stdout)
    assert not parsed["synthetic"] and parsed["supplied_export_used"]
    assert not parsed["real_market_data_verified"]
    assert parsed["features"]["activity_turnover_rank"] == 2
    assert parsed["currency"] == "USD" and parsed["session"] == "regular"
    assert Path(args[1]).read_bytes() == original


def test_cli_complete_size_flow_request_does_not_identify_investors(tmp_path):
    path = tmp_path / "flow.json"
    path.write_text(json.dumps([{"code": "US.AAA", "big_in_flow": -7,
                                "capital_flow_item_time": "2026-12-03 09:30:00",
                                "last_valid_time": "2026-12-03 16:00:00"}]))
    result = _run([*_real_args(tmp_path), "--order-flow", str(path),
                   "--flow-field", "big_in_flow", "--flow-period", "intraday"])
    assert result.returncode == 0 and not result.stderr
    f = json.loads(result.stdout)["features"]
    assert f["activity_large_order_value"] == "-7"
    assert f["activity_large_order_status"] == "NEGATIVE_PROXY_NOT_IDENTITY"
    assert f["activity_institution_status"] == f["activity_foreign_status"] == "MISSING"


@pytest.mark.parametrize("args", [[], ["--demo", "--symbol", "AAA"],
                                  ["--demo", "--max-age-seconds", "1"]])
def test_cli_does_not_guess_missing_inputs_or_silently_ignore_demo_options(args):
    result = _run(args)
    assert result.returncode == 2 and not result.stdout
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("extra", [["--max-age-seconds", "0"],
                                   ["--flow-field", "big_in_flow"],
                                   ["--flow-period", "intraday"]])
def test_invalid_freshness_or_partial_flow_request_rejected(tmp_path, extra):
    result = _run([*_real_args(tmp_path), *extra])
    assert result.returncode == 2 and "Traceback" not in result.stderr


@pytest.mark.parametrize("change", ["future", "naive", "sensitive", "oversize",
                                    "nested_snapshot", "nested_flow"])
def test_cli_input_rejection_does_not_echo_private_content(tmp_path, change):
    args = _real_args(tmp_path)
    if change == "future":
        args[-1] = "2026-12-03T20:59:00+00:00"
    elif change == "naive":
        args[-1] = "2026-12-03T21:00:01"
    elif change == "sensitive":
        Path(args[1]).write_text('[{"api_key":"never-print-this"}]')
    elif change == "oversize":
        Path(args[1]).write_bytes(b"x" * (4 * 1024 * 1024 + 1))
    else:
        nested = b"[" * 2000 + b"0" + b"]" * 2000
        if change == "nested_snapshot":
            Path(args[1]).write_bytes(nested)
        else:
            flow = tmp_path / "nested-flow.json"
            flow.write_bytes(nested)
            args.extend(["--order-flow", str(flow), "--flow-field", "big_in_flow",
                         "--flow-period", "intraday"])
    result = _run(args)
    assert result.returncode == 2 and not result.stdout
    assert "never-print-this" not in result.stderr and "Traceback" not in result.stderr


def test_windows_optional_profile_does_not_reinterpret_mac_dependency_locks():
    from tong_quant.application.dependency_lock import dependency_specification_hash

    raw = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert raw["project"]["optional-dependencies"]["windows"] == ["tzdata>=2025.1"]
    for profile in ("runtime", "dev"):
        manifest = json.loads((ROOT / "requirements" / (
            profile + "-macos-arm64-py312.manifest.json")).read_text())
        assert dependency_specification_hash(ROOT, profile) == manifest[
            "dependency_specification_hash"]
