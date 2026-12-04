# Research Deployment Runbook

Scope: offline research-host installation and diagnostics only. This is not
authorization to run Paper Trading, brokers, live execution or allocation.
Framework 0.8.0; schema 0.8.3; PIT UNSUITABLE; production NOT_READY.
Migration head: 0011_refresh_ledger. Dated observations below retain their
original versions and are not retroactively upgraded.

## Current-Mac Clean Installation - 2026-12-01

This bounded WP-LAUNCH-001 check used a new Python 3.12 environment on the
owner's current Mac, without system site packages, editable installs or user-site
imports. An explicit official PyPI index supplied the four hash-locked build
tools and 35 hash-locked runtime dependencies. The approved jsonpath source
archive was built with those pinned tools and --no-build-isolation; other
dependencies retained their locked artifact checks. No pins were changed.
The superseding run used an allowlisted environment rather than inheriting
host credential variables. PIP_CONFIG_FILE=/dev/null and an asserted empty
isolated pip configuration disabled extra configured package locations. Retained
pip installation reports recorded all four build and 35 runtime downloads from
HTTPS files.pythonhosted.org URLs, with no URL credentials. Integrity/source
location evidence is not an audit of upstream source-build behavior.

The build input was an isolated Git archive of
`41a43f61b65c56903af390a79765b4d1ed270293` plus the exact ten-file working diff
(November 30 code and initial installation handoff), checked against the original
before use. The directory deliberately
contained no Git metadata or private data. It is not a clean committed release.

| Identity | SHA-256 |
| --- | --- |
| Applied working diff | `c8382f00302133247381549ae409798fa1d89a6b8684b7a0ac93cb3163a08272` |
| Built framework wheel | `5c09d7b7f45168b25ed072542b328279a0cd2d3e6d8972c0963338a164d27fe6` |
| Runtime dependency manifest | `34d2939495101ff0d519a0db7ab2f3d8e4b98c1c829d322bbcb7ec22cb9c29b3` |

The framework wheel was installed with its own hash and --no-deps --no-index.
pip check passed; the existing native lock verifier reported artifact_integrity
and environment_matches true with no mismatched packages. The package origin
was beneath the new environment, all 288 installed Python files were byte-equal
to the frozen source, and both trend-binding entry points were importable.
This verifies install/origin/content, not their economic effectiveness or a
fresh full regression run. No source-build bit reproducibility is claimed.

Installed status ran from outside the source and exited 0 with execution and
notifications disabled. Installed preflight exited 2, with 11 of 15 checks
passing. The four retained blockers were git_identity_unavailable,
checkout_dirty_or_unavailable, source_not_bound_to_commit and
database_missing_or_integrity_failed. These were expected for a source-only
archive without a supplied database, not waived checks. Governance, dependency
lock, runtime/source matching and safe configuration checks passed. A database
audit hash in the failed report is not proof of a restored or present database.

Temporary install receipts, wheel and the full preflight remain outside Git;
they contain no copied private database or raw provider files. The original
project HEAD/diff were unchanged by the installation experiment. This handoff
documentation was written afterward, so the recorded diff/wheel are not the
final publication tree. Neither a release commit nor remote CI is claimed.
The initial scratch installation had no retained download origins and inherited
non-Python/pip environment variables. Independent static review identified those
two limitations; the allowlisted/report-retaining run above supersedes it. There
is no evidence that credentials were present or leaked, and no such exposure is
claimed as a completed security audit. The original initial-run receipts remain
separate, not rewritten into the superseding record.

Focused unchanged deployment/lock regressions passed 44 tests with no skips,
failures or errors (1.673 seconds) in the development environment. Ruff, mypy
(328 files), 189 governance checks and whitespace checks passed. They are not
a fresh full suite or tests run inside the new runtime-only environment.

### Encrypted Recovery Still Needs Owner Action

