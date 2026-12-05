"""Opt-in decimal MACD comparison, never a replacement for default research."""

import json
from dataclasses import dataclass
from decimal import (
    ROUND_HALF_EVEN,
    Context,
    Decimal,
    DivisionByZero,
    InvalidOperation,
    Overflow,
    localcontext,
)
from hashlib import sha256

from tong_quant.research.technical.indicators import TechnicalParameters, macd
from tong_quant.version import TECHNICAL_CALCULATIONS_VERSION

REFERENCE_VERSION = "macd-decimal34-reference-v1"
MAX_CLOSES = 20000


def _context() -> Context:
    return Context(prec=34, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                   capitals=1, clamp=0, flags=[],
                   traps=[InvalidOperation, DivisionByZero, Overflow])


def _decimal_text(value: Decimal) -> str:
    with localcontext(_context()):
        return str(value)


@dataclass(frozen=True, slots=True)
class ReferenceMACDPoint:
    dif: Decimal
    dea: Decimal
    histogram: Decimal
    cross: str


def _parameters(parameters: TechnicalParameters | None) -> TechnicalParameters:
    result = TechnicalParameters() if parameters is None else parameters
    if type(result) is not TechnicalParameters:
        raise ValueError("reference requires typed technical parameters")
    result.__post_init__()
    return result


def _prices(closes: tuple[Decimal, ...]) -> None:
    if type(closes) is not tuple or len(closes) > MAX_CLOSES:
        raise ValueError("reference requires bounded decimal close tuple")
    for value in closes:
        if type(value) is not Decimal or not value.is_finite() or value <= 0:
            raise ValueError("reference closes must be finite positive decimals")
        parts = value.as_tuple()
        if (len(parts.digits) > 72 or not isinstance(parts.exponent, int)
                or not -36 <= parts.exponent <= 36 or value.adjusted() > 24):
            raise ValueError("reference close exceeds numeric bounds")


def reference_macd(
    closes: tuple[Decimal, ...], parameters: TechnicalParameters | None = None,
) -> ReferenceMACDPoint | None:
    parameters = _parameters(parameters)
    _prices(closes)
    if len(closes) < parameters.macd_slow + parameters.macd_signal:
        return None
    # Fix every context attribute; neither ambient context nor DefaultContext is policy.
    with localcontext(_context()):
        fast_alpha, slow_alpha, signal_alpha = (
            Decimal(2) / Decimal(period + 1) for period in (
                parameters.macd_fast, parameters.macd_slow, parameters.macd_signal))
        fast = slow = closes[0]
        dea = dif = histogram = previous = Decimal(0)
        for close in closes[1:]:
            previous = histogram
            fast = fast + (close - fast) * fast_alpha
            slow = slow + (close - slow) * slow_alpha
            dif = fast - slow
            dea = dea + (dif - dea) * signal_alpha
            histogram = dif - dea
        cross = ("bullish" if previous <= 0 < histogram else
                 "bearish" if previous >= 0 > histogram else "none")
        return ReferenceMACDPoint(dif, dea, histogram, cross)


def _direction(value: Decimal | float) -> str:
    return "bullish" if value > 0 else "bearish" if value < 0 else "neutral"


def _hash(document: dict[str, object]) -> str:
    content = json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(content.encode()).hexdigest()


def macd_reference_audit(
    closes: tuple[Decimal, ...], parameters: TechnicalParameters | None = None,
) -> dict[str, object]:
    parameters = _parameters(parameters)
    reference = reference_macd(closes, parameters)
    legacy = macd([float(value) for value in closes], parameters)
    periods = {"fast": parameters.macd_fast, "slow": parameters.macd_slow,
               "signal": parameters.macd_signal}
    input_hash = _hash({"closes": [_decimal_text(value) for value in closes], "periods": periods})
    point: dict[str, object] | None = None
    if reference is not None:
        point = {"dif": _decimal_text(reference.dif), "dea": _decimal_text(reference.dea),
                 "histogram": _decimal_text(reference.histogram), "cross": reference.cross,
                 "histogram_direction": _direction(reference.histogram)}
    reference_payload: dict[str, object] = {
        "version": REFERENCE_VERSION, "input_hash": input_hash, "periods": periods,
        "close_count": len(closes), "required_count": parameters.macd_slow + parameters.macd_signal,
        "precision": 34, "rounding": "ROUND_HALF_EVEN", "seed": "FIRST_CLOSE_DEA_FIRST_DIF_ZERO",
        "operation_order": "ema=previous+(value-previous)*alpha;alpha=2/(span+1)",
        "histogram_convention": "DIF_MINUS_DEA_NOT_DOUBLED", "neutral_band": "NONE",
        "status": "COMPUTED_REFERENCE_ONLY" if point is not None else "INSUFFICIENT_HISTORY",
        "point": point,
    }
    legacy_point: dict[str, object] | None = None
    if legacy is not None:
        legacy_point = {"dif": legacy.dif, "dea": legacy.dea, "histogram": legacy.histogram,
                        "cross": legacy.cross, "histogram_direction": _direction(legacy.histogram)}
    return {
        "kind": "macd_reference_comparison", "reference": reference_payload,
        "reference_hash": _hash(reference_payload),
        "legacy": {"version": TECHNICAL_CALCULATIONS_VERSION, "point": legacy_point,
                   "input_conversion": "Decimal_to_float_for_existing_pandas_method"},
        "histogram_direction_disagrees": (
            _direction(reference.histogram) != _direction(legacy.histogram)
            if reference is not None and legacy is not None else None),
        "cross_disagrees": (reference.cross != legacy.cross
                            if reference is not None and legacy is not None else None),
        "default_evaluator_changed": False, "source_qualified": False,
        "strategy_validated": False, "execution_authorized": False,
        "limitations": [
            "Fixed precision is reproducible arithmetic, not exact real-number mathematics",
            "No near-zero neutral policy is inferred; tiny signs may remain rounding-sensitive",
            "Input hash binds supplied values, not original source or session/PIT truth",
            "Reference fingerprint excludes intentionally platform-sensitive legacy output",
            "This method is not wired into research scores, signals or holding decisions",
            "Existing default golden failures are preserved, not repaired by this comparison",
        ],
    }
