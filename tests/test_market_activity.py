import json
from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal, localcontext
from hashlib import sha256
from zoneinfo import ZoneInfo

import pytest

from tong_quant.data.market_activity import (
    ActivityEvidence,
    ActivityUniverse,
    ActivityWindow,
    AmountBasis,
    FlowKind,
    FlowObservation,
    InvestorGroup,
    TurnoverObservation,
    market_activity_features,
)
from tong_quant.data.providers.moomoo_activity import (
    SOURCE,
    moomoo_order_flow_observations,
    moomoo_turnover_observations,
)
from tong_quant.domain.enums import Market, SignalAction
from tong_quant.domain.models import Bar, Instrument
from tong_quant.research.korean_pullback import PullbackMarketPolicy, observe_korean_pullback

D = Decimal
END = datetime(2026, 12, 3, 21, tzinfo=UTC)
START = END.replace(hour=14, minute=30)
CAPTURE = END + timedelta(seconds=1)
WINDOW = ActivityWindow(Market.US, "USD", START, END, "regular")
HASH = "a" * 64
SUBJECT = Instrument("AAA", Market.US, "Synthetic", currency="USD")
UNIVERSE = ActivityUniverse(("AAA", "BBB", "CCC"), WINDOW, CAPTURE, SOURCE, HASH)


def _row(symbol="AAA", value="30", **changes):
    return replace(TurnoverObservation(symbol, WINDOW, END, CAPTURE, SOURCE, HASH,
                                      D(value) if value is not None else None), **changes)


def _evidence(**changes):
    return replace(ActivityEvidence(UNIVERSE, (_row(), _row("BBB", "30"), _row("CCC", "10"))),
                   **changes)


def _features(evidence=None, as_of=CAPTURE):
    return market_activity_features(SUBJECT, evidence or _evidence(), as_of=as_of)


def _flow(kind=FlowKind.INVESTOR_NET_TRADE, group=InvestorGroup.INSTITUTION, **changes):
    return replace(FlowObservation("AAA", WINDOW, END, CAPTURE, "synthetic_classified_feed", HASH,
                                  kind, group, "synthetic nonresident classification", D("12"),
                                  "USD"), **changes)


def test_reported_turnover_competition_rank_preserves_ties_and_boundaries():
    f = _features()
    assert f["activity_turnover_rank"] == 1 and f["activity_turnover_tie_count"] == 2
    assert f["activity_reported_turnover"] == "30"
    assert f["activity_turnover_coverage_count"] == 3
    assert f["activity_turnover_rank_status"] == "OBSERVED_IN_DECLARED_UNIVERSE"
    assert f["activity_rank_scope"] == "DECLARED_UNIVERSE_ONLY"
    assert not f["activity_market_wide_rank_qualified"]
    assert not f["activity_source_qualified"] and not f["activity_strategy_admitted"]
    bottom = replace(SUBJECT, symbol="CCC")
    result = market_activity_features(bottom, _evidence(), as_of=CAPTURE)
    assert result["activity_turnover_rank"] == 3


@pytest.mark.parametrize("case", ["missing", "null", "proxy", "stale", "source", "window",
                                  "same_time_conflict", "latest_null"])
def test_incomplete_or_invalid_cross_section_withholds_all_ranks(case):
    base = _evidence()
    rows = list(base.turnover)
    if case == "missing":
        rows.pop()
    elif case == "null":
        rows[-1] = replace(rows[-1], amount=None)
    elif case == "proxy":
        rows[-1] = replace(rows[-1], basis=AmountBasis.CLOSE_VOLUME_PROXY)
    elif case == "stale":
        rows[-1] = replace(rows[-1], observed_at=END - timedelta(minutes=6))
    elif case == "source":
        rows[-1] = replace(rows[-1], source="other")
    elif case == "window":
        rows[-1] = replace(rows[-1], window=replace(WINDOW, session="extended"))
    elif case == "same_time_conflict":
        rows.append(replace(rows[-1], amount=D("100")))
    else:
        rows.append(replace(rows[-1], amount=None, available_at=CAPTURE + timedelta(seconds=1)))
    f = _features(replace(base, turnover=tuple(rows)), as_of=CAPTURE + timedelta(seconds=2))
    assert f["activity_turnover_rank"] is None
    assert f["activity_turnover_rank_status"] == "INCOMPLETE_OR_INVALID_UNIVERSE"


