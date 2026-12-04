# Tong Quant Architecture Overview

December 2 research extension: the Korean pullback observer reuses checked daily
bars, technical diagnostics and a research WATCH Signal with a separate disabled
market policy. No automatic report/display/strategy/execution edge is added.
The owner's cross-horizon and growth-plus-hedging design requirements are in
investment-principles-v1.zh-CN.md. Existing ResearchModule/Validation protocols
are reusable foundations; the strategies package is still a placeholder, not a
complete plugin loader or order/fill simulator. Joint horizon qualification,
portfolio-hedge validation and automatic display mounting remain future work.

November 16 MSFT dimension proposal: retained source/body verification -> one-off
expanded-name/context/ancestor inventory -> explicit source/dimension binding
design, not runtime parsing or source admission. Six axes/17 pair observations
show why tag/period-only selection and free-text statement scope cannot qualify
future dimensional inputs. No new domain/report/schema/score dependency exists.
See proposals/msft-dimensional-context-review-v1.zh-CN.md for scope and open gates.

November 16 SEC exclusions: unchanged retained-body verifier and numeric subset
-> opt-in, versioned structural inventory of rejected occurrences -> existing
read-only SEC CLI. Original default receipts/period comparisons are preserved.
Context and ancestor/target observations can overlap; no excluded values are
accepted and no new scoring/ResearchReport/schema edge exists. See the existing
SEC body review and MSFT thesis specifications for the real scoped audit.

November 16 comparison display repair: unchanged original price/Nasdaq receipts
-> context/boolean-consistency validation -> v7 optional date-comparison labels.
Future, missing, out-of-span and intraday-unknown cases remain unassessed, never
raw false-as-success. No new domain/schema/source/scoring edge; old JSON/hashes,
stored v6 notes and no-source default views remain unchanged.

November 15 explicit Nasdaq co-review: price snapshot + explicitly selected
retained calendar DB/root/year/age policy -> original-body/source-age reader ->
price-hash-bound receipt -> optional v6 Chinese diagnostic. Same-store reads
share the price snapshot; separate stores share only a cutoff. Full nested
provenance, native early-close times and stale/failed observations stay visible.
No lossy TradingSession conversion, inferred calendar, indicator/coverage change,
source admission or trading authority. See the existing Nasdaq source record.

November 15 annual calendar coverage: original daily series plus same-snapshot
market calendar declarations -> existing date comparison extended to years ->
source-hash/parent/cutoff-bound coverage v2 -> optional v5 gap summary. No exchange
calendar is inferred or imported from another database, and unknown legacy trust
cannot become source approval. Existing indicators and prior coverage/default
outputs stay unchanged. This exposes a source gap; it does not close that gap.

November 15 optional timeframe alignment: the same checked daily series and
calendar receipt -> separate ended weekly/monthly/yearly SMA/MACD/KDJ -> dated,
unscored comparison metadata -> v4 Chinese diagnostic. No new data source or
independent vote is created. Raw source observations, retrieval availability and
calendar boundaries remain distinct; exchange-close/freshness/decision admission
stays false or unassessed. Prior month/year receipts and default views are unchanged.

November 15 long-horizon observations: checked original daily versions -> local
ended month/year buckets -> existing SMA/MACD/KDJ -> optional unscored CLI JSON
and context/hash-checked Chinese note. No synthetic daily Bar is manufactured;
KDJ accepts a small read-only OHLC protocol. Default outputs are unchanged.
Missing/suspended ended periods and known missing months within years block
calculations, while unended periods remain excluded. Session/action/source
qualification and cross-timeframe investment validation remain open; no trading
or schema edge is added. See long-horizon-observations-2026-11-15.zh-CN.md.

November 15 thesis declaration integration: explicit request-bound plan -> the
existing report builder -> existing assessment features -> transactional report
storage -> historical report reconstruction. New opt-in report version only;
default report bytes and domain/Request/Report schemas remain unchanged. All such
reports are INCOMPLETE and cannot obtain InvestmentScore; future references are
rejected before publication. This is structural declaration diagnostics, not
source verification, business-thesis evaluation, a new CLI or trading authority.
See proposals/msft-holding-thesis-validation-v1.zh-CN.md for the bounded contract.

November 9: the existing single-equity Markdown view checks all child cutoffs
against the price cutoff as actual UTC instants. New view version v2-utc-context
rejects DST-fold mismatches and accepts equivalent aware labels; no new domain
model, source, schema or trading edge. Original JSON and retained v1 files remain
unchanged; regenerated Markdown has a new version/hash, not upgraded authority.

November 8 [Turtle price observations](turtle-price-observations-2026-11-08.md):
checked original daily bars -> shared private Trend price geometry -> opt-in
unscored JSON/Chinese view. Full Trend outputs/default receipts stay exact;
sentiment/industry remain missing and no full setup approval follows. No new
domain report, source, schema, strategy threshold or trading edge.

November 8 [single-equity usability](single-equity-usability-2026-11-08.zh-CN.md):
existing fixed-cutoff overseas diagnostic -> optional application-layer Chinese
Markdown view, with original JSON default and no capture in view mode. No second
ResearchReport, decision/scoring policy, database schema or trading edge. Real
NVDA evidence demonstrates this limited read-only workflow, not strategy admission.

November 8 [research confidence clocks](research-confidence-utc-2026-11-08.md):
existing evidence -> aware actual-UTC visibility/maxima -> prospective versioned
confidence -> the same ResearchReport/SQLite/reconstruction path. Preserve explicit
legacy methods, original timestamps and old records. No formula, schema, source,
strategy or trading edge; helper integrity is not provider/PIT qualification.

November 8 [Nasdaq source age](nasdaq-calendar-freshness-2026-11-08.md): existing
offline retained-body verification -> optional exact UTC capture-age limit ->
hash-bound freshness receipt. Stale/unsupported rows remain observed, not current
inputs; no latest-failure fallback or automatic refresh. Old default v1 output
is unchanged/UNASSESSED. No new schema, provider, strategy or trading edge.

November 7 [US session/calendar proposal](proposals/us-regular-session-calendar-v1.md):
source/policy/operative-date receipts -> proposed ordinary regular-session plan ->
proposed venue/session-qualified price coverage, preserving original timestamps,
early closes, trust/precision and trade-date semantics. This is design only, not
a new runtime dependency/model/schema or source capture. A reviewed future-hours
notice cannot activate a session or reinterpret existing civil-date diagnostics.
Regular-only research remains a possible scoped path; overnight support is absent.

November 7 [Nasdaq explicit source](nasdaq-calendar-source-2026-11-07.md):
fixed bounded public HTTPS body -> standard-library strict schedule table parser
-> original-body/versioned-envelope evidence -> existing neutral ingestion and
artifact/batch repositories -> exact-cutoff offline snapshot reconstruction.
Partial explicit closure/early-close declarations only; LOW/retrieval-time, no
canonical calendar insertion, source/strategy qualification or old visibility.
Manual CLI exclusively reserves a new diagnostic DB and never migrates an existing
file. No automated worker/monitor, schema/default or trading edge is added.

November 6 [calendar declaration coverage](calendar-declaration-coverage-2026-11-06.md):
original daily/calendar receipt + existing TradingSession versions -> strict UTC/
source validation -> market-local declared-date comparisons -> optional same-SQL-
snapshot read-only display. Unknown/closed-conflict/missing/suspension states stay
distinct. Calendar trust and precision remain UNKNOWN, exchange binding unverified;
no source/session/PIT/scoring authority. SQLite calendar flags now reject lossy
write conversion and malformed truthy read values, without schema or old-row
rewrite. Original calendar receipt and legacy scores/default paths are unchanged.

November 6 [calendar period observations](calendar-period-diagnostics-2026-11-06.md):
original visible daily tuples -> shared checked chronology/version selector ->
separate suspension-preserving market-local week/month Decimal aggregates ->
optional read-only global diagnostic. Missing/unended/suspended buckets remain
explicit; calendar ended never implies session coverage, source or PIT approval.
No research score or old records are replaced. New Technical assessments label
legacy 5/21-interval and configured range proxies explicitly, prospectively v0.5.5.
No schema, collector, order, broker, portfolio or notification edge is added.

November 6 [SEC period research binding](us-sec-research-binding-2026-11-06.md):
existing exact-period reader -> immutable copied SECPeriodResearchInput ->
ResearchContext validation -> existing Financial assessment feature JSON ->
single official report/atomic repository -> unchanged reconstruction mechanism.
Explicit US equity/cutoff/sector binding is unverified identity, not canonical
facts or admitted accounting. Failed states remain available only at read cutoff,
unscored and incomplete. No source/schema/default/trading edge or old-record
upgrade. Financial model version advances prospectively to v0.5.22.

November 6 [US exact SEC periods](us-sec-period-inputs-2026-11-06.md):
explicit immutable native tag/date selections -> existing retained SEC body/
catalog/concept reader -> exact context/occurrence diagnostics -> optional v3
global technical display. Instant/flow, 52/53-week dates and unresolved scope
remain distinct; no annual/quarter inference, duplicate aggregation or aliases.
Old source/CLI paths are unchanged unless selected. No schema, official report,
financial policy, score, validation or trading edge is added.

