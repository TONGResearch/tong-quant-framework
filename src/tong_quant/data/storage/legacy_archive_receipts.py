"""Read-only byte/content consistency checks, never receipt-origin authentication."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import cast

from tong_quant.core.exceptions import DatabaseIntegrityError
from tong_quant.core.security import reject_sensitive_structure
from tong_quant.data.storage.engineering import (
    DatabaseIntegrityReport,
    DatabaseTableCount,
    LegacyDatabaseArchiveManifest,
    SQLiteIntegrityService,
    _archive_utc,
    _file_sha256,
    _integrity_report,
    _logical_dump_hash,
    _require_legacy_archive_source,
    _safe_operation_paths,
    database_integrity_json,
    database_legacy_archive_json,
)
from tong_quant.version import DATABASE_LEGACY_RECEIPT_VERSION

MAX_RECEIPT_BYTES = 256_000


@dataclass(frozen=True, slots=True)
class LegacyArchiveReceiptVerification:
    archive_path: Path
    receipt_path: Path
    verified_at: datetime
    archive_id: str
    receipt_sha256: str
    archive_sha256: str
    archive_size_bytes: int
    archive_content_hash: str
    archive_audit: DatabaseIntegrityReport
    model_version: str = DATABASE_LEGACY_RECEIPT_VERSION


def verify_legacy_archive_receipt(
    *, archive_path: Path, receipt_path: Path,
    integrity_service: SQLiteIntegrityService | None = None,
    clock: Callable[[], datetime] | None = None,
) -> LegacyArchiveReceiptVerification:
    """Inspect only explicit existing files; embedded historical paths are never opened."""
    archive, receipt = _safe_operation_paths(archive_path, receipt_path)
    if (not archive.is_file() or not receipt.is_file()
            or archive.samefile(receipt)):
        raise DatabaseIntegrityError("legacy archive verification requires distinct existing files")
    original_receipt = _read_receipt(receipt)
    manifest = _load_manifest(original_receipt)
    original_archive = _file_sha256(archive)
    size = archive.stat().st_size
    if original_archive != manifest.archive_sha256 or size != manifest.archive_size_bytes:
        raise DatabaseIntegrityError("legacy archive bytes do not match receipt")
    _require_standalone_archive(archive)
    audit = (integrity_service or SQLiteIntegrityService()).audit(archive)
    _require_legacy_archive_source(audit)
    content_hash = _logical_dump_hash(archive)
    if (audit.audit_hash != manifest.copy_audit.audit_hash
            or audit.table_counts != manifest.copy_audit.table_counts
            or content_hash != manifest.archive_content_hash):
        raise DatabaseIntegrityError("legacy archive content does not match receipt")
    if (_file_sha256(archive) != original_archive or archive.stat().st_size != size
            or _read_receipt(receipt) != original_receipt):
        raise DatabaseIntegrityError("legacy archive or receipt changed during verification")
    _require_standalone_archive(archive)
    verified_at = _archive_utc(clock() if clock is not None else datetime.now(UTC))
    if verified_at < max(_archive_utc(manifest.completed_at), _archive_utc(audit.checked_at)):
        raise DatabaseIntegrityError("legacy archive verification clock precedes evidence")
    return LegacyArchiveReceiptVerification(
        archive, receipt, verified_at, manifest.archive_id, sha256(original_receipt).hexdigest(),
        original_archive, size, content_hash, audit,
    )


def legacy_archive_verification_json(
    report: LegacyArchiveReceiptVerification,
) -> dict[str, object]:
    return {
        "model_version": report.model_version,
        "archive_path": str(report.archive_path),
        "receipt_path": str(report.receipt_path),
        "verified_at": report.verified_at.isoformat(),
        "archive_id": report.archive_id,
        "receipt_sha256": report.receipt_sha256,
        "archive_sha256": report.archive_sha256,
        "archive_size_bytes": report.archive_size_bytes,
        "archive_content_hash": report.archive_content_hash,
        "archive_audit": database_integrity_json(report.archive_audit),
        "receipt_bytes_verified": True,
        "archive_content_verified": True,
        "receipt_origin_authenticated": False,
        "original_source_verified": False,
        "recovery_run_complete": False,
        "source_pit_or_execution_approved": False,
    }


def _read_receipt(path: Path) -> bytes:
    with path.open("rb") as stream:
        raw = stream.read(MAX_RECEIPT_BYTES + 1)
    if not raw or len(raw) > MAX_RECEIPT_BYTES:
        raise DatabaseIntegrityError("legacy archive receipt size is unsupported")
    return raw


def _require_standalone_archive(path: Path) -> None:
    # SQLite header offsets 18/19: rollback=1, WAL=2; mode=ro alone can create WAL/SHM.
    with path.open("rb") as stream:
        header = stream.read(20)
    if (len(header) != 20 or header[:16] != b"SQLite format 3\x00"
            or header[18:20] != b"\x01\x01" or any(
                sidecar.exists() or sidecar.is_symlink()
                for sidecar in (Path(str(path) + suffix)
                                for suffix in ("-wal", "-shm", "-journal"))
            )):
        raise DatabaseIntegrityError("legacy archive must be standalone rollback-journal bytes")


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict) or any(type(key) is not str for key in value):
        raise ValueError("object required")
    return cast(dict[str, object], value)


def _text(value: object) -> str:
    if type(value) is not str or not value or "\x00" in value:
        raise ValueError("text required")
    return value


def _integer(value: object, *, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError("integer required")
    return value


def _strings(value: object) -> tuple[str, ...]:
    if type(value) is not list or any(type(item) is not str for item in value):
        raise ValueError("text array required")
    return tuple(value)


def _instant(value: object) -> datetime:
    result = datetime.fromisoformat(_text(value))
    _archive_utc(result)
    return result


def _audit(value: object) -> DatabaseIntegrityReport:
    raw = _object(value)
    if (raw["status"] != "failed" or type(raw["foreign_key_violations"]) is not list
            or raw["foreign_key_violations"] != [] or any(raw[name] is not True for name in (
                "requires_migration", "migration_checksums_valid", "migration_ledger_is_prefix",
                "schema_fingerprint_valid", "schema_definition_valid", "credential_columns_absent",
            ))):
        raise ValueError("historical audit required")
    counts = _object(raw["table_counts"])
    report = _integrity_report(
        database_path=Path(_text(raw["database_path"])), checked_at=_instant(raw["checked_at"]),
        passed=False, integrity_messages=_strings(raw["integrity_messages"]),
        table_counts=tuple(DatabaseTableCount(_text(key), _integer(value))
                           for key, value in sorted(counts.items())),
        schema_version=_text(raw["schema_version"]), migration_head=_text(raw["migration_head"]),
        migration_checksums_valid=True, migration_ledger_is_prefix=True,
        schema_fingerprint=_text(raw["schema_fingerprint"]),
        computed_schema_fingerprint=_text(raw["computed_schema_fingerprint"]),
        schema_fingerprint_valid=True, schema_definition_valid=True, credential_columns_absent=True,
        warnings=_strings(raw["warnings"]), error_code=_text(raw["error_code"]),
    )
    _require_legacy_archive_source(report)
    if _canonical(raw) != _canonical(database_integrity_json(report)):
        raise ValueError("audit does not match reconstructed observations")
    return report


def _unique_object(items: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def _reject_constant(value: str) -> object:
    raise ValueError("nonfinite JSON constant")


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _load_manifest(raw: bytes) -> LegacyDatabaseArchiveManifest:
    try:
        document = _object(json.loads(
            raw.decode("utf-8"), object_pairs_hook=_unique_object, parse_constant=_reject_constant,
        ))
        reject_sensitive_structure(document)
        manifest = LegacyDatabaseArchiveManifest(
            source_path=Path(_text(document["source_path"])),
            destination_path=Path(_text(document["destination_path"])),
            started_at=_instant(document["started_at"]),
            completed_at=_instant(document["completed_at"]),
            source_audit=_audit(document["source_audit"]),
            copy_audit=_audit(document["copy_audit"]),
            post_source_audit=_audit(document["post_source_audit"]),
            source_content_hash=_text(document["source_content_hash"]),
            archive_content_hash=_text(document["archive_content_hash"]),
            post_source_content_hash=_text(document["post_source_content_hash"]),
            archive_sha256=_text(document["archive_sha256"]),
            archive_size_bytes=_integer(document["archive_size_bytes"], minimum=1),
            schema_definition_hash=_text(document["schema_definition_hash"]),
            implementation_module_sha256=_text(document["implementation_module_sha256"]),
            sqlite_version=_text(document["sqlite_version"]),
            content_model_version=_text(document["content_model_version"]),
            model_version=_text(document["model_version"]),
        )
        # Compare JSON types as well as values; Python treats True and 1 as equal.
        if _canonical(document) != _canonical(database_legacy_archive_json(manifest)):
            raise ValueError("receipt does not match reconstructed manifest")
        return manifest
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
        raise DatabaseIntegrityError("legacy archive receipt is invalid") from None


__all__ = [
    "LegacyArchiveReceiptVerification", "MAX_RECEIPT_BYTES",
    "legacy_archive_verification_json", "verify_legacy_archive_receipt",
]
