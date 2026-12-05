# Technical Implementation Audit: October 20, 2026

## December 5 Separate MACD Reference

Actual run 47437092568 for published 5e1acfc fails six period goldens on both
Ubuntu and expanded Windows. Linux full suite: 6 failed, 5638 passed, 6 skipped;
Windows scoped suite: 6 failed, 411 passed. The two malformed-clock cases are
repaired. Twelve complete remote receipt hashes, including CLI trailing newline,
were reconstructed. Matching original price/technical hashes coexist with local
histogram +1.7860712908657206e-14 versus remote -6.994405055138486e-15, different
MACD cross, BULLISH versus BEARISH momentum and aligned versus conflicted output.
Library/compiler/CPU attribution has not been isolated. No private data is needed
for these synthetic observations; no change of expected hashes is justified.

The separate `macd-decimal34-reference-v1` method operates on bounded positive
Decimal tuples (at most 20000, at most 72 coefficient digits, exponent -36..36,
adjusted exponent at most 24). It seeds both price EMAs from the first close and
DEA from the first DIF (zero). Each recurrence uses exactly
`previous + (value - previous) * alpha`, with `alpha = 2 / (span + 1)` rounded
within a fresh explicit 34-digit ROUND_HALF_EVEN context. Every context setting,
including exponent bounds/traps/flags, is supplied rather than inherited. Warmup
remains slow+signal. Histogram is DIF-DEA, not doubled; crossover uses strict sign
comparisons. This is finite-precision arithmetic, not exact mathematics and not
a calibrated near-zero neutral policy. Input validation precedes warmup.

The audit returns reference decimal strings and its own version/input fingerprint,
separately comparing the unchanged legacy float/Pandas result. The reference hash
excludes legacy output so it can be checked across platforms; the full audit is
intentionally allowed to differ in legacy values and disagreement flags. Original
Decimal string representation remains part of the supplied-value identity. None
of these hashes authenticates original source/session/PIT or method profitability.

`scripts/inspect_macd_reference.py` requires `--demo` or `--input PATH`. Supplied
JSON has `closes` as decimal strings and optional integer `fast`, `slow`, `signal`.
Duplicate/unknown keys, numeric JSON closes, nonfinite/oversized input and symlinks
are rejected with a generic message. No network, database, canonical persistence,
ResearchReport/Signal, holding action or default algorithm/version is modified.
The Fraction test uses dyadic EMA weights whose finite expansions fit within the
context, independently checking recurrence values rather than comparing two calls
to the same method. Context and frozen-fingerprint tests are software evidence,
not actual remote host results until CI runs. Existing six default failures remain.

## December 3 Shared ATR Context Repair

A fixed synthetic fractional OHLC series produced technical_atr
3.9753086430000004 in the usual Decimal context and 3.97531 at precision 6,
while technical_input_hash and calculation version stayed identical. This is a
reproducibility defect, not a provider discrepancy or an investment outcome.
The December 2 Korean observer already isolated its diagnostics, but that local
wrapper did not repair the shared ATR API, Trend or ordinary display recomputation.

Shared ATR now performs the three Decimal price differences inside a fresh
Context(prec=34), including its fixed rounding/exponent/trap policy. Conversion to
float, max/absolute value, float summation and arithmetic division remain the
existing method, explicitly not Wilder smoothing. The fixed subtraction policy
is reproducible, not an exact-arbitrary-precision arithmetic guarantee or a new
ATR/sizing/trading rule. Caller context settings and flags are left unchanged.

Prospective calculation version is technical-calculations-v4-fixed-atr-context;
Technical research is technical-v0.5.6-fixed-atr-context, Trend research is
trend-v0.5.5-fixed-atr-context, and price-only Trend observations are
trend-price-observations-v2-fixed-atr-context. New hashes/receipts intentionally
change with these versions even where numbers do not. Stored reports, source
rows and old receipts are not migrated or rewritten. Current bound rendering
rejects old-version diagnostics; explicitly rebuild from retained original inputs
for the new version and preserve the historical artifact separately. An unbound
historical display is not upgraded by rendering it.

