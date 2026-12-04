"""Point-in-time activity evidence and descriptive ranks, never trade decisions."""

import json
import re
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from hashlib import sha256

from tong_quant.core.security import reject_sensitive_structure
from tong_quant.domain.enums import Market
from tong_quant.domain.models import Instrument, require_timezone

VERSION = "market-activity-observations-v0.1"
MAX_ROWS = 20000
Feature = str | int | float | bool | None


class AmountBasis(StrEnum):
    REPORTED = "reported_turnover"
    CLOSE_VOLUME_PROXY = "close_volume_proxy"


class FlowKind(StrEnum):
    ORDER_SIZE_PROXY = "order_size_proxy"
    INVESTOR_NET_TRADE = "investor_class_net_trade"
    HOLDINGS_CHANGE = "holdings_change"


class InvestorGroup(StrEnum):
    LARGE_ORDER = "large_order"
    INSTITUTION = "institution"
    FOREIGN = "foreign"


def _text(value: str, name: str) -> None:
    if type(value) is not str or not value.strip() or len(value) > 256:
        raise ValueError(f"invalid {name}")
    reject_sensitive_structure(value, path=name)


def _digest(value: str) -> None:
    if type(value) is not str or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise ValueError("source bytes require a lowercase SHA256")


def _symbol(value: str) -> None:
    if type(value) is not str or re.fullmatch(r"[A-Z0-9][A-Z0-9.\-]{0,31}", value) is None:
        raise ValueError("invalid activity symbol")


def _number(value: Decimal | None, *, nonnegative: bool) -> None:
    if value is not None and (not isinstance(value, Decimal) or not value.is_finite()
                              or (nonnegative and value < 0)):
        raise ValueError("activity amount requires a finite Decimal or explicit missing value")


@dataclass(frozen=True, slots=True)
class ActivityWindow:
    market: Market
    currency: str
    start: datetime
    end: datetime
    session: str

    def __post_init__(self) -> None:
        if (not isinstance(self.market, Market) or type(self.currency) is not str
                or re.fullmatch(r"[A-Z]{3}", self.currency) is None):
            raise ValueError("explicit market and currency required")
        require_timezone(self.start, "activity start")
        require_timezone(self.end, "activity end")
        if self.start.astimezone(UTC) >= self.end.astimezone(UTC):
            raise ValueError("activity window must have positive duration")
        if self.session not in {"regular", "extended", "all"}:
            raise ValueError("explicit activity session required")


def _clock(window: ActivityWindow, observed: datetime, available: datetime) -> None:
    window.__post_init__()
    require_timezone(observed, "activity observation")
    require_timezone(available, "activity availability")
    if not (window.start.astimezone(UTC) <= observed.astimezone(UTC)
            <= window.end.astimezone(UTC) <= available.astimezone(UTC)):
        raise ValueError("activity observation/window/availability chronology mismatch")


@dataclass(frozen=True, slots=True)
class TurnoverObservation:
    symbol: str
    window: ActivityWindow
    observed_at: datetime
    available_at: datetime
    source: str
    source_hash: str
    amount: Decimal | None
    basis: AmountBasis = AmountBasis.REPORTED

    def __post_init__(self) -> None:
        _symbol(self.symbol)
        _clock(self.window, self.observed_at, self.available_at)
        _text(self.source, "activity source")
        _digest(self.source_hash)
        _number(self.amount, nonnegative=True)
        if not isinstance(self.basis, AmountBasis):
            raise ValueError("explicit turnover amount basis required")


@dataclass(frozen=True, slots=True)
class FlowObservation:
    symbol: str
    window: ActivityWindow
    observed_at: datetime
    available_at: datetime
    source: str
    source_hash: str
    kind: FlowKind
    group: InvestorGroup
    definition: str
    value: Decimal | None
    unit: str

    def __post_init__(self) -> None:
        _symbol(self.symbol)
        _clock(self.window, self.observed_at, self.available_at)
        _text(self.source, "flow source")
        _digest(self.source_hash)
        _text(self.definition, "investor classification definition")
        _number(self.value, nonnegative=False)
        if not isinstance(self.kind, FlowKind) or not isinstance(self.group, InvestorGroup):
            raise ValueError("explicit flow kind and investor group required")
        if ((self.kind is FlowKind.ORDER_SIZE_PROXY) != (self.group is InvestorGroup.LARGE_ORDER)
                or self.unit not in {self.window.currency, "shares"}
                or (self.kind is not FlowKind.HOLDINGS_CHANGE
                    and self.unit != self.window.currency)):
            raise ValueError("flow identity, meaning or units mismatch")


