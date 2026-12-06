"""Inspect supplied SEC 13F XML tables or an offline demo, without network or writes."""

import argparse
import json
import os
import stat
from collections.abc import Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from tong_quant.data.providers.sec_13f_activity import (
    MAX_BYTES,
    SEC13FDeclaration,
    compare_sec13f_holdings,
)


def _read(path: Path, limit: int = MAX_BYTES) -> bytes:
    def signature(info: os.stat_result) -> tuple[int, ...]:
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("explicit regular input file required")
        return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
                info.st_mtime_ns, info.st_ctime_ns)

    initial = signature(path.lstat())
    flags = (os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
             | getattr(os, "O_NONBLOCK", 0))
    descriptor = os.open(path, flags)
    try:
        opened = signature(os.fstat(descriptor))
        if initial != opened or signature(path.lstat()) != opened:
            raise ValueError("input changed before reading")
        content = bytearray()
        while len(content) <= limit:
            part = os.read(descriptor, min(65536, limit + 1 - len(content)))
            if not part:
                break
            content.extend(part)
        if signature(os.fstat(descriptor)) != opened or signature(path.lstat()) != opened:
            raise ValueError("input changed while reading")
    finally:
        os.close(descriptor)
    if not 0 < len(content) <= limit:
        raise ValueError("input file outside size bound")
    return bytes(content)


def _pairs(items: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate declaration field")
        result[key] = value
    return result


def _constant(value: str) -> None:
    raise ValueError("nonfinite declaration number")


def _declaration(value: object) -> SEC13FDeclaration:
    keys = {"manager_cik", "accession", "report_period", "accepted_at", "captured_at", "form"}
    if (not isinstance(value, dict) or set(value) != keys
            or any(type(field) is not str for field in value.values())):
        raise ValueError("complete explicit filing declaration required")
    return SEC13FDeclaration(value["manager_cik"], value["accession"],
        date.fromisoformat(value["report_period"]), datetime.fromisoformat(value["accepted_at"]),
        datetime.fromisoformat(value["captured_at"]), value["form"])


def _demo_table(shares: int) -> bytes:
    return ("<informationTable><infoTable><cusip>000000AA1</cusip>"
            "<titleOfClass>COM</titleOfClass><shrsOrPrnAmt>"
            f"<sshPrnamt>{shares}</sshPrnamt><sshPrnamtType>SH</sshPrnamtType>"
            "</shrsOrPrnAmt><investmentDiscretion>SOLE</investmentDiscretion>"
            "</infoTable></informationTable>").encode()


def inspect(args: argparse.Namespace) -> dict[str, object]:
    if args.demo:
        cutoff = datetime(2026, 11, 17, tzinfo=UTC)
        old = SEC13FDeclaration("0000000001", "0000000001-26-000001", date(2026, 6, 30),
            datetime(2026, 8, 14, tzinfo=UTC), datetime(2026, 8, 15, tzinfo=UTC))
        new = SEC13FDeclaration("0000000001", "0000000001-26-000002", date(2026, 9, 30),
            datetime(2026, 11, 16, tzinfo=UTC), cutoff)
        previous, current = _demo_table(400), _demo_table(450)
        cusip, title, days = "000000AA1", "COM", 120
    else:
        metadata = json.loads(_read(args.declarations, 65536).decode("utf-8"),
                              object_pairs_hook=_pairs, parse_constant=_constant)
        if not isinstance(metadata, dict) or set(metadata) != {
            "previous", "current", "cusip", "title_of_class", "as_of", "max_report_age_days"
        }:
            raise ValueError("explicit bounded comparison declarations required")
        old, new = _declaration(metadata["previous"]), _declaration(metadata["current"])
        if type(metadata["as_of"]) is not str:
            raise ValueError("explicit cutoff required")
        cutoff = datetime.fromisoformat(metadata["as_of"])
        cusip, title, days = (metadata["cusip"], metadata["title_of_class"],
                              metadata["max_report_age_days"])
        if type(days) is not int or not 0 < days <= 3650:
            raise ValueError("explicit positive bounded age policy required")
        previous, current = _read(args.previous_table), _read(args.current_table)
    comparison = compare_sec13f_holdings(previous, current, previous_declaration=old,
        current_declaration=new, cusip=cusip, title_of_class=title, as_of=cutoff,
        max_report_age=timedelta(days=days))
    return {"kind": "sec13f_holdings_inspection", "status": "OBSERVATION_ONLY",
            "synthetic": args.demo, "supplied_tables_used": not args.demo,
            "real_market_data_verified": False, "comparison": comparison,
            "execution_authorized": False}


def _json_value(value: object) -> str:
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    raise TypeError("unsupported inspection output")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--demo", action="store_true")
    for name in ("previous-table", "current-table", "declarations"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args(argv)
    supplied = (args.previous_table, args.current_table, args.declarations)
    if (args.demo and any(path is not None for path in supplied)
            or not args.demo and any(path is None for path in supplied)):
        parser.error("use --demo alone or explicitly supply both tables and declarations")
    try:
        result = inspect(args)
        output = json.dumps(result, default=_json_value, sort_keys=True, indent=2, allow_nan=False)
    except (OSError, ValueError, TypeError, OverflowError, RecursionError):
        parser.exit(2, "13F inspection rejected input; check scope, declarations and clocks.\n")
    print(output)


if __name__ == "__main__":
    main()
