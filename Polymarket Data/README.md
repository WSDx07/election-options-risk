# Polymarket election probabilities

These files contain daily Polymarket prices for U.S. election balance-of-power outcomes, expressed as percentages, for the FIN-690ML project. They can be matched by date to SPY options and underlying price data for exploratory analysis.

## Files

| File | Event and coverage | Notes |
| --- | --- | --- |
| `polymarket_2024_daily_probabilities_noon.csv` | 2024 election: April 25–November 5, 2024 | 195 calendar days; includes presidential and congressional combinations and Congress-only sums. |
| `polymarket_2026_daily_probabilities_noon.csv` | 2026 midterms: July 12, 2025–November 3, 2026 | 480 calendar days; the first seven days have missing prices. Dates in this file use month/day/year formatting. |
| `polymarket_2028_daily_probabilities_noon.csv` | 2028 election: November 7–December 1, 2026 | 25 calendar days; includes presidential and congressional combinations. This is a historical snapshot, not a live feed. `other_pct` is missing throughout. |

`Supporting Files` contains the more detailed files with source observation timestamps and ages, event metadata, and year-specific methodology notes.

## Reading the columns

- `date`, `weekday`, and `noon_new_york` identify the calendar day and its noon cutoff. Dates include weekends and holidays, so filter or join to the SPY trading calendar for financial-market analysis.
- Columns ending in `_pct` are percentages: for example, 43.5 represents 43.5%. `d` and `r` mean Democratic and Republican; `pres`, `senate`, and `house` identify the office or chamber.
- `democrats_congress_pct` and `republicans_congress_pct` in the 2024 and 2028 files sum the appropriate presidential outcomes for control of both chambers. The comparable 2026 columns are `democrats_sweep_pct` and `republicans_sweep_pct`; the 2026 event concerns congressional control directly.
- `r_senate_d_house_pct` and `d_senate_r_house_pct` represent the two divided-control combinations. `divided_control_pct` is their sum. Congress-only sums exclude Other and are constructed from differently structured markets across election years.
- `other_pct` is a separate outcome. Blank means missing, not zero. Total columns add the relevant raw outcome prices only when all inputs are available.

## Timing and interpretation

Noon is 12:00 in `America/New_York`: Eastern Daylight Time in summer and Eastern Standard Time in winter. For each outcome, the underlying detailed data selects the latest API observation at or before noon, up to one hour earlier. Observation timestamps and ages are retained in the detailed files. The age of an API observation does not necessarily indicate the age of its underlying trade or quote.

The prices are market-implied indicators, not guaranteed calibrated probabilities or executable quotes. Outcome prices are unnormalized and may not add to 100%; examine Other and document any normalization before using them as portfolio scenario weights. The 2028 source also lists generic inactive placeholder outcomes, which are excluded from the reported sums.

For modeling, align each observation with SPY information available by the same noon cutoff. Compute changes over consecutive SPY trading days rather than assuming every calendar day is a trading day. Use the 2028 series separately when appropriate: it describes a different election and has limited coverage in this snapshot.

## Sources

- Polymarket event metadata: https://gamma-api.polymarket.com/events?slug=balance-of-power-2024-election, https://gamma-api.polymarket.com/events?slug=balance-of-power-2026-midterms, and https://gamma-api.polymarket.com/events?slug=balance-of-power-2028-election.
- Historical prices: https://docs.polymarket.com/api-reference/markets/get-prices-history.

See each year’s notes in `Supporting Files` for coverage and additional caveats.

## Provisional 2022 data

`polymarket_2022_daily_probabilities_noon_PROVISIONAL.csv` estimates daily 2022 congressional-control prices from the [tanaerao/polymarket-midterms](https://github.com/tanaerao/polymarket-midterms) trade dataset. The source timestamps have **no documented timezone**; noon is calculated assuming UTC, so timing is unverified. The Republican sweep is an estimated residual, not a directly observed market price. The file uses individual trades, unlike the other years' API price series. See `Supporting Files/polymarket_2022_data_notes.md` and the detailed estimates before use; treat the data as provisional and verify source sharing rights.

## State Senate markets

Daily files for the team's selected 2024 and 2026 state Senate races contain Democratic-win and Republican-win market prices, with source timestamps and observation ages. The team has excluded 2022 state Senate data. See `Supporting Files/senate_states_data_notes.md` before use; the state list was supplied retrospectively and is not yet verified as a pre-election selection rule.