@dataclass(frozen=True, slots=True)
class ActivityUniverse:
    """A declared list, not an independently certified whole-market universe."""

    symbols: tuple[str, ...]
    window: ActivityWindow
    available_at: datetime
    source: str
    source_hash: str

    def __post_init__(self) -> None:
        self.window.__post_init__()
        require_timezone(self.available_at, "universe availability")
        if self.available_at.astimezone(UTC) < self.window.end.astimezone(UTC):
            raise ValueError("universe availability precedes window end")
        if (type(self.symbols) is not tuple or not 0 < len(self.symbols) <= MAX_ROWS
                or len(set(self.symbols)) != len(self.symbols)):
            raise ValueError("explicit bounded unique universe required")
        for symbol in self.symbols:
            _symbol(symbol)
        _text(self.source, "universe source")
        _digest(self.source_hash)


@dataclass(frozen=True, slots=True)
class ActivityEvidence:
    universe: ActivityUniverse
    turnover: tuple[TurnoverObservation, ...] = ()
    flows: tuple[FlowObservation, ...] = ()
    max_age: timedelta = timedelta(minutes=5)

    def __post_init__(self) -> None:
        self.universe.__post_init__()
        if (type(self.turnover) is not tuple or type(self.flows) is not tuple
                or len(self.turnover) > MAX_ROWS or len(self.flows) > MAX_ROWS
                or type(self.max_age) is not timedelta or self.max_age <= timedelta(0)):
            raise ValueError("invalid activity evidence bounds/freshness policy")
        if (any(not isinstance(row, TurnoverObservation) for row in self.turnover)
                or any(not isinstance(row, FlowObservation) for row in self.flows)):
            raise ValueError("turnover and flow observations must remain separately typed")
        observations: tuple[TurnoverObservation | FlowObservation, ...] = (
            *self.turnover, *self.flows)
        symbols = set(self.universe.symbols)
        for observation in observations:
            if not isinstance(observation, (TurnoverObservation, FlowObservation)):
                raise ValueError("unsupported activity observation type")
            observation.__post_init__()
            if observation.symbol not in symbols:
                raise ValueError("activity observation lies outside declared universe")


def _same_window(left: ActivityWindow, right: ActivityWindow) -> bool:
    return (left.market is right.market and left.currency == right.currency
            and left.session == right.session
            and left.start.astimezone(UTC) == right.start.astimezone(UTC)
            and left.end.astimezone(UTC) == right.end.astimezone(UTC))


def _json_value(value: object) -> object:
    if isinstance(value, datetime):
        return value.astimezone(UTC).isoformat()
    if isinstance(value, timedelta):
        return str(value.total_seconds())
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError("unsupported activity binding value")


def _latest(rows: tuple[TurnoverObservation | FlowObservation, ...]
            ) -> TurnoverObservation | FlowObservation | None:
    if not rows:
        return None
    # Never substitute an older good observation for a failed latest capture.
    latest = max(row.available_at.astimezone(UTC) for row in rows)
    selected = [row for row in rows if row.available_at.astimezone(UTC) == latest]
    canonical = {json.dumps(asdict(row), default=_json_value, sort_keys=True) for row in selected}
    return selected[0] if len(canonical) == 1 else None


def _status(row: TurnoverObservation | FlowObservation, evidence: ActivityEvidence,
            cutoff: datetime, *, require_window: bool = True) -> str:
    if require_window and not _same_window(row.window, evidence.universe.window):
        return "WINDOW_MISMATCH"
    if cutoff - row.observed_at.astimezone(UTC) > evidence.max_age:
        return "STALE"
    return "OBSERVED"


