"""Decode explicitly supplied Moomoo JSON exports, without SDK, network or accounts."""

import json
from datetime import UTC, datetime
from decimal import Decimal
from hashlib import sha256
from zoneinfo import ZoneInfo

from tong_quant.core.security import reject_sensitive_structure
from tong_quant.data.market_activity import (
    ActivityUniverse,
    ActivityWindow,
    FlowKind,
    FlowObservation,
    InvestorGroup,
    TurnoverObservation,
)
from tong_quant.domain.enums import Market
from tong_quant.domain.models import require_timezone

SOURCE = "moomoo_json_export"
MAX_BYTES = 4 * 1024 * 1024


def _pairs(items: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate activity JSON key")
        result[key] = value
    return result


def _constant(value: str) -> None:
    raise ValueError("nonfinite activity JSON value")


def _rows(content: bytes) -> list[dict[str, object]]:
    if type(content) is not bytes or not 0 < len(content) <= MAX_BYTES:
        raise ValueError("bounded UTF8 activity export required")
    decoded = json.loads(content.decode("utf-8"), parse_float=Decimal, parse_int=Decimal,
                         object_pairs_hook=_pairs, parse_constant=_constant)
    reject_sensitive_structure(decoded, path="moomoo_activity")
    if (not isinstance(decoded, list) or not 0 < len(decoded) <= 20000
            or any(not isinstance(row, dict) for row in decoded)):
        raise ValueError("activity export requires a nonempty bounded row list")
    return decoded


def _amount(value: object) -> Decimal | None:
    if value is None:
        return None
    if not isinstance(value, Decimal) or not value.is_finite():
        raise ValueError("native activity amount must be a finite JSON number or null")
    return value


def _time(value: object, market: Market) -> datetime:
    if type(value) is not str or market is not Market.US:
        raise ValueError("native activity clock required")
    local = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    zone = ZoneInfo("America/New_York")
    first, second = local.replace(tzinfo=zone, fold=0), local.replace(tzinfo=zone, fold=1)
    if first.utcoffset() != second.utcoffset():
        raise ValueError("ambiguous or nonexistent local activity clock")
    if first.astimezone(UTC).astimezone(zone).replace(tzinfo=None) != local:
        raise ValueError("nonexistent local activity clock")
    return first.astimezone(UTC)


def _code(value: object, window: ActivityWindow) -> str:
    if window.market is not Market.US or type(value) is not str or not value.startswith("US."):
        raise ValueError("native activity code/market mismatch")
    return value.split(".", 1)[1]


def moomoo_turnover_observations(content: bytes, universe: ActivityUniverse, *,
                                 captured_at: datetime) -> tuple[TurnoverObservation, ...]:
    """update_time is a quote clock, not independently certified turnover timing."""
    universe.__post_init__()
    require_timezone(captured_at, "moomoo capture")
    if (universe.source != SOURCE or universe.window.market is not Market.US
            or universe.window.currency != "USD"):
        raise ValueError("Moomoo export requires matching source and explicit US/USD scope")
    rows, digest = _rows(content), sha256(content).hexdigest()
    result = []
    for row in rows:
        if not {"code", "update_time", "turnover"} <= row.keys():
            raise ValueError("native snapshot fields missing; no volume-price imputation")
        if row.get("currency", "USD") != "USD":
            raise ValueError("native snapshot currency conflicts with US/USD mapping")
        symbol = _code(row["code"], universe.window)
        if symbol not in universe.symbols:
            raise ValueError("native snapshot symbol outside declared universe")
        result.append(TurnoverObservation(symbol, universe.window,
            _time(row["update_time"], universe.window.market), captured_at,
            SOURCE, digest, _amount(row["turnover"])))
    return tuple(result)


def moomoo_order_flow_observations(content: bytes, *, symbol: str, window: ActivityWindow,
                                   captured_at: datetime, field: str,
                                   period: str) -> tuple[FlowObservation, ...]:
    """One explicitly selected size measure; never sum overlapping main/large buckets."""
    window.__post_init__()
    require_timezone(captured_at, "moomoo flow capture")
    if window.market is not Market.US or window.currency != "USD":
        raise ValueError("only explicit US/USD export mapping is implemented")
    if (field not in {"big_in_flow", "super_in_flow", "main_in_flow"}
            or period not in {"intraday", "day", "week", "month"}
            or (field == "main_in_flow" and period == "intraday")):
        raise ValueError("unsupported native size-flow field/period")
    rows, digest = _rows(content), sha256(content).hexdigest()
    result = []
    for row in rows:
        required = {field, "capital_flow_item_time"}
        if period == "intraday":
            required.add("last_valid_time")
        if not required <= row.keys():
            raise ValueError("native flow fields or real-time validity clock missing")
        if row.get("currency", "USD") != "USD":
            raise ValueError("native flow currency conflicts with US/USD mapping")
        if "code" in row and _code(row["code"], window) != symbol:
            raise ValueError("native flow subject mismatch")
        item_start = _time(row["capital_flow_item_time"], window.market)
        if item_start != window.start.astimezone(UTC):
            raise ValueError("native flow start does not match explicit period")
        observed = (_time(row["last_valid_time"], window.market) if period == "intraday"
                    else item_start)
        result.append(FlowObservation(symbol, window, observed, captured_at, SOURCE, digest,
            FlowKind.ORDER_SIZE_PROXY, InvestorGroup.LARGE_ORDER,
            f"moomoo:{field}:{period};provider_size_classification_not_investor_identity",
            _amount(row[field]), window.currency))
    return tuple(result)
