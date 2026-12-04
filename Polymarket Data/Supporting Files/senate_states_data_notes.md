# State Senate markets: daily noon data

These files cover the ten state Senate election races chosen by the team after the elections. The list is a retrospective research selection, not a verified contemporaneous race-rating screen. Verify dated selection evidence before making any claim of an ex-ante selection. The 2026 test period has already been examined, so new modeling using it is exploratory. Multiple state markets do not create independent election cycles.

## Files and columns

- `polymarket_2024_senate_states_noon.csv`: Arizona, Michigan, Nevada, Pennsylvania, and Wisconsin; April 4 through November 5, 2024.
- `polymarket_2026_senate_states_noon.csv`: Maine, Michigan, North Carolina, Ohio, and Texas; October 14, 2025 through November 3, 2026.

Each row is a calendar day, including weekends. `date`, `weekday`, and `noon_new_york` identify the day and cutoff. Each state has `*_dem_pct` and `*_rep_pct`: the prices of the separately traded YES contracts for Democratic and Republican party wins, multiplied by 100. The matching detailed CSVs in `Supporting Files` contain each price?s `*_observed_utc` and `*_age_seconds` columns. For example, `arizona_dem_pct` is the Democratic-win price for Arizona in percentage units, while `arizona_rep_pct` is the separately observed Republican-win price.

These prices are **not automatically complements**. Separate contracts can differ because of timing, spreads, market conditions, and possible third-party or other outcomes. Do not assume the two prices total 100% or silently normalize them. They are market-implied indicators, not guaranteed calibrated probabilities or executable quotes.

## Method

Metadata and token identifiers come from the Polymarket Gamma API. Historical values come from https://docs.polymarket.com/api-reference/markets/get-prices-history at one-minute fidelity. The latest API-reported observation at or before 12:00 America/New_York is selected for each contract, provided its reported timestamp is at most one hour earlier; otherwise the value is blank. Noon follows Eastern daylight and standard time. API observation age does not necessarily measure the age of the underlying quote or trade. The source's historical price construction and data have not been independently validated.

Party contracts are matched to the question about the party winning that state's general-election Senate race. Consult each contract's resolution rules, including third-party outcomes and special election details, before modeling. Contract IDs, token IDs, questions and retrieval time are saved in `senate_states_market_metadata.json`.

Run `python "Polymarket Data/Supporting Files/download_senate_states.py"` from the project root to refresh both files and metadata. It requires Python 3.9+, `requests`, and New York timezone data; it overwrites those outputs. Check source terms before redistribution.

## Modeling cautions

The source IV is end-of-day and these election observations are noon. A date join does not make them simultaneous; retain the forecast cutoff and publication-time limitations. Compare models on the same eligible dates; preserve missing values and state counts. The state lists were supplied after the elections, and the 2026 test was already viewed. The extension is exploratory, does not prove causality, and cannot guarantee improved accuracy or statistical significance.