def test_future_any_row_or_universe_rejected_without_fallback():
    with pytest.raises(ValueError, match="future"):
        _features(as_of=END)
    future = replace(_row(), available_at=CAPTURE + timedelta(seconds=10))
    with pytest.raises(ValueError, match="future"):
        _features(replace(_evidence(), turnover=(*_evidence().turnover, future)))


def test_exact_duplicate_allowed_latest_revision_used_and_hash_changes():
    e = _evidence()
    a = _features(replace(e, turnover=(*e.turnover, e.turnover[0])))
    assert a["activity_turnover_rank"] == 1
    newer = replace(e.turnover[0], amount=D("15"), available_at=CAPTURE + timedelta(seconds=1))
    b = _features(replace(e, turnover=(*e.turnover, newer)), as_of=newer.available_at)
    assert b["activity_turnover_rank"] == 2
    assert a["activity_hash"] != b["activity_hash"]


@pytest.mark.parametrize("value", [True, 3, "3", D("NaN"), D("Infinity"), D("-1")])
def test_bad_turnover_numbers_never_become_missing_or_zero(value):
    with pytest.raises(ValueError):
        _row(amount=value)


@pytest.mark.parametrize("change", [{"currency": "usd"}, {"end": START},
                                    {"start": START.replace(tzinfo=None)}, {"session": "guess"}])
def test_window_validation(change):
    with pytest.raises(ValueError):
        replace(WINDOW, **change)


@pytest.mark.parametrize("change", [{"symbols": ("AAA", "AAA")}, {"symbols": ()},
                                    {"source_hash": "bad"}, {"source": "api_key=private"}])
def test_universe_validation(change):
    with pytest.raises(ValueError):
        replace(UNIVERSE, **change)


@pytest.mark.parametrize("case", ["market", "currency", "symbol", "negative_age"])
def test_subject_and_evidence_scope(case):
    if case == "negative_age":
        with pytest.raises(ValueError):
            replace(_evidence(), max_age=timedelta(0))
        return
    subject = replace(SUBJECT, **{"market": {"market": Market.HONG_KONG},
                      "currency": {"currency": "HKD"}, "symbol": {"symbol": "ZZZ"}}[case])
    with pytest.raises(ValueError):
        market_activity_features(subject, _evidence(), as_of=CAPTURE)


def test_large_orders_do_not_become_institution_or_foreign_buying():
    flow = _flow(FlowKind.ORDER_SIZE_PROXY, InvestorGroup.LARGE_ORDER)
    f = _features(replace(_evidence(), flows=(flow,)))
    assert f["activity_large_order_status"] == "POSITIVE_PROXY_NOT_IDENTITY"
    assert f["activity_institution_status"] == f["activity_foreign_status"] == "MISSING"
    assert not f["activity_institution_identity_confirmed"]


def test_institution_and_foreign_reported_separately_without_overlap_summing():
    institution = _flow()
    foreign = _flow(group=InvestorGroup.FOREIGN, value=D("-3"))
    f = _features(replace(_evidence(), flows=(institution, foreign)))
    assert f["activity_institution_value"] == "12"
    assert f["activity_institution_status"] == "POSITIVE_PROVIDER_REPORTED_NOT_VERIFIED"
    assert f["activity_foreign_value"] == "-3"
    assert f["activity_foreign_status"] == "NEGATIVE_PROVIDER_REPORTED_NOT_VERIFIED"
    assert not f["activity_foreign_identity_confirmed"]
    assert "activity_total_institution_foreign" not in f