November 6 [US issuer declarations](us-issuer-declarations-2026-11-06.md):
existing retained SEC catalog -> exact envelope/registry/batch reconstruction ->
bounded raw ticker declarations -> explicit symbol comparison -> optional global
technical display. Catalog/claims share one SQL snapshot and actual cutoff;
exchange arrays remain unpaired. Old source normalizers/records and default
display outputs are unchanged. Match remains unverified issuer-level evidence,
not historical security identity, financial policy, score or trading approval.

November 5 [US-first read-only increment](us-readonly-delivery-2026-11-05.zh-CN.md):
existing global technical CLI -> retained Yahoo price/native financial readers +
explicit SEC body/catalog/concept reader -> same-cutoff diagnostic JSON. Shared
database reads are atomic SQL snapshots; separate files share only a cutoff.
No ticker/CIK inference, canonical financial mapping, new report model, score or
trade path. Latest failures/conflicts remain visible; same-origin agreement is
not calibration. Additive opt-in display version only, old no-SEC output unchanged.
November 30 is a delivery target, not readiness promotion or a four-market waiver.

November 5 [prepared local ownership](prepared-resource-ownership-2026-11-05.md):
explicit private empty coordinator -> immutable metadata pins -> exclusive
nonblocking OS flock -> process/session validation -> descriptor close only.
Fork children lose copied ownership without unlocking the parent; uncertain
release quarantines process reuse. This owns one cooperative inode, not a complete
resource set or space reservation. No file provisioning, collector wiring, DB
schema/default, source or trading change. Group mapping and supervisor recovery
remain open.

November 5 [committed fetch lease guard](refresh-fetch-lease-guard-2026-11-05.md):
typed lease outside caller-store context -> new read-only snapshot -> current
metadata/plan/job/attempt FETCHING identity and UTC bounds. No new record or
download. Context-local connection visibility is not a global lock; subsequent
handoffs still require fencing. RETAINING guards stay transaction-compatible.
No runtime collector, resource reservation, schema/default or trading change.

November 5 [one-shot admission/recovery design](proposals/one-shot-refresh-admission-v1.md):
proposed cooperative multi-resource ownership -> fresh capacity checks -> durable
CAS claim -> bounded single capture -> fixed-batch ingestion -> exact receipt
inspection -> safe descriptor release. Not implemented or activated. A synthetic
concurrent preflight example demonstrates observation cannot reserve joint capacity.
Fork/child cleanup, external writers, staging/DB budgets and cross-store recovery
remain explicit gates. No runtime/schema/default/source or trading change.

November 4 [read-only capacity preflight](artifact-capacity-preflight-2026-11-04.md):
explicit immutable budgets + one declared artifact size -> bounded no-follow
single-volume metadata inventory (including unregistered/temp/hard-linked names)
-> conservative free-space and logical-budget diagnostics. Partial/unsafe/changed
scans remain non-successful with unknown totals. No file-body reads, deletion,
reservation, enforced quota or existing-writer integration. All authorities false;
serialized admission/recovery remains required before bounded one-shot capture.

November 4 [read-only exact refresh inspection](refresh-reconciliation-2026-11-04.md):
job -> immutable scope/attempt -> exact batch -> raw/evidence/observations ->
explicit artifact references -> shared secure byte audit. Schema checks and all
relational reads share one snapshot; files remain non-atomic. Original registry
ownership can predate this batch but cannot be missing. Shared parameter/status
helpers avoid read/write contract drift. No search-based substitution, repair,
checkpoint, source admission, collection activation or trading change.

November 4 [shared original rollback retention](artifact-rollback-retention-2026-11-04.md):
content-addressed put -> independent DB registration; failed attempts abandon
their receipt without deleting published shared bytes. A created flag is not
exclusive ownership. Failed DB publication remains rolled back; unregistered
files stay unqualified pending reconciliation. No automatic GC, schema/default
or source/trading admission change. Disk limits, global reference inventory and
cross-store/restore acceptance remain open before unattended capture.

November 3 [durable refresh ledger](refresh-ledger-persistence-2026-11-03.md):
offline plan -> persisted CAS claim -> bounded capture (worker pending) -> retaining
-> optional typed ingestion association -> atomic batch/evidence/attempt commit
-> reconciliation required. Dedicated repository reuses store connections and
transactions. Migration 0011 / schema 0.8.3; old checksums/SCHEMA unchanged,
retained user DBs not upgraded. No completion checkpoint or trading admission.
[Reviewed GitHub sync](github-reviewed-sync-2026-11-03.md) runs separately in
this chat; a scheduled code sync is not autonomous data refresh or data backup.

November 3 [refresh attempt contract](refresh-attempt-contract-2026-11-03.md):
explicit lease/policy/time -> pure immutable phase/outcome transitions -> bounded
fetch retry or reconciliation-required state. No database claim, ingestion hook,
checkpoint or worker is activated. Current-value ownership is not persistent CAS.
The [ledger proposal](proposals/data-refresh-ledger-v1.zh-CN.md) requires dedicated
tables, atomic typed batch association, recovery and fingerprint/backup tests;
schema/migration head remain unchanged. No trading or research-admission edge.

November 3 [dual operating modes](ai-assisted-and-independent-operation.zh-CN.md):
AI/human interaction and future independent data/rule runs share official research,
validation and risk gates; language cannot authorize trading or mutate strategies.
The [A-share static refresh bridge](akshare-offline-refresh-bridge-2026-11-03.md)
adds declared equity scope -> existing DailyBarRequest with explicit NONE and
versioned routing/fetch/normalization context. Yahoo keeps ProviderDatasetRequest;
post-capture AKShare evidence requests remain distinct. No collection, persistence,
scheduler, current listing/source/sector admission or trading change. Plan v2 only.

November 3 [offline refresh planner](offline-data-refresh-plan-2026-11-03.md):
bounded explicit scopes + UTC cutoff + local Git context -> existing static Yahoo
request validators -> deterministic JSON plan, preserving unsupported bridges.
No fetch, database, schedule, provider permission test or research/trading edge.
All authority flags false; observation/calendar/due/freshness knowledge absent.
AKShare's legacy ingestion remains separate. Additive plan version only; no schema.
Next: reviewed source bridges and durable attempts before one-shot collection.

November 3 [automated refresh design](proposals/automated-data-refresh-v1.zh-CN.md):
explicit watchlist/scope -> offline plan -> proposed durable job/attempt supervisor
-> existing bounded providers/ingestion -> retained unqualified evidence -> changed
research-input list. Scheduler activation and financial/research admission are
separate gates. Current ingestion batches are not pre-fetch attempt/lease records;
no response cannot be represented by a fabricated provider hash. Design only,
no runtime/schema/default/schedule or trading change. Existing monitor is not daily
universe refresh. Next: bounded planner and audited crash-safe one-shot worker.

November 2 [original document freshness](original-document-freshness-2026-11-02.md):
immutable original-review receipts + shared configured report/source limits ->
separate calendar/UTC age diagnostics -> existing Financial/report persistence
and opt-in read-only co-display. Re-review cannot refresh source/period; missing
inputs stay unknown. Zero limits do not admit freshness. No new report/schema/
provider or trading path. Financial version financial-v0.5.21-document-freshness;
default config gains maximum_source_age_seconds=0 with changed configuration identity.

October 31 [read-only ratio selection](readonly-ratio-source-selection-2026-10-31.md):
existing technical CLI -> explicit primary/supplemental URLs -> one review-store
snapshot -> immutable exact ratio readers -> separate versioned co-display panel
inside existing combined hash. Old no-ratio outputs remain unchanged; separate
database files do not become atomic. No official report/score/source/PIT/trading
admission, schema change or new provider. Panel version global-review-ratio-display-v1.

October 31 [multi-document ratio research](multi-document-ratio-research-2026-10-31.md):
existing exact readers -> primary + bounded immutable supplemental receipts in
ResearchContext -> distinct canonically ordered Financial features -> single
official report/reconstruction. Same equity/cutoff/sector and unique document
checks precede run writes; missing/failed states survive. No row merging,
primary-question fallback, cross-PDF equations, score/PIT/schema or trading
admission. Financial version financial-v0.5.20-multi-document-ratios.

October 31 [separate bank liquidity source](bank-liquidity-source-evidence-2026-10-31.md):
existing bounded Maybank PDF capture -> separate source-pinned three-row ratio
review -> exact reader/immutable ratio research slot. No runtime/schema changes.
Rolling LCR remains unknown basis, not instant arithmetic; cross-document scope,
aggregation, freshness, formula and scoring admission stay unresolved. Existing
Financial Statements editions remain unchanged; no policy/PIT/trading promotion.

October 31 [cross-receipt ratio arithmetic](manual-ratio-arithmetic-2026-10-31.md):
existing immutable money/ratio receipts + exact two-review source plan -> bounded
instant-percent equation diagnostics -> existing Financial JSON/hash features and
report reconstruction beside Technical. Exact/rounded residuals stay separate;
no formula, regulatory scope, source/policy/score/PIT or trading admission. No schema.