def market_activity_features(instrument: Instrument, evidence: ActivityEvidence, *,
                             as_of: datetime) -> dict[str, Feature]:
    """Rank only a fully covered declared list; retain separate flow meaning/status."""
    evidence.__post_init__()
    require_timezone(as_of, "activity cutoff")
    cutoff, universe = as_of.astimezone(UTC), evidence.universe
    if (instrument.symbol not in universe.symbols or instrument.market is not universe.window.market
            or instrument.currency != universe.window.currency):
        raise ValueError("activity subject does not match universe")
    if instrument.available_at is not None and instrument.available_at.astimezone(UTC) > cutoff:
        raise ValueError("future activity instrument")
    if universe.available_at.astimezone(UTC) > cutoff:
        raise ValueError("future activity universe")
    observations: tuple[TurnoverObservation | FlowObservation, ...] = (
        *evidence.turnover, *evidence.flows)
    for row in observations:
        if row.available_at.astimezone(UTC) > cutoff:
            raise ValueError("future activity observation")
    binding = {"version": VERSION, "evidence": asdict(evidence), "as_of": cutoff,
               "subject": instrument.symbol}
    features: dict[str, Feature] = {
        "activity_version": VERSION,
        "activity_hash": sha256(json.dumps(binding, default=_json_value, sort_keys=True,
                                            separators=(",", ":")).encode()).hexdigest(),
        "activity_rank_scope": "DECLARED_UNIVERSE_ONLY",
        "activity_universe_count": len(universe.symbols),
        "activity_source_qualified": False,
        "activity_market_wide_rank_qualified": False,
        "activity_institution_identity_confirmed": False,
        "activity_foreign_identity_confirmed": False,
        "activity_strategy_admitted": False,
    }
    amounts: dict[str, Decimal] = {}
    issues: list[str] = []
    by_symbol: dict[str, list[TurnoverObservation]] = {symbol: [] for symbol in universe.symbols}
    for turnover in evidence.turnover:
        by_symbol[turnover.symbol].append(turnover)
    for symbol in universe.symbols:
        own_rows = tuple(by_symbol[symbol])
        latest = _latest(own_rows)
        status = "AMBIGUOUS_LATEST" if own_rows else "MISSING"
        if isinstance(latest, TurnoverObservation):
            status = _status(latest, evidence, cutoff)
            if latest.source != universe.source or len({r.source for r in own_rows}) != 1:
                status = "SOURCE_MISMATCH"
            elif latest.basis is not AmountBasis.REPORTED:
                status = "PROXY_NOT_TURNOVER"
            elif latest.amount is None:
                status = "MISSING"
            if status == "OBSERVED" and latest.amount is not None:
                amounts[symbol] = latest.amount
        if status != "OBSERVED":
            issues.append(f"{symbol}:{status}")
    features["activity_turnover_coverage_count"] = len(amounts)
    features["activity_turnover_rank_status"] = (
        "OBSERVED_IN_DECLARED_UNIVERSE" if not issues else "INCOMPLETE_OR_INVALID_UNIVERSE")
    features["activity_turnover_issues"] = ",".join(issues)
    own = amounts.get(instrument.symbol)
    features["activity_reported_turnover"] = str(own) if own is not None else None
    # Competition ranking makes ties explicit: equal amounts receive equal ranks.
    features["activity_turnover_rank"] = (
        1 + sum(value > own for value in amounts.values())
        if own is not None and not issues else None)
    features["activity_turnover_tie_count"] = (
        sum(value == own for value in amounts.values()) if own is not None and not issues else None)
    for kind, group, label in (
        (FlowKind.ORDER_SIZE_PROXY, InvestorGroup.LARGE_ORDER, "large_order"),
        (FlowKind.INVESTOR_NET_TRADE, InvestorGroup.INSTITUTION, "institution"),
        (FlowKind.INVESTOR_NET_TRADE, InvestorGroup.FOREIGN, "foreign"),
        (FlowKind.HOLDINGS_CHANGE, InvestorGroup.INSTITUTION, "institution_holdings_change"),
        (FlowKind.HOLDINGS_CHANGE, InvestorGroup.FOREIGN, "foreign_holdings_change"),
    ):
        rows = tuple(row for row in evidence.flows if row.symbol == instrument.symbol
                     and row.kind is kind and row.group is group)
        latest_flow = _latest(rows)
        prefix = f"activity_{label}"
        status = "AMBIGUOUS_LATEST" if rows else "MISSING"
        value = None
        if isinstance(latest_flow, FlowObservation):
            status = _status(latest_flow, evidence, cutoff,
                             require_window=kind is not FlowKind.HOLDINGS_CHANGE)
            definitions = {(r.source, r.definition, r.unit) for r in rows}
            if len(definitions) != 1:
                status = "UNRECONCILED_DEFINITIONS"
            elif latest_flow.value is None:
                status = "MISSING"
            elif (latest_flow.window.market is not instrument.market
                  or latest_flow.window.currency != instrument.currency):
                status = "SCOPE_MISMATCH"
            number = latest_flow.value
            if status == "OBSERVED" and number is not None:
                value = str(number)
                status = ("POSITIVE" if number > 0 else "NEGATIVE" if number < 0 else "ZERO")
                status += ("_PROXY_NOT_IDENTITY" if kind is FlowKind.ORDER_SIZE_PROXY
                           else "_HOLDINGS_NOT_TRADES" if kind is FlowKind.HOLDINGS_CHANGE
                           else "_PROVIDER_REPORTED_NOT_VERIFIED")
            features[prefix + "_definition"] = latest_flow.definition
            features[prefix + "_source"] = latest_flow.source
            features[prefix + "_observed_at"] = latest_flow.observed_at.astimezone(UTC).isoformat()
            features[prefix + "_unit"] = latest_flow.unit
        features[prefix + "_status"] = status
        features[prefix + "_value"] = value
    return features