Eight new synthetic cases use an exact Fraction subtraction reference and vary
precision, rounding, exponent limits and traps; they check direct ATR, complete
diagnostic equality/caller flags, active startup reference stability, Trend
observation/receipt equality, cross-context source-bound rendering and rejection
of an old calculation-version label without mutating the supplied document.
Existing gap/warm-up tests remain. Three frozen integer Trend assessment hashes
are retained under an explicit historical version; the current default output
must match that complete payload with only the model/derived-evidence version
fields changed. This preserves the numerical regression without pretending new
default version labels yield old serialized bytes.

The first full run was interrupted on owner redirection: six frozen default-hash
failures, 4629 passed and six skips (599.43 seconds). It is not a passing run.
Before changing expectations, the same synthetic fixture was run through both
the unchanged main implementation and candidate API plus actual offline CLI for
US/HK/MY. Type-sensitive complete-document comparison found exactly nine changed
fields per market: previous/current technical calculation version, input hash,
diagnostic content hash and binding hash, plus the outer digest hash. Numeric
observations, original source identities, shape, cutoffs and authority flags were
identical. API and actual CLI serialization agreed, including its trailing newline.

The six pre-existing canonical/CLI hashes are retained. A test-only override of
the old calculation-version label proves this fixed numeric fixture still yields
those exact historical bytes; it does not run an old algorithm or authorize old
reports under current binding. Six new default hashes are separately pinned.
Complete output equality permits only those nine explicit version/derived-hash
fields to differ, and the real current CLI must equal current API JSON plus newline.
Opt-in byte preservation is within a calculation version, not a prohibition on
versioned numeric repairs; stored reports and old evidence remain unchanged.

Related Technical/Trend/display/research/Korean-observer/period scope passes 569
tests, no skips/failures/errors (45.379 seconds). The isolated full code/test tree
passes 5425 with six skips, no failures/errors (583.764 seconds), recorded in
/private/tmp/tong-atr-full-second-20261203.xml. Ruff, mypy (329 files) and 192
governance checks pass. Independent read-only review found no actionable scoped
issue and independently checked all retained hashes, API/CLI byte equality and
the nine-field deltas. The old-label rejection case is narrower than a complete
historical source-bound artifact reconstruction. Final handoff prose follows
collection, not exact final publication-candidate verification. This repair does
not test real prices, source freshness,
exchange calendar/corporate actions, all numeric consumers, strategy performance,
Paper/live readiness or the still-open encrypted recovery/launch acceptance.

## Scope And Authority

This review inspects the actual PyCharm working tree, preserving pre-existing
dirty financial/recovery work. Earlier conversational stock commentary did not
run Tong Quant. Tong's new request authorizes WP-RESEARCH-002 for deterministic
technical calculations before the provider horizon finishes. It does not waive
WP-RESEARCH-001 source admission, historical validation, size/style or live gates.
Framework/schema stay 0.8.0/0.8.2; existing ResearchAssessment features JSON stores
the new diagnostics without a migration.

## Coverage