December 1 follow-up: the old image is now mounted and exact-image metadata
reports encryption true. Total filesystem capacity is 67,067,904 bytes, with
28,213,248 available. The bounded data-directory metadata scan observes 220
regular files and 135,425,998 apparent bytes, without following symlinks, reading
contents or copying files. This does not identify the complete approved recovery
set or bound an active database's snapshot/WAL growth. The old destination is too
small for those observed apparent bytes even before recovery overhead. No backup
was attempted, and no old image/file was resized, overwritten or deleted.

The next owner action is a new separate encrypted destination, not another unlock
of the old one. A proposed 2 GB sparsebundle leaves initial headroom but is not a
reservation or verified complete recovery budget. Use the local system password
dialog only, preserve the old image, and recheck mounted-image identity, encryption,
source inventory and available space before a new-directory snapshot/restore drill.
The earlier unmounted observation below remains historical; it is not current state.

A November 30 metadata check found the historical iCloud sparsebundle named
TongQuantEvidenceBackup.sparsebundle and reported encrypted=YES. It was not
mounted at that check. This qualifies the earlier "no prepared location"
statement; it does not establish a usable current backup destination. The owner
must unlock it through the local system dialog, never through chat or command
arguments. Do not recreate, overwrite or resize that image automatically.

After unlock, recheck the exact mounted image identity, encryption, available
capacity and current recovery inventory before any private-data copy. The
October 18 approximately 64 MiB capacity and recovery drill are historical, not
current measurements. Use SQLiteBackupService and a new approved encrypted
directory, then verify database and separately inventoried evidence recovery;
never filesystem-copy a live database. No new backup, restore or iCloud upload
verification was performed in this installation check. U5, PIT and production
readiness remain unaccepted; GitHub code sync is not encrypted evidence backup.

## What Is Implemented

### December 1: Seven-Registry Recovery Preflight And Restore Repair

An explicit read-only inventory used the existing database and artifact audit
services. Operational uses data/raw/provider-artifacts; the six processed scopes
use data/processed/raw/provider-artifacts, as pinned in their existing runbooks.
No latest-file guessing, source capture, backup, restore or migration occurred.

| Scope | Schema/head | Registered/verified observations |
| --- | --- | --- |
| Operational | 0.8.2 / 0010 | 4/4 |
| Exploratory | 0.8.2 / 0010 | 11/11 |
| Technical request | 0.8.2 / 0010 | 21/21 |
| SEC filings | 0.8.2 / 0010 | 10/10 |
| Nasdaq calendar | 0.8.3 / 0011 | 1/1 |
| Primary documents | 0.8.2 / 0010 | 11/11 |
| Global technical | 0.8.2 / 0010 | 7/7 |

The 65 rows are registry observations, not independent sources or a deduplicated
recovery set. All seven SQLite integrity checks returned ok, with no foreign-key
violations and valid migration checksums/definitions. Complete current-version
audit still fails for the six historical schemas, not evidence of corruption.
Ninety-three explicitly observed DB/sidecar/artifact path pins matched at both
endpoints, including null pins for absent sidecars. This is not cross-store
atomicity, an active-writer barrier or a complete nonregistry recovery inventory.
Rules/manual packets/configuration/cache exclusions still require explicit review.

The restore admission allowlist mistakenly omitted schema 0.8.2 even though its
0010 schema-definition hash was already retained. The new synthetic case failed
before repair while the three older supported variants passed. Adding 0.8.2
preserves every other admission guard and uses only the existing new-path SQLite
copy/migration flow. Synthetic checks preserve original source bytes, reject
invalid guard fields/unknown versions/integrity failures and retain the separate
current-version backup rejection. No migration SQL/checksum, metadata rewrite or
manifest qualification was changed; old reports do not become new acceptance.

Focused related cases: 41 passed, no failures/errors/skips (3.858 seconds).
Independent two-file static review found no actionable issue. Empty portfolio
lineage and default provider-origin fixture values do not prove full legacy
business-content migration, and explicit legacy foreign-key rejection remains
a coverage follow-up. Final publication checks remain separate.

