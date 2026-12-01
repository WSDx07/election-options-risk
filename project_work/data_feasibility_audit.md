# Data feasibility audit

Audit of the files currently in the repository, December 1, 2026. Counts below are descriptive checks, not proof of source accuracy, actual publication times or successful model performance. See the source READMEs and notes for provenance and licensing.

## Decision

**The core 2024–2026 IV forecasting study is feasible to attempt with the current data.** There are enough overlapping daily observations to build a small, chronological comparison of market-only models and models with Polymarket features, subject to cleaning and the limits of two election cycles. Model performance and sufficient final-test sample size are not yet established.

**A continuously observed fixed-contract portfolio through the elections is not established by these extracts.** Their daily selection filters remove contracts as moneyness, delta or time to expiration changes; 2026 observations also end before Election Day. Use the existing files to select candidate positions and illustrate valuation, but acquire or verify fixed-contract price histories before claiming a continuous, observed portfolio performance or valuation-error comparison. Forecast-based revaluation is feasible as an illustration once models and pricing assumptions are specified; comparison against observed values requires matching contract prices on test dates.

## 1. Daily model data

Primary file: `SPY Options Data/spy_provider_iv30_polymarket_daily.csv`. Underlying daily IV/price history: `SPY Options Data/spy_provider_iv30_daily.csv`. The latter contains 642 rows, April 25, 2024–November 13, 2026, no duplicate dates, and one missing `iv30` observation. It can supply trading-day prices and prior/next IV observations across the election-window boundaries.

| Audit item | 2024 event | 2026 event |
|---|---:|---:|
| Joined rows / unique dates | 135 / 135 | 331 / 331 |
| Date range | Apr 25–Nov 5, 2024 | Jul 14, 2025–Nov 3, 2026 |
| Missing IV | 0 | 1 |
| Missing any of the four named congressional outcomes | 0 | 5 |
| Chain flags | 135 flag 0 | 320 flag 0; 10 flag 5; 1 flag 1 |
| Complete same-day election outcomes, IV, `hv20` and close; flag 0 or 5 | 135 | 325 |
| Of those, with a nonmissing next provider IV on a flag 0 or 5 day | 135 | 324 |
| Of those, with the next provider date also inside the same event window | 134 | 323 |

These are preliminary counts, not final model sample sizes. They do not yet require nonmissing prior-day election features, feature lookback windows, verified calendar continuity or a particular split. The event-window condition counts date membership and a valid next provider IV; the final pipeline must also check eligibility of the next row and feature/target boundaries. Exclude flags 1–4. The provider says flag 5 remains usable for fields other than certain volume measures; retain it only after documenting the choice and consider a flag-0-only sensitivity check.

The named election prices are not normalized probabilities. The recorded total including Other ranges from 97.05% to 107.75% in 2024 and 95.7% to 103.4% in 2026 where available. Inspect Other and missingness; do not silently force totals to 100%. The 2024 congressional measures are sums over a presidential/congressional event; the 2026 measures come from a congressional event. Standardize names but retain this distinction.

**Use:** `iv30` as the daily IV target; `close`, `hv20`, current and lagged IV, and returns as candidate market inputs; noon congressional-control prices and changes as candidate election inputs. Compute returns from the full market series before restricting to event dates. Choose the exact eligible sample, feature definitions and chronological split before model tuning. Check provider dates against an independent trading calendar and avoid bridging missing IV dates.

**Timing:** Use noon New York Polymarket values for both elections. The IV series is calculated from end-of-day chains, and its exact publication time is unknown. Define the forecast for after that day's IV becomes available, targeting the next trading day's IV. Noon election prices and end-of-day IV are not simultaneous; the team believes noon and end-of-day election prices differ little, but this audit did not independently measure that difference. Do not present the design as a noon forecast.

The five joined 2028 rows are too few for the primary analysis. The 2022 election series is provisional, with an unverified source timezone and an inferred Republican-control residual; the provider IV file above has no 2022 coverage. Neither is suitable for the primary test as currently documented.

## 2. Contract and portfolio data