| Method | Before this review | Current result / remaining boundary |
|---|---|---|
| Modified Turtle | Donchian, volume, two supplied confirmations, ATR/pyramid geometry | Strict prior-channel breakout and conjunctive four confirmations. Failure gives CAUTION/no score; success uses the weakest component. Supplied sentiment/industry scores still need source-qualified calculation. |
| MACD + KDJ | Design only | Configurable numeric calculations and current cross observations; not a validated entry strategy. |
| Indicator resonance | No family computation | Two descriptive families: trend structure and momentum. Correlated indicators count once; contradictions remain visible. No confluence investment score. |
| Body crossing three MAs | Design only | Explicit bullish/bearish candle-body crossing, configurable SMA cluster; wick-only crossing is rejected. Default 5/10/20 is a declared convention. |
| Startup capture | Design only | Causal WATCH/ARMED/CONFIRMED/INVALIDATED/EXPIRED observations; later confirmation never changes an earlier prefix. Missing warm-up remains insufficient. |
| Dynamic stop | Rolling ATR references | Added long/short setup invalidation references that only tighten while confirmed. Not position-aware or executable; intrabar touches/fills are not inferred. |
| Granville | Basic MA alignment | Eight named predicates, with continuation and extreme-deviation mean reversion kept separate. No universal chart-platform equivalence claim. |
| Large/small cap | Design only | Still blocked on qualified PIT market caps, shares and eligible universe; no ranking from current snapshots. |
| A-share patterns | Upper shadow computed; remaining patterns supplied | Fixed explicit integer breadth admission and strict >3000. VWAP, first/second-board, opening support, low-volume pullback and timing windows are not automatically calculated from intraday data. |
| Seven-plus-one | No verified specification/code found | DEFERRED_BY_OWNER after Tong explicitly postponed it this turn. It does not block the other requested methods; never guess a similarly named internet method. |
| Fundamentals | Source-bound diagnostics | Remains unscored without admitted sector/source policy. Technical agreement cannot override this gap. |
| Weekly/monthly trend | Five/21-observation returns | Still proxies, not completed exchange-week/month bars. |
| T+1 | Scoped SSE market-rule pilot | Not an all-China execution implementation or proof of SZSE/STAR/BSE account permissions. |

## Versioned Formulas

- MACD uses existing pandas recursive EWM (`adjust=False`), first-close seed,
  alpha=2/(period+1), DIF=fast-slow, DEA=EMA(DIF), histogram=DIF-DEA, not doubled.
  Output requires slow+signal observations; seed/window dependence is retained.
- KDJ uses full N-observation RSV, K=D=50 seed, alpha=1/K and 1/D recursion,
  zero-range RSV=50, unclipped J=3K-2D, and N+1 warm-up for cross comparison.
- SMA uses full trailing close windows. Body crossing compares the current
  candle with current-inclusive MAs. Granville predicates explicitly freeze MA
  period, slope lookback, relative support tolerance and extreme deviation.
- Startup arms on body crossing and confirms only on a later close beyond the
  original candle high/low. A close beyond the prior invalidation reference
  invalidates first. Unconfirmed setups expire after configured observed bars.
  Arithmetic true-range ATR (not Wilder smoothing) tightens references; these
  are not fills, orders or verified exchange-session counts.
- Existing Technical score excludes the new diagnostics, which carry
  `technical_scoring_admitted=false`. No automatic financial synthesis, scoring
  admission, parameter profitability or buy/sell effectiveness is claimed.

