# Turnover And Investor Activity Observations

WP-RESEARCH-005, December 4, 2026. Descriptive evidence only. This increment does
not complete the strategy, launch, source/PIT or full-system delivery gates.

## Runnable Scope

`data.market_activity.market_activity_features` accepts an explicit `Instrument`,
`ActivityEvidence` and aware cutoff. Each universe/window/row carries market,
currency, period/session, actual availability and source hashes. The universe is
a caller-declared list with its own source binding, never an independent market
membership certificate. Generic records cover the four existing markets; native
Moomoo export mapping is deliberately US/USD-only pending market-specific review.
Other supplied currency labels and contradictory native currency fields are
rejected, not copied or converted. Generic records retain their explicit units.

Reported turnover is not share volume or closing price times volume. Ranks are
computed only if every declared member has a fresh, unambiguous, reported amount
under the same source/window/currency/session. Missing, stale, proxy, conflicting,
wrong-window or wrong-source records withhold the rank for the entire list.
Equal amounts receive competition ranks and explicit tie counts. Unknown is not
zero and a partial active/gainer list cannot establish whole-market top50.

Flow channels are separate: size-based proxy; provider-reported institution net
trade; provider-reported foreign net trade; institution/foreign holdings changes.
A foreign classification requires an explicit source definition. These labels
describe supplied evidence, not independently verified identity. Foreign and
institution classifications may overlap and are never added. Holdings changes
cannot confirm current net trades; age is measured from observation, not the
fresh download. No actual classified-investor feed is implemented in this slice.

All original rows are rechecked. Future data is rejected; exact duplicate latest
records are harmless, conflicting latest records remain ambiguous, latest nulls
never fall back. Different source/definition/unit series are not reconciled by
choosing the most favorable one. Freshness uses actual UTC instants and an
explicit caller policy, not proof of market completion. Canonical hashes bind
the data/parameters/cutoff/version; they are not authentication or PIT approval.

`data.providers.moomoo_activity` strictly decodes supplied UTF8 JSON row-list
exports, preserving the exact export hash. This is transformed export evidence,
not original HTTP wire bytes or a registered ProviderEvidenceBatch. No SDK,
network connection, credentials, account probing, entitlement or polling occurs.
Snapshots require native `code`, `update_time`, `turnover`; null stays unknown.
Other fields cannot impute missing turnover. Native US clocks are Eastern and
ambiguous/nonexistent DST clocks are rejected. The quote `update_time` is not
independently certified turnover timing; supplied period/session semantics still
need review. No Moomoo `equity_valid` flag authenticates a whole equity universe.

Size-flow decoding selects exactly one of big/super/main fields, never their
overlapping sum. Native start must match the explicit window; intraday data also
requires `last_valid_time`. `main_in_flow` is rejected for intraday. Historical
item-start is retained as the observation clock, not replaced with an invented
period-end; it does not certify a completed daily/weekly/monthly flow period.

`observe_korean_pullback(..., activity=evidence)` explicitly attaches these
features to the existing universal RESEARCH/WATCH, strength0 Signal. Attachment
requires the latest active daily observation's market-local date to match the
activity window. It has an opt-in v0.2-activity label and binds the activity hash.
Without attachment, the existing v0.1 features/hash/model path is unchanged.
The full default Signal serialization is pinned to a hash captured from the
unchanged baseline source; explicit activity=None is checked against omission.
All unresolved original predicates and entry/exit/strategy/source gates remain.
Daily final bars are not pre-close replay evidence. No second ResearchReport,
InvestmentScore, automatic top50 pass, order or long-position action is created.

## Remaining Work

December 6 adds the following separate supplied-table path; it does not close
the qualified source/capture/strategy items below or change existing v0.1 output.

1. Qualify a dated full equity universe, native amount units/window semantics and
   actual account-permitted read-only capture; route retained evidence through
   existing provider contracts/SQLiteStore rather than an ad hoc normalized store.
2. Obtain and review investor-classification feeds separately by market; require
   their real publication/availability, definition, corrections and permissions.
   US public size flows/13F do not supply real-time authenticated foreign buying.
3. Calibrate rankings/thresholds, intraday windows, original predicates and costs;
   conduct chronological OOS and independent method review before strategy use.
4. Only then consider formal reporting/UI/scheduled integration under existing
   gates. Runtime/notification defaults remain disabled and production NOT_READY.

## Primary References

- [Moomoo snapshots](https://openapi.moomoo.com/moomoo-api-doc/quote/get-market-snapshot.html)
- [Moomoo capital flow](https://openapi.moomoo.com/moomoo-api-doc/quote/get-capital-flow.html)
- [SEC 13F timing and scope](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f)

Software fixtures use synthetic symbols/amounts only. No personal holdings or raw
broker exports are added to the repository. No commit/push or live activation.

## December 6: SEC 13F Reported Holdings

`data.providers.sec_13f_activity.compare_sec13f_holdings` reads two explicitly
supplied UTF8 information-table XML byte strings. It supports the SEC information
table namespace or an unqualified equivalent, not HTML, an entire submission,
arbitrary XML or a full XSD/conformance validator. Limits are 4 MiB per table,
20,000 direct rows, no DTD/entities, and 24-digit nonnegative integer quantities.
Only the consumed identifier/class/amount/discretion fields are interpreted;
market-value units are deliberately not parsed or converted.

Each `SEC13FDeclaration` supplies the manager CIK, accession, quarter-end period,
offset-aware acceptance and capture times, and `13F-HR` form. These are caller
declarations, not authenticated facts from the XML cover page or SEC index.
Capture must be at/after acceptance and visible by the cutoff. Neither historical
PIT availability nor a latest-revision chain is established. `13F-HR/A` and notice
forms are unsupported; do not discard an actual amendment merely to use this API.

Comparison selects the exact supplied CUSIP and security class for the same
declared manager. Stock symbol/CUSIP mapping is not inferred. One unshared SH row
with no put/call is supported; identical duplicates are still ambiguous. Shared
discretion/other-manager rows withhold the result. Put/call and PRN rows are not
ordinary shares. Absence means NOT_DISCLOSED_NOT_ZERO, never an entry/liquidation.
An explicitly reported zero is distinct from absence. No managers are aggregated.

The output is a raw integer share-count difference, not net purchases, transaction
times, cash flow or sentiment. Corporate actions/transfers/confidential omissions
remain unreviewed. An explicit maximum report-age policy measures from quarter-end
UTC midnight conservatively; a new download cannot refresh an old position. The
chosen periods need not be adjacent, so do not label every result quarter-on-quarter.
Both current institutional and foreign net trades remain NOT_AVAILABLE_FROM_13F;
foreign domicile cannot be deduced from filer location or a 13F filing alone.
No automatic ActivityEvidence/Korean Signal attachment is added in this slice.

Use `scripts/inspect_sec13f_holdings.py --demo` for synthetic software behavior.
The separate explicit-file mode is documented in the Windows guide; it reads only
the two table paths and declaration path given on the command line, never paths
embedded in metadata. It does not fetch, store, modify, score or trade. Supplied
metadata and source hashes remain unqualified and all trading flags remain false.
