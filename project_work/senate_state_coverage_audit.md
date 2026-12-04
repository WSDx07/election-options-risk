# Senate state-market coverage and overlap audit

## Purpose

This audit checks the newly downloaded state Senate files against the existing eligible IV forecast dataset and the saved chronological specification. It does not fit models, change the original notebook, or establish an ex-ante selection rule. Source: `Polymarket Data/Supporting Files/senate_states_data_notes.md` and the files named below.

## Overlap with the existing eligible sample

| Split | Existing eligible dates | Dates with state file row | At least two state levels and prior-session changes | All five state levels and prior-session changes |
| --- | ---: | ---: | ---: | ---: |
| Training | 328 | 269 | 268 | 268 |
| Validation | 83 | 83 | 83 | 83 |
| Test | 37 | 37 | 37 | 37 |
| Boundary-excluded | 2 | 2 | 2 | 2 |

The 59 unmatched training dates are 2026-event dates between July 22 and October 13, 2025, before the state files begin. October 14, 2025 has current prices but no prior-session price in the downloaded state files. Thus a comparison requiring both current Democratic price levels and prior-session changes for at least two states loses 60 of the original training dates. Of the 268 retained training dates, 133 belong to the 2024 event and 135 to the 2026 event. The validation and test counts are unchanged. These are counts, not proof that the data are statistically adequate.

All five state prices and changes are available on the 388 retained train/validation/test dates (268 + 83 + 37). The proposed aggregate uses the previous actual trading session as represented in the provider's full market-date series; this audit assumes that series matches the NYSE calendar. Its calendar was checked by the existing notebook, but the present audit did not independently rerun that notebook or verify the external exchange calendar.

## Source and timestamp checks

- The compact and detailed files have matching, unique dates and identical price columns. All 20 party-specific price series are within 0–100 and have no missing values over the downloaded calendar windows.
- All recorded observation timestamps are at or before noon New York time, their recorded ages match the timestamp differences, and no age exceeds 3,600 seconds. These checks establish API observation timing only; they cannot establish when the underlying trade or quote last changed.
- The local metadata confirms each selected question names the expected party and the chosen outcome is YES; token IDs and market IDs are retained in `senate_state_coverage_by_market.csv`. This check is not an independent verification of underlying contract resolution rules or source reliability.
- In 2024 each party/state series has 216 observations and maximum reported age 59 seconds. In 2026 each has 386 observations, with exactly one observation per series more than 10 minutes old and a maximum age of 3,487 seconds. Source observation age is not trade freshness.
- Election state lists were supplied retrospectively, after the election periods. Dated pre-election ratings, their availability at each modeled date, the rule for selection, and rights/permissions remain to be verified. Do not describe the list as selected ex ante.

## Interpretation and next step

A state-feature comparison is feasible by these coverage checks. For a fair comparison, refit the existing baselines on the same 268 training dates and evaluate all feature sets on the same validation/test dates. This changes the training sample relative to the original published comparison, so preserve the existing results and show both sample counts. Use only training and validation for tuning. Because the 2026 test has already been reviewed and the state lists were supplied later, the state-feature comparison is exploratory, not a fresh independent test. More state markets do not add independent election cycles or guarantee statistical significance.

The provider's end-of-day IV publication time remains unverified. Noon state prices precede same-day IV snapshots, but a forecast using same-day IV should be described as made only after that IV is available and aimed at a subsequent observation. Matching party price series to market questions does not establish quote quality, calibration, liquidity, or correct full resolution mechanics. The fresh-kernel notebook run remains outstanding.

## Artifacts and reproduction

- `project_work/results/senate_state_coverage_by_market.csv`: state, party, source market and token IDs, coverage and observation ages.
- `project_work/results/senate_state_overlap_by_split.csv`: counts shown above.
- `project_work/results/senate_state_overlap_dates.csv`: date-level overlap and exclusions.
- `scripts/audit_senate_state_coverage.py`: run from the project root to regenerate these tables; it uses pandas and numpy and reads existing local inputs. It does not download data or refit the models.
