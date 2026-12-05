import importlib.util
import json
import os
import subprocess
import sys
from decimal import ROUND_DOWN, ROUND_UP, Decimal, DefaultContext, Inexact, localcontext
from fractions import Fraction
from pathlib import Path

import pytest

from tong_quant.research.technical.indicators import TechnicalParameters
from tong_quant.research.technical.macd_reference import macd_reference_audit, reference_macd


def _script():
    path = Path(__file__).parents[1] / "scripts/inspect_macd_reference.py"
    spec = importlib.util.spec_from_file_location("reference_cli", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_decimal_reference_matches_independent_exact_dyadic_recurrence():
    closes = tuple(map(Decimal, (100, 101, 99, 102, 98, 104, 103, 97, 105, 106)))
    fast = slow = Fraction(closes[0])
    dea = previous = histogram = Fraction(0)
    for close in closes[1:]:
        previous = histogram
        fast += (Fraction(close) - fast) / 2
        slow += (Fraction(close) - slow) / 4
        dif = fast - slow
        dea += (dif - dea) / 2
        histogram = dif - dea
    result = reference_macd(closes, TechnicalParameters(macd_fast=3, macd_slow=7, macd_signal=3))
    assert result is not None
    assert (Fraction(result.dif), Fraction(result.dea), Fraction(result.histogram)) == (
        dif, dea, histogram)
    assert result.cross == ("bullish" if previous <= 0 < histogram else
                            "bearish" if previous >= 0 > histogram else "none")


@pytest.mark.parametrize("rounding", [ROUND_DOWN, ROUND_UP])
@pytest.mark.parametrize("precision", [2, 6, 80])
@pytest.mark.parametrize("capitals", [0, 1])
def test_reference_and_fingerprint_ignore_ambient_decimal_context(rounding, precision, capitals):
    closes = tuple(Decimal(f"100.{index:03d}") for index in range(400))
    expected = macd_reference_audit(closes)
    with localcontext() as context:
        context.prec = precision
        context.rounding = rounding
        context.capitals = capitals
        context.traps[Inexact] = True
        assert macd_reference_audit(closes) == expected


def test_constant_prices_are_neutral_without_artificial_tolerance():
    result = reference_macd((Decimal("123.456"),) * 100)
    assert result is not None
    assert result.dif == result.dea == result.histogram == 0
    assert result.cross == "none"


def test_reference_does_not_inherit_mutated_default_context():
    closes = tuple(Decimal(f"100.{index:03d}") for index in range(400))
    expected = macd_reference_audit(closes)
    saved = DefaultContext.copy()
    try:
        DefaultContext.prec = 2
        DefaultContext.rounding = ROUND_UP
        DefaultContext.capitals = 0
        DefaultContext.traps[Inexact] = True
        assert macd_reference_audit(closes) == expected
    finally:
        for name in ("prec", "rounding", "Emin", "Emax", "capitals", "clamp"):
            setattr(DefaultContext, name, getattr(saved, name))
        DefaultContext.traps = saved.traps.copy()
        DefaultContext.flags = saved.flags.copy()


def test_scientific_input_identity_uses_fixed_exponent_case():
    closes = (Decimal("1.234e-8"),) * 35
    expected = macd_reference_audit(closes)
    with localcontext() as context:
        context.capitals = 0
        assert macd_reference_audit(closes) == expected


def test_reference_fingerprint_is_frozen_separately_from_legacy(monkeypatch):
    from tong_quant.research.technical import macd_reference
    from tong_quant.research.technical.indicators import MACDPoint

    closes = tuple(Decimal(f"100.{index:03d}") for index in range(400))
    expected = macd_reference_audit(closes)
    assert expected["reference_hash"] == (
        "0cecfa2f02928657dd7fbbc7c8c87f319c8bd63f8ca41d91f20442ae9b22d095")
    monkeypatch.setattr(macd_reference, "macd", lambda *_: MACDPoint(1, 1, -1e-14, "bearish"))
    changed = macd_reference_audit(closes)
    assert changed["reference_hash"] == expected["reference_hash"]
    assert changed["reference"] == expected["reference"]
    assert changed["legacy"] != expected["legacy"]
    assert changed["histogram_direction_disagrees"] is True
    assert changed["cross_disagrees"] is True


def test_warmup_is_preserved_and_not_reported_as_agreement():
    result = macd_reference_audit((Decimal(100),) * 34)
    assert result["reference"]["status"] == "INSUFFICIENT_HISTORY"
    assert result["reference"]["point"] is None
    assert result["cross_disagrees"] is None
    assert result["histogram_direction_disagrees"] is None


@pytest.mark.parametrize("closes", [
    [Decimal(1)], (1,), (True,), (1.0,), ("1",), (Decimal(0),), (Decimal(-1),),
    (Decimal("NaN"),), (Decimal("Infinity"),), (Decimal("1e-37"),),
    (Decimal("1e25"),), (Decimal("1e999999"),), (Decimal(1),) * 20001,
])
def test_invalid_and_oversized_inputs_fail_before_warmup(closes):
    with pytest.raises(ValueError):
        reference_macd(closes)


def test_audit_has_no_execution_or_source_promotion():
    result = macd_reference_audit((Decimal(100),) * 35)
    for field in ("default_evaluator_changed", "source_qualified", "strategy_validated",
                  "execution_authorized"):
        assert result[field] is False
    assert result["reference"]["point"]["histogram_direction"] == "neutral"
    assert len(result["reference_hash"]) == 64


def test_cli_demo_is_explicit_and_deterministic(capsys):
    _script().main(["--demo"])
    first = json.loads(capsys.readouterr().out)
    _script().main(["--demo"])
    second = json.loads(capsys.readouterr().out)
    assert first == second
    assert first["synthetic"] and not first["supplied_input_used"]


def test_cli_supplied_decimal_strings_are_not_converted_through_float(tmp_path, capsys):
    path = tmp_path / "prices.json"
    closes = ["100.00000000000000000000000000001"] * 35
    path.write_text(json.dumps({"closes":closes}))
    _script().main(["--input", str(path)])
    result = json.loads(capsys.readouterr().out)
    assert not result["synthetic"] and result["supplied_input_used"]
    assert result["reference"]["point"]["histogram_direction"] == "neutral"


@pytest.mark.parametrize("content", [
    '{"closes":[],"closes":[]}', '{"closes":[1]}', '{"closes":["NaN"]}',
    '{"closes":["1_0"]}', '{"closes":["1"],"fast":true}',
    '{"closes":["1"],"secret":"do-not-echo"}', '{"closes":[NaN]}',
    '{"closes":["1"],"slow":1}', '{"closes":["1e999999"]}',
    '[]', '{"closes":null}', '{"closes":["-1"]}',
])
def test_cli_rejects_invalid_schema_without_echoing_content(content, tmp_path, capsys):
    path = tmp_path / "prices.json"
    path.write_text(content)
    with pytest.raises(SystemExit) as error:
        _script().main(["--input", str(path)])
    assert error.value.code == 2
    output = capsys.readouterr()
    assert not output.out and "do-not-echo" not in output.err


def test_cli_rejects_symlink_without_requiring_os_symlink_privilege(tmp_path, monkeypatch):
    alias = tmp_path / "alias.json"
    monkeypatch.setattr(Path, "is_symlink", lambda _: True)
    with pytest.raises(SystemExit):
        _script().main(["--input", str(alias)])


def test_cli_rejects_oversized_file(tmp_path):
    path = tmp_path / "prices.json"
    path.write_bytes(b" " * 512001)
    with pytest.raises(SystemExit):
        _script().main(["--input", str(path)])


def test_offline_entry_runs_from_unrelated_directory(tmp_path):
    root = Path(__file__).parents[1]
    env = {**os.environ, "PYTHONPATH": str(root / "src")}
    result = subprocess.run([sys.executable, str(root / "scripts/inspect_macd_reference.py"),
                             "--demo"], cwd=tmp_path, env=env, capture_output=True,
                            text=True, timeout=20)
    assert result.returncode == 0 and not result.stderr
    assert json.loads(result.stdout)["synthetic"] is True