def test_holdings_changes_do_not_confirm_current_net_trades_or_freshness():
    quarter = replace(WINDOW, start=START - timedelta(days=90), end=END - timedelta(days=40))
    flow = _flow(kind=FlowKind.HOLDINGS_CHANGE, window=quarter,
                 observed_at=quarter.end, unit="shares")
    f = _features(replace(_evidence(), flows=(flow,)))
    assert f["activity_institution_status"] == "MISSING"
    assert f["activity_institution_holdings_change_status"] == "STALE"
    assert f["activity_institution_holdings_change_value"] is None
    f = _features(replace(_evidence(), flows=(flow,), max_age=timedelta(days=60)))
    assert f["activity_institution_holdings_change_status"] == "POSITIVE_HOLDINGS_NOT_TRADES"


@pytest.mark.parametrize("case", ["missing_latest", "conflicting_latest", "definition",
                                  "source", "stale", "window"])
def test_flow_failures_never_fall_back_or_merge(case):
    flow = _flow()
    rows = [flow]
    expected = "MISSING"
    if case == "missing_latest":
        rows.append(replace(flow, value=None, available_at=CAPTURE + timedelta(seconds=1)))
    elif case == "conflicting_latest":
        rows.append(replace(flow, value=D("-1")))
        expected = "AMBIGUOUS_LATEST"
    elif case in {"definition", "source"}:
        rows.append(replace(flow, **{case: "different"}))
        expected = "AMBIGUOUS_LATEST"
    elif case == "stale":
        rows = [replace(flow, observed_at=END - timedelta(minutes=6))]
        expected = "STALE"
    else:
        rows = [replace(flow, window=replace(WINDOW, currency="HKD"), unit="HKD")]
        expected = "SCOPE_MISMATCH"
    f = _features(replace(_evidence(), flows=tuple(rows)), as_of=CAPTURE + timedelta(seconds=2))
    assert f["activity_institution_status"] == expected
    assert f["activity_institution_value"] is None


def test_new_definition_does_not_silently_replace_an_unreconciled_series():
    flow = _flow()
    newer = replace(flow, definition="other semantics", available_at=CAPTURE + timedelta(seconds=1))
    f = _features(replace(_evidence(), flows=(flow, newer)), as_of=newer.available_at)
    assert f["activity_institution_status"] == "UNRECONCILED_DEFINITIONS"


def test_reported_zero_is_not_missing_and_context_hash_binds_scope_policy_and_source():
    flow = _flow(value=D(0))
    f = _features(replace(_evidence(), flows=(flow,)))
    assert f["activity_institution_status"] == "ZERO_PROVIDER_REPORTED_NOT_VERIFIED"
    assert f["activity_institution_value"] == "0"
    for changed in (
        replace(_evidence(), max_age=timedelta(minutes=6)),
        replace(_evidence(), universe=replace(UNIVERSE, source_hash="b" * 64)),
        replace(_evidence(), turnover=(*_evidence().turnover[:-1], _row("CCC", "11"))),
    ):
        assert _features(changed)["activity_hash"] != _features()["activity_hash"]


def test_activity_record_types_are_not_interchangeable():
    with pytest.raises(ValueError, match="separately typed"):
        replace(_evidence(), turnover=(_flow(),))
    with pytest.raises(ValueError, match="separately typed"):
        replace(_evidence(), flows=(_row(),))


@pytest.mark.parametrize("market,currency", [(Market.HONG_KONG, "HKD"),
                                           (Market.MALAYSIA, "MYR"),
                                           (Market.CHINA_A, "CNY")])
def test_generic_activity_is_market_neutral_but_moomoo_mapping_is_us_only(market, currency):
    window = replace(WINDOW, market=market, currency=currency)
    universe = replace(UNIVERSE, window=window)
    rows = tuple(replace(row, window=window) for row in _evidence().turnover)
    f = market_activity_features(replace(SUBJECT, market=market, currency=currency),
                                ActivityEvidence(universe, rows), as_of=CAPTURE)
    assert f["activity_turnover_rank"] == 1
    with pytest.raises(ValueError):
        moomoo_turnover_observations(_snapshot(), universe, captured_at=CAPTURE)


