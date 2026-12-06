"""Bounded supplied 13F tables: reported share changes, never current net buying."""

import re
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime, timedelta
from hashlib import sha256
from xml.etree import ElementTree as ET

from tong_quant.core.security import reject_sensitive_structure
from tong_quant.domain.models import require_timezone

VERSION = "sec-13f-holdings-observations-v0.1"
MAX_BYTES = 4 * 1024 * 1024
MAX_ROWS = 20000
NAMESPACE = "http://www.sec.gov/edgar/document/thirteenf/informationtable"


@dataclass(frozen=True, slots=True)
class SEC13FDeclaration:
    """Caller declarations, not an authenticated cover page or revision history."""

    manager_cik: str
    accession: str
    report_period: date
    accepted_at: datetime
    captured_at: datetime
    form: str = "13F-HR"

    def __post_init__(self) -> None:
        if (type(self.manager_cik) is not str
                or re.fullmatch(r"[0-9]{10}", self.manager_cik) is None
                or int(self.manager_cik) == 0
                or type(self.accession) is not str
                or re.fullmatch(r"[0-9]{10}-[0-9]{2}-[0-9]{6}", self.accession) is None):
            raise ValueError("explicit manager CIK and accession required")
        if (type(self.report_period) is not date
                or (self.report_period.month, self.report_period.day)
                not in {(3, 31), (6, 30), (9, 30), (12, 31)} or self.form != "13F-HR"):
            raise ValueError("only declared original quarterly 13F-HR tables are supported")
        require_timezone(self.accepted_at, "13F acceptance")
        require_timezone(self.captured_at, "13F capture")
        if (self.accepted_at.astimezone(UTC).date() <= self.report_period
                or self.accepted_at.astimezone(UTC) > self.captured_at.astimezone(UTC)):
            raise ValueError("13F report/acceptance/capture chronology mismatch")


@dataclass(frozen=True, slots=True)
class SEC13FHolding:
    cusip: str
    title_of_class: str
    shares: int
    amount_type: str
    put_call: str
    discretion: str
    other_manager: str


def _field(element: ET.Element, name: str, ns: str, *, optional: bool = False) -> str:
    found = element.findall(ns + name)
    if optional and not found:
        return ""
    if len(found) != 1 or len(found[0]) or not (found[0].text or "").strip():
        raise ValueError("missing, nested or repeated 13F field")
    value = (found[0].text or "").strip()
    if len(value) > 256:
        raise ValueError("oversize 13F field")
    return value


def _holdings(content: bytes) -> tuple[SEC13FHolding, ...]:
    if type(content) is not bytes or not 0 < len(content) <= MAX_BYTES:
        raise ValueError("bounded UTF8 13F information table required")
    text = content.decode("utf-8")
    if "\x00" in text or "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise ValueError("XML declarations/entities are not supported")
    reject_sensitive_structure(text, path="13f_table")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as error:
        raise ValueError("invalid 13F XML") from error
    if root.tag not in {"informationTable", "{" + NAMESPACE + "}informationTable"}:
        raise ValueError("unsupported 13F information-table namespace/root")
    ns = "{" + NAMESPACE + "}" if root.tag.startswith("{") else ""
    if not 0 < len(root) <= MAX_ROWS or any(row.tag != ns + "infoTable" for row in root):
        raise ValueError("bounded direct 13F rows required")
    result = []
    for row in root:
        # Misplaced or wrong-namespace optional fields must not become absent fields.
        leaves = {ns + name for name in ("nameOfIssuer", "titleOfClass", "cusip", "figi",
                  "value", "putCall", "investmentDiscretion", "otherManager")}
        containers = {
            ns + "shrsOrPrnAmt": {ns + "sshPrnamt", ns + "sshPrnamtType"},
            ns + "votingAuthority": {ns + "Sole", ns + "Shared", ns + "None"},
        }
        for child in row:
            if child.tag in leaves:
                if len(child):
                    raise ValueError("13F leaf field contains nested content")
            elif child.tag in containers:
                if any(item.tag not in containers[child.tag] or len(item) for item in child):
                    raise ValueError("unsupported nested 13F field or namespace")
            else:
                raise ValueError("unsupported 13F row field or namespace")
        cusip = _field(row, "cusip", ns)
        amounts = row.findall(ns + "shrsOrPrnAmt")
        if re.fullmatch(r"[A-Z0-9*@#]{9}", cusip) is None or len(amounts) != 1:
            raise ValueError("invalid 13F identifier/amount structure")
        shares = _field(amounts[0], "sshPrnamt", ns)
        amount_type = _field(amounts[0], "sshPrnamtType", ns)
        put_call = _field(row, "putCall", ns, optional=True)
        discretion = _field(row, "investmentDiscretion", ns)
        if (re.fullmatch(r"[0-9]{1,24}", shares) is None
                or amount_type not in {"SH", "PRN"} or put_call not in {"", "Put", "Call"}
                or discretion not in {"SOLE", "DFND", "OTR"}):
            raise ValueError("unsupported 13F amount or holding classification")
        result.append(SEC13FHolding(cusip, _field(row, "titleOfClass", ns), int(shares),
            amount_type, put_call, discretion, _field(row, "otherManager", ns, optional=True)))
    return tuple(result)


