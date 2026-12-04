"""Opt-in daily observations for an unadmitted short-term method, never orders."""

import json
import tomllib
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Context, Decimal, InvalidOperation, localcontext
from hashlib import sha256
from pathlib import Path
from zoneinfo import ZoneInfo

from tong_quant.data.market_activity import ActivityEvidence, market_activity_features
from tong_quant.domain.enums import AssetType, InstrumentCategory, Market, SignalAction, SignalStage
from tong_quant.domain.models import Bar, Instrument, Signal, require_timezone
from tong_quant.research.bar_inputs import checked_daily_bars
from tong_quant.research.technical.diagnostics import technical_diagnostics
from tong_quant.research.technical.indicators import TechnicalParameters

MODEL_VERSION = "korean-pullback-observations-v0.1"
UNRESOLVED_RULES = (
    "new_high_window_and_price_basis", "strong_surge_and_pullback_window",
    "rising_bearish_and_doji_definition", "resistance_variant_and_window",
    "turnover_reference_session", "theme_leadership_and_historical_universe",
    "institutional_flow_source_and_availability", "tail_session_entry_cutoff",
    "next_session_timeout_and_rise_reference", "ma5_exit_confirmation_basis",
    "high_level_and_fivefold_volume_denominator", "initial_stop_and_position_risk",
)


@dataclass(frozen=True, slots=True)
class PullbackMarketPolicy:
    market: Market
    currency: str
    min_turnover: Decimal | None = None
    max_turnover_rank: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.market, Market):
            raise ValueError("market must be explicit")
        if (type(self.currency) is not str or len(self.currency) != 3
                or not self.currency.isascii() or not self.currency.isalpha()
                or not self.currency.isupper()):
            raise ValueError("currency must be an uppercase three-letter code")
        value = self.min_turnover
        if value is not None and (not isinstance(value, Decimal)
                                  or not value.is_finite() or value <= 0):
            raise ValueError("minimum turnover must be a positive finite Decimal")
        rank = self.max_turnover_rank
        if rank is not None and (type(rank) is not int or rank < 1):
            raise ValueError("maximum turnover rank must be a positive integer")


def load_pullback_policies(path: Path) -> tuple[PullbackMarketPolicy, ...]:
    """Read a separate disabled research profile; never mutate runtime settings."""
    with path.open("rb") as stream:
        raw = tomllib.load(stream)
    if (set(raw) != {"model_version", "enabled", "markets"}
            or raw["model_version"] != MODEL_VERSION or raw["enabled"] is not False):
        raise ValueError("unsupported or enabled pullback profile")
    markets = raw["markets"]
    if not isinstance(markets, dict) or set(markets) != {market.value for market in Market}:
        raise ValueError("profile must explicitly configure all supported markets")
    policies = []
    for market in Market:
        item = markets[market.value]
        if (not isinstance(item, dict) or "currency" not in item
                or set(item) - {"currency", "min_turnover", "max_turnover_rank"}):
            raise ValueError("invalid market policy fields")
        minimum = item.get("min_turnover")
        if minimum is not None:
            if type(minimum) is not str:
                raise ValueError("minimum turnover requires an exact decimal string")
            try:
                minimum = Decimal(minimum)
            except InvalidOperation as error:
                raise ValueError("invalid minimum turnover") from error
        policies.append(PullbackMarketPolicy(
            market, item["currency"], minimum, item.get("max_turnover_rank"),
        ))
    return tuple(policies)