October 31 [bank capital/equity source editions](bank-capital-equity-evidence-2026-10-31.md):
same retained PDF -> preserved new monetary/ratio review editions -> explicit new
draft plan pins -> existing immutable research inputs and unqualified questions.
No runtime/model/schema change or implicit capital/equity/net-loan alias. Old
receipts remain reproducible; selected narrative cannot populate numeric LCR.

October 30 [original ratios in research](original-ratio-research-binding-2026-10-30.md):
exact ratio reader -> distinct immutable ReviewedRatioResearchInput -> existing
ResearchContext/Financial -> existing report JSON/SQLite reconstruction alongside
Technical/native/monetary context. Explicit row questions preserve unknown metric
definitions; no formulas, bank-plan credit, source/score/PIT approval or new schema.
Copied receipts validate before run writes but do not requery live sources.

October 29 [original bank percentages](global-bank-ratio-evidence-2026-10-29.md):
retained PDF -> independent GlobalRatioReview/Adapter -> existing provider-neutral
ingestion/artifacts/SQLite -> exact source-pinned percentage reader. Original
percent/period/definition notes cannot alias monetary facts, China YTD ROE or an
admitted bank policy. No source/score/PIT authority, new schema or trading edge.
Official ratio ResearchContext/checklist binding remains a separate bounded slice.

October 29 [same-filing annual changes](manual-income-comparatives-2026-10-29.md):
new preserved manual review edition -> explicit new source-pinned bank plan ->
typed immutable receipt -> bounded annual descriptive comparisons in existing
CLI/Financial features. Historical receipts remain exact; no automatic rebinding,
canonical mapping, score, migration or trading dependency. Comparatives do not
establish the information available in the original historical year.

October 29 [draft bank document coverage](bank-source-input-coverage-2026-10-29.md):
exact immutable manual receipt + explicit versioned source-pinned questions ->
annotation/missing/unsupported/external diagnostics -> existing global CLI and
unscored Financial report features. No new engine, schema, outcome model or
canonical metrics. Plan/receipt/output hashes bind context, not source truth.

October 29 [reviewed-document research binding](reviewed-document-research-binding-2026-10-29.md):
exact retained manual reader -> immutable copied receipt -> existing ResearchContext
-> unscored Financial features alongside Technical -> existing report JSON and
SQLite reconstruction. No new report/domain outcome/schema. Source identity and
UTC/row integrity revalidate before writes; an immutable receipt is not a live
requery, independent authentication, sector policy or source/score/PIT approval.

October 28 [bank income arithmetic](bank-income-arithmetic-2026-10-28.md): exact
source-pinned manual receipts -> strict existing review-model reconstruction ->
explicit signed same-column sums -> diagnostic hash in existing technical CLI.
New 15-row statement review appends existing neutral evidence, preserving older
editions/receipts. No new schema/domain model/provider, inferred accounting
mapping, score or trading dependency. Arithmetic is not source verification.

October 28 [explicit native/manual candidate review](global-native-manual-candidates-2026-10-28.md):
existing exact same-cutoff financial/manual readers -> caller-declared candidate
pairs -> hash-bound scope/period/unit/precision/revision gap diagnostics in the
existing technical CLI. No inferred mappings, nearest-value selection, numeric
consistency or scoring admission. Default output and existing source versions
stay unchanged; no database/domain/trading dependencies are introduced.

October 28 [technical/reviewed-filing co-display](global-review-display-2026-10-28.md):
existing exact price/native-financial readers + optional source-pinned manual
reader -> same-cutoff diagnostic in the existing CLI -> versioned combined hash.
No new engine, official report or schema. Same-file reads reuse a snapshot;
separate files explicitly do not claim atomicity. Source statuses and currency
labels remain independent and unqualified, never automatic field/valuation/score
admission. Provider integration inventory distinguishes code from real permissions.

October 28 [overseas monetary review](global-document-manual-review-2026-10-28.md):
explicit source-pinned manual plan -> current retained PDF check -> actual recording
time -> existing neutral evidence persistence -> exact review reconstruction and
same-snapshot parent recheck. Native labels/scope/column/unit/period/page annotations
remain unqualified, missing cells null. No canonical alias, financial score,
ResearchReport duplication or schema/dependency/trading layer change. Review/write
race can invalidate use; source pins never rebind automatically.

October 28 [HK/MY primary PDFs](hk-my-primary-documents-2026-10-28.md):
explicit fixed-host PDF request with unverified annotations -> bounded transport
-> original bytes/envelope -> existing neutral ingestion and evidence storage ->
exact explicit-document snapshot read. No numeric extraction, domain model,
schema, scoring or trading dependency. Official-domain capture and manual page
inspection cannot promote issuer identity, publication, accounting or PIT truth.

October 27 [SEC primary-body subset](sec-body-numeric-review-2026-10-27.md):
verified catalog -> explicit pinned periodic document -> bounded original bytes
inside one envelope -> existing evidence/artifact/batch persistence -> exact
same-snapshot reconstruction -> bounded Inline XBRL subset -> same-accession API
numeric correspondence. Body/envelope hashes are distinct; unsupported facts
remain visible. No schemas/scripts/entities/redirects execute. Agreement is
same-origin and unqualified, never independent calibration, source admission,
accounting certification or financial scoring. No new schema/domain/trading layer.

October 27 [SEC older-page references](sec-older-pages-2026-10-27.md):
verified recent catalog -> explicit parent-pinned page request -> shared SEC
transport/neutral persistence -> exact page/parent reconstruction -> bounded
archive view -> opt-in concept reference matching. Default recent-only contracts
remain exact; page-v1 extrema checks remain reproducible while v2 uses declared
interval containment. Failed/mismatched pages and cross-page duplicates cannot
silently become usable history. No schema, canonical facts, report, score or
trading dependency; actual source/accounting and historical gates remain open.

October 27 [SEC XBRL concept references](sec-concept-evidence-2026-10-27.md):
explicit CIK/taxonomy/tag -> shared bounded SEC transport -> existing neutral
evidence/artifact storage -> exact retained reconstruction + same-snapshot filing
catalog -> reference diagnostics. Native units/periods/accessions and conflicting
or missing rows remain separate. No canonical aliases, latest-value ranking,
another report model, schema change, numeric corroboration or scoring admission.
Existing metadata v1/v2 receipts remain exact; actual retrieval stays availability.

October 27 [SEC issuer-disclosure evidence](sec-filing-evidence-2026-10-27.md):
explicit CIK -> bounded SEC submissions capture -> existing neutral evidence/
artifact/batch persistence -> retained-snapshot reconstruction -> read-only CLI.
Contact identity stays transient/environment-only; no redirect, ticker guess or
financial-fact mapping is introduced. V2 form-aware report-date labels fix a real
prospective-event false quarantine while preserving exact v1 reconstruction.
Acceptance is not public availability; LOW/retrieval-time and uncaptured older
pages remain explicit. No schema, official score/replay or trading dependency.

October 27 [native Financial research binding](native-financial-research-binding-2026-10-27.md):
verified retained reader -> immutable NativeFinancialResearchInput -> existing
ResearchContext -> FinancialResearchModule -> existing ResearchAssessment features
-> ResearchReport/SQLite reconstruction. Receipt and review JSON/hashes preserve
unqualified evidence/missing states without canonical facts or another model.
No admitted Financial score/InvestmentScore, schema change or replay eligibility;
real official runs still require independent screened-queue lineage. Native
receipt trust/sector labels cannot grant authority, even with recomputed hashes.

October 27 [native financial changes and sector questions](global-native-sector-review-2026-10-27.md):
existing read_global_fundamental_inputs receipt -> pure native_review -> optional
combined CLI diagnostic. Context/checksum/time and latest-period compatibility
checks precede Decimal amount arithmetic. Sector-specific four-dimension research
questions remain unadmitted and unknown, not Financial/InvestmentScore policies.
No new report model, repository, provider, schema or execution dependency; original
receipts/China same-filing contracts are unchanged. Public hashes cannot grant
source authentication or strategy admission.

October 27 [native global financial input context](global-native-financial-inputs-2026-10-27.md):
YahooFundamentalSnapshotAdapter -> existing neutral evidence/artifact ingestion ->
read_global_fundamental_inputs -> optional combined technical diagnostic at one
SQLite snapshot/cutoff. Shared retained_snapshot verifies reconstruction/ownership
for global prices and financials; Yahoo identity routing is shared separately.
Native annual labels/currencies/unknown release/revision/accounting semantics
remain outside canonical FundamentalFact and official Financial scoring. Existing
price hashes/versions remain exact. No table, official model, broker or execution
dependency is added; caller sector labels and same-currency labels grant nothing.

October 27 [global price-to-technical bridge](global-price-technical-bridge-2026-10-27.md):
YahooGlobalSnapshotAdapter -> existing neutral evidence/artifact ingestion ->
read-only GlobalPriceInputs -> existing technical_diagnostics, with explicit
capture versus fixed-cutoff CLI read. New snapshot dataset/version preserves
legacy Yahoo calibration/monitor identities; it is not an independent provider.
Reconstructed native-price bars are transient exploratory inputs, not canonical
or PIT-qualified data, scored research or a second ResearchReport. Current local
date, malformed/latest failure/ties/source ownership and age blocks stay visible.
The shared HTTP client bounds response reads. No new table or trading dependency.