@pytest.mark.parametrize("change", [{"group": InvestorGroup.LARGE_ORDER}, {"unit": "shares"},
                                    {"definition": ""}, {"value": True},
                                    {"observed_at": CAPTURE}, {"available_at": START}])
def test_bad_flow_semantics_and_clocks(change):
    with pytest.raises(ValueError):
        _flow(**change)


def _snapshot(**changes):
    row = {"code": "US.AAA", "update_time": "2026-12-03 16:00:00", "turnover": 123.45}
    return json.dumps([{**row, **changes}]).encode()


def test_native_snapshot_keeps_actual_amount_and_missing_does_not_impute():
    rows = moomoo_turnover_observations(_snapshot(), UNIVERSE, captured_at=CAPTURE)
    assert rows[0].amount == D("123.45") and rows[0].source_hash != HASH
    assert rows[0].observed_at == END
    missing = moomoo_turnover_observations(_snapshot(turnover=None, last_price=99, volume=20),
                                          UNIVERSE, captured_at=CAPTURE)
    assert missing[0].amount is None


@pytest.mark.parametrize("content", [b'[{"code":"US.AAA","turnover":1,"turnover":2}]',
                                     b'[{"token":"private"}]', b'[]', b'null',
                                     b'[{"turnover":NaN}]', b'\xff'])
def test_export_strict_json_and_credential_boundary(content):
    with pytest.raises((ValueError, UnicodeDecodeError)):
        moomoo_turnover_observations(content, UNIVERSE, captured_at=CAPTURE)


@pytest.mark.parametrize("change", [{"turnover": True}, {"turnover": "123"},
                                    {"code": "HK.AAA"}, {"code": "US.ZZZ"},
                                    {"turnover": -1}, {"update_time": "2026-12-04 16:00:00"}])
def test_export_rejects_bad_numbers_scope_and_future(change):
    with pytest.raises(ValueError):
        moomoo_turnover_observations(_snapshot(**change), UNIVERSE, captured_at=CAPTURE)


@pytest.mark.parametrize("currency", ["HKD", "MYR", "CNY", "EUR"])
def test_us_native_amounts_cannot_be_relabelled_as_another_currency(currency):
    window = replace(WINDOW, currency=currency)
    with pytest.raises(ValueError, match="USD"):
        moomoo_turnover_observations(_snapshot(), replace(UNIVERSE, window=window),
                                     captured_at=CAPTURE)
    with pytest.raises(ValueError, match="USD"):
        _native_flow(window=window)


def test_contradictory_native_currency_rejected_for_both_decoders():
    with pytest.raises(ValueError, match="currency"):
        moomoo_turnover_observations(_snapshot(currency="HKD"), UNIVERSE, captured_at=CAPTURE)
    with pytest.raises(ValueError, match="currency"):
        _native_flow(_flow_bytes(currency="HKD"))


def _flow_bytes(**changes):
    return json.dumps([{"code": "US.AAA", "big_in_flow": 12,
                        "capital_flow_item_time": "2026-12-03 09:30:00",
                        "last_valid_time": "2026-12-03 16:00:00", **changes}]).encode()


def _native_flow(content=None, **changes):
    args = {"symbol": "AAA", "window": WINDOW, "captured_at": CAPTURE,
            "field": "big_in_flow", "period": "intraday", **changes}
    return moomoo_order_flow_observations(content or _flow_bytes(), **args)


def test_native_flow_is_size_proxy_only_and_keeps_negative_values():
    row = _native_flow(_flow_bytes(big_in_flow=-7))[0]
    assert row.value == -7 and row.kind is FlowKind.ORDER_SIZE_PROXY
    assert row.group is InvestorGroup.LARGE_ORDER
    f = _features(replace(_evidence(), flows=(row,)))
    assert f["activity_large_order_status"] == "NEGATIVE_PROXY_NOT_IDENTITY"
    assert f["activity_institution_status"] == "MISSING"


@pytest.mark.parametrize("change", [{"field": "in_flow"}, {"field": "main_in_flow"},
                                    {"period": "unknown"}])