References: [pandas EWM](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.ewm.html),
[TA-Lib function taxonomy](https://ta-lib.org/functions/). They define methods,
not evidence of investment returns. Tests include independent recursive
references and eight explicit event fixtures, not proprietary-vendor parity.

## Provenance And Actual Data

The shared selector checks visible timestamps, one subject/source, unadjusted
finite OHLCV, conflicting versions and multiple timestamps on one UTC date.
Duplicate rows/revisions cannot inflate warm-up. Latest suspended revisions
cannot resurrect an older price. Diagnostics bind selected rows, parameters,
version and cutoff in a hash. Empty-input hashes must be read with their outer
subject; these are input hashes, not issuer report identities.

Hash identity is not source authentication. Unadjusted action jumps, missing
sessions, staleness, incomplete-session timestamps and unknown historical
corrections remain independent limitations. Calculations do not raise trust,
PIT readiness or strategy confidence. Mean-reversion events cannot become
additional trend-continuation votes.

At the pinned diagnostic cutoff 2026-10-20T15:00:00+08:00 both existing business
databases returned zero visible bars for 000063, 002624, 920982, 688363 and 600109.
This means database/query absence, not provider-wide unavailability. The new
read-only `scripts/inspect_technical_inputs.py` creates no queue/report/score
or database and intentionally exits 2 for partial diagnostics.

Real captures use the existing bounded AKShare neutral-evidence ingestion into
the separate ignored `data/processed/technical-request-20261020.sqlite3`, never
the existing business databases. First 000063 attempt failed; a bounded retry
accepted 674 rows with zero rejects. Original frame/query evidence and
LOW/retrieval-time warnings remain retained; this does not qualify an original
historical publication/revision series. Other capture outcomes and diagnostic
coverage must be read from the actual run, not inferred from this first success.

Final capture outcome: 000063, 002624, 688363 and 600109 each have 674 retained
daily observations (2024-01-01 query start, last observed 2026-10-19). BSE 920982
failed with DataProviderError on both attempts. A real adapter defect routed
920-prefix fallback requests to Shanghai; it is repaired with a separately
versioned routing parameter and eight regression cases. Retrying the correct
BSE route still failed, so source availability is unresolved, not certified by
the code fix. No old/new ticker alias or historical membership is fabricated.
Issuer identity is corroborated by this [BSE disclosure](https://www.bse.cn/disclosure/2026/2026-05-18/89258161a83b47ccaa11f6fc3c559156.pdf).

At calculation cutoff 2026-10-20T09:45:41.580662Z the actual local code produced:

| Symbol | Last raw close | MACD DIF / DEA | K / D | Calculated technical context |
|---|---|---|---|---|
| 000063 | 27.27 | -1.630736 / -1.308052 | 10.303314 / 8.841552 | BEARISH trend structure, conflicted momentum |
| 002624 | 9.94 | -0.198929 / -0.260393 | 59.748139 / 60.775684 | BEARISH trend structure, conflicted momentum |
| 920982 | unavailable | unavailable | unavailable | INSUFFICIENT_DATA |
| 688363 | 34.00 | -0.464389 / -0.449997 | 30.716428 / 28.681568 | BEARISH trend structure, conflicted momentum |
| 600109 | 8.07 | -0.099712 / -0.106578 | 46.696966 / 49.180248 | BEARISH trend structure, conflicted momentum |

Prices above are October 19 observations, not October 20 real-time quotes.
Positive MACD histogram is not positive DIF or proof of reversal; K>D is not
automatically a new crossover. Extreme-downside Granville events observed in
000063/002624/688363 do not prove a bottom. The four available series show no
current triple-body-cross event. Setup-state labels refer only to their own
body-cross candidate and direction, never full-Turtle approval. No source-bound
financial integration, independent replay or validated buy/sell result was
generated by this diagnostic run. These numbers are not trade instructions.

## Remaining Work

1. Analyze all five equities as Tong clarified; seven-plus-one is postponed.
2. Qualified calendar/actions/price and intraday evidence; preserve capture gaps.
3. Source-bound sentiment/industry and sector financial policies, then an
   explicit horizon-aware synthesis rather than manually favorable scores.
4. Component/ablation/combined-method validation, nearby-parameter stability,
   OOS, costs, T+1, limits, suspension, liquidity and failed-exit tests.

Execution, Paper, Broker, Portfolio and Notification modules are unchanged.
Execution and notifications stay disabled, allow_live_orders stays false, PIT
stays UNSUITABLE and production NOT_READY. No commit/push is included.

Final-code full suite: 1281 passed / 6 skipped; Ruff and mypy (238 source/script
files) pass. Final governance and whitespace checks are recorded in canonical
status. Tests use synthetic fixtures; they do not prove real-source accuracy,
profitability or vendor indicator parity. A subsequent owner-deferral label-only
change is verified with the focused technical/research/governance suite.
That focused run passes 240 tests. All four newly registered raw-frame files
verify against the registry under the actual pipeline root
`data/processed/raw/provider-artifacts` (report hash
`8e36127fb34a6313fb584ea0023e2b8895c9ddf9ff8c599f421c8c5e2e7b3454`).
An earlier audit with the generic `data/raw/provider-artifacts` root reported
four missing files; correcting the explicit root resolved that observation,
not a repair/replacement of bytes. This audit is not source corroboration or
encrypted recovery. New captures are not covered by earlier encrypted backups.
