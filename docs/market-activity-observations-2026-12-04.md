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