def test_unsupported_size_measure_and_realtime_main_rejected(change):
    with pytest.raises(ValueError):
        _native_flow(**change)


@pytest.mark.parametrize("change", [{"last_valid_time": None}, {"code": "US.BBB"},
                                    {"capital_flow_item_time": "2026-12-03 10:00:00"}])
def test_native_flow_requires_explicit_validity_and_exact_subject_window(change):
    with pytest.raises(ValueError):
        _native_flow(_flow_bytes(**change))


def test_historical_flow_does_not_invent_a_native_completion_clock():
    row = _native_flow(_flow_bytes(main_in_flow=12), field="main_in_flow", period="day")[0]
    assert row.observed_at == START
    f = _features(replace(_evidence(), flows=(row,)))
    assert f["activity_large_order_status"] == "STALE"


@pytest.mark.parametrize("clock", ["2026-11-01 01:30:00", "2026-03-08 02:30:00"])
def test_ambiguous_or_nonexistent_us_native_clocks_rejected(clock):
    with pytest.raises(ValueError, match="ambiguous|nonexistent"):
        moomoo_turnover_observations(_snapshot(update_time=clock), UNIVERSE, captured_at=CAPTURE)


def test_utc_equivalent_window_and_hash_and_decimal_context():
    e = _evidence()
    f = _features(e)
    zone = ZoneInfo("Asia/Kuala_Lumpur")
    other = replace(WINDOW, start=START.astimezone(zone), end=END.astimezone(zone))
    equivalent = replace(e, universe=replace(UNIVERSE, window=other,
                         available_at=CAPTURE.astimezone(zone)),
                         turnover=tuple(replace(row, window=other,
                             observed_at=END.astimezone(zone),
                             available_at=CAPTURE.astimezone(zone))
                                        for row in e.turnover))
    with localcontext() as context:
        context.prec = 2
        assert _features(equivalent, as_of=CAPTURE.astimezone(zone)) == f


def test_korean_attachment_reuses_watch_and_keeps_default_bytes_and_unresolved_gates():
    bars = tuple(Bar(SUBJECT, END - timedelta(days=130-i), CAPTURE,
                     D(20), D(32), D(19), D(30), D(100), source="synthetic")
                 for i in range(131))
    policy = PullbackMarketPolicy(Market.US, "USD")
    default = observe_korean_pullback(SUBJECT, bars, as_of=CAPTURE, policy=policy)
    explicit_none = observe_korean_pullback(SUBJECT, bars, as_of=CAPTURE,
                                           policy=policy, activity=None)
    # Captured from the unchanged baseline observer source da5800bb40961054.
    payload = json.dumps(asdict(default), sort_keys=True, separators=(",", ":"),
                         default=lambda value: value.isoformat(), allow_nan=False).encode()
    assert len(payload) == 4548
    assert sha256(payload).hexdigest() == (
        "471e625bad8c7eda91b42fb386783b8c388423b5d43da959b12bcc5af79dcd69")
    assert asdict(explicit_none) == asdict(default)
    observed = observe_korean_pullback(SUBJECT, bars, as_of=CAPTURE, policy=policy,
                                      activity=_evidence())
    assert default.model_version == "korean-pullback-observations-v0.1"
    assert default.features["pullback_turnover_rank_status"] == "NOT_EVALUATED"
    assert observed.action is SignalAction.WATCH and observed.strength == 0
    assert observed.model_version == "korean-pullback-observations-v0.2-activity"
    assert observed.features["activity_turnover_rank"] == 1
    assert observed.features["pullback_foreign_flow_status"] == "MISSING"
    assert not observed.features["pullback_strategy_admitted"]
    assert observed.features["pullback_entry_status"] == "NOT_EVALUATED"
    assert "institutional_flow_source_and_availability" in observed.invalidations
    assert (default.features["pullback_observation_hash"]
            != observed.features["pullback_observation_hash"])
    with pytest.raises(ValueError, match="date mismatch"):
        observe_korean_pullback(SUBJECT, bars[:-1], as_of=CAPTURE, policy=policy,
                                activity=_evidence())