def _selection(rows: tuple[SEC13FHolding, ...], cusip: str, title: str
               ) -> tuple[str, int | None]:
    matched = tuple(row for row in rows if row.cusip == cusip and row.title_of_class == title)
    common = tuple(row for row in matched if row.amount_type == "SH" and not row.put_call)
    if not common:
        return ("EXCLUDED_OPTION_OR_PRINCIPAL" if matched else "NOT_DISCLOSED_NOT_ZERO", None)
    if len(common) != 1:
        return "AMBIGUOUS_MULTIPLE_ROWS", None
    row = common[0]
    if row.discretion != "SOLE" or row.other_manager not in {"", "0"}:
        return "SHARED_OR_OTHER_MANAGER_UNSUPPORTED", None
    return "REPORTED_SINGLE_ROW_UNQUALIFIED", row.shares


def compare_sec13f_holdings(
    previous: bytes, current: bytes, *, previous_declaration: SEC13FDeclaration,
    current_declaration: SEC13FDeclaration, cusip: str, title_of_class: str,
    as_of: datetime, max_report_age: timedelta,
) -> dict[str, object]:
    """Compare two explicitly chosen filings for one manager/security/class, without summing."""
    require_timezone(as_of, "13F cutoff")
    cutoff = as_of.astimezone(UTC)
    for declaration in (previous_declaration, current_declaration):
        declaration.__post_init__()
        if declaration.captured_at.astimezone(UTC) > cutoff:
            raise ValueError("13F capture is not available at cutoff")
    if (previous_declaration.manager_cik != current_declaration.manager_cik
            or previous_declaration.report_period >= current_declaration.report_period
            or previous_declaration.accession == current_declaration.accession):
        raise ValueError("distinct ordered periods for the same declared manager required")
    if (type(cusip) is not str or re.fullmatch(r"[A-Z0-9*@#]{9}", cusip) is None
            or type(title_of_class) is not str or not title_of_class.strip()
            or len(title_of_class) > 256 or type(max_report_age) is not timedelta
            or max_report_age <= timedelta(0)):
        raise ValueError("explicit security class and positive report-age policy required")
    reject_sensitive_structure(title_of_class, path="13f_class")
    before = _selection(_holdings(previous), cusip, title_of_class)
    after = _selection(_holdings(current), cusip, title_of_class)
    age = cutoff - datetime.combine(current_declaration.report_period, datetime.min.time(), UTC)
    status = "OBSERVED_CHANGE_NOT_TRADES_UNQUALIFIED"
    change = None
    if before[1] is None or after[1] is None:
        status = "INCOMPLETE_OR_UNSUPPORTED_HOLDINGS"
    elif age > max_report_age:
        status = "STALE_REPORT_PERIOD"
    else:
        change = after[1] - before[1]
    return {
        "version": VERSION, "status": status, "cusip": cusip,
        "title_of_class": title_of_class, "as_of": cutoff.isoformat(),
        "max_report_age_seconds": max_report_age.total_seconds(),
        "previous_declaration": asdict(previous_declaration),
        "current_declaration": asdict(current_declaration),
        "previous_source_hash": sha256(previous).hexdigest(),
        "current_source_hash": sha256(current).hexdigest(),
        "previous_status": before[0], "current_status": after[0],
        "previous_reported_shares": before[1], "current_reported_shares": after[1],
        "reported_share_change": change, "unit": "shares",
        "institution_net_trade_status": "NOT_AVAILABLE_FROM_13F",
        "foreign_net_trade_status": "NOT_AVAILABLE_FROM_13F",
        "source_qualified": False, "metadata_authenticated": False,
        "latest_revision_verified": False, "security_mapping_verified": False,
        "corporate_action_adjusted": False, "market_wide_coverage_verified": False,
        "strategy_admitted": False, "execution_authorized": False,
    }
