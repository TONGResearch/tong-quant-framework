from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal, localcontext
from pathlib import Path

import pytest

from tong_quant.domain.enums import Adjustment, AssetType, Market, SignalAction, SignalStage
from tong_quant.domain.models import Bar, Instrument
from tong_quant.research.korean_pullback import (
    PullbackMarketPolicy,
    load_pullback_policies,
    observe_korean_pullback,
)
from tong_quant.research.technical.indicators import TechnicalParameters

SUBJECT = Instrument("SYN", Market.US, "Synthetic only", currency="USD")
POLICY = PullbackMarketPolicy(Market.US, "USD")


def _bars(count=130):
    start = datetime(2025, 1, 1, tzinfo=UTC)
    return tuple(Bar(
        SUBJECT, start + timedelta(days=index), start + timedelta(days=index, hours=20),
        Decimal(index + 10), Decimal(index + 12), Decimal(index + 9), Decimal(index + 11),
        Decimal(100), Decimal(1000), source="synthetic",
    ) for index in range(count))


def _observe(bars=None, policy=POLICY, **kwargs):
    return observe_korean_pullback(
        SUBJECT, _bars() if bars is None else bars,
        as_of=datetime(2026, 1, 1, tzinfo=UTC), policy=policy, **kwargs,
    )


def test_default_profiles_never_inherit_korean_notional_or_runtime_enablement():
    policies = load_pullback_policies(Path("config/research/korean_pullback.toml"))
    assert {item.market for item in policies} == set(Market)
    assert {item.currency for item in policies} == {"USD", "CNY", "HKD", "MYR"}
    assert all(item.min_turnover is None and item.max_turnover_rank is None for item in policies)


def test_descriptive_signal_uses_existing_contract_and_diagnostics():
    result = _observe()
    f = result.features
    assert result.stage is SignalStage.RESEARCH and result.action is SignalAction.WATCH
    assert result.strength == 0.0
    assert f["pullback_ma5"] == "138"
    assert f["pullback_ma120"] == "80.5"
    assert f["pullback_close_above_ma5"] is True
    assert f["pullback_volume_ratio_prior20_hypothesis"] == "1"
    assert f["macd_dif"] is not None and f["kdj_k"] is not None
    assert f["granville_available"] is False
    assert f["pullback_runtime_enabled"] is False
    assert f["pullback_strategy_admitted"] is False
    assert f["pullback_turnover_threshold_observed"] is None
    for key in ("pullback_entry_status", "pullback_exit_status",
                "pullback_institutional_flow_status", "pullback_turnover_rank_status"):
        assert f[key] == "NOT_EVALUATED"
    assert "source_and_session_qualification" in result.invalidations
    assert "market_turnover_calibration" in result.invalidations


def test_exact_notional_comparison_and_hash_bind_policy_but_never_admit():
    low = replace(POLICY, min_turnover=Decimal("1000"), max_turnover_rank=50)
    high = replace(low, min_turnover=Decimal("1000.000000000001"))
    a, b = _observe(policy=low), _observe(policy=high)
    assert a.features["pullback_turnover_threshold_observed"] is True
    assert b.features["pullback_turnover_threshold_observed"] is False
    assert a.features["pullback_observation_hash"] != b.features["pullback_observation_hash"]
    assert a.action is b.action is SignalAction.WATCH
    assert a.features["pullback_turnover_rank_status"] == "NOT_EVALUATED"


def test_rising_bearish_is_labeled_hypothesis_not_entry():
    bars = _bars()
    last = replace(bars[-1], open=Decimal(141), high=Decimal(142))
    result = _observe((*bars[:-1], last))
    assert result.features["pullback_rising_bearish_hypothesis"] is True
    assert "rising_bearish_and_doji_definition" in result.invalidations
    assert result.features["pullback_entry_status"] == "NOT_EVALUATED"


@pytest.mark.parametrize("count", [0, 1, 4, 5, 119])
def test_warmup_and_empty_data_never_pass(count):
    result = _observe(_bars(count))
    assert result.features["pullback_ma120"] is None
    assert "moving_average_warmup" in result.invalidations
    assert result.action is SignalAction.WATCH


def test_suspended_latest_blocks_old_active_fallback():
    bars = _bars()
    result = _observe((*bars[:-1], replace(bars[-1], is_suspended=True)))
    assert result.features["technical_input_status"] == "SUSPENDED_LATEST"
    assert result.features["pullback_ma5"] is None
    assert result.features["pullback_latest_turnover"] is None


