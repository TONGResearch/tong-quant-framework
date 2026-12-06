from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import localcontext
from hashlib import sha256

import pytest

from tong_quant.data.providers.sec_13f_activity import (
    MAX_BYTES,
    NAMESPACE,
    SEC13FDeclaration,
    compare_sec13f_holdings,
)

NOW = datetime(2026, 11, 17, tzinfo=UTC)
OLD = SEC13FDeclaration("0000000001", "0000000001-26-000001", date(2026, 6, 30),
    datetime(2026, 8, 14, tzinfo=UTC), datetime(2026, 8, 15, tzinfo=UTC))
NEW = SEC13FDeclaration("0000000001", "0000000001-26-000002", date(2026, 9, 30),
    datetime(2026, 11, 16, tzinfo=UTC), NOW)


def _row(shares="450", *, cusip="000000AA1", title="COM", kind="SH", option="",
         discretion="SOLE", manager=""):
    return (f"<infoTable><cusip>{cusip}</cusip><titleOfClass>{title}</titleOfClass>"
            f"<shrsOrPrnAmt><sshPrnamt>{shares}</sshPrnamt>"
            f"<sshPrnamtType>{kind}</sshPrnamtType></shrsOrPrnAmt>"
            + (f"<putCall>{option}</putCall>" if option else "")
            + f"<investmentDiscretion>{discretion}</investmentDiscretion>"
            + (f"<otherManager>{manager}</otherManager>" if manager else "")
            + "</infoTable>")


def _table(*rows, ns=False):
    namespace = f' xmlns="{NAMESPACE}"' if ns else ""
    return (f"<informationTable{namespace}>" + "".join(rows or (_row(),))
            + "</informationTable>").encode()


def _compare(previous=None, current=None, **kwargs):
    defaults = dict(previous_declaration=OLD, current_declaration=NEW,
                    cusip="000000AA1", title_of_class="COM", as_of=NOW,
                    max_report_age=timedelta(days=120))
    return compare_sec13f_holdings(_table(_row("400")) if previous is None else previous,
                                  _table() if current is None else current,
                                  **(defaults | kwargs))


@pytest.mark.parametrize("ns", [True, False])
@pytest.mark.parametrize("shares,expected", [("450", 50), ("350", -50), ("400", 0), ("0", -400)])
def test_exact_selected_share_change_is_not_institution_or_foreign_trading(ns, shares, expected):
    original, latest = _table(_row("400"), ns=ns), _table(_row(shares), ns=ns)
    result = _compare(original, latest)
    assert result["reported_share_change"] == expected
    assert result["current_source_hash"] == sha256(latest).hexdigest()
    assert result["previous_source_hash"] == sha256(original).hexdigest()
    assert result["unit"] == "shares"
    assert result["institution_net_trade_status"] == "NOT_AVAILABLE_FROM_13F"
    assert result["foreign_net_trade_status"] == "NOT_AVAILABLE_FROM_13F"
    assert all(result[field] is False for field in (
        "source_qualified", "metadata_authenticated", "latest_revision_verified",
        "security_mapping_verified", "corporate_action_adjusted", "market_wide_coverage_verified",
        "strategy_admitted", "execution_authorized"))


def test_integer_share_arithmetic_does_not_inherit_decimal_context():
    with localcontext() as context:
        context.prec = 2
        result = _compare(_table(_row("999999999999999999999999")), _table(_row("1")))
    assert result["reported_share_change"] == -999999999999999999999998


@pytest.mark.parametrize("side", ["previous", "current"])
def test_missing_position_is_not_imputed_as_zero_or_new_entry_exit(side):
    result = _compare(**{side: _table(_row(cusip="000000BB2"))})
    assert result["reported_share_change"] is None
    assert result[side + "_status"] == "NOT_DISCLOSED_NOT_ZERO"


