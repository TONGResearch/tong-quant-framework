import hashlib
import json
import sqlite3
import subprocess
import sys
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from tong_quant.core.exceptions import DatabaseIntegrityError
from tong_quant.data.storage import engineering
from tong_quant.data.storage import legacy_archive_receipts as receipts
from tong_quant.data.storage.engineering import (
    DatabaseAuditStatus,
    SQLiteBackupService,
    SQLiteIntegrityService,
    database_integrity_json,
    database_legacy_archive_json,
)
from tong_quant.data.storage.migrations import (
    CNINFO_ARTIFACT_CAPTURE,
    MIGRATION_HEAD,
    PORTFOLIO_EVIDENCE_LINEAGE,
    PROVIDER_CALIBRATION_ATTEMPTS,
    PROVIDER_CONTRACT_RUN_ORIGIN,
    SCHEMA_DEFINITION_HASHES,
    schema_fingerprint,
)
from tong_quant.data.storage.sqlite import SQLiteStore
from tong_quant.domain.enums import AssetType, Market
from tong_quant.domain.models import Instrument

NOW = datetime(2026, 8, 21, 12, tzinfo=UTC)
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _database(path: Path) -> SQLiteStore:
    store = SQLiteStore(path)
    store.initialize()
    store.upsert_instruments(
        (
            Instrument(
                symbol="600000",
                market=Market.CHINA_A,
                name="Synthetic Equity",
                asset_type=AssetType.EQUITY,
                available_at=NOW,
                source="test",
            ),
        )
    )
    return store


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_read_only_audit_validates_schema_migrations_and_rows(tmp_path: Path) -> None:
    path = tmp_path / "source.sqlite3"
    _database(path)
    before = _sha256(path)
    service = SQLiteIntegrityService(clock=lambda: NOW)

    first = service.audit(path)
    service.clock = lambda: NOW + timedelta(days=1)
    second = service.audit(path)

    assert first.status is DatabaseAuditStatus.PASSED
    assert first.migration_head == MIGRATION_HEAD
    assert first.schema_fingerprint_valid is True
    assert first.schema_definition_valid is True
    assert first.migration_checksums_valid is True
    assert first.foreign_key_violations == ()
    assert dict((item.table, item.rows) for item in first.table_counts)[
        "instruments"
    ] == 1
    assert first.audit_hash == second.audit_hash
    assert first.checked_at != second.checked_at
    assert _sha256(path) == before