October 27 [confirmed read-only release scope](four-market-readonly-release-2026-10-27.zh-CN.md):
China A, US, Hong Kong and Malaysia, both financial and nonfinancial equities,
share the existing official research/assessment/validation contracts. Tong's
scope confirmation supersedes the earlier China-A nonfinancial-only proposal,
not source/sector/strategy admission. The six delivery acceptance groups remain
under WP-LAUNCH-001; the previous narrow-pilot effort estimate is not applicable.
The matrix preserves shared Technical/Trend versus A-share-only Pattern, missing
Style/weekly-monthly/intraday coverage, and separate bank/securities/insurance
definitions. Global Yahoo evidence is not qualified canonical market data.
Synthetic cross-market tests exercise existing calculations only. No new runtime
model, schema, scoring rule, provider or live/Paper path is introduced.

October 27 [nonfinancial input checklist](nonfinancial-input-checklist-2026-10-27.md):
`research.financial.nonfinancial_inputs` checks selected group/CNY/ratio/quarter
semantics and actual-UTC latest versions from FinancialInputSnapshot. Requested,
missing, rejected/unsupported/ambiguous, semantic/period mismatch and observed-
unqualified states remain separate, as do report-age and availability-age data.
Existing financial configuration supplies age policy; the combined CLI optionally
pins a target quarter. Official Financial assessments retain the full checklist
and policy hash in existing features JSON. No new ResearchReport, repository,
schema, provider, score or admission path is introduced; source/sector scoring
and current share/action/valuation evidence remain independently required.

October 27 [financial snapshot UTC integrity](financial-snapshot-utc-2026-10-27.md):
existing FundamentalFact chronology and FinancialInputSnapshot admission/context/
hash revalidation compare actual UTC instants. A conservative UTC date guard
removes caller-timezone-dependent period bounds without defining market calendars.
Bank/nonfinancial latest selection follows actual availability then revision;
later rejection cannot select old favorable values, and ties remain ambiguous.
Runtime versions distinguish changed semantics; original source packets, SQLite
schema/rows, official report model and disabled scoring/live gates are unchanged.
No new provider, repository, score or trading dependency is introduced.

October 26 [manual share-action document review](share-action-review-2026-10-26.md):
`data.share_action_reviews` defines explicit scope/kind/stage/whole-share/date
annotations, outside canonical facts/actions and official ResearchReport models.
`data.reviewed_filing_source` centralizes retained CNInfo byte/registry/batch/UTC
binding for these and dated share-count reviews; successful legacy share-count
receipts remain unchanged. Inventory v2 joins only explicitly supplied exact-PDF
reviews, retains unmatched inputs and labels event relation to the base interval.
The combined CLI remains read-only; no provider, schema, execution or scoring
dependency is added. Reported completion is a manual claim, not independent
implementation evidence, issuer delta or full continuity qualification.

October 26 [share-continuity disclosure inventory](share-continuity-inventory-2026-10-26.md):
`data.share_continuity_inputs` joins the explicit base share review to visible
CNInfo metadata in one read snapshot, checking actual UTC capture/completion and
record/batch ownership before title-review tagging. Duplicate versions/rejections
remain visible; publication windows and empty/untagged lists cannot prove complete
effective-date continuity or no changes. Initial v1 emitted an unreviewed document
inventory; v2 above adds explicit manual reviews, not another ResearchQueue or
share ledger. Existing
neutral captures supply metadata/targeted PDFs; schema, scoring, Paper/live gates
and other provider consumers are unchanged and require independent review.

October 26 [dated issuer share-count review](share-count-review-2026-10-26.md):
`data.share_capital_inputs` separates immutable manual whole-share/issuer/period
annotations from group monetary Financial facts. Its read-only inspection checks
retained CNInfo bytes/registry/completed batch and UTC review visibility, binding
the review/source/cutoff into identity. The combined CLI opts in explicitly; no
SDK, new Provider, canonical table write or alternate ResearchReport is added.
Current continuity remains unqualified; missing/conflicting components and LOW/
retrieval-time ceilings stay visible. Unrestricted is not index free float and
CNY share capital is not shares. No schema/scoring/valuation/readiness change.

October 26 [daily refresh and suspension guard](daily-refresh-suspension-guard-2026-10-26.md):
the shared selector offers an explicit current-assessment latest-active check;
historical selection remains unchanged. Technical, Trend and Pattern opt in, and
direct diagnostics consume original context with hash-bound suspension/timestamp
visibility rather than prefiltered old closes. Latest suspension yields no score
and incomplete persisted report/InvestmentAssessment; old rows stay intact.
New module/calculation versions change no schema or stored historical report.
Real neutral ingestion refreshes 002624 to October 23 with retrieval-time/LOW
evidence and 678 exact frame-reconstructed rows; software/source checks cannot
promote PIT, financial/strategy qualification, Paper or live authority.

October 26 [common-cutoff price input alignment](price-input-alignment-2026-10-26.md):
the combined candidate CLI consumes retained Yahoo price evidence alongside
existing Financial/technical/market-value diagnostics in one read snapshot.
`research.technical.quote_alignment` calls the exact source-bound reader,
validates supplied equity bars and binds full row/quote/policy identities. UTC
quote/capture/bar age and Shanghai date comparisons preserve missing/unsupported/
failed/tied/suspended inputs. Different dates are not provider conflicts; same-
date snapshot/close arithmetic is not independent consistency or valuation.
This stays read-only and diagnostic, not an admitted ResearchReport/scoring path.
No schema, provider capture, trust/readiness promotion or trading change.

October 25 [Yahoo China price evidence](yahoo-china-quote-evidence-2026-10-25.md):
the scoped YahooChinaQuoteEvidenceAdapter uses the existing Provider interface
and neutral evidence/artifact ingestion for a distinct price-only dataset.
quote_evidence provides one-snapshot reconstruction with exact retained decoded
content, artifact/batch ownership and cutoff checks, plus explicit failure/tie
handling. The capture/read-only CLI does not populate canonical bars/facts or
automatically feed research/scoring. Global Yahoo capabilities, existing market-
value inputs, schema and Tushare stay unchanged. One actual LOW/retrieval-time
price is retained; shares/market values, source/clock/session qualification and
transport hardening remain open. No live/Portfolio/Notification dependencies.

October 25 [provider ingestion UTC integrity](provider-ingestion-utc-integrity-2026-10-25.md):
existing provider-neutral contracts recheck child chronology and actual UTC
retrieval binding. Neutral ingestion validates returned batches and strict
availability/event/publication cutoffs before file/SQLite/canonical publication;
timezone-aware completion and IngestionBatch chronology also use UTC. The runtime
timing marker is centralized separately from unchanged evidence/packet identities.
Relaxed PIT cannot bypass chronology or trust ceilings. Schema, retained data,
source qualification and live gates are unchanged; other temporal consumers still
require separate review. Tushare transport stays frozen.

October 24 [research input UTC integrity](research-input-utc-integrity-2026-10-24.md):
ResearchContext visibility and fundamental version keys use actual UTC instants
before persisted runs. Shared daily selection keys/sorts revisions in UTC and
retains latest suspension/intraday rejection. Financial latest diagnostics and
availability maxima, plus technical diagnostic timestamp output, share UTC
ordering. Folded local labels cannot leak later inputs or alias revisions.
Existing report/module versions advance; original records/schema, source trust,
financial admission and disabled live gates are unchanged. Other temporal
consumers still require independent audit; no global PIT certification follows.

October 24 [market-value research binding](market-value-research-binding-2026-10-24.md):
the source-neutral optional MarketValueInputSnapshot enters existing ResearchContext,
FinancialResearchModule and official ResearchReport/SQLite features. Exact cutoff,
equity identity and mutation checks precede persisted runs. Matching v2 hashes bind
all supplied daily-bar content and explicit quote/capture/bar age policy, including
when quotes are unavailable. Latest suspension cannot select old active prices.
The stored diagnostic includes reasons, ages, limits, evidence and trust without
granting scoring, valuation or decision authority. Default ages stay UNASSESSED;
schema/capture contracts, source trust and live gates remain unchanged.

October 23 [market-value capture/matching](market-value-inputs-2026-10-23.md):
`providers.eastmoney_market_values` implements the existing ProviderEvidenceAdapter
interface and neutral atomic ingestion. A bounded delivered-body envelope retains
HTTP failures as observations, not zero prices or numeric coverage. Source-neutral
MarketValueInputSnapshot receipts and an explicit source verifier separate storage
consistency from unit/share-class/clock trust. The combined CLI consumes exact
source-bound current observations and unscored date/price/residual diagnostics;
failed/latest tied captures cannot resurrect old quotes. No ResearchReport,
source/sector valuation policy, scoring, canonical prices/facts, schema or trading
module changes. Real access remains UNAVAILABLE; no PE/PB/PS is computed.

