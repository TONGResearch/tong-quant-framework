"""Compare explicit decimal closes with legacy MACD; read-only and research-only."""

import argparse
import json
import re
import stat
from collections.abc import Sequence
from decimal import Decimal
from pathlib import Path

from tong_quant.research.technical.indicators import TechnicalParameters
from tong_quant.research.technical.macd_reference import MAX_CLOSES, macd_reference_audit

MAX_BYTES = 512000
_PRICE = re.compile(r"[+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate input key")
        result[key] = value
    return result


def _constant(value: str) -> object:
    raise ValueError("nonfinite JSON constant")


def inspect(path: Path | None) -> dict[str, object]:
    if path is None:
        closes = tuple(Decimal(f"100.{index:03d}") for index in range(400))
        parameters = TechnicalParameters()
    else:
        if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):
            raise ValueError("explicit regular input required")
        with path.open("rb") as handle:
            raw = handle.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("reference input exceeds bound")
        document = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                              parse_constant=_constant)
        if (type(document) is not dict or not {"closes"} <= document.keys()
                or not document.keys() <= {"closes", "fast", "slow", "signal"}):
            raise ValueError("unsupported reference input schema")
        values = document["closes"]
        if type(values) is not list or len(values) > MAX_CLOSES:
            raise ValueError("bounded decimal strings required")
        for value in values:
            if (type(value) is not str or len(value) > 128
                    or _PRICE.fullmatch(value) is None):
                raise ValueError("closes require ASCII decimal strings")
        closes = tuple(Decimal(value) for value in values)
        parameters = TechnicalParameters(macd_fast=document.get("fast", 12),
            macd_slow=document.get("slow", 26), macd_signal=document.get("signal", 9))
    return {**macd_reference_audit(closes, parameters), "synthetic": path is None,
            "supplied_input_used": path is not None}


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--demo", action="store_true")
    choice.add_argument("--input", type=Path)
    args = parser.parse_args(argv)
    try:
        result = inspect(args.input)
    except (OSError, ValueError, TypeError, OverflowError, RecursionError, ArithmeticError):
        parser.exit(2, "MACD comparison rejected input; "
                      "check bounds, periods and decimal strings.\n")
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