def test_backup_and_dry_run_restore_preserve_database_state(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    backup = tmp_path / "backups" / "source-20260821.sqlite3"
    restored = tmp_path / "restore-drill" / "source.sqlite3"
    _database(source)
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    service = SQLiteBackupService(
        integrity_service=integrity,
        clock=lambda: NOW,
        pages_per_step=1,
    )

    manifest = service.create_backup(
        source_path=source,
        destination_path=backup,
    )
    restore = service.dry_run_restore(
        backup_path=backup,
        destination_path=restored,
    )

    assert manifest.table_counts_match is True
    assert manifest.source_audit_hash == manifest.backup_audit_hash
    assert manifest.migration_head == MIGRATION_HEAD
    assert manifest.backup_sha256 == _sha256(backup)
    assert backup.stat().st_mode & 0o777 == 0o600
    assert restore.common_table_counts_match is True
    assert restore.source_migration_head == MIGRATION_HEAD
    assert restore.restored_migration_head == MIGRATION_HEAD
    assert restore.migration_applied is False
    assert manifest.source_content_hash == manifest.backup_content_hash
    assert restore.same_schema_content_verified is True
    assert restore.source_content_hash == restore.restored_content_hash
    assert restore.restored_sha256 == _sha256(restored)
    assert restored.stat().st_mode & 0o777 == 0o600


def _legacy_database(
    source: Path, previous_head: str, schema_version: str,
) -> None:
    _database(source)
    with closing(sqlite3.connect(source)) as connection, connection:
        connection.execute(
            """
            INSERT INTO provider_contract_runs (
                run_id, started_at, completed_at, status,
                implementation_version, generated_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("legacy-run", NOW.isoformat(), NOW.isoformat(), "healthy", "v1", NOW.isoformat()),
        )
        connection.execute("DROP TRIGGER refresh_batch_immutable")
        connection.execute("DROP TABLE refresh_attempts")
        connection.execute("DROP TABLE refresh_jobs")
        if previous_head != PORTFOLIO_EVIDENCE_LINEAGE.migration_id:
            connection.execute("DROP TABLE portfolio_evidence_references")
        connection.execute("DELETE FROM schema_migrations WHERE migration_id > ?", (previous_head,))
        if previous_head not in {
            PROVIDER_CONTRACT_RUN_ORIGIN.migration_id, PORTFOLIO_EVIDENCE_LINEAGE.migration_id,
        }:
            connection.execute(
                "ALTER TABLE provider_contract_runs DROP COLUMN origin_reference"
            )
            connection.execute("ALTER TABLE provider_contract_runs DROP COLUMN run_origin")
        if previous_head == CNINFO_ARTIFACT_CAPTURE.migration_id:
            connection.execute("DROP TABLE provider_calibration_attempts")
        fingerprint = schema_fingerprint(connection)
        connection.execute(
            "DELETE FROM schema_migrations WHERE migration_id = ?",
            (MIGRATION_HEAD,),
        )
        if previous_head not in {
            PROVIDER_CONTRACT_RUN_ORIGIN.migration_id, PORTFOLIO_EVIDENCE_LINEAGE.migration_id,
        }:
            connection.execute(
                "DELETE FROM schema_migrations WHERE migration_id = ?",
                (PROVIDER_CONTRACT_RUN_ORIGIN.migration_id,),
            )
        if previous_head == CNINFO_ARTIFACT_CAPTURE.migration_id:
            connection.execute(
                "DELETE FROM schema_migrations WHERE migration_id = ?",
                (PROVIDER_CALIBRATION_ATTEMPTS.migration_id,),
            )
        connection.execute("DELETE FROM schema_fingerprints")
        connection.execute(
            """
            INSERT INTO schema_fingerprints (
                migration_head, schema_fingerprint,
                schema_definition_hash, recorded_at
            ) VALUES (?, ?, ?, ?)
            """,
            (
                previous_head,
                fingerprint,
                SCHEMA_DEFINITION_HASHES[previous_head],
                NOW.isoformat(),
            ),
        )
        connection.execute(
            "UPDATE schema_metadata SET value = ? WHERE key = 'migration_head'",
            (previous_head,),
        )
        connection.execute(
            "UPDATE schema_metadata SET value = ? WHERE key = 'schema_version'",
            (schema_version,),
        )
        connection.execute(
            "UPDATE schema_metadata SET value = ? WHERE key = 'schema_fingerprint'",
            (fingerprint,),
        )
        if schema_version == "0.8.2":
            connection.execute(
                "UPDATE provider_contract_runs SET run_origin = ?, origin_reference = ? "
                "WHERE run_id = ?",
                ("scheduled", "synthetic-run-reference", "legacy-run"),
            )


@pytest.mark.parametrize(
    ("previous_head", "schema_version"),
    (
        (PORTFOLIO_EVIDENCE_LINEAGE.migration_id, "0.8.2"),
        (PROVIDER_CONTRACT_RUN_ORIGIN.migration_id, "0.8.1"),
        (PROVIDER_CALIBRATION_ATTEMPTS.migration_id, "0.8.0"),
        (CNINFO_ARTIFACT_CAPTURE.migration_id, "0.8.0"),
    ),
)
def test_restore_migrates_a_supported_fingerprinted_backup(
    tmp_path: Path, previous_head: str, schema_version: str,
) -> None:
    source = tmp_path / "source.sqlite3"
    restored = tmp_path / "restored.sqlite3"
    _legacy_database(source, previous_head, schema_version)
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    before = integrity.audit(source)
    original_bytes = source.read_bytes()
    if schema_version == "0.8.2":
        rejected_backup = tmp_path / "not-a-current-backup.sqlite3"
        with pytest.raises(DatabaseIntegrityError, match="pre-backup audit"):
            SQLiteBackupService(integrity).create_backup(
                source_path=source, destination_path=rejected_backup,
            )
        assert not rejected_backup.exists()
        for field in (
            "requires_migration", "migration_checksums_valid", "migration_ledger_is_prefix",
            "schema_fingerprint_valid", "schema_definition_valid", "credential_columns_absent",
        ):
            with pytest.raises(DatabaseIntegrityError, match="pre-restore audit"):
                engineering._require_restorable(replace(before, **{field: False}))
        with pytest.raises(DatabaseIntegrityError, match="pre-restore audit"):
            engineering._require_restorable(replace(before, schema_version="0.8.4"))
        with pytest.raises(DatabaseIntegrityError, match="pre-restore audit"):
            engineering._require_restorable(replace(before, integrity_messages=("not ok",)))

    report = SQLiteBackupService(
        integrity_service=integrity,
        clock=lambda: NOW,
    ).dry_run_restore(backup_path=source, destination_path=restored)

    assert before.passed is False
    assert before.requires_migration is True
    assert before.schema_fingerprint_valid is True
    assert before.schema_definition_valid is True
    assert before.schema_version == schema_version
    assert report.source_migration_head == previous_head
    assert report.restored_migration_head == MIGRATION_HEAD
    assert report.migration_applied is True
    assert report.same_schema_content_verified is False
    assert report.common_table_counts_match is True
    assert integrity.audit(restored).passed is True
    assert source.read_bytes() == original_bytes
    with sqlite3.connect(restored) as connection:
        expected_origin = (
            ("scheduled", "synthetic-run-reference") if schema_version == "0.8.2"
            else ("unknown", None)
        )
        assert connection.execute(
            "SELECT run_origin, origin_reference FROM provider_contract_runs WHERE run_id = ?",
            ("legacy-run",),
        ).fetchone() == expected_origin
        assert connection.execute(
            "SELECT COUNT(*) FROM portfolio_evidence_references"
        ).fetchone() == (0,)


@pytest.mark.parametrize(
    ("previous_head", "schema_version"),
    (
        (PORTFOLIO_EVIDENCE_LINEAGE.migration_id, "0.8.2"),
        (PROVIDER_CONTRACT_RUN_ORIGIN.migration_id, "0.8.1"),
        (PROVIDER_CALIBRATION_ATTEMPTS.migration_id, "0.8.0"),
        (CNINFO_ARTIFACT_CAPTURE.migration_id, "0.8.0"),
    ),
)
def test_legacy_restore_rejects_orphan_before_copying(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    previous_head: str, schema_version: str,
) -> None:
    source = tmp_path / "source.sqlite3"
    destination = tmp_path / "restored.sqlite3"
    _legacy_database(source, previous_head, schema_version)
    with closing(sqlite3.connect(source)) as connection, connection:
        connection.execute(
            """
            INSERT INTO provider_contract_checks (
                check_id, run_id, provider, dataset, market, subject,
                request_as_of, status, records_observed, trust_level,
                availability_precision, latency_ms, required_fields_json,
                missing_fields_json, limitations_json, error_code, checked_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            ("orphan-check", "missing-parent", "synthetic", "synthetic", "US", "TEST",
             NOW.isoformat(), "degraded", 0, "LOW", "retrieval_time", 0.0,
             "[]", "[]", "[]", "", NOW.isoformat()),
        )
    original_bytes = source.read_bytes()
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    before = integrity.audit(source)
    assert before.passed is False
    assert before.requires_migration is True
    assert before.schema_version == schema_version
    assert before.integrity_messages == ("ok",)
    assert before.migration_checksums_valid is True
    assert before.migration_ledger_is_prefix is True
    assert before.schema_fingerprint_valid is True
    assert before.schema_definition_valid is True
    assert before.credential_columns_absent is True
    assert len(before.foreign_key_violations) == 1
    violation = before.foreign_key_violations[0]
    assert violation.table == "provider_contract_checks"
    assert violation.parent == "provider_contract_runs"
    assert not destination.exists()

    def forbidden_copy(**kwargs: object) -> Path:
        raise AssertionError("invalid legacy source must fail before copying")

    monkeypatch.setattr(engineering, "_copy_to_temporary", forbidden_copy)
    with pytest.raises(DatabaseIntegrityError, match="pre-restore audit"):
        SQLiteBackupService(integrity).dry_run_restore(
            backup_path=source, destination_path=destination,
        )
    assert not destination.exists()
    assert list(tmp_path.glob(".restored.sqlite3.*.tmp")) == []
    assert source.read_bytes() == original_bytes
    assert integrity.audit(source).audit_hash == before.audit_hash


def _populate_legacy_lineage(source: Path, origin: str, reference: str | None) -> None:
    """Storage-only fixtures, not semantically admitted research or validation."""
    payload = json.dumps(
        {
            "note": 'Synthetic "quoted" \\ slash \u4e2d\u6587',
            "nested": [False, None, "line\nbreak"],
        },
        ensure_ascii=True, separators=(",", ":"),
    )
    with closing(sqlite3.connect(source)) as connection, connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute(
            """
            INSERT INTO portfolio_proposals (
                proposal_id, as_of, base_currency, status, cash_weight,
                target_volatility, expected_portfolio_volatility, expected_max_drawdown,
                concentration_summary_json, exposure_summary_json, correlation_summary_json,
                reasons_json, limitations_json, metadata_json, model_version, ingested_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            ("synthetic-proposal", NOW.isoformat(), "USD", "conditional", 0.875,
             0.125, 0.03125, 0.0625, payload, payload, payload, '["storage-only"]',
             '["not strategy evidence"]', payload, "synthetic-portfolio-v1", NOW.isoformat()),
        )
        connection.executemany(
            """
            INSERT INTO portfolio_evidence_references (
                proposal_id, instrument_id, research_report_id, investment_assessment_id,
                investment_assessment_status, investment_score_id, investment_score,
                investment_confidence, validation_report_id, validation_status,
                validation_generated_at, validation_configuration_hash,
                validation_model_version, ingested_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                ("synthetic-proposal", "US:SYNTH-A", "research-a", "assessment-a", "completed",
                 "score-a", 83.125, 71.25, "validation-a", "reliable", NOW.isoformat(),
                 "a" * 64, "synthetic-validation-v1", NOW.isoformat()),
                ("synthetic-proposal", "US:SYNTH-B", "research-b", "assessment-b", "low_confidence",
                 "score-b", 62.5, 38.75, "validation-b", "conditionally_reliable", NOW.isoformat(),
                 "b" * 64, "synthetic-validation-v2", NOW.isoformat()),
            ],
        )
        connection.execute(
            "UPDATE provider_contract_runs SET run_origin = ?, origin_reference = ? "
            "WHERE run_id = ?",
            (origin, reference, "legacy-run"),
        )


def _legacy_lineage_rows(path: Path) -> dict[str, tuple[tuple[object, ...], ...]]:
    tables = ("portfolio_proposals", "portfolio_evidence_references", "provider_contract_runs")
    with closing(sqlite3.connect(path)) as connection:
        return {
            table: tuple(sorted(connection.execute(f'SELECT * FROM "{table}"').fetchall()))
            for table in tables
        }


@pytest.mark.parametrize(
    ("origin", "reference"),
    (("scheduled", "synthetic-run-reference"), ("manual", "synthetic-manual-reference"),
     ("unknown", None)),
)
def test_legacy_restore_preserves_populated_lineage_fields(
    tmp_path: Path, origin: str, reference: str | None,
) -> None:
    source = tmp_path / "legacy.sqlite3"
    destination = tmp_path / "restored.sqlite3"
    _legacy_database(source, PORTFOLIO_EVIDENCE_LINEAGE.migration_id, "0.8.2")
    _populate_legacy_lineage(source, origin, reference)
    expected = _legacy_lineage_rows(source)
    assert len(expected["portfolio_proposals"]) == 1
    assert len(expected["portfolio_evidence_references"]) == 2
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    before = integrity.audit(source)
    original_bytes = source.read_bytes()
    original_content_hash = engineering._logical_dump_hash(source)
    assert before.requires_migration is True
    assert before.foreign_key_violations == ()
    assert before.schema_definition_valid is True

    report = SQLiteBackupService(integrity, clock=lambda: NOW).dry_run_restore(
        backup_path=source, destination_path=destination,
    )

    assert _legacy_lineage_rows(destination) == expected
    assert _legacy_lineage_rows(source) == expected
    assert source.read_bytes() == original_bytes
    assert engineering._logical_dump_hash(source) == original_content_hash
    assert integrity.audit(source).audit_hash == before.audit_hash
    assert integrity.audit(destination).passed is True
    assert report.source_migration_head == PORTFOLIO_EVIDENCE_LINEAGE.migration_id
    assert report.restored_migration_head == MIGRATION_HEAD
    assert report.migration_applied is True
    assert report.common_table_counts_match is True
    assert report.same_schema_content_verified is False
    assert report.source_content_hash == original_content_hash
    assert report.source_content_hash != report.restored_content_hash
    assert report.restored_sha256 == _sha256(destination)
    assert destination.stat().st_mode & 0o777 == 0o600


def test_legacy_restore_rejects_orphan_lineage_before_copying(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = tmp_path / "legacy.sqlite3"
    destination = tmp_path / "restored.sqlite3"
    _legacy_database(source, PORTFOLIO_EVIDENCE_LINEAGE.migration_id, "0.8.2")
    _populate_legacy_lineage(source, "scheduled", "synthetic-run-reference")
    with closing(sqlite3.connect(source)) as connection, connection:
        connection.execute(
            "UPDATE portfolio_evidence_references SET proposal_id = ? WHERE instrument_id = ?",
            ("missing-proposal", "US:SYNTH-A"),
        )
    expected = _legacy_lineage_rows(source)
    original_bytes = source.read_bytes()
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    before = integrity.audit(source)
    assert before.passed is False
    assert before.requires_migration is True
    assert before.integrity_messages == ("ok",)
    assert before.schema_version == "0.8.2"
    for field in (
        "migration_checksums_valid", "migration_ledger_is_prefix", "schema_fingerprint_valid",
        "schema_definition_valid", "credential_columns_absent",
    ):
        assert getattr(before, field) is True
    assert len(before.foreign_key_violations) == 1
    assert before.foreign_key_violations[0].table == "portfolio_evidence_references"
    assert before.foreign_key_violations[0].parent == "portfolio_proposals"

    def forbidden_copy(**kwargs: object) -> Path:
        raise AssertionError("orphan lineage must fail before any database copy")

    monkeypatch.setattr(engineering, "_copy_to_temporary", forbidden_copy)
    with pytest.raises(DatabaseIntegrityError, match="pre-restore audit"):
        SQLiteBackupService(integrity).dry_run_restore(
            backup_path=source, destination_path=destination,
        )
    assert not destination.exists()
    assert list(tmp_path.glob(".restored.sqlite3.*.tmp")) == []
    assert _legacy_lineage_rows(source) == expected
    assert source.read_bytes() == original_bytes
    assert integrity.audit(source).audit_hash == before.audit_hash


@pytest.mark.parametrize(
    ("origin", "reference"),
    (("scheduled", "synthetic-run-reference"), ("manual", "synthetic-manual-reference"),
     ("unknown", None)),
)
def test_original_schema_archive_preserves_populated_legacy_without_initialization(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, origin: str, reference: str | None,
) -> None:
    source = tmp_path / "legacy.sqlite3"
    archive = tmp_path / "retained" / "original.sqlite3"
    restored = tmp_path / "restored.sqlite3"
    _legacy_database(source, PORTFOLIO_EVIDENCE_LINEAGE.migration_id, "0.8.2")
    _populate_legacy_lineage(source, origin, reference)
    expected = _legacy_lineage_rows(source)
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    before = integrity.audit(source)
    source_bytes = source.read_bytes()
    service = SQLiteBackupService(integrity, clock=lambda: NOW, pages_per_step=1)

    def forbidden_initialize(self: SQLiteStore) -> None:
        raise AssertionError("original-schema archive must never initialize or migrate")

    with monkeypatch.context() as scoped:
        scoped.setattr(SQLiteStore, "initialize", forbidden_initialize)
        manifest = service.create_legacy_archive(source_path=source, destination_path=archive)

    assert _legacy_lineage_rows(archive) == expected
    assert source.read_bytes() == source_bytes
    assert integrity.audit(source).audit_hash == before.audit_hash
    assert integrity.audit(archive).requires_migration is True
    assert integrity.audit(archive).schema_version == "0.8.2"
    assert manifest.source_audit.status is DatabaseAuditStatus.FAILED
    assert manifest.copy_audit.status is DatabaseAuditStatus.FAILED
    assert manifest.post_source_audit.status is DatabaseAuditStatus.FAILED
    assert manifest.source_audit.audit_hash == manifest.copy_audit.audit_hash == before.audit_hash
    assert manifest.source_content_hash == manifest.archive_content_hash
    assert manifest.source_content_hash == manifest.post_source_content_hash
    assert manifest.archive_sha256 == _sha256(archive)
    assert manifest.archive_size_bytes == archive.stat().st_size
    assert archive.stat().st_mode & 0o777 == 0o600
    assert manifest.implementation_module_sha256 == _sha256(Path(engineering.__file__))
    document = database_legacy_archive_json(manifest)
    assert document["schema_preserved"] is True
    assert document["migration_applied"] is False
    assert document["archive_bytes_verified"] is True
    for field in ("receipt_persisted", "recovery_run_complete", "source_pit_or_execution_approved"):
        assert document[field] is False
    assert document["source_audit"]["status"] == "failed"
    assert json.loads(engineering.serialize_database_report(document))["archive_id"] == (
        manifest.archive_id
    )
    assert replace(manifest, completed_at=NOW + timedelta(seconds=1)).archive_id != (
        manifest.archive_id
    )
    assert list(archive.parent.glob(".original.sqlite3.*.tmp")) == []
    with pytest.raises(DatabaseIntegrityError, match="pre-backup audit"):
        service.create_backup(source_path=source, destination_path=tmp_path / "not-current.sqlite3")
    archive_bytes = archive.read_bytes()
    report = service.dry_run_restore(backup_path=archive, destination_path=restored)
    assert report.migration_applied is True
    assert report.same_schema_content_verified is False
    assert _legacy_lineage_rows(restored) == expected
    assert archive.read_bytes() == archive_bytes
    assert source.read_bytes() == source_bytes


@pytest.fixture
def archivable_legacy_source(tmp_path: Path) -> Path:
    source = tmp_path / "legacy.sqlite3"
    _legacy_database(source, PORTFOLIO_EVIDENCE_LINEAGE.migration_id, "0.8.2")
    _populate_legacy_lineage(source, "scheduled", "synthetic-run-reference")
    return source


@pytest.mark.parametrize(
    "field",
    ("requires_migration", "migration_checksums_valid", "migration_ledger_is_prefix",
     "schema_fingerprint_valid", "schema_definition_valid", "credential_columns_absent"),
)
@pytest.mark.parametrize("bad_value", (False, 1, None))
def test_original_schema_archive_rejects_every_invalid_boolean_guard_before_copy(
    archivable_legacy_source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    field: str, bad_value: object,
) -> None:
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    valid = integrity.audit(archivable_legacy_source)
    invalid = replace(valid, **{field: bad_value})
    source_bytes = archivable_legacy_source.read_bytes()
    destination = tmp_path / "archive.sqlite3"

    def forbidden_copy(**kwargs: object) -> Path:
        raise AssertionError("failed legacy guard must reject before copy")

    monkeypatch.setattr(SQLiteIntegrityService, "audit", lambda self, path: invalid)
    monkeypatch.setattr(engineering, "_copy_to_temporary", forbidden_copy)
    with pytest.raises(DatabaseIntegrityError, match="original-schema archive audit"):
        SQLiteBackupService(integrity, clock=lambda: NOW).create_legacy_archive(
            source_path=archivable_legacy_source, destination_path=destination,
        )
    assert not destination.exists()
    assert list(tmp_path.glob(".archive.sqlite3.*.tmp")) == []
    assert archivable_legacy_source.read_bytes() == source_bytes


@pytest.mark.parametrize(
    ("head", "schema_version"),
    ((MIGRATION_HEAD, "0.8.3"), (PROVIDER_CONTRACT_RUN_ORIGIN.migration_id, "0.8.1"),
     (PROVIDER_CALIBRATION_ATTEMPTS.migration_id, "0.8.0"),
     (CNINFO_ARTIFACT_CAPTURE.migration_id, "0.8.0")),
)
def test_original_schema_archive_rejects_other_versions_before_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, head: str, schema_version: str,
) -> None:
    source = tmp_path / "source.sqlite3"
    if head == MIGRATION_HEAD:
        _database(source)
    else:
        _legacy_database(source, head, schema_version)
    source_bytes = source.read_bytes()

    def forbidden_copy(**kwargs: object) -> Path:
        raise AssertionError("unsupported historical scope must reject before copy")

    monkeypatch.setattr(engineering, "_copy_to_temporary", forbidden_copy)
    with pytest.raises(DatabaseIntegrityError, match="original-schema archive audit"):
        SQLiteBackupService(
            SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: NOW,
        ).create_legacy_archive(
            source_path=source, destination_path=tmp_path / "archive.sqlite3",
        )
    assert source.read_bytes() == source_bytes
    assert not (tmp_path / "archive.sqlite3").exists()


@pytest.mark.parametrize("defect", ("orphan", "checksum", "definition", "nul"))
def test_original_schema_archive_rejects_real_storage_defects_before_copy(
    archivable_legacy_source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, defect: str,
) -> None:
    with closing(sqlite3.connect(archivable_legacy_source)) as connection, connection:
        if defect == "orphan":
            connection.execute("UPDATE portfolio_evidence_references SET proposal_id = 'missing'")
        elif defect == "checksum":
            connection.execute("UPDATE schema_migrations SET checksum = ?", ("f" * 64,))
        elif defect == "definition":
            connection.execute(
                "UPDATE schema_fingerprints SET schema_definition_hash = ?", ("f" * 64,),
            )
        else:
            connection.execute("UPDATE portfolio_proposals SET metadata_json = ?", ("bad\x00text",))
    source_bytes = archivable_legacy_source.read_bytes()

    def forbidden_copy(**kwargs: object) -> Path:
        raise AssertionError("storage defects must reject before copy")

    monkeypatch.setattr(engineering, "_copy_to_temporary", forbidden_copy)
    with pytest.raises(DatabaseIntegrityError, match="original-schema archive audit|NUL text"):
        SQLiteBackupService(
            SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: NOW,
        ).create_legacy_archive(
            source_path=archivable_legacy_source, destination_path=tmp_path / "archive.sqlite3",
        )
    assert archivable_legacy_source.read_bytes() == source_bytes
    assert not (tmp_path / "archive.sqlite3").exists()


@pytest.mark.parametrize("target", ("source", "copy"))
def test_original_schema_archive_rejects_same_count_content_drift(
    archivable_legacy_source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, target: str,
) -> None:
    original_copy = engineering._copy_to_temporary
    copied_paths = []

    def changing_copy(**kwargs: object) -> Path:
        copied = original_copy(**kwargs)
        copied_paths.append(copied)
        changed = archivable_legacy_source if target == "source" else copied
        with closing(sqlite3.connect(changed)) as connection, connection:
            connection.execute(
                "UPDATE provider_contract_runs SET implementation_version = 'changed'"
            )
        return copied

    monkeypatch.setattr(engineering, "_copy_to_temporary", changing_copy)
    with pytest.raises(DatabaseIntegrityError, match="source or snapshot changed"):
        SQLiteBackupService(
            SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: NOW,
        ).create_legacy_archive(
            source_path=archivable_legacy_source, destination_path=tmp_path / "archive.sqlite3",
        )
    assert not (tmp_path / "archive.sqlite3").exists()
    assert copied_paths and all(not path.exists() for path in copied_paths)


def test_original_schema_archive_does_not_overwrite_destination_race(
    archivable_legacy_source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    publish = engineering._publish_without_overwrite
    destination = tmp_path / "archive.sqlite3"
    source_bytes = archivable_legacy_source.read_bytes()

    def racing_publish(temporary: Path, destination: Path) -> None:
        destination.write_bytes(b"race-owned-file")
        publish(temporary, destination)

    monkeypatch.setattr(engineering, "_publish_without_overwrite", racing_publish)
    with pytest.raises(DatabaseIntegrityError, match="overwrite is disabled"):
        SQLiteBackupService(
            SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: NOW,
        ).create_legacy_archive(
            source_path=archivable_legacy_source, destination_path=destination,
        )
    assert destination.read_bytes() == b"race-owned-file"
    assert archivable_legacy_source.read_bytes() == source_bytes
    assert list(tmp_path.glob(".archive.sqlite3.*.tmp")) == []


def test_original_schema_archive_copy_exception_removes_temporary(
    archivable_legacy_source: Path, tmp_path: Path,
) -> None:
    def interrupted(status: int, remaining: int, total: int) -> None:
        raise RuntimeError("synthetic interruption")

    with pytest.raises(RuntimeError, match="synthetic interruption"):
        SQLiteBackupService(
            SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: NOW,
            progress=interrupted, pages_per_step=1,
        ).create_legacy_archive(
            source_path=archivable_legacy_source, destination_path=tmp_path / "archive.sqlite3",
        )
    assert not (tmp_path / "archive.sqlite3").exists()
    assert list(tmp_path.glob(".archive.sqlite3.*.tmp")) == []


@pytest.mark.parametrize("clock_kind", ("naive", "reversed"))
def test_original_schema_archive_rejects_invalid_clock_without_publication(
    archivable_legacy_source: Path, tmp_path: Path, clock_kind: str,
) -> None:
    clock_values = iter((NOW.replace(tzinfo=None), NOW) if clock_kind == "naive"
                        else (NOW + timedelta(seconds=1), NOW))
    with pytest.raises(ValueError, match="clocks must be timezone-aware|unchanged historical"):
        SQLiteBackupService(
            SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: next(clock_values),
        ).create_legacy_archive(
            source_path=archivable_legacy_source, destination_path=tmp_path / "archive.sqlite3",
        )
    assert not (tmp_path / "archive.sqlite3").exists()
    assert list(tmp_path.glob(".archive.sqlite3.*.tmp")) == []


@pytest.mark.parametrize(
    ("field", "value"),
    (("status", DatabaseAuditStatus.PASSED), ("error_code", "unexpected_failure"),
     ("schema_version", ""), ("migration_head", "unknown_head"),
     ("integrity_messages", ("not ok",)), ("schema_fingerprint", ""),
     ("computed_schema_fingerprint", "f" * 64),
     ("foreign_key_violations", (engineering.ForeignKeyViolation("child", 1, "parent", 0),))),
)
def test_original_schema_archive_rejects_inconsistent_audit_identity_before_copy(
    archivable_legacy_source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    field: str, value: object,
) -> None:
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    invalid = replace(integrity.audit(archivable_legacy_source), **{field: value})

    def forbidden_copy(**kwargs: object) -> Path:
        raise AssertionError("inconsistent source identity must reject before copy")

    monkeypatch.setattr(SQLiteIntegrityService, "audit", lambda self, path: invalid)
    monkeypatch.setattr(engineering, "_copy_to_temporary", forbidden_copy)
    with pytest.raises(DatabaseIntegrityError, match="original-schema archive audit"):
        SQLiteBackupService(integrity, clock=lambda: NOW).create_legacy_archive(
            source_path=archivable_legacy_source, destination_path=tmp_path / "archive.sqlite3",
        )
    assert not (tmp_path / "archive.sqlite3").exists()


@pytest.mark.parametrize("failed_phase", (2, 3))
def test_original_schema_archive_rechecks_copy_and_post_source_integrity(
    archivable_legacy_source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    failed_phase: int,
) -> None:
    original_audit = SQLiteIntegrityService.audit
    original_copy = engineering._copy_to_temporary
    calls = []
    copied_paths = []
    source_bytes = archivable_legacy_source.read_bytes()

    def tracking_copy(**kwargs: object) -> Path:
        copied = original_copy(**kwargs)
        copied_paths.append(copied)
        return copied

    def audit_with_failure(self: SQLiteIntegrityService, path: Path) -> object:
        report = original_audit(self, path)
        calls.append(path)
        return (
            replace(report, schema_definition_valid=False) if len(calls) == failed_phase else report
        )

    monkeypatch.setattr(SQLiteIntegrityService, "audit", audit_with_failure)
    monkeypatch.setattr(engineering, "_copy_to_temporary", tracking_copy)
    with pytest.raises(DatabaseIntegrityError, match="original-schema archive audit"):
        SQLiteBackupService(
            SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: NOW,
        ).create_legacy_archive(
            source_path=archivable_legacy_source, destination_path=tmp_path / "archive.sqlite3",
        )
    assert len(copied_paths) == 1
    assert calls == [
        archivable_legacy_source, copied_paths[0], archivable_legacy_source,
    ][:failed_phase]
    assert not (tmp_path / "archive.sqlite3").exists()
    assert list(tmp_path.glob(".archive.sqlite3.*.tmp")) == []
    assert archivable_legacy_source.read_bytes() == source_bytes


@pytest.mark.parametrize("kind", ("same", "existing", "hardlink", "source_symlink", "dest_symlink"))
def test_original_schema_archive_rejects_unsafe_paths_without_copy(
    archivable_legacy_source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str,
) -> None:
    source = archivable_legacy_source
    destination = tmp_path / "archive.sqlite3"
    if kind == "same":
        destination = source
    elif kind == "existing":
        destination.write_bytes(b"keep-existing")
    elif kind == "hardlink":
        destination.hardlink_to(source)
    elif kind == "source_symlink":
        source = tmp_path / "source-link.sqlite3"
        source.symlink_to(archivable_legacy_source)
    else:
        destination.symlink_to(source)
    before = archivable_legacy_source.read_bytes()
    original_destination = destination.read_bytes() if destination.exists() else None

    def forbidden_copy(**kwargs: object) -> Path:
        raise AssertionError("unsafe paths must reject before copy")

    monkeypatch.setattr(engineering, "_copy_to_temporary", forbidden_copy)
    with pytest.raises(DatabaseIntegrityError, match="different|overwrite|symbolic link"):
        SQLiteBackupService(
            SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: NOW,
        ).create_legacy_archive(source_path=source, destination_path=destination)
    assert archivable_legacy_source.read_bytes() == before
    if original_destination is not None:
        assert destination.read_bytes() == original_destination
    else:
        assert not destination.exists()


def test_original_schema_archive_rejects_module_source_change_before_publication(
    archivable_legacy_source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    file_hash = engineering._file_sha256
    count = 0

    def changing_hash(path: Path) -> str:
        nonlocal count
        if path == Path(engineering.__file__):
            count += 1
            return ("a" if count == 1 else "b") * 64
        return file_hash(path)

    monkeypatch.setattr(engineering, "_file_sha256", changing_hash)
    with pytest.raises(DatabaseIntegrityError, match="source or snapshot changed"):
        SQLiteBackupService(
            SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: NOW,
        ).create_legacy_archive(
            source_path=archivable_legacy_source, destination_path=tmp_path / "archive.sqlite3",
        )
    assert count == 2
    assert not (tmp_path / "archive.sqlite3").exists()
    assert list(tmp_path.glob(".archive.sqlite3.*.tmp")) == []


@pytest.fixture
def legacy_receipt_files(archivable_legacy_source: Path, tmp_path: Path):
    archive = tmp_path / "archive.sqlite3"
    manifest = SQLiteBackupService(
        SQLiteIntegrityService(clock=lambda: NOW), clock=lambda: NOW,
    ).create_legacy_archive(source_path=archivable_legacy_source, destination_path=archive)
    receipt = tmp_path / "receipt.json"
    receipt.write_text(json.dumps(database_legacy_archive_json(manifest)))
    receipt.chmod(0o600)
    return archive, receipt, manifest


def _verify_receipt(archive: Path, receipt: Path, **kwargs):
    return receipts.verify_legacy_archive_receipt(
        archive_path=archive, receipt_path=receipt,
        integrity_service=SQLiteIntegrityService(clock=lambda: NOW),
        clock=kwargs.get("clock", lambda: NOW),
    )


def _receipt_footprint(tmp_path: Path):
    return {str(p.relative_to(tmp_path)): (p.read_bytes(), p.stat().st_mode & 0o777)
            for p in tmp_path.rglob("*") if p.is_file()}


def test_saved_legacy_receipt_verification_is_read_only_and_not_authentication(
    legacy_receipt_files, tmp_path,
):
    archive, receipt, manifest = legacy_receipt_files
    before = _receipt_footprint(tmp_path)
    report = _verify_receipt(archive, receipt)
    document = receipts.legacy_archive_verification_json(report)
    assert report.archive_id == manifest.archive_id
    assert report.archive_sha256 == _sha256(archive)
    assert report.receipt_sha256 == _sha256(receipt)
    assert report.archive_audit.status is DatabaseAuditStatus.FAILED
    assert document["receipt_bytes_verified"] is True
    assert document["archive_content_verified"] is True
    for key in ("receipt_origin_authenticated", "original_source_verified",
                "recovery_run_complete", "source_pit_or_execution_approved"):
        assert document[key] is False
    assert json.loads(receipt.read_text())["receipt_persisted"] is False
    assert _receipt_footprint(tmp_path) == before


def test_receipt_uses_only_explicit_moved_archive_not_embedded_historical_paths(
    legacy_receipt_files, tmp_path, monkeypatch,
):
    archive, receipt, manifest = legacy_receipt_files
    moved = tmp_path / "moved.sqlite3"
    archive.rename(moved)
    manifest.source_path.unlink()
    calls = []
    original = SQLiteIntegrityService.audit

    def audit(self, path):
        calls.append(path)
        return original(self, path)

    monkeypatch.setattr(SQLiteIntegrityService, "audit", audit)
    report = _verify_receipt(moved, receipt)
    assert report.archive_path == moved.resolve()
    assert report.archive_id == manifest.archive_id
    assert calls == [moved.resolve()]
    assert not archive.exists() and not manifest.source_path.exists()


@pytest.mark.parametrize("raw", [
    b"", b"{", b"[]", b"null", b"\xff", b'{"x":1,"x":2}',
    b'{"x":{"y":1,"y":2}}', b'{"x":NaN}', b'{"x":Infinity}',
    b'{"password":"synthetic-do-not-echo"}', b"[" * 2000 + b"]" * 2000,
])
def test_receipt_rejects_malformed_duplicate_nonfinite_or_sensitive_json(
    legacy_receipt_files, raw,
):
    archive, receipt, _ = legacy_receipt_files
    receipt.write_bytes(raw)
    with pytest.raises(DatabaseIntegrityError) as error:
        _verify_receipt(archive, receipt)
    assert "synthetic-do-not-echo" not in str(error.value)


@pytest.mark.parametrize("field,value", [
    ("archive_id", "f" * 64), ("archive_sha256", "f" * 64),
    ("archive_size_bytes", True), ("archive_size_bytes", 1.0),
    ("model_version", "unknown"), ("content_model_version", "unknown"),
    ("sqlite_version", "unknown"), ("implementation_module_sha256", "bad"),
    ("source_path", ""), ("started_at", "2026-08-21T12:00:00"),
    ("completed_at", "2025-08-21T12:00:00+00:00"),
    ("receipt_persisted", True), ("recovery_run_complete", True),
    ("source_pit_or_execution_approved", True), ("migration_applied", True),
    ("schema_preserved", 1), ("archive_bytes_verified", 1), ("unknown", False),
])
def test_receipt_reconstructs_manifest_instead_of_trusting_fields(
    legacy_receipt_files, field, value,
):
    archive, receipt, _ = legacy_receipt_files
    document = json.loads(receipt.read_text())
    document[field] = value
    receipt.write_text(json.dumps(document))
    with pytest.raises(DatabaseIntegrityError):
        _verify_receipt(archive, receipt)


@pytest.mark.parametrize("field,value", [
    ("status", "passed"), ("audit_hash", "f" * 64), ("requires_migration", 1),
    ("schema_definition_valid", False), ("model_version", "unknown"),
    ("table_counts", {"instruments": True}),
    ("foreign_key_violations", [{"table": "unexpected"}]),
    ("checked_at", "2026-08-21T12:00:00"), ("unknown", True),
])
def test_receipt_recomputes_nested_audit_and_validates_scalar_types(
    legacy_receipt_files, field, value,
):
    archive, receipt, _ = legacy_receipt_files
    document = json.loads(receipt.read_text())
    document["copy_audit"][field] = value
    receipt.write_text(json.dumps(document))
    with pytest.raises(DatabaseIntegrityError, match="receipt is invalid"):
        _verify_receipt(archive, receipt)


def test_receipt_rejects_missing_fields_and_bounds_actual_stream_reads(
    legacy_receipt_files, monkeypatch,
):
    import io

    archive, receipt, _ = legacy_receipt_files
    original = Path.open
    reads = []

    class BoundedStream(io.BytesIO):
        def read(self, size=-1):
            reads.append(size)
            assert size == receipts.MAX_RECEIPT_BYTES + 1
            return super().read(size)

    def opening(self, *args, **kwargs):
        if self == receipt:
            return BoundedStream(b" " * (receipts.MAX_RECEIPT_BYTES + 2))
        return original(self, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "open", opening)
        with pytest.raises(DatabaseIntegrityError, match="size is unsupported"):
            _verify_receipt(archive, receipt)
    assert reads == [receipts.MAX_RECEIPT_BYTES + 1]
    document = json.loads(receipt.read_text())
    del document["copy_audit"]["schema_definition_valid"]
    receipt.write_text(json.dumps(document))
    with pytest.raises(DatabaseIntegrityError, match="receipt is invalid"):
        _verify_receipt(archive, receipt)


@pytest.mark.parametrize("change", ["bytes", "forged_byte_pin", "forged_content_pin"])
def test_receipt_detects_archive_and_same_count_logical_tampering(legacy_receipt_files, change):
    archive, receipt, manifest = legacy_receipt_files
    if change == "forged_content_pin":
        manifest = replace(manifest, source_content_hash="f" * 64,
                           archive_content_hash="f" * 64, post_source_content_hash="f" * 64)
        receipt.write_text(json.dumps(database_legacy_archive_json(manifest)))
    else:
        with closing(sqlite3.connect(archive)) as connection, connection:
            connection.execute(
                "UPDATE provider_contract_runs SET implementation_version='tampered'",
            )
        if change == "forged_byte_pin":
            manifest = replace(manifest, archive_sha256=_sha256(archive),
                               archive_size_bytes=archive.stat().st_size)
            receipt.write_text(json.dumps(database_legacy_archive_json(manifest)))
    with pytest.raises(DatabaseIntegrityError, match="bytes|content"):
        _verify_receipt(archive, receipt)


@pytest.mark.parametrize("changed", ["receipt", "archive", "sidecar"])
def test_receipt_verification_rechecks_both_files_after_inspection(
    legacy_receipt_files, monkeypatch, changed,
):
    archive, receipt, _ = legacy_receipt_files
    original = receipts._logical_dump_hash

    def hashing(path):
        value = original(path)
        target = (receipt if changed == "receipt" else
                  Path(str(archive) + "-journal") if changed == "sidecar" else archive)
        with target.open("ab") as stream:
            stream.write(b" ")
        return value

    monkeypatch.setattr(receipts, "_logical_dump_hash", hashing)
    with pytest.raises(DatabaseIntegrityError, match="changed during verification|standalone"):
        _verify_receipt(archive, receipt)


@pytest.mark.parametrize("kind", ["wal_mode", "-wal", "-shm", "-journal", "dangling_sidecar"])
def test_receipt_rejects_wal_or_sidecars_before_opening_sqlite(
    legacy_receipt_files, tmp_path, monkeypatch, kind,
):
    archive, receipt, manifest = legacy_receipt_files
    if kind == "wal_mode":
        with closing(sqlite3.connect(archive)) as connection:
            assert connection.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
        manifest = replace(manifest, archive_sha256=_sha256(archive),
                           archive_size_bytes=archive.stat().st_size)
        receipt.write_text(json.dumps(database_legacy_archive_json(manifest)))
    elif kind == "dangling_sidecar":
        Path(str(archive) + "-wal").symlink_to(tmp_path / "missing-target")
    else:
        Path(str(archive) + kind).write_bytes(b"unverified-sidecar")
    before = _receipt_footprint(tmp_path)

    def forbidden_audit(self, path):
        raise AssertionError("unsupported archive must reject before SQLite")

    monkeypatch.setattr(SQLiteIntegrityService, "audit", forbidden_audit)
    with pytest.raises(DatabaseIntegrityError, match="standalone"):
        _verify_receipt(archive, receipt)
    assert _receipt_footprint(tmp_path) == before


@pytest.mark.parametrize("kind", [
    "same", "hardlink", "archive_symlink", "receipt_symlink", "missing_archive", "missing_receipt",
])
def test_receipt_verification_rejects_unsafe_explicit_paths_without_writing(
    legacy_receipt_files, tmp_path, kind,
):
    archive, receipt, _ = legacy_receipt_files
    alias = tmp_path / "alias"
    if kind == "same":
        receipt = archive
    elif kind == "hardlink":
        alias.hardlink_to(archive)
        receipt = alias
    elif kind.endswith("symlink"):
        alias.symlink_to(archive if kind == "archive_symlink" else receipt)
        if kind == "archive_symlink":
            archive = alias
        else:
            receipt = alias
    elif kind == "missing_archive":
        archive = tmp_path / "missing" / "archive.sqlite3"
    else:
        receipt = tmp_path / "missing" / "receipt.json"
    before = _receipt_footprint(tmp_path)
    with pytest.raises(DatabaseIntegrityError):
        _verify_receipt(archive, receipt)
    assert _receipt_footprint(tmp_path) == before
    assert not (tmp_path / "missing").exists()


@pytest.mark.parametrize("clock", [lambda: NOW.replace(tzinfo=None),
                                   lambda: NOW - timedelta(seconds=1)])
def test_receipt_verification_requires_aware_nonreversed_clock(legacy_receipt_files, clock):
    archive, receipt, _ = legacy_receipt_files
    with pytest.raises((ValueError, DatabaseIntegrityError)):
        _verify_receipt(archive, receipt, clock=clock)


def test_backup_never_overwrites_existing_destination(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    destination = tmp_path / "existing.sqlite3"
    _database(source)
    destination.write_bytes(b"keep-me")
    before = destination.read_bytes()
    service = SQLiteBackupService(SQLiteIntegrityService(clock=lambda: NOW))

    with pytest.raises(DatabaseIntegrityError, match="overwrite is disabled"):
        service.create_backup(source_path=source, destination_path=destination)

    assert destination.read_bytes() == before


def test_current_schema_restore_does_not_reinitialize_or_rewrite_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = tmp_path / "source.sqlite3"
    restored = tmp_path / "restored.sqlite3"
    _database(source)
    before = engineering._logical_dump_hash(source)

    def forbidden_initialize(self: SQLiteStore) -> None:
        raise AssertionError("current-schema restore must not reinitialize metadata")

    monkeypatch.setattr(SQLiteStore, "initialize", forbidden_initialize)
    report = SQLiteBackupService(SQLiteIntegrityService()).dry_run_restore(
        backup_path=source, destination_path=restored,
    )
    assert report.same_schema_content_verified is True
    assert engineering._logical_dump_hash(restored) == before
    assert engineering._logical_dump_hash(source) == before


@pytest.mark.parametrize("operation", ["backup", "restore"])
def test_same_count_content_tampering_blocks_publication(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, operation: str,
) -> None:
    source = tmp_path / "source.sqlite3"
    destination = tmp_path / "destination.sqlite3"
    _database(source)
    original_copy = engineering._copy_to_temporary
    before = engineering._logical_dump_hash(source)

    def changed_copy(**kwargs: object) -> Path:
        temporary = original_copy(**kwargs)
        with sqlite3.connect(temporary) as connection:
            connection.execute("UPDATE instruments SET name = 'Changed synthetic name'")
        return temporary

    monkeypatch.setattr(engineering, "_copy_to_temporary", changed_copy)
    service = SQLiteBackupService(SQLiteIntegrityService())
    with pytest.raises(DatabaseIntegrityError, match="logical content"):
        if operation == "backup":
            service.create_backup(source_path=source, destination_path=destination)
        else:
            service.dry_run_restore(backup_path=source, destination_path=destination)
    assert not destination.exists()
    assert list(tmp_path.glob(".destination.sqlite3.*.tmp")) == []
    assert engineering._logical_dump_hash(source) == before


def test_integrity_audit_closes_its_read_snapshot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = tmp_path / "source.sqlite3"
    _database(source)
    original = engineering._read_only_connection
    connections: list[sqlite3.Connection] = []

    def tracked(path: Path) -> sqlite3.Connection:
        connection = original(path)
        connections.append(connection)
        return connection

    monkeypatch.setattr(engineering, "_read_only_connection", tracked)
    assert SQLiteIntegrityService().audit(source).passed
    for connection in connections:
        with pytest.raises(sqlite3.ProgrammingError, match="closed"):
            connection.execute("SELECT 1")


def test_logical_dump_rejects_text_that_sqlite_quote_would_truncate(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    _database(source)
    with sqlite3.connect(source) as connection:
        connection.execute("UPDATE instruments SET name = ?", ("synthetic\0hidden",))
    assert SQLiteIntegrityService().audit(source).passed
    with pytest.raises(DatabaseIntegrityError, match="NUL text"):
        SQLiteBackupService(SQLiteIntegrityService()).create_backup(
            source_path=source, destination_path=tmp_path / "snapshot.sqlite3",
        )
    assert not (tmp_path / "snapshot.sqlite3").exists()


def test_backup_rejects_source_as_destination(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    _database(source)
    service = SQLiteBackupService(SQLiteIntegrityService(clock=lambda: NOW))

    with pytest.raises(DatabaseIntegrityError, match="must be different"):
        service.create_backup(source_path=source, destination_path=source)


def test_backup_rejects_symbolic_link_destination(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    destination = tmp_path / "backup-link.sqlite3"
    _database(source)
    destination.symlink_to(tmp_path / "unpublished-target.sqlite3")
    service = SQLiteBackupService(SQLiteIntegrityService(clock=lambda: NOW))

    with pytest.raises(DatabaseIntegrityError, match="symbolic link"):
        service.create_backup(source_path=source, destination_path=destination)

    assert not (tmp_path / "unpublished-target.sqlite3").exists()


def test_interrupted_backup_removes_partial_snapshot(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    destination = tmp_path / "interrupted.sqlite3"
    _database(source)

    def interrupt(_status: int, _remaining: int, _total: int) -> None:
        raise RuntimeError("simulated interruption")

    service = SQLiteBackupService(
        SQLiteIntegrityService(clock=lambda: NOW),
        progress=interrupt,
        pages_per_step=1,
    )

    with pytest.raises(RuntimeError, match="simulated interruption"):
        service.create_backup(source_path=source, destination_path=destination)

    assert not destination.exists()
    assert tuple(tmp_path.glob(".interrupted.sqlite3.*.tmp")) == ()


def test_corrupted_database_and_backup_fail_closed(tmp_path: Path) -> None:
    corrupted = tmp_path / "corrupted.sqlite3"
    corrupted.write_bytes(b"not a sqlite database")
    destination = tmp_path / "should-not-exist.sqlite3"
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    service = SQLiteBackupService(integrity)

    report = integrity.audit(corrupted)

    assert report.passed is False
    assert report.error_code == "DatabaseError"
    with pytest.raises(DatabaseIntegrityError, match="failed pre-backup audit"):
        service.create_backup(
            source_path=corrupted,
            destination_path=destination,
        )
    assert not destination.exists()


def test_migration_checksum_mismatch_blocks_backup(tmp_path: Path) -> None:
    source = tmp_path / "tampered.sqlite3"
    destination = tmp_path / "backup.sqlite3"
    _database(source)
    with sqlite3.connect(source) as connection:
        connection.execute(
            "UPDATE schema_migrations SET checksum = 'tampered' WHERE migration_id = ?",
            (MIGRATION_HEAD,),
        )
    integrity = SQLiteIntegrityService(clock=lambda: NOW)
    service = SQLiteBackupService(integrity)

    report = integrity.audit(source)

    assert report.passed is False
    assert report.migration_checksums_valid is False
    with pytest.raises(DatabaseIntegrityError, match="failed pre-backup audit"):
        service.create_backup(source_path=source, destination_path=destination)
    assert not destination.exists()


def test_corrupted_backup_blocks_restore_and_leaves_no_destination(
    tmp_path: Path,
) -> None:
    source = tmp_path / "source.sqlite3"
    backup = tmp_path / "backup.sqlite3"
    restored = tmp_path / "restored.sqlite3"
    _database(source)
    service = SQLiteBackupService(SQLiteIntegrityService(clock=lambda: NOW))
    service.create_backup(source_path=source, destination_path=backup)
    payload = bytearray(backup.read_bytes())
    payload[:16] = b"corrupted backup"
    backup.write_bytes(payload)

    with pytest.raises(DatabaseIntegrityError, match="failed pre-restore audit"):
        service.dry_run_restore(backup_path=backup, destination_path=restored)

    assert not restored.exists()


def test_read_only_audit_command_outputs_structured_report(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    _database(source)

    result = subprocess.run(
        (
            sys.executable,
            "scripts/manage_database.py",
            "audit",
            "--database",
            str(source),
        ),
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    report = json.loads(result.stdout)
    assert report["status"] == "passed"
    assert report["migration_head"] == MIGRATION_HEAD
    assert report == database_integrity_json(
        SQLiteIntegrityService().audit(source)
    ) | {"checked_at": report["checked_at"]}


def test_backup_command_rejects_report_at_database_destination(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    destination = tmp_path / "backup.sqlite3"
    _database(source)

    result = subprocess.run(
        (
            sys.executable,
            "scripts/manage_database.py",
            "backup",
            "--database",
            str(source),
            "--destination",
            str(destination),
            "--output",
            str(destination),
        ),
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "must differ" in result.stderr
    assert not destination.exists()