October 23 [annual/trailing inputs](trailing-financial-inputs-2026-10-23.md):
`research.financial.trailing` consumes the existing FinancialInputSnapshot, not
provider SDKs. Explicit manual edition reviews bind full current/FY/prior-YTD
receipt hashes and actual review availability. Only reported annual amounts or
reviewed descriptive calendar-YTD arithmetic are emitted; defaults grant no
review. FinancialResearchModule and combined CLI retain separate original basis
and trailing diagnostics, hashes, limitations and unscored report semantics.
Two real annual inputs use the existing source-reviewed neutral ingestion;
schema/framework/source-packet versions are unchanged. No market-value, valuation
qualification, independent TTM verification, scoring or execution is introduced.

October 23 [valuation-basis diagnostics](valuation-basis-inputs-2026-10-23.md):
v7 reviewed current nonfinancial group parent equity is signed, amount-normalized
and reconstructed through the existing provider-neutral source-bound reader.
`research.financial.valuation` inspects annual earnings/revenue and parent book
bases; the official Financial module and combined read-only CLI consume those
diagnostics. Interim amounts are not annual/TTM data; absent dated equity market
value is an unimplemented input, not a provider outage. No multiples, scores,
second ResearchReport, migration or trading authority are introduced. Old review
packets remain stable; source trust/readiness are not upgraded.

October 23 [research evaluation-cutoff binding](research-assessment-cutoff-2026-10-23.md):
`research.timing.require_assessment_cutoff` is shared by direct condition reviews
and the single report builder, including condition-free reports and separate
PolicyAssessment. Logical evaluation instants must equal the request cutoff;
assessment/child future checks compare UTC instants, including DST folds.
SQLite integration retains failed-run audit/queue recovery without publishing
reports, assessments, evidence or signals. New report/condition versions distinguish
the contract; historical records, schema, data trust and live gates are unchanged.

October 22 [nonfinancial cash/balance diagnostics](nonfinancial-cash-balance-2026-10-22.md):
five explicit source-bound observations extend existing reviewed-filing ingestion
with v6 packets/receipts, retaining v1-v5 identities. The shared Financial module
and combined-input CLI consume `research.financial.nonfinancial`; same-filing
ratios and exact cash-flow reconciliation remain unscored and carry input hashes,
trust/availability labels, periods and missing/conflict states. Invalid component
checks withhold dependent cash ratios. No new report model, schema migration or
trading dependency is introduced; incomplete reports cannot issue InvestmentScore.

October 22 [nonfinancial ROE input](nonfinancial-roe-inputs-2026-10-22.md):
the existing reviewed-filing provider, neutral ingestion and source-bound reader
now support explicit signed current calendar-YTD weighted ROE in percent. V5
ratio packets and input receipts distinguish the richer contract; v1-v4 source
packet bytes stay unchanged. It flows through existing financial/combined
diagnostics, without a generic ROE/ROIC alias, annualization, sector score,
new report type, schema migration or change to trading-related modules.

October 20 [candidate-condition bridge](research-condition-bridge-2026-10-20.md):
an explicit request style joins module assessments and actual hard-screen
results in `research.conditions`, then the existing report builder persists
diagnostics in features JSON. Content-bound conditions distinguish blocked,
waiting, rejected and validation-required hypotheses without creating scores,
buy/sell actions or a second ResearchReport. Financial qualification, strategy
validation and execution gates stay independent. AKShare endpoint diagnosis is
read-only provider tooling with per-worker time bounds, not ingestion approval.

October 20 [technical implementation audit](technical-implementation-audit-2026-10-20.md):
`research.technical.indicators` -> `events` -> `diagnostics` -> existing
TechnicalResearchModule -> ResearchAssessment/ResearchReport features JSON.
The shared checked daily selector also supports a read-only diagnostic CLI.
Versioned MACD/KDJ, triple/Granville, causal startup and monotonic invalidation
features are descriptive/unscored; no investment, validation, schema or trading
boundary is bypassed. Trend requires all four confirmations; A-share Pattern
requires an actual count strictly above 3000. Full source-aware confluence,
historical size/style and seven-plus-one remain incomplete as documented.

Registered provider-byte portability is checked read-only by
`data.storage.artifact_audit`, exposed through `scripts/audit_provider_artifacts.py`.
It reads one registry snapshot and verifies explicit-root files with bounded
streaming hashes. It neither copies data nor substitutes for database integrity,
encrypted restore drills, provider trust or PIT qualification. See
[artifact portability audit](artifact-portability-2026-10-18.md).

This is the canonical current architecture for the V0.8 research platform and
its engineering-stabilization work. Milestone documents provide detail but must
not override the boundaries in this document.

## Design Decision

The shared evidence-driven helper admits only a complete declared set with
one numeric observation per name. Unknown annotations cannot alter score or
confidence but remain in original evidence/ids; missing/duplicate/nonnumeric
inputs keep reports incomplete. Policy/Industry/Value versions distinguish
the repair; Financial and direct calculated-score paths retain their separate
boundaries. This is structural admission, not source-trust promotion. See
[declared research evidence](research-evidence-admission-2026-10-20.md).

`research.financial.inputs` evaluates nine explicitly named China-A group-bank
requirements against the exact typed receipt. Missing, not requested, rejected,
unsupported, ambiguous and period/definition mismatch remain separate from
financial-period age and trust. Effective settings wire the age limit; zero
means UNASSESSED. Hashes bind input/policy/cutoff/target/results. Financial module
features and the read-only CLI expose diagnostics only; no scoring or schema
change. See [bank research inputs](bank-research-input-policy-2026-10-19.md).

The adopted Financial admission repair removes evidence-only numeric scoring
until a source-bound sector policy is separately admitted. Empty/missing facts
or receipts must not select a permissive legacy branch; diagnostics and original
evidence remain visible. Incomplete Financial dependency reports cannot produce
InvestmentScore through the existing builders. It is a local source repair,
not deployment acceptance; see
[financial scoring admission](financial-scoring-admission-2026-10-19.md).

Bank period-end ratios use a distinct v3 manual review with explicit percent,
null currency, measurement basis and bank/group applicability. Monetary v1/v2
packets remain byte-stable. Typed receipts and financial research diagnostics
retain the distinction without annualization, monetary growth, scoring or
readiness promotion; no schema change. See
[bank financial inputs](bank-financial-inputs-2026-10-19.md).

Reviewed filing comparatives carry a distinct filing edition/column and
unverified-original-revision basis. V1 source identities remain byte-stable;
new comparative packets and input receipts have explicit versions. The
`research.financial.comparisons` calculator produces only source-bound
same-filing YTD/prior-year-end diagnostics with missing/nonpositive/incompatible
states, never financial scores or returns. See
[financial comparatives](financial-comparatives-2026-10-19.md).

`data.financial_inputs` supplies immutable provider-neutral diagnostic receipts;
`data.filing_inputs` reconstructs the supported reviewed source in one read
snapshot, checking bytes, exact content and completed batch provenance.
ResearchContext binds exact consumed facts/cutoffs and Financial research with
fundamentals stays unscored until separately qualified. A source-binding pass
cannot qualify manual annotations, bank scoring or historical data. See
[financial source inputs](financial-source-inputs-2026-10-19.md).

The separate `data.providers.reviewed_filings` adapter accepts a dedicated
manual issuer extraction with explicit group/current-period CNY-million
semantics. `data.filing_facts` requires registered PDF bytes and existing issuer
metadata, then publishes LOW/retrieval-time facts with their neutral evidence/
review-packet/audit transaction. Table presence does not approve research:
scope/sector/source limitations require the companion evidence. See
[reviewed filing facts](reviewed-filing-facts-2026-10-18.md).

Financial native observations remain separate from canonical facts. The bounded
`data.calibration.financial_review` boundary reads retained frame/PDF bytes and
explicit manual accounting annotations, reusing exact numeric calibration with
a LOW trust ceiling. Its output denies canonical population, scoring, replay
and validation. Source-matched numbers do not approve native accounting scope,
revision history or provider independence. See the
[financial source review](financial-source-corroboration-2026-10-18.md).

Technical, Trend and Pattern share `research.bar_inputs` for visible daily
observation selection and structural validation. Model versions distinguish
corrected N-interval return semantics and duplicate/revision warm-up handling.
This boundary does not infer sessions, source trust or trading authority. See
[research bar integrity and progress](research-bar-integrity-2026-10-18.md).

China A, US, Hong Kong, and Malaysia share the same workflow and domain
contracts. They do not share every market policy or trading rule.

V1.0 remains focused on individual equities. The domain model reserves broader
`Instrument` and `TradableInstrument` language so future versions can add
funds, ETFs, REITs, bond funds, money-market funds, and allocation research
without renaming the current equity workflow.

```text
Provider adapters
      |
Canonical point-in-time data
      |
Discovery -> Hard Screening -> Research Queue -> ResearchReport
                                                    |
                                      InvestmentAssessment + InvestmentScore
                                                    |
                                              ValidationReport
                                                    |
                                       PortfolioProposal + RiskAssessment

ResearchReport / ValidationReport / PortfolioProposal / RiskAssessment
                               |
                     Notification outbox -> Deferred delivery

Universal Signals accompany analytical stages; they do not replace
completed Research, InvestmentScore, or authoritative Validation lineage.

                     Execution remains disabled
      ^
MarketRules + calendar + fees + currency + corporate actions
```

