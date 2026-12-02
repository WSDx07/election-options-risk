# Data and methods

The executed specification is `results/analysis_specification.json`; its SHA256 is
`866bae69b54a5943bc762f5f510b790515be910f27ec1674adac6277dc8ada42`. See notebook Parts A-D for the executable definitions.

Primary data: 2024/2026 noon Polymarket prices and provider end-of-day SPY IV30.
Expanded 2021-2026 provider history matches all 642 original overlapping rows. The
comparable 2022 IV permits a separate training sensitivity, but its provisional election
timestamps and Republican residual keep it outside the primary sample. No 2028 modeling.

The target is next actual NYSE session IV change. The model cutoff is after current
provider EOD data become available; exact publication time is unknown. Flags 1-4 are
excluded, flag 5 retained; all lags and targets use the full calendar without filling gaps.
Both feature sets include public election timing. Added variables are raw congressional
prices and their one-session changes. Features and penalty grids are fixed in the specification.

Training: 328 rows through April 30, 2026. Validation: 83
rows from May through August. Final test: 37 rows from September 1,
with targets through November 3. Boundary targets are purged. Fit preprocessing only on
fitting data, choose settings using validation MAE, refit on train plus validation and
freeze models through the final test. Ridge is primary; Lasso and shallow boosting are
secondary. The final test is within the 2026 cycle.

MAE and RMSE use volatility percentage points. Both paired versions use the same dates.
Full exclusions, clean rows, selected settings, all validation and final results, predictions,
strict-flag and provisional-2022 sensitivities are in `results/`. The final notebook cell
records source attribution and unresolved timing, provenance and sharing-rights limits.
Raw prices are not normalized. Future target values never enter feature construction.
