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