## Market Differences

`MarketRules` is the main boundary for differences such as:

- Settlement and sale eligibility
- Board lot and odd-lot behavior
- Daily price limits and volatility interruptions
- Trading sessions, holidays, and time zones
- Short-selling availability
- Auction and intraday execution rules
- Fees, stamp duty, and currency

The current market-rule helpers reject quantity, sellability, and price-limit
queries until dated evidence and evaluators exist. `markets.capabilities`
inspects versioned evidence for calendar, settlement, quantity, price limits,
and security status within an exact market/exchange/board/account scope.
Intervals use an inclusive start and exclusive end. Future, untrusted, expired,
or overlapping evidence cannot complete coverage. Coverage alone cannot
authorize simulation. The SSE main-board pilot adds reviewed official source
capture and a typed evaluator for ordinary quantity/sellability/daily-band
calculations. Its application-level runtime inventory reads existing PIT data
through MarketDataService in one SQLite read snapshot, preserves explicit
closed dates and corporate-action revisions, and produces hashed input/gap
records. Optional SQLite `read_only=True` uses `mode=ro` and query-only access,
never initializes/migrates or changes journal mode. It is not an authoritative
context builder: reviewed calendar/price provenance, listing-phase/action
coverage, account evidence and full trading restrictions are still missing.
The [real operational sample](operational-data-sample-2026-10-16.md) now fills
an isolated research database through the existing AKShare pipeline. New bars,
calendars and numeric facts retain retrieval visibility; fallback turnover is
unknown when absent, and price/action writes preserve existing company
metadata. The ingestion CLI isolates provider access behind a bounded worker
and reports zero accepted rows as partial. These changes do not migrate old
data, authenticate numeric revisions, or supply trusted calculation context.
The [corporate-action batch parser](corporate-action-mapping-2026-10-16.md)
now corroborates explicit per-basis descriptions with numeric components,
counts accepted input rows separately from events, and persists every row
rejection atomically. Existing PIT-key writes reject conflicting amounts or
metadata; new observations preserve history. New actions are LOW trust,
retrieval-time observations, never automatic price/holding adjustments.
See [the pilot contract and recovery steps](sse-main-board-pilot.md).
The [symbol-scope repair](sse-pilot-symbol-scope-2026-10-22.md) shares a conservative
six-digit ASCII 600/601/603/605 boundary between evaluator and inventory. SSE/XSHG
tags cannot by themselves admit another board's symbol. Rejected inventory
records stay visible; matching prefixes do not replace the dated security master
or any existing runtime/evidence gate. Centralized calculation/runtime versions
distinguish new results without rewriting historical evidence or schema.
Availability precision is separate from trust: unknown, estimated and date-only
timestamps remain incomplete until conservative visibility is established.
Retrieval-time evidence can be used only after capture and keeps that warning.

## Layer Boundaries

### Data

Provider adapters fetch external data. Normalizers convert it into canonical
models. Strategies never call AKShare, Tushare, or brokers directly.

`ProviderNeutralIngestionService` checks capability ownership before fetching
and enforces the full `UNKNOWN < LOW < MEDIUM < HIGH < VERIFIED` ceiling for
records and artifacts before filesystem or database publication. Equal or lower
trust is preserved, not promoted or silently clamped. Relaxing PIT timestamp
checks cannot relax trust checks. Availability precision is independent and
does not raise trust. This structural ceiling is not independent provider
verification; new calendar/price evidence still needs reviewed provenance.
The correction does not rewrite or certify previously persisted evidence.

The SSE calendar-notice adapter binds explicit date assertions to a reviewed
source hash, archives raw bytes through the same neutral transaction, and
retains MEDIUM/retrieval-time limitations. A typed MarketDataService read
includes these records in the SSE inventory's existing SQLite snapshot, without
silently changing canonical sessions or constructing trusted context. Conflicts,
malformed assertions and review expiry are visible. See
[the real capture and remaining limits](sse-calendar-notice-evidence-2026-10-16.md).

The transport-free calendar profile and application-level
`SSECalendarPlanBuilder` combine a complete reviewed annual notice with verified
effective weekday rules. This yields a separate deterministic **ordinary
schedule**, not actual exchange operation or settlement. All annual assertions
and current artifact bytes are required; incomplete, expired, future, tampered
or conflicting sources cannot yield favorable inferred dates. The runtime
reader keeps canonical sessions and raw gaps unchanged, includes plan hashes,
and requires an explicit rule capture. No Paper/market-rule calculation consumes
this plan. See [scope, evidence and remaining gates](sse-calendar-plan-2026-10-16.md).

Unadjusted AKShare daily rows now use the same neutral ingestion unit of work
for canonical rows and source-bound frame artifacts. Cache serialization is
preserved, fingerprints are verified, and reconstruction must match normalized
prices exactly. Read-side inventory exposes exact row/source/time/artifact
bindings while preserving LOW trust and unresolved artifact/source review.
See [the price capture and contract](daily-price-evidence-2026-10-16.md).
Other legacy AKShare datasets remain on their existing typed pipeline; this
does not complete the provider migration or independently authenticate prices.

Dated suspension captures now share this neutral ingestion unit of work:
raw delivered-frame artifact + provider evidence + LOW/retrieval-time reported
start events. The current-suspension snapshot API rejects calls because its
former endpoint returned delisted-market quotes. Reported end and expected
resumption dates remain metadata, never confirmed resumptions; AKShare
calibration uses the same normalizer. Runtime v1.5 reads lifecycle/evidence in
the existing SQLite snapshot and preserves legacy/missing-coverage warnings.
Neither event presence nor absence establishes current ST, suspension, normal
listing phase or tradability. See [repair and real capture](suspension-evidence-repair-2026-10-16.md).

`data.lifecycle_review` now owns structural usability review for lifecycle
events/status records. It retains deterministic original-record hashes,
as-of bounds, dispositions and reason codes. Runtime v1.6 includes these
reviews; lifecycle coverage excludes quarantined/out-of-scope records and
cannot average weak trust into a stronger label. This is logical quarantine,
not database deletion, artifact-byte verification or a current-status clearance.
Raw service reads remain preservation APIs and historical calibration reports
are not silently recertified. See [scope and remaining enforcement boundaries](lifecycle-usability-review-2026-10-16.md).

Replay v0.6.3.4 carries original status/review metadata in decision hashes,
preserves unusable diagnostic samples, and blocks formal validation on invalid
status even when declared trust/readiness looks favorable. The request factory
rechecks current policy, content/instrument/time binding and usability.
Reconstruction uses one SQLite read snapshot; persistence happens afterwards
in one manifest/sample transaction. These structural safeguards do not prove
source truth or real strategy reliability. Exact UTC calendar endpoint prices
now honor horizon/lag and separate visibility cutoffs; missing endpoints do not
shift the window. The request factory recomputes the bound price-only outcome.
Content-addressed manifests and manifest-owned samples reject replacement and
relinking; repository publication is atomic. Full research/evidence/policy
snapshots and visible input inventories now enter sample identity; the request
factory checks nested eligibility, content hashes and derived fields. Evidence
writes reject conflicting identity reuse. Exact original-run context and raw
source attestation, and corporate-action/session-aware outcomes, remain open. See
[the research-content binding repair](replay-research-binding-2026-10-16.md),
[the outcome/immutability repair](replay-outcome-integrity-2026-10-16.md),
[the status-boundary repair](replay-status-review-2026-10-16.md) and
[remaining deployment groups](deployment-gap-plan-2026-10-16.md).

The [SSE pilot coverage manifest](sse-pilot-coverage-2026-10-16.md) composes
existing runtime/data/research readers in one snapshot. It distinguishes
counts, exact price bindings, original trust and unknown session denominators,
lists configured input deficits and preserves missing evidence without
promoting PIT or enabling a strategy. Protected optional exports are new local
metadata files, not another domain persistence path or a backup of source bytes.

Native AKShare financial snapshots now use the same neutral evidence/artifact
transaction, with exact serialized-row binding, LOW/retrieval-time semantics
and unknown canonical metric/accounting unit. They do not populate financial
facts or research scores. The [isolated real expansion](exploratory-data-expansion-2026-10-16.md)
and pilot inventory v1.1 distinguish raw observations, canonical data and
validated research; larger row counts cannot silently advance readiness.
The legacy normalizer now preserves numeric zero and rejects conflicting
value aliases transactionally. Its remaining currency/unit/period assumptions
are explicitly warned, not certified; see the
[reviewed-mapping checklist](financial-numeric-hardening-2026-10-17.md).
Canonical fact persistence now checks all material content under a reserved
writer transaction and call-local savepoint. Same-hash disagreements and
within-call conflicts fail explicitly; retries preserve original content and
audit metadata. See [fact integrity](fundamental-fact-integrity-2026-10-18.md).
This storage guarantee is not source verification or approval of legacy facts.
ResearchContext now revalidates candidate identity, metric binding, visible
queue/metadata/periods and fact consistency before a run starts. Financial
diagnostics select the latest period/visible version deterministically and
retain unit/trust/precision metadata; see
[research input integrity](research-input-integrity-2026-10-18.md).
Caller-owned nested data is not deep-frozen, and accounting/source eligibility
remains a separate gate.