def observe_korean_pullback(
    instrument: Instrument, bars: tuple[Bar, ...], *, as_of: datetime,
    policy: PullbackMarketPolicy,
    parameters: TechnicalParameters | None = None,
    activity: ActivityEvidence | None = None,
) -> Signal:
    """Return descriptive WATCH only; a daily observation is not a tail-session replay."""
    require_timezone(as_of, "as_of")
    if policy.market is not instrument.market or policy.currency != instrument.currency:
        raise ValueError("market/currency policy does not match instrument")
    if instrument.available_at is not None and instrument.available_at.astimezone(UTC) > (
        as_of.astimezone(UTC)
    ):
        raise ValueError("instrument was unavailable at cutoff")
    if any(bar.instrument != instrument for bar in bars):
        raise ValueError("bar instrument does not match research subject")
    selected = checked_daily_bars(bars, as_of=as_of, require_latest_active=True)
    with localcontext(Context(prec=34)):
        diagnostic = technical_diagnostics(bars, parameters or TechnicalParameters(), as_of=as_of)
    features: dict[str, float | int | str | bool | None] = {
        key: str(value) if isinstance(value, Decimal) else value
        for key, value in diagnostic.items()
    }
    closes = [bar.close for bar in selected]
    latest = selected[-1] if selected else None
    with localcontext(Context(prec=34)):
        ma5 = sum(closes[-5:], Decimal(0)) / 5 if len(closes) >= 5 else None
        ma120 = sum(closes[-120:], Decimal(0)) / 120 if len(closes) >= 120 else None
        prior_volume = selected[-21:-1]
        volume_mean = (sum((bar.volume for bar in prior_volume), Decimal(0)) / 20
                       if len(prior_volume) == 20 else None)
        volume_ratio = latest.volume / volume_mean if latest and volume_mean else None
    is_equity = (instrument.asset_type is AssetType.EQUITY
                 and instrument.category is InstrumentCategory.EQUITY)
    missing = list(UNRESOLVED_RULES)
    missing.extend(("source_and_session_qualification", "cost_aware_oos_validation"))
    if not is_equity:
        missing.append("non_equity_excluded")
    if latest is None:
        missing.append("active_daily_observations")
    if ma5 is None or ma120 is None:
        missing.append("moving_average_warmup")
    if policy.min_turnover is None:
        missing.append("market_turnover_calibration")
    if policy.max_turnover_rank is None:
        missing.append("market_rank_calibration")
    if latest is None or latest.turnover is None:
        missing.append("reported_turnover")
    features.update({
        "pullback_model_version": MODEL_VERSION,
        "pullback_research_only": True,
        "pullback_runtime_enabled": False,
        "pullback_strategy_admitted": False,
        "pullback_status": "DEFINITION_AND_EVIDENCE_REQUIRED",
        "pullback_missing": ",".join(missing),
        "pullback_equity_scope": is_equity,
        "pullback_market": policy.market.value,
        "pullback_currency": policy.currency,
        "pullback_min_turnover": _decimal_text(policy.min_turnover),
        "pullback_max_turnover_rank": policy.max_turnover_rank,
        "pullback_turnover_rank_status": "NOT_EVALUATED",
        "pullback_ma5": _decimal_text(ma5),
        "pullback_ma120": _decimal_text(ma120),
        "pullback_close_above_ma5": latest.close > ma5 if latest and ma5 else None,
        "pullback_close_above_ma120": latest.close > ma120 if latest and ma120 else None,
        # This explicit interpretation is a hypothesis, not the author's approved entry rule.
        "pullback_rising_bearish_hypothesis": (
            closes[-2] < latest.close < latest.open if latest and len(closes) >= 2 else None),
        "pullback_latest_turnover": _decimal_text(latest.turnover) if latest else None,
        "pullback_turnover_threshold_observed": (
            latest.turnover >= policy.min_turnover
            if latest and latest.turnover is not None and policy.min_turnover is not None
            else None),
        "pullback_volume_ratio_prior20_hypothesis": (
            _decimal_text(volume_ratio)),
        "pullback_institutional_flow_status": "NOT_EVALUATED",
        "pullback_entry_status": "NOT_EVALUATED",
        "pullback_exit_status": "NOT_EVALUATED",
        "pullback_holding_horizon_status": "NOT_VALIDATED",
    })
    if activity is not None:
        activity_features = market_activity_features(instrument, activity, as_of=as_of)
        if latest is None:
            raise ValueError("activity attachment requires a latest active daily observation")
        zones = {Market.US: "America/New_York", Market.HONG_KONG: "Asia/Hong_Kong",
                 Market.CHINA_A: "Asia/Shanghai", Market.MALAYSIA: "Asia/Kuala_Lumpur"}
        zone = ZoneInfo(zones[instrument.market])
        if latest.timestamp.astimezone(zone).date() != activity.universe.window.end.astimezone(
            zone
        ).date():
            raise ValueError("activity window and latest daily observation date mismatch")
        features.update(activity_features)
        features["pullback_turnover_rank_status"] = activity_features[
            "activity_turnover_rank_status"]
        features["pullback_institutional_flow_status"] = activity_features[
            "activity_institution_status"]
        features["pullback_foreign_flow_status"] = activity_features["activity_foreign_status"]
        features["pullback_model_version"] = "korean-pullback-observations-v0.2-activity"
    binding = {
        "version": features["pullback_model_version"],
        "technical_input_hash": features["technical_input_hash"],
        "subject": {"symbol": instrument.symbol, "market": instrument.market.value,
                    "currency": instrument.currency, "asset_type": instrument.asset_type.value,
                    "category": instrument.category.value},
        "policy": {"min_turnover": _decimal_text(policy.min_turnover),
                   "max_turnover_rank": policy.max_turnover_rank},
        "unresolved_rules": UNRESOLVED_RULES,
    }
    if activity is not None:
        binding["activity_hash"] = features["activity_hash"]
    features["pullback_observation_hash"] = sha256(json.dumps(
        binding, sort_keys=True, separators=(",", ":"), allow_nan=False,
    ).encode()).hexdigest()
    return Signal(
        source="korean_pullback_observations", stage=SignalStage.RESEARCH,
        instrument=instrument, generated_at=as_of, effective_at=as_of,
        action=SignalAction.WATCH, strength=0.0,
        reasons=("Unadmitted short-term research; predicates and evidence remain unresolved",),
        features=features, invalidations=tuple(missing),
        model_version=str(features["pullback_model_version"]),
    )


def _decimal_text(value: Decimal | None) -> str | None:
    return str(value) if value is not None else None