@pytest.mark.parametrize("row,status", [
    (_row(option="Put"), "EXCLUDED_OPTION_OR_PRINCIPAL"),
    (_row(option="Call"), "EXCLUDED_OPTION_OR_PRINCIPAL"),
    (_row(kind="PRN"), "EXCLUDED_OPTION_OR_PRINCIPAL"),
    (_row(discretion="DFND"), "SHARED_OR_OTHER_MANAGER_UNSUPPORTED"),
    (_row(discretion="OTR"), "SHARED_OR_OTHER_MANAGER_UNSUPPORTED"),
    (_row(manager="1"), "SHARED_OR_OTHER_MANAGER_UNSUPPORTED"),
    (_row() + _row(), "AMBIGUOUS_MULTIPLE_ROWS"),
    (_row(title="CL A"), "NOT_DISCLOSED_NOT_ZERO"),
])
def test_unsupported_or_duplicate_rows_withhold_instead_of_aggregating(row, status):
    result = _compare(current=_table(row))
    assert result["reported_share_change"] is None and result["current_status"] == status


def test_options_do_not_inflate_one_distinct_common_share_row():
    result = _compare(current=_table(_row(), _row(option="Call", shares="9999")))
    assert result["reported_share_change"] == 50


def test_fresh_download_does_not_refresh_old_reporting_period():
    result = _compare(as_of=NOW + timedelta(days=100),
                      current_declaration=replace(NEW, captured_at=NOW + timedelta(days=100)))
    assert result["status"] == "STALE_REPORT_PERIOD"
    assert result["reported_share_change"] is None
    assert result["current_reported_shares"] == 450


@pytest.mark.parametrize("changes", [
    {"manager_cik": "1"}, {"accession": "bad"}, {"form": "13F-HR/A"},
    {"report_period": date(2026, 9, 29)}, {"report_period": NOW},
    {"accepted_at": datetime(2026, 11, 16)},
    {"captured_at": datetime(2026, 11, 17)},
    {"accepted_at": NOW + timedelta(seconds=1)},
    {"accepted_at": datetime(2026, 9, 30, tzinfo=UTC)},
])
def test_bad_or_amendment_declarations_are_rejected(changes):
    with pytest.raises(ValueError):
        replace(NEW, **changes)


@pytest.mark.parametrize("changes", [
    {"current_declaration": replace(NEW, manager_cik="0000000002")},
    {"current_declaration": replace(NEW, accession=OLD.accession)},
    {"previous_declaration": replace(OLD, report_period=NEW.report_period,
                                     accepted_at=NEW.accepted_at, captured_at=NOW)},
    {"current_declaration": replace(NEW, captured_at=NOW + timedelta(seconds=1))},
    {"as_of": NOW.replace(tzinfo=None)}, {"max_report_age": timedelta(0)},
    {"cusip": "AAA"}, {"title_of_class": ""},
])
def test_pair_scope_cutoff_and_policy_fail_closed(changes):
    with pytest.raises(ValueError):
        _compare(**changes)


@pytest.mark.parametrize("content", [
    b"", b"x" * (MAX_BYTES + 1), b"\xff", b"<informationTable>",
    b"<!DOCTYPE x [<!ENTITY z 'x'>]><informationTable/>",
    b'<informationTable xmlns="https://example.invalid"/>',
    b"<informationTable/>", b"<informationTable><wrapper/></informationTable>",
    _table(_row(shares="-1")), _table(_row(shares="1.5")), _table(_row(shares="NaN")),
    _table(_row(shares="1" * 25)), _table(_row(kind="USD")), _table(_row(option="UP")),
    _table(_row().replace("<cusip>", "<cusip>000000AA1</cusip><cusip>")),
    _table(_row().replace("<sshPrnamt>450", "<sshPrnamt><nested/>450")),
    _table(_row().replace("COM", "password=never-print-this")),
])
def test_malformed_oversize_and_sensitive_xml_is_rejected(content):
    with pytest.raises((ValueError, UnicodeError)):
        _compare(current=content)


@pytest.mark.parametrize("field,value", [("putCall", "Call"), ("otherManager", "1")])
@pytest.mark.parametrize("shape", ["namespace", "nested", "container_namespace"])
def test_misplaced_optional_classification_never_becomes_an_absent_field(field, value, shape):
    if shape == "namespace":
        extra = f'<{field} xmlns="urn:unexpected">{value}</{field}>'
    elif shape == "nested":
        extra = f"<value><{field}>{value}</{field}></value>"
    else:
        extra = (f'<votingAuthority><{field} xmlns="urn:unexpected">{value}</{field}>'
                 '</votingAuthority>')
    table = _table(_row().replace("</infoTable>", extra + "</infoTable>"))
    with pytest.raises(ValueError):
        _compare(current=table)