The isolated code/test suite passed 5374 cases with six skipped, no failures or
errors (563.072 seconds). JUnit SHA-256:
`e7fca623bbf88262395fbde6594ba4ade15eb0171f4e1e05f906893d82337834`.
Ruff, mypy (328 files), 189 governance and whitespace checks passed. Documentation
was completed after test collection; this is not exact final publication-tree
validation, a real restore or whole-system delivery acceptance.

Current create_backup still requires a current-version source; this patch does
not make the six old databases directly archivable through that API. A separately
reviewed legacy-snapshot procedure or explicitly staged migration/recovery plan
is still needed. Never upgrade originals in place or present a migrated copy
as an independently retained original-schema archive. Existing cross-schema
row-count checks are not full business-content equality. The larger encrypted
destination and complete source inventory remain prerequisites for real work.

### December 2: Legacy Foreign-Key Rejection And Origin Preservation

Four synthetic regression cases now verify public restore rejection before
copying at heads 0007/0008/0009/0010 when exactly one provider-check parent is
missing. All other legacy admission checks are explicitly true; a copy-helper
trap prevents a false pass from later copy/migration rejection. No destination
database or temporary copy is created, and source bytes/audit identity remain
unchanged. The 0.8.2 success case preserves a nondefault scheduled origin and
synthetic reference. This is storage preservation, not scheduled-run provenance.

The shared synthetic fixture explicitly closes SQLite connections before byte
pins. Initial test development exposed delayed WAL checkpoint timing and an
overstrong expectation that restore path preparation creates no parent directory;
the corrected checks require no copied/published database, not a new runtime
directory-cleanup guarantee. No runtime fix or real-source mutation is inferred.
Focused database/artifact checks: 45 passed, no skips/failures/errors, 4.264 seconds.
Independent read-only static review found no actionable scoped issue. The cases
cover one FK relationship at four migration heads, not four FK shapes, and do not
prove historical-file compatibility or populated portfolio-lineage equality.
Current-version backup admission and all readiness/default boundaries persist.
No real database/backup access, archive, migration, collection or push occurred.

The isolated full code/test suite passed 5378 tests with six skips and no
failures/errors (581.109 seconds). JUnit SHA-256:
`4449059d7039e5b16c796cac54df067e5659edad8b435a25963a2d25ea3f73dc`.
Ruff, mypy (328 source files), 189 governance checks and whitespace checks pass.
Final handoff text was completed after collection; this is not verification of
an exact final publication tree, production readiness or milestone acceptance.

### December 4: Saved Legacy Receipt Consistency Verification

The separate storage API verify_legacy_archive_receipt(archive_path=...,
receipt_path=...) inspects two explicit existing, distinct regular files. It does
not publish a receipt, create an archive/directory, migrate, initialize or restore
a database. Direct symlinks and same-file/hardlink aliases reject. Receipt source,
destination and old temporary audit paths are historical labels only: none is
opened, and an archive may move without rewriting those labels.

Receipt reads request at most 256001 bytes before enforcing the 256000-byte bound.
Strict UTF-8 JSON rejects duplicate keys at every object level and nonfinite
constants. Supported reports are rebuilt with the existing integrity-report
factory, recomputing audit hashes; the original legacy guards and manifest clock,
version/hash/count checks still apply. Exact canonical JSON roundtrips reject
missing/extra fields, flag tampering and boolean/integer confusion. This v1 scope
expects producer representations and its SQLite/content versions, not a generic
backward-compatible certificate loader. Invalid payloads yield a generic error,
not user JSON or credential-like text.

The explicit archive must match the saved SHA-256 and size. Before SQLite opens
it, a bounded 20-byte header check requires rollback-format read/write versions
and absent -wal/-shm/-journal paths, including dangling symlinks. This deliberately
rejects active/WAL archives rather than relying on mode=ro, which can create
auxiliary files, or immutable=1, which could ignore a live WAL. The actual legacy
audit, table counts and sqlite-iterdump-content-v1 hash must match the reconstructed
copy receipt. Archive/receipt bytes and standalone status are observed again.
The verification clock must be aware and no earlier than its inspected evidence.

