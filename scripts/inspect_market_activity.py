"""Inspect explicit US/USD exports or a labelled offline demo; never trade or capture."""

import argparse
import json
import stat
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path

from tong_quant.data.market_activity import (
    ActivityEvidence,
    ActivityUniverse,
    ActivityWindow,
    market_activity_features,
)
from tong_quant.data.providers.moomoo_activity import (
    MAX_BYTES,
    SOURCE,
    moomoo_order_flow_observations,
    moomoo_turnover_observations,
)
from tong_quant.domain.enums import Market
from tong_quant.domain.models import Instrument, require_timezone


def _read(path: Path) -> bytes:
    if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("explicit regular export file required")
    with path.open("rb") as handle:
        content = handle.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError("activity export exceeds bound")
    return content


def _time(value: str) -> datetime:
    result = datetime.fromisoformat(value)
    require_timezone(result, "explicit activity clock")
    return result


def inspect(args: argparse.Namespace) -> dict[str, object]:
    symbols: tuple[str, ...]
    flow: bytes | None
    if args.demo:
        symbols, symbol = ("AAA", "BBB", "CCC"), "AAA"
        start = datetime(2026, 12, 3, 14, 30, tzinfo=UTC)
        end = datetime(2026, 12, 3, 21, tzinfo=UTC)
        captured = cutoff = end + timedelta(seconds=1)
        session, age = "regular", 300
        snapshot = json.dumps([{"code": f"US.{code}", "turnover": amount,
                                "update_time": "2026-12-03 16:00:00"}
                               for code, amount in zip(symbols, (300, 200, 100), strict=True)]
                              ).encode()
        flow = json.dumps([{"big_in_flow": 12,
                            "capital_flow_item_time": "2026-12-03 09:30:00",
                            "last_valid_time": "2026-12-03 16:00:00"}]).encode()
        field, period = "big_in_flow", "intraday"
    else:
        symbols, symbol = tuple(args.symbols), args.symbol
        start, end = _time(args.window_start), _time(args.window_end)
        captured, cutoff = _time(args.captured_at), _time(args.as_of)
        session, age = args.session or "regular", args.max_age_seconds or 300
        snapshot = _read(args.snapshot)
        flow = _read(args.order_flow) if args.order_flow is not None else None
        field, period = args.flow_field, args.flow_period
    window = ActivityWindow(Market.US, "USD", start, end, session)
    # This hashes the caller's declared list, not an authenticated market universe.
    list_hash = sha256(json.dumps(symbols, separators=(",", ":")).encode()).hexdigest()
    universe = ActivityUniverse(symbols, window, captured, SOURCE, list_hash)
    turnover = moomoo_turnover_observations(snapshot, universe, captured_at=captured)
    flows = (moomoo_order_flow_observations(flow, symbol=symbol, window=window,
             captured_at=captured, field=field, period=period) if flow is not None else ())
    evidence = ActivityEvidence(universe, turnover, flows, timedelta(seconds=age))
    features = market_activity_features(Instrument(symbol, Market.US, symbol, currency="USD"),
                                        evidence, as_of=cutoff)
    return {"kind": "market_activity_inspection", "status": "OBSERVATION_ONLY",
            "synthetic": args.demo, "supplied_export_used": not args.demo,
            "real_market_data_verified": False,
            "subject": symbol, "market": "us", "currency": "USD", "session": session,
            "window_start": start.astimezone(UTC).isoformat(),
            "window_end": end.astimezone(UTC).isoformat(),
            "captured_at": captured.astimezone(UTC).isoformat(),
            "as_of": cutoff.astimezone(UTC).isoformat(), "max_age_seconds": age,
            "features": features, "execution_authorized": False}


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--symbols", nargs="+")
    parser.add_argument("--symbol")
    for field in ("window-start", "window-end", "captured-at", "as-of"):
        parser.add_argument("--" + field)
    parser.add_argument("--session", choices=("regular", "extended", "all"))
    parser.add_argument("--max-age-seconds", type=int)
    parser.add_argument("--order-flow", type=Path)
    parser.add_argument("--flow-field", choices=("big_in_flow", "super_in_flow", "main_in_flow"))
    parser.add_argument("--flow-period", choices=("intraday", "day", "week", "month"))
    args = parser.parse_args(argv)
    values = vars(args)
    required = ("snapshot", "symbols", "symbol", "window_start", "window_end",
                "captured_at", "as_of")
    if args.demo:
        if any(value is not None for name, value in values.items() if name != "demo"):
            parser.error("--demo cannot be mixed with supplied-export options")
    else:
        if any(values[name] is None for name in required):
            parser.error("inspection requires explicit export, universe, subject and all clocks")
        if ((args.order_flow is not None) != (args.flow_field is not None)
                or (args.order_flow is not None) != (args.flow_period is not None)):
            parser.error("order-flow file, field and period must be provided together")
        if args.max_age_seconds is not None and args.max_age_seconds <= 0:
            parser.error("freshness age must be positive")
    try:
        result = inspect(args)
    except (OSError, ValueError, TypeError, OverflowError, RecursionError):
        parser.exit(2, "Activity inspection rejected input; check scope, clocks and fields.\n")
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