def test_no_turnover_imputation_from_close_times_volume():
    bars = _bars()
    result = _observe((*bars[:-1], replace(bars[-1], turnover=None)))
    assert result.features["pullback_latest_turnover"] is None
    assert "reported_turnover" in result.invalidations


@pytest.mark.parametrize("mutation", ["future", "duplicate", "adjusted", "intraday", "subject"])
def test_inadmissible_bars_fail_closed(mutation):
    bars = _bars()
    last = bars[-1]
    if mutation == "future":
        last = replace(last, available_at=datetime(2027, 1, 1, tzinfo=UTC))
    elif mutation == "duplicate":
        bars = (*bars, replace(last, volume=Decimal(101)))
    elif mutation == "adjusted":
        last = replace(last, adjustment=Adjustment.FORWARD)
    elif mutation == "intraday":
        bars = (*bars, replace(last, timestamp=last.timestamp + timedelta(hours=1)))
    else:
        last = replace(last, instrument=replace(SUBJECT, symbol="OTHER"))
    with pytest.raises(ValueError):
        _observe((*bars[:-1], last) if mutation not in {"duplicate", "intraday"} else bars)


@pytest.mark.parametrize("policy", [
    PullbackMarketPolicy(Market.CHINA_A, "CNY"), PullbackMarketPolicy(Market.US, "MYR"),
])
def test_policy_cannot_be_applied_to_other_market_or_currency(policy):
    with pytest.raises(ValueError):
        _observe(policy=policy)


@pytest.mark.parametrize("value", [True, 0, "100", Decimal(0), Decimal(-1),
                                 Decimal("NaN"), Decimal("Infinity")])
def test_invalid_minimum_turnover_rejected(value):
    with pytest.raises(ValueError):
        replace(POLICY, min_turnover=value)


@pytest.mark.parametrize("value", [True, 0, -1, 2.5, "50"])
def test_invalid_rank_rejected(value):
    with pytest.raises(ValueError):
        replace(POLICY, max_turnover_rank=value)


def test_hash_repeatability_parameters_cutoff_and_decimal_context():
    offset = Decimal("0.123456789123")
    bars = tuple(replace(bar, high=bar.high + offset, low=bar.low - offset)
                 for bar in _bars(220))
    first = _observe(bars)
    with localcontext() as context:
        context.prec = 6
        second = _observe(bars)
    assert first.features == second.features
    assert first.features["technical_atr"] == pytest.approx(3.246913578246)
    assert first.features["granville_available"] is True
    other = _observe(bars, parameters=TechnicalParameters(macd_fast=10))
    identity = first.features["pullback_observation_hash"]
    assert identity != other.features["pullback_observation_hash"]
    shorter = _observe(bars[:-1])
    assert shorter.features["pullback_observation_hash"] != identity
    with pytest.raises(ValueError):
        observe_korean_pullback(SUBJECT, bars, as_of=bars[-1].timestamp, policy=POLICY)


def test_non_equities_are_explicitly_excluded_even_with_valid_daily_features():
    fund = replace(SUBJECT, asset_type=AssetType.ETF)
    result = observe_korean_pullback(
        fund, tuple(replace(bar, instrument=fund) for bar in _bars()),
        as_of=datetime(2026, 1, 1, tzinfo=UTC), policy=POLICY,
    )
    assert result.features["pullback_equity_scope"] is False
    assert "non_equity_excluded" in result.invalidations


@pytest.mark.parametrize("old,new", [
    ('enabled = false', 'enabled = true'),
    ('enabled = false', 'enabled = 0'),
    ('currency = "USD"', 'currency = "USD"\nmin_turnover = 1000'),
    ('currency = "USD"', 'currency = "USD"\nmin_turnover = "NaN"'),
    ('currency = "USD"', 'currency = "USD"\nunknown = true'),
    ('[markets.us]', '[markets.unknown]'),
])
def test_config_rejects_enablement_unknown_fields_bad_thresholds(tmp_path, old, new):
    text = Path("config/research/korean_pullback.toml").read_text()
    path = tmp_path / "profile.toml"
    path.write_text(text.replace(old, new))
    with pytest.raises(ValueError):
        load_pullback_policies(path)


def test_market_config_accepts_exact_explicit_experimental_threshold(tmp_path):
    text = Path("config/research/korean_pullback.toml").read_text()
    path = tmp_path / "profile.toml"
    path.write_text(text.replace('currency = "USD"',
                                'currency = "USD"\nmin_turnover = "1000.01"\n'
                                'max_turnover_rank = 30'))
    policy = next(item for item in load_pullback_policies(path) if item.market is Market.US)
    assert policy.min_turnover == Decimal("1000.01") and policy.max_turnover_rank == 30