legacy_archive_verification_json reports receipt-byte/archive-content consistency
and retains the failed historical audit. receipt_origin_authenticated,
original_source_verified, recovery_run_complete and source_pit_or_execution_approved
remain false. The old receipt's receipt_persisted=false is historical producer
state and is not rewritten. Hashes can be recomputed by a forger; this check does
not authenticate authorship, original source, current loaded runtime or research
semantics. Pre/post checks are not an exclusive-writer/path-race barrier or an
atomic cross-store snapshot. Use only operator-controlled quiescent files; real
private recovery is still not authorized or accepted by these synthetic checks.

No existing engineering.py algorithm changes. The synthetic tests cover valid
populated receipts, moved archives/deleted embedded sources, actual bounded reads,
malformed/deep/duplicate/nonfinite JSON, types/versions/hashes/flags, same-count
tampering, observed byte/sidecar drift, unsafe paths and clocks. No true private
source, encrypted image, broker, account or external original data is accessed.
The next bounded step is separately reviewed receipt persistence/reconciliation,
not an implicit call to this verifier from a live operator or trading workflow.

SQLite format/sidecar rationale: [header versions](https://www.sqlite.org/fileformat.html#file_format_version_numbers)
and [read-only WAL databases](https://www.sqlite.org/wal.html#read_only_databases).

### December 4: Original-Schema Snapshot Software

This supersedes only the December 2 design's statement that no snapshot API
exists. It does not complete the proposed operator workflow or authorize a real
private-data operation. The new explicit API is
SQLiteBackupService.create_legacy_archive(source_path=..., destination_path=...).
No CLI, scheduler, new configuration switch or operator default is added.

The dedicated admission accepts exactly schema 0.8.2 with head
0010_portfolio_evidence_lineage, the known definition, valid checksum/prefix/
fingerprint/credential-column checks, integrity exactly ok and no FK violation.
It requires the original failed legacy audit and requires_migration=true; no
legacy observation is relabeled current-version passed. Unknown/current/other
historical schemas and each failed guard reject before copying. NUL text fails
the existing logical-content helper before any snapshot is created.

The method reuses SQLite backup to a fresh temporary sibling, never initializes
or migrates either file, and compares full table counts, audit identities and
sqlite-iterdump-content-v1 hashes across source, temporary copy and post-source
observations. Observed source/copy/code-file drift rejects publication. Existing
non-overwrite publication retains mode 0600 and a new destination only. Existing
create_backup/dry_run_restore and all 31 prior function/method AST bodies remain
unchanged. A later, separate dry_run_restore may migrate another new copy while
the retained historical archive bytes remain unchanged.

LegacyDatabaseArchiveManifest and database_legacy_archive_json preserve the three
original audit reports, exact snapshot SHA-256/size, definition, content hashes,
SQLite/content/model versions and ordered timezone-aware clocks normalized to UTC
in the identity. archive_id derives from those observations. The copy audit's
path identifies the temporary file as inspected, not a surviving temporary;
destination_path/archive_sha256 identify the published bytes. The engineering
module source-file fingerprint is explicitly not transitive code authentication,
full installed-runtime binding or proof that loaded bytecode matches that file.

The manifest says archive_bytes_verified=true, schema_preserved=true and
migration_applied=false, but receipt_persisted=false, recovery_run_complete=false
and source_pit_or_execution_approved=false. These are storage observations, not
an independently verified certificate. Receipt writing/reading/reverification
and an atomic-or-reconcilable operator run are separate unimplemented work. A
caller failing to retain its receipt must leave published bytes for explicit
reconciliation, not call the run complete or delete historical archives.

Pre/post observations are not an exclusive-writer barrier or cross-store atomic
snapshot; transient/reverted writes can escape observation. Source authenticity,
full inventory and operator writer coordination remain required. Ordinary caught
copy/verification exceptions clean the new temporary; process crashes, hard kills
and interpreter termination are not a crash-cleanup guarantee. Any orphan temporary
is unverified and cannot be selected as a backup implicitly.

Fifty-one new synthetic archive-method cases exercise three populated origin
variants, exact scope/guard admission, real FK/checksum/definition/NUL defects,
same-count source/copy content drift, failed copy/post audits, aliases/symlinks,
destination races, ordinary copy exceptions, module-file changes and invalid
clocks. The initial related scope passed 122 tests (9.91 seconds). Independent
follow-up found a P2 test gap: failure injection used only audit-call count and
could mask checking the wrong file. The final assertions capture the real new
temporary and require source/temporary/source paths. The strengthened related
scope passes 122 tests (8.56 seconds); static follow-up closes that finding.

The isolated full runtime implementation/pre-strengthening test tree passes
5480 tests with six skips, no failures/errors (794.70 seconds). JUnit SHA-256:
`7e18d713391ee9e61b7770aa2889031224e3330e86b5938c821c5fee7143a582`.
The two path assertions changed after full collection; the final focused rerun,
not that full run, verifies their strengthening. Ruff, mypy (329 source files),
192 governance and whitespace checks pass. Independent read-only implementation,
negative-test and wording reviews found no remaining actionable scoped issue;
they did not execute tests or authenticate private/real sources. Final verification
and handoff prose follows collection, not exact final publication-tree validation.
Source integration must check selected baseline/final hashes and preserve all
other dirty work; existing backup/restore function bodies must remain unchanged.
No real source/backup, mounted
image, source capture, broker or account is accessed. New encrypted destination,
capacity/inventory, receipt protocol and full U5/launch acceptance remain open;
PIT UNSUITABLE, production NOT_READY and execution/notifications disabled persist.

### December 3: Populated Legacy Lineage Storage Regression

Four new synthetic tests extend the public restore entry point without runtime
changes. Three 0.8.2/0010 fixtures hold one proposal, two distinct evidence
references and a provider run; scheduled/manual/unknown origin variants include
both nondefault references and null. Every stored column in those three tables
is compared after isolated migration to 0011, including fractional numeric
values, distinct IDs/status/version/hash fields and escaped/nested JSON text.
Fixture connections close before source-byte pins. Source rows, complete file
bytes, logical dump and audit identity remain unchanged, and the restored file
passes current audit with mode 0600. Reports keep migration_applied=true and
same_schema_content_verified=false, with distinct source/restored content hashes.

The fourth fixture changes exactly one evidence row to a missing proposal. Its
other integrity guards pass; the public restore rejects before the copy helper,
creates no destination/temporary database and preserves the source. This adds
the lineage-to-proposal FK shape; prior provider-check FK cases remain intact.

These are storage-only fixtures, not authoritative persisted research, Investment
or Validation artifacts. They test three tables and one migration step, not every
business table, historical head or domain invariant. They do not implement a
runtime cross-schema field/content comparison, original-schema archival boundary
or real-source authentication. The earlier empty-lineage coverage gap is narrowed,
not a claim of complete recovery acceptance. Legacy backup admission is unchanged;
real encrypted recovery still requires sufficient capacity and reviewed inventory.

Focused database/artifact checks pass 49 tests (5.14 seconds). The isolated full
code/test tree passes 5429 tests with six skips, no failures/errors (729.25 seconds).
JUnit SHA-256:
`cae305c828c5644192413e93f6369f87e8684a0fc70c0b38028a84d555c69afd`.
Ruff, mypy (329 source files), 192 governance checks and whitespace checks pass.
Independent read-only code and claim-consistency reviews found no actionable
scoped issue; neither executed the tests or authenticated private/real sources.
Final verification/handoff prose follows collection, not an exact final
publication-candidate test run. Source integration must retain all other dirty
work and verify the selected file hashes before and after patching.
No private source/backup was accessed; no runtime/default/readiness/commit/push
change. WP-LAUNCH-001 stays ready, not accepted.

### December 2: Proposed Original-Schema Archive Boundary

Status: design only under WP-LAUNCH-001 recovery maintenance. No archive API,
CLI, configuration switch or private-data operation is implemented or authorized
by this section. The next bounded software slice is synthetic implementation
and review of this boundary, not an in-place migration or real backup attempt.

The seven-source inventory has six 0.8.2/0010 sources. Existing create_backup
requires a passed current-schema audit; existing dry_run_restore migrates an
eligible legacy source into a separate copy. Neither operation currently retains
a verified original-schema archive of these six sources. Do not remove the
create_backup guard, relabel a failed legacy audit as passed, change schema
metadata manually or call a migrated copy an original-schema archive.

The proposed addition is a separately named SQLiteBackupService method and
versioned storage-only receipt. Initially admit exactly schema 0.8.2 with head
0010_portfolio_evidence_lineage and the already retained expected schema-definition
hash. Current create_backup and dry_run_restore signatures/semantics stay intact;
no implicit latest source, provider fetch, scheduler, broker or allocation access.

The proposed source admission requires requires_migration=true, integrity exactly
ok, no FK violation, valid checksum ledger and prefix, matching fingerprint and
known definition, and absent credential columns. Unknown versions/heads, missing
or mismatched metadata, lossy NUL text and any failed check stop before copying.
The receipt preserves the original audit status/error as legacy; archival
verification is a separate claim, never DatabaseAuditStatus.PASSED or readiness.

Proposed storage sequence:

1. Accept explicit source and new destination paths through the existing path
   safety checks. Reject same paths, hard-link aliases, symbolic-link destinations
   and existing destinations. Do not open a destination database before admission.
2. Audit and hash source logical content through the existing read-only helpers.
   Use SQLite's backup API for a new temporary sibling of the destination; never
   filesystem-copy a live database, its WAL or its shared-memory file.
3. Do not call SQLiteStore.initialize, migration functions, DDL or metadata writes
   in this archival path. Audit the temporary archive against the same exact
   historical schema/head and compare complete table counts, audit identity,
   schema identity and sqlite-iterdump-content-v1 logical content.
4. Re-audit/re-hash the original source before publication. Observed drift or
   any temporary-copy mismatch rejects publication and removes only the newly
   created temporary file. A post-check is not an exclusive-writer barrier or
   cross-database atomicity; the operator must separately stop/review writers.
5. Publish the verified archive with the existing non-overwrite mechanism and
   restrictive permissions. Bind the exact archive SHA-256/size, original schema,
   migration head, fingerprint/definition, source/archive/post-source audit and
   logical hashes, table counts, SQLite version, code identity and UTC clocks.
   Record schema_preserved=true and migration_applied=false; neither field is
   a research/source/PIT/strategy/trading approval.
6. The operator stores the private receipt and archive in the same approved
   encrypted run directory. File publication and receipt persistence are not an
   atomic bundle. A receipt-write failure leaves an incomplete run, not accepted
   recovery; retain already-published verified bytes for explicit reconciliation,
   never delete old archives or fabricate a successful receipt.
7. A later, separately requested dry_run_restore reads that verified archive and
   migrates only another new isolated copy. Compare archived bytes before/after,
   require current-schema integrity on the restored copy, and retain the existing
   same_schema_content_verified=false across the transition. Row-count equality
   is not populated cross-schema business-content equality.

The logical dump contract is representation/SQLite-version sensitive and rejects
embedded NUL text; it is not a canonical forensic hash. A SQLite backup need not
be byte-identical to its source file. The archive file hash identifies retained
bytes; matching logical hashes describe same-schema content at the observed
checks, not source authenticity or an unobserved history of concurrent writes.

Real-data operation additionally requires local verification of the exact new
mounted encrypted image, destination identity, restrictive access and a reviewed
capacity budget for seven archives, co-retained originals/rules/manual packets,
receipts and peak isolated restore/temporary/WAL overhead. No caller-supplied
encrypted=true flag or a directory name substitutes for mounted-image evidence.
The proposed 2 GB image remains an initial sizing suggestion, not a reservation
or complete measured requirement. Preserve the old image; request no password
in chat, resize or overwrite. A local same-Mac/cloud-backed copy does not prove
cloud upload completion, independent-device recovery or off-device durability.

Synthetic implementation acceptance must include:

| Case | Required observation |
| --- | --- |
| Valid 0.8.2 archive | Schema/head/metadata and logical content retained without initialization |
| Populated lineage/origin | Nonempty related records and nondefault origin values retained |
| Unsupported/current schema | Dedicated historical method rejects rather than changing existing APIs |
| Each failed integrity guard | Public archival entry rejects before the copy helper runs |
| Source/copy drift | Same-count content or metadata changes cannot pass |
| NUL/representation boundary | Lossy dump rejected; comparison contract/version visible |
| Destination/race/interruption | No overwrite or publication of an unverified temporary snapshot |
| Receipt failure | Run remains incomplete; verified published bytes are not silently deleted |
| Archive-to-restore | Only new restored copy migrates; archived bytes remain unchanged |
| Disabled authorities | No provider/source/PIT/research/execution/notification promotion |

None of these proposed acceptance cases has been run as an archive-method test;
the method does not yet exist. Existing recovery regressions cannot be reported
as implementation or validation of this proposal. Larger encrypted destination,
complete source inventory, real co-retention/restore and U5 acceptance stay open.

Independent read-only review found no actionable design issue. Existing related
database/artifact/deployment regressions passed 67 tests, no failures/errors/skips
(4.856 seconds). The isolated unchanged-code suite passed 5378 with six skips,
no failures/errors (584.507 seconds); JUnit SHA-256:
`0d4172186e1c0231eeea82cd429417b86d916b91de598aa1030856903b19fdc0`.
Ruff, mypy (328 files), 189 governance and whitespace checks pass. These results
do not validate the unimplemented archival boundary or its acceptance matrix.
Final handoff text follows collection, not an exact publication-candidate run.

The installed `tong-quant` console command and `python -m tong_quant` support:

```bash
tong-quant status --project-root /absolute/path/to/TongQuant_v1
tong-quant preflight --project-root /absolute/path/to/TongQuant_v1
```

`status` accepts an explicit `--config` and repeated `--config-override` paths.
`preflight` requires an explicit project root, applies the same configuration
selection and optionally audits `--database /absolute/path/to/existing.sqlite3`.
Relative paths are resolved against that root, not the caller's working directory.
Configuration, governance documents and databases remain external to the wheel;
the command does not create or migrate them.

Preflight checks Python 3.12, installed framework version, installed dependency
consistency, Git identity and a clean checkout, effective safe configuration,
governance consistency, and the existing SQLite integrity/migration/fingerprint
audit. It compares Python source hashes across the installed package, checkout
and explicit Git commit. Commit bytes are read through a Git archive in memory,
never extracted onto the filesystem.

Subprocesses have 30-second deadlines and their output/errors are not rendered.
Configuration credential fields are rejected before reporting. The report
exposes hashes and fixed diagnostic codes, not settings, database rows,
credential values or Git filenames. It does not inspect provider credentials
or make provider/broker network calls. The underlying database audit may be
expensive on large databases; schedule it during maintenance rather than treat
preflight as a low-latency liveness probe.

| Exit | Meaning |
| --- | --- |
| 0 | All scoped offline host checks passed at observation time. Not production/PIT/Paper/live approval. |
| 2 | One or more checks failed or required evidence was unavailable; or CLI arguments were invalid. |

The report always declares production/PIT readiness unassessed and Paper/live
authorization false. It is an advisory point-in-time observation, not a durable
authorization token or a service that continuously protects later operations.

## Controlled Installation

1. Review accumulated changes and obtain approval before committing/pushing.
   On the target device, use the reviewed commit in a clean dedicated clone;
   confirm remote identity separately. Do not interpret the currently dirty
   development checkout as a release candidate.
2. Build a wheel into a new external release directory, not source control:

   ```bash
   python -m pip wheel --no-deps --wheel-dir /absolute/new/release-dir /absolute/project-root
   ```

   Record its SHA-256, commit, Python/platform and build dependency versions.
   The initial macOS arm64/Python 3.12 native dependency locks are now in
   [requirements](../requirements/README.md); use the pinned build tools with
   `--no-build-isolation` for a controlled build. Artifact signing, other host
   profiles and independent target-machine qualification remain open.
3. Create a separate Python 3.12 environment and install the reviewed wheel
   with its compatible dependencies. Retain the old environment for rollback;
   do not replace the active installation in place. Provider tokens belong in
   the environment only, never TOML, SQLite, shell arguments or Git.
4. Restore approved data to an isolated path and run the documented database
   audit. A Git clone does not contain ignored databases, raw source artifacts,
   provider monitor history or local evidence bundles. Do not copy a running
   SQLite file with filesystem copy commands; use `SQLiteBackupService` and
   the [database engineering workflow](database-migrations.md) on an approved
   encrypted destination. Retain/verify referenced source artifacts separately.
   Run the [registered-artifact audit](artifact-portability-2026-10-18.md) on
   both source and destination using each database's explicit artifact root.
   Its passing result is not a complete recovery or production readiness gate.
5. Run installed `status` and `preflight` from outside the source directory.
   Keep execution/notifications disabled, strict PIT enabled, and prices
   unadjusted. Fix failed checks without weakening them or fabricating data.
6. Retain the operator-reviewed wheel/hash/configuration and database audit
   identities. A passing host check cannot replace the strategy/data/risk/
   recovery evidence in [the deployment gap plan](deployment-gap-plan-2026-10-16.md).

## Recovery and Rollback

Stop the research process before changing its selected release. Keep execution
and notifications disabled throughout. Switch back to the retained reviewed
environment and matching configuration only after checking schema compatibility.
For data recovery, perform a verified restore drill into a new path, compare
audits and migration fingerprints, and get operator review before selecting it.
Never overwrite the active source database or discard newer source evidence.
The preflight itself performs no backup, restore, migration or rollback.

## Local Verification - 2026-10-18

- Built a pure-Python research wheel and installed it into a separate temporary
  target. Both package origin and installed metadata were checked, not merely
  import success through an editable checkout.
- The installed console command ran successfully from outside the project.
- The wheel contains package code/metadata only, with no local SQLite, bytecode,
  virtual environment, raw data or provider artifacts.
- Local offline preflight remains blocked by the dirty checkout and its code
  not matching the current committed baseline. Runtime/checkout byte matching,
  configuration safety, dependency health and operational database audit pass.
  The database content audit hash remains
  `fce73cf7f000c105b6aa96b12d108f4aba3d34805fdfd02f608e116b564133a0`.
- CI now builds a wheel, installs it into an isolated target, checks installed
  origin/version and runs the console command outside checkout. These new CI
  steps have not run remotely because changes have not been pushed.
- Local smoke artifact: 210 wheel members; SHA-256
  `4c74bf77ce81df84c02b840ef863800649d62801be47deb8244769a75d2d7ff6`.
  This is an unreviewed temporary development build, not a signed release.
- Full pytest: 862 passed, 6 skipped, including 22 new preflight/CLI/identity
  regression cases. Ruff, mypy (219 source/script files), governance and
  whitespace checks pass. No schema change; all changes remain uncommitted
  and unpushed. The business database content audit is unchanged.

Local installation reused the project's already installed runtime dependencies;
this first smoke slice was not a clean-machine dependency-resolution test. The
subsequent [dependency baseline](dependency-baseline-2026-10-18.md) records a
fresh venv installation without borrowed site packages. No cloud/system service,
broker, simulated ledger or live trading process was deployed.

## Next Release Gates

Review and commit the accumulated changes; reproduce the wheel from that clean
commit; qualify dependency profiles on each target host; verify encrypted backup and
restore plus artifact portability. Continue the trusted-input/real-strategy
chain and governed Paper work in parallel. A finalized runtime installation
cannot make an unvalidated strategy or UNSUITABLE historical data deployable
for real money.