Offline research operations now expose an installed `tong-quant` command and
`application.deployment_preflight`. Preflight composes settings, governance,
installed dependency/source checks and the read-only SQLite integrity service;
it imports no provider SDK, broker, Paper, Portfolio, Notification or Execution
module. Runtime/checkout/commit source hashes and explicit nonauthorization
flags keep host diagnostics distinct from research and trading-readiness gates.
See the [deployment runbook](research-deployment-runbook.md). No service process,
schema migration or automatic recovery is introduced by this command.
Preflight v1.1 additionally composes `application.dependency_lock`: structured
native manifests bind exact requirement text, root specs and build inputs;
installed package versions are checked without SDK imports. Runtime manifest
hashes enter the diagnostic. The resolver-report compiler is an operator tool,
not a runtime dependency resolver or a new persistence path. See the
[native baseline](dependency-baseline-2026-10-18.md) for platform/source-build limits.

Comparable global daily bars use an explicit unadjusted contract:

```text
Yahoo / Massive / deterministic fixture
              |
      ProviderEvidenceAdapter
              |
 exchange session + OHLCV + action dates + price basis
              |
 DailyBarCalibrationCoordinator
              |
 completed | unavailable | incompatible
              |
 SQLite calibration attempt + optional consistency report
```

Agreement is bounded by the weakest declared provider trust. Missing access and
adjusted/unadjusted mismatches never become successful empty comparisons.

### Strategy

Strategies consume immutable, point-in-time inputs and return explainable
signals. A signal is not an order.

The same rule applies to discovery, every screening dimension, research,
market-regime classification, value analysis, trend analysis, events, and AI.
Only the execution package may turn an approved Signal into an Order.

### Validation

Validation audits point-in-time Research and decision outcomes. It does not
simulate orders, fills, Paper Trading, or live execution.

### Risk and Portfolio

Portfolio construction proposes allocation research artifacts. Risk may mark a
PortfolioProposal acceptable, conditional, rejected, or incomplete, but it does
not create or reduce orders.

`PortfolioProposalEngine.from_settings()` configures Portfolio and Risk from
one effective Settings object. Candidate sector/country/theme classifications
flow directly into generic `RiskPositionInput` records and consistent exposure
summaries; holding role and listing market must not replace those fields.
These classifications remain declared research inputs, not independently
verified issuer exposures. Portfolio and Risk model versions are centralized
and checked by governance; the current versions are `v0.7.1`.

Authoritative proposal reconstruction and lineage verification share a SQLite
read snapshot. Risk remains independent of Portfolio domain classes. Risk
estimates are heuristics pending empirical calibration, especially drawdown,
correlation, currency, and multi-theme exposure.

### Execution

Execution is disabled by default. `ExecutionDisabledGuard` and
`ExecutionReadinessGate` fail closed unless future readiness requirements are
explicitly satisfied. Broker adapters remain placeholders and cannot be reached
from Research, Validation, Portfolio, Risk, or Notification code.

## Point-in-Time Contract

Every observation has:

- Observation or event time
- Availability or publication time
- Source

A decision at time `t` may only use records with `available_at <= t`.

## Suggested Future Package Growth

Add concrete modules only when their milestone begins:

- `data/providers/akshare.py`
- `data/calendars/china_a.py`
- `strategies/trend/tong_trend.py`
- `validation/event_driven.py`
- `execution/paper.py`
- `execution/brokers/qmt.py`

This prevents empty framework abstractions from growing faster than working
research code.

## V0.2 Data Foundation

The data foundation now implements the provider, cache, validation,
normalization, SQLite, and point-in-time read boundaries described above. See
`docs/data-foundation.md` for schemas, supported datasets, and limitations.

## V0.3 Market Regime Engine

The regime engine is an analytical layer between point-in-time market data and
future screening, research, portfolio, and strategy systems:

```text
MarketDataService + timestamped external metrics
                    |
              Input Builder
                    |
       Normalized RegimeMetric [-1, 1]
                    |
       Configured weighted classifier
                    |
    MarketRegime + universal WATCH Signal
```

It never creates orders and does not contain a trading strategy. Transition
states remain informational and map to the primary `Sideways` state. Regime is
a weighted decision input, never an automatic approval or rejection. See
`docs/market-regime-engine.md`.

## Data Foundation Hardening

Historical research must reconstruct both what a company reported and which
securities were eligible at the decision time:

```text
FundamentalFact revisions -----> point-in-time fundamental query
UniverseMembership ------------> historical candidate universe
InstrumentStatus --------------> historical tradability and classification
```

These records use separate effective and availability timestamps. Effective
dates describe when a fact or status applies; availability timestamps describe
when the system was allowed to know it. Screening must consume these canonical
queries rather than current company snapshots or today's listed-stock universe.

V0.6.2 adds conservative PIT population around these contracts:

```text
AKShare raw response
        |
Raw schema validation + payload fingerprint
        |
Availability warning + provider limitation audit
        |
Normalized PIT facts / statuses / memberships / corporate actions
        |
PITReadinessAssessment
```

`AvailabilityPrecision` and `DataTrustLevel` are separate. A record can be
available only at retrieval time while still carrying useful medium-trust
content, or it can have an exact date with low confidence in completeness.
HistoricalReplaySource consumes readiness assessments and preserves incomplete
or low-trust reconstruction with warnings; readiness never silently upgrades
provider data.

PIT remediation extends this boundary without introducing trading behavior:

```text
Lifecycle/publication/universe evidence
                 |
HistoricalCoverageEvaluator ---- ProviderCalibrationEngine
                 |                         |
       coverage assessment       consistency report
                 \_________________________/
                              |
             PITReadinessAssessment
             usable | caution | unsuitable
```

Security lifecycle and constituent data accumulate forward from dated
snapshots. Complete historical membership or status intervals are never
invented. Fundamental publication evidence can improve availability timing,
but later revised numeric values are not backfilled into earlier revisions.

Evidence-backed reassessment sits above data collection and below governance:

```text
Phase III artifacts + contract history + baselines + calibration attempts
                              |
                  EvidenceReadinessEvaluator
                              |
       current | proposed | effective classification + blockers
                              |
                  separate human governance review
```

The evaluator is deterministic and content-addressed. Missing values remain
unknown, stale artifacts remain visible, and effective classifications cannot
change automatically. See `docs/evidence-readiness-reassessment.md`.

## Future Asset Classes

The market package reserves this future structure:

```text
markets/
  china_a/
  us/
  hong_kong/
  malaysia/
  funds/
```

The reserved fund branch is documentation and import-safe package scaffolding
only. It does not contain fund screening, fund research, allocation, orders, or
broker integration.

## V0.4 Screening Engine

Screening implements the first complete upstream workflow:

```text
OpportunityCandidate
        |
Ordered Hard Screening ------ failure ------> EXCLUDE Signal
        |
Seven Dimension Assessments
        |
Research Score
        |
Research Queue Entry + RESEARCH Signal
        |
Future Validation
```

Research Queue `priority_score`, `urgency_score`, and `confidence_score` remain
separate values. Research Score helps allocate research attention and remains a
Screening concern. Screening does not own research outcomes or investment
assessment models.

Shared screening orchestration lives in `screening/`. China A, US, Hong Kong,
and Malaysia inject separate market policies for status eligibility, risk
flags, liquidity, and financial-health requirements.

## V0.5 Research Engine

Research consumes V0.4 Research Queue entries and executes only the requested
modules plus their declared dependencies:

```text
Research Queue -> ResearchContext -> Module dependency graph
                                    |
              Policy / Financial / Industry / Value
              Technical / Trend / China A Pattern
                                    |
                  falsifiable ResearchReport
                                    |
                      universal RESEARCH Signal
                                    |
                 InvestmentAssessment + status
                                    |
                       Future Validation
```

Every report contains a thesis, counter thesis, and explicit invalidation
conditions. Confidence combines evidence quality, completeness, module
agreement, and point-in-time integrity with a weakest-link cap. Market Regime
is retained as a research variable rather than a gate. See
`docs/research-engine.md`.

Investment Score is calculated only after a completed `ResearchReport` and
must be interpreted together with `InvestmentAssessmentStatus`. A high score
with low confidence remains a low-confidence opportunity. Incomplete or
insufficient-data assessments do not carry an interpretable score.

## V0.6 Validation Engine

Validation audits stored historical outputs rather than turning research
signals into simulated orders:

```text
Discovery / Screening / Research outputs
                    |
       Pre-registered OutcomeDefinition
                    |
       Point-in-time ValidationSample
                    |
 Historical + Walk-Forward + OOS
 Regime + Thesis + Factor + Accuracy
 Decision Journal + Portfolio Research Risk
                    |
      ValidationReport + REVIEW Signal
```

Research correctness and decision correctness remain separate. Portfolio
validation measures concentration of research attention across country,
industry, theme, and style; it is not portfolio return backtesting.

Every run carries a reproducibility snapshot containing the Git commit,
framework version, configuration hash, research version, validation version,
and database schema version. See `docs/validation-engine.md`.