| File | Coverage and audit | Appropriate use |
|---|---|---|
| `spy_black_scholes_contract_inputs_2022_2024_2026.csv` | 24,987 rows / 251 dates in 2022; 8,358 / 252 in 2024; 913 / 204 in 2026. No duplicate date/contract pairs. The 2026 rows have no bid or ask and 584 of 913 lack estimated IV. | Candidate selection and illustrative theoretical valuation; check each contract and source. Not a complete fixed-contract panel. |
| `spy_options_near_money_2022.csv` | 87,937 rows; 2022 end-of-day source; 12 rows have nonpositive bids, crossed quotes or missing bid/ask under the audit rule. | Wider 2022 contract selection and price checks; filter questionable quotes and verify source provenance. |
| `spy_options_near_money_2024.csv` | 37,092 rows; 2024 end-of-day source; no invalid quotes under the same basic rule. | Wider 2024 contract selection and price checks; verify source provenance and quote timing. |
| `spy_options_noon_trades_2026_no_iv.csv` | 913 selected noon trade bars; Jan 2–Oct 23, 2026; no bid/ask or provider IV. | Candidate 2026 contracts and observed trade-price illustrations, not quote-based midpoints or through-election tracking. |
| `spy_option_estimated_iv_noon.csv` | 736 preliminary contract estimates across the 2024 and 2026 noon extract; simplified trade-based Black–Scholes inversion. | Optional sensitivity analysis or documented contract input, not provider quote-based IV or independent price validation. |
| `spy_noon_option_trade_bars.csv` and `spy_options_polymarket_joined.csv` | Earlier selected noon trade-bar extracts; not complete option chains. | Supporting checks, not the primary daily IV model dataset. |

The combined contract-input file uses 25–35 days to expiration and provider absolute delta 0.40–0.60 in 2022/2024; 2026 uses a different near-spot noon trade selection. Earlier rows are provider end-of-day; 2026 rows are noon trades. Missing 2026 quotes, different selection rules, possible stale trade prices, provider provenance and unverified rights limit direct comparisons. The interest rate is a prior-observation one-month Treasury proxy, not a matched zero-coupon rate; dividend yield is not supplied. Review `black_scholes_contract_inputs_notes.md` before valuation. Its statement that no 2022 Polymarket data is in the repository predates the provisional file.

### Fixed-contract spot check

As a diagnostic, the audit examined dates 20 weekdays before each election and selected the closest-to-spot call and put among rows with 25–35 days to expiration, without requiring the call and put to share an expiration or requiring expiration after Election Day. This is **not the final portfolio rule**, and weekdays are not a verified exchange calendar. For the particular closest contracts found:

- 2022, October 11: each selected contract appears on only two dates in the combined input file and five dates in the wider near-money file. The selected expiration, November 7, is before the election, so these contracts would fail a post-election-expiration rule.
- 2024, October 8: each appears on three dates in the combined file and eight dates in the wider file, ending October 17 for these contracts.
- 2026, October 6: each appears only on the entry date in the combined extract. The full 2026 extract stops October 23, before November 3.

This spot check does not prove that no other pair can be tracked for longer. It does demonstrate why daily selected rows cannot be assumed to form continuous fixed-contract histories. Check the exact positions after finalizing the selection rule; obtain wider chain history for a robust fixed-portfolio evaluation.

## 3. Data to use and next actions

1. **Primary modeling:** use the 2024 and 2026 rows from `spy_provider_iv30_polymarket_daily.csv`, supported by `spy_provider_iv30_daily.csv` and Polymarket detailed timestamp files. Apply the documented quality and timing checks.
2. **Portfolio construction:** use the combined Black–Scholes input file to identify candidates; inspect the wider 2022/2024 files and 2026 trade file for actual matching contract observations. Use observed quotes or trades only with their correct labels.
3. **Model comparison:** after cleaning, set chronological train/validation/test dates, compare persistence, and fit Lasso, Ridge and boosted trees with and without election inputs. Do not count the preliminary table as final sample sizes.
4. **Portfolio evaluation:** establish coverage for fixed selected contracts on held-out dates; obtain additional contract history if a continuous or through-election comparison is required. Compare forecast-based values with observed prices only on dates with matching independent observations. Do not treat IV inverted from a price and used to reproduce that same price as an independent test.
5. **2022:** use for a clearly labeled portfolio illustration only where contract data permits. Keep its provisional Polymarket data out of the primary forecast until its timezone and construction are validated and comparable IV history is obtained.
6. **Record limitations and permissions:** confirm source rights, quote/price timing, dividend assumptions, contract multiplier and applicability of European Black–Scholes to American-style SPY options. Provider IV is CC BY-NC-SA 4.0; consult the repository notes for source attribution and restrictions.