## V0.6.3 Historical Replay

Historical replay is the bridge from PIT storage to validation samples:

```text
SQLite PIT records
        |
ReplayQuery
        |
HistoricalReplayBuilder
        |
ReplayManifest + ReplayValidationSample
        |
ValidationRequestFactory
        |
Validation Engine
```

ReplayConfidence measures the quality of reconstruction, not research
correctness. ST, suspended, delisted, low-trust, provider-limited, and
incomplete samples remain visible with warnings.

## V0.7 Portfolio And Risk

Portfolio and Risk extend validated research into proposal-only portfolio
construction:

```text
InvestmentAssessment + InvestmentScore + Validation evidence
        |
PortfolioCandidate
        |
PortfolioProposal + PositionProposal
        |
RiskAssessment
```

PortfolioProposal is a research artifact. It is not decision authorization,
execution instruction, or live connectivity request.

RiskAssessment covers concentration, sector, country, theme, correlation,
volatility targeting, drawdown, liquidity, risk budgets, and scenario stress
tests. It can mark a proposal acceptable, conditional, rejected, or incomplete,
but it cannot create orders.

## V0.7.1 Hardening

V0.7.1 hardens the boundary before any V0.8 work:

- Execution defaults to `disabled`.
- `ExecutionDisabledGuard` and `ExecutionReadinessGate` protect future
  OrderFactory and Broker entry points.
- Risk consumes generic `RiskPositionInput` objects instead of importing
  Portfolio `PositionProposal`.
- `SQLitePortfolioRepository` can reconstruct PortfolioProposal,
  PositionProposal, RiskAssessment, exposures, and constraints by proposal id.
- Framework and replay metadata use centralized version constants.
- Notification compatibility is limited to research artifacts:
  ResearchReport, ValidationReport, PortfolioProposal, and RiskAssessment.
  Notification code must not import Execution, Order, Broker, Trade, or Fill
  concepts.

## V0.8 Notification Engine

V0.8 adds research-information delivery without changing execution boundaries:

```text
ResearchReport / ValidationReport / PortfolioProposal / RiskAssessment
                               |
                    Artifact-specific renderer
                               |
               NotificationRecord + deterministic dedup key
                               |
                       SQLite notification_outbox
                               |
                     Deferred dispatcher claim
                               |
                  Telegram / WeChat / Email channel
                               |
                 notification_deliveries audit history
```

`disabled` mode produces no records. `preview` persists rendered records that
cannot be dispatched. `enabled` persists pending records; only the separate
dispatcher may claim and deliver them. Channels receive `NotificationMessage`
objects and never receive domain artifacts directly.

The dedup key is derived from artifact hash, channel, and recipient. Provider
credentials are read from environment variables only and never enter rendered
content, SQLite, or delivery errors. Every message contains the mandatory
research-information disclaimer. See `docs/notification-engine.md`.

## Engineering Stabilization

The hardened Notification outbox uses expiring claims. Orphaned dispatching
records return to retry when attempts remain and move to a persistent dead-letter
record after the final attempt. Delivery remains at-least-once: a process crash
after a provider accepts a message but before the receipt commits can cause a
duplicate, so future channels need provider idempotency or reconciliation.

SQLite uses an ordered checksum-verified migration ledger. Research and
Validation final-run writes use one transaction boundary. Existing analytical
foreign keys will be added only through staged table rebuilds after orphan
audits; this phase does not perform a global schema rewrite.

The authoritative AKShare quality classifications are in
`docs/data-trust-matrix.md`. Current snapshots and provider-limited histories
must not be treated as stronger evidence than that matrix allows.

The remediation evidence and calibration rules are documented in
`docs/pit-data-quality-audit.md`, `docs/historical-coverage-matrix.md`, and
`docs/provider-calibration.md`.

## Provider Evidence Hardening

New provider integrations use `ProviderEvidenceAdapter` and
`ProviderNeutralIngestionService`. Capabilities, point-in-time timestamps, raw
hashes, trust, availability precision, and limitations cross one shared
transactional boundary before evidence reaches SQLite. CNInfo disclosure
evidence retains distinct `cninfo_via_akshare` and `cninfo_direct` provenance.
Direct filing bytes use a content-addressed `ProviderArtifactStore`; SQLite
stores immutable metadata and capture observations. Yahoo unadjusted daily bars
remain unofficial, low-trust, retrieval-time evidence.

The physical database schema is registered by baseline migration and protected
by a canonical fingerprint that is checked before pending migrations. Weekly
provider contract monitoring records access and field health separately from
data evidence. A healthy contract does not upgrade provider trust or PIT
readiness. See `docs/provider-evidence-foundation.md`.

Stored contract checks feed a separate longitudinal baseline builder:

```text
ProviderContractRun + ProviderContractCheck history
                         |
           explicit period + cadence + scopes
                         |
             ProviderBaselineManifest
                 /        |        \
          success    field coverage  continuity
```

Baseline manifests are immutable and content-addressed. Missing scheduled
periods and failed probes remain distinct, and observed trust is reported
without producing a new trust assessment or changing PIT readiness.

The repository-operations path evaluates the latest run against its stored
history without entering the Notification Engine:

```text
ProviderContractRun + prior observations
                    |
          ProviderHealthAssessor
                    |
       ProviderHealthReport (operations only)
          /          |             \
    one-off      repeated       implementation
    condition     condition          defect
```

Only implementation defects fail CI. Repeated degradation or unavailability
requires operator acknowledgement but remains distinct from a code failure.
Reports carry ownership, recovery steps, run/check identities, versions, and
retention metadata. See `docs/provider-monitor-operations.md`.

## Database Engineering Boundary

Database recovery is isolated from domain repositories:

```text
SQLite source (read-only audit)
            |
     SQLite online backup
            |
 same-directory temporary snapshot
            |
 integrity + FK + migration + fingerprint + row-count audit
            |
  no-overwrite destination publication
```

`SQLiteIntegrityService` never initializes or migrates its audited source.
`SQLiteBackupService` may run forward migrations only inside an isolated
restore-drill copy. No active source or existing destination is overwritten.
See `docs/database-backup-restore.md`.

Provider Calibration Phase II adds Tushare behind a canonical calibration
adapter. Consistency reports, individual conflict observations, and dataset
confidence are persisted separately. Credentials remain environment-only, and
calibration is disabled by default. See `docs/provider-calibration-phase-ii.md`.

Execution remains disabled and live orders remain frozen. Controlled-launch
engineering now runs beside provider evidence: `WP-LAUNCH-001` hardens
authority and market rules, followed by a deterministic Paper Trading ledger
and then read-only or provider-native sandbox connectivity. None of these
packages may submit a live order or promote itself to live execution.

## Reserved Technical And Style Research Extension

`WP-RESEARCH-001` reserves a future extension after the longitudinal evidence
and readiness gates. It adds technical and style evidence without creating an
independent indicator-trading stack:

```text
Visible PIT bars + PIT fundamentals + historical eligible universe
                              |
      Technical families + Style context + Fundamental quality
                              |
             conflict-preserving confluence assessment
                              |
                       ResearchReport
                              |
                         Validation
```

MACD and KDJ belong to one momentum family. Moving-average alignment,
Granville events, and triple-average candle events belong to trend structure.
Volume, breadth, and industry heat remain participation evidence. Size is
cross-sectional Style Research and requires PIT market cap plus historical
universe membership. Each family contributes at most once, and no confluence
state is an execution decision. See `docs/technical-research-extension.md`.

The remaining evidence, research, validation, portfolio, operational, broker,
and rollout gates are documented in `docs/execution-readiness-storyboard.md`.

## Historical Replay Data-Quality Gate

Historical Replay keeps reconstruction and research correctness separate, but
only an explicitly eligible reconstruction may become a `ValidationRequest`:

```text
ReplayQuery(required inputs + readiness datasets + minimum trust)
                              |
          PIT reconstruction preserving every subject
                              |
 ReplayConfidence(validation_eligible + blocking reasons)
                              |
      fail-closed ValidationRequestFactory
```

The gate requires visible `USABLE` PIT assessments for every declared dataset,
at least `MEDIUM` trust, no critical missing input, and no silently excluded
sample. ST, suspended, delisting, and delisted subjects remain visible and do
not count as missing merely because their lifecycle state is adverse. Consumed
readiness evidence is selected as of replay generation time and frozen by hash.
See `docs/backtesting-data-assurance.md`.

## Real Financial And Technical Inputs

WP-RESEARCH-004 extends retained manual filing observations to explicit CNY,
CNY-thousand and CNY-million units and nonfinancial calendar-YTD operating cash
flow. Extended v4 packets coexist with unchanged v1/v2 monetary and v3 bank-ratio
packets. The neutral evidence/fact transaction and read-side source checks remain
the ownership boundaries; no schema or scoring authority is introduced.
The combined input CLI reads financial receipts and checked bars in one snapshot
and explicit cutoff, preserving missing inputs and technical contradictions.
It is not a second ResearchReport, screening success or entry/exit decision.
See `docs/nonfinancial-research-inputs-2026-10-20.md` for the actual 002624 example.
