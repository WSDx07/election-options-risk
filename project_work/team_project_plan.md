# Team project plan: election expectations and SPY options risk

## Project goal

Test whether adding Polymarket congressional-control expectations improves forecasts of changes in SPY implied volatility (IV), compared with forecasts using SPY market information alone. Then illustrate how the competing IV forecasts affect the valuation of hypothetical options portfolios.

This is an exploratory forecasting and risk-valuation study, not a claim that elections cause IV changes or that the models generate trading profits. We will report the result even if Polymarket does not improve forecasts.

## Data and timing decisions

- **Primary model data:** `SPY Options Data/spy_provider_iv30_polymarket_daily.csv`. Use the 2024 and 2026 election windows. The file contains provider-calculated daily 30-day at-the-money IV (`iv30`), historical volatility (`hv20`), SPY price, chain-quality flags and Polymarket data.
- **Underlying daily market data:** `SPY Options Data/spy_provider_iv30_daily.csv`. Retain this source to check the join and calculate market features across dates outside the election windows.
- **Election data:** the 2024 and 2026 files in `Polymarket Data/` and their supporting notes. Use the same **noon New York cutoff** for both years. The team observed little difference between noon and end-of-day election prices; record how that was checked if we use it as evidence.
- **Portfolio data:** `SPY Options Data/spy_black_scholes_contract_inputs_2022_2024_2026.csv`, its notes, and the underlying contract files when checking prices and rebuilding inputs.
- **2022:** the Polymarket series is provisional: its source timezone is unverified and Republican sweep is an estimated residual. The current provider daily IV file does not cover 2022. Do not include 2022 in the primary prediction test unless these gaps are resolved.

The Polymarket observations are at or before noon; the provider IV is calculated from an end-of-day option chain. For the primary design, predict the next trading day's IV **after the current day's IV is available**, using that day's noon Polymarket prices and market information. The source does not specify the IV publication time, so state that limitation. A small noon-to-close difference in election prices does not make noon and end-of-day IV observations simultaneous.

## Step 1 — Audit the data

1. Confirm date ranges, missing values, duplicate dates, units and usable observation counts for each election window. The initial joined file has 135 dates with IV in the 2024 window and 330 in the 2026 window, before additional cleaning.
2. Check Polymarket observation ages and missing outcomes. Standardize comparable Democratic-control, Republican-control and divided-control measures. Document that the 2024 event includes presidential outcomes while the 2026 event is Congress-only. Prices need not sum to 100%; do not silently treat missing values as zero.
3. Review the provider's `chain_flag`: exclude unusable captures (flags 1–4), and document whether flag 5 is retained under the provider's guidance. Check missing IV and consecutive trading dates.
4. Audit the contract files for prices, available dates, fixed contract identifiers, moneyness and expiration. The 2026 noon trade extract ends October 23, before the November 3 election, and has no bid/ask quotes. Earlier contract data uses a different end-of-day source.
5. Record data sources, attribution and permissions, including the provider IV license. Record which inputs and dates pass the checks.

**Deliverable:** a short coverage table and a decision on which portfolio dates and years can actually be evaluated.

## Step 2 — Define the target, features and split

1. Set the primary target to next-trading-day IV change: `iv30[t+1] - iv30[t]`. `iv30` is a decimal: 0.20 means 20%. Forecast the next IV level by adding the predicted change to current IV.
2. Build market features available by the prediction cutoff: current IV, recent IV changes, SPY returns and recent realized volatility. Calculate returns using the complete trading-day market series before joining to election windows, so a gap between events is not treated as one daily return.
3. Add a small, documented set of election features, such as congressional-control prices and changes since the previous SPY trading day, plus days until the election. Avoid redundant outcome measures and use identical feature definitions across years where possible.
4. Before fitting, choose exact chronological training, validation and final-test dates after inspecting usable coverage. A starting approach is 2024 plus early 2026 for training, a later 2026 period for validation and the final 2026 period for testing. Ensure each target falls within its assigned split; do not use future observations in features or preprocessing.
5. Reserve the final test for one evaluation after model choices are fixed. Report usable date counts in each split.

**Deliverable:** a dated modeling specification and one clean row per eligible trading day.

## Step 3 — Set up benchmarks and train models

1. Use a persistence benchmark: predict no change in IV, so tomorrow's IV equals today's.
2. Train **Lasso, Ridge and boosted trees** using market-only features. For each method, train a second version using the same market features plus Polymarket features.
3. Fit scaling, missing-value handling and other preprocessing on training data only. Tune model settings on the validation period using chronological procedures. Keep the models and feature set small enough for the available sample.
4. Compare models on the same eligible dates using IV-change MAE and RMSE. Evaluate the fixed models on the final test and report both improvements and declines relative to the benchmarks.

**Deliverable:** a table of validation and final-test results for persistence and all six model versions, plus a short interpretation. Daily observations within the same election are related; the sample is not equivalent to hundreds of independent elections.

## Step 4 — Construct hypothetical options portfolios

1. Choose and write down one strategy, starting budget, entry date relative to Election Day, target strike relative to SPY (`K/S`), target days to expiration and expiration selection rule. For example, consider a long near-the-money call and put with an expiration after Election Day. These are examples to finalize, not results.
2. Apply the same selection rules to 2022, 2024 and 2026 **where the available contracts permit**. Choose whole contract quantities, record the entry price convention and hold unused budget as cash.
3. Keep each chosen contract and quantity fixed after entry; replacing contracts daily creates a different rolling strategy. Report delta, vega and theta, where available or consistently calculated, because equal budgets do not imply equal risk.
4. Verify each selected contract has enough subsequent observations for the planned comparison. If not, choose an earlier common evaluation window, obtain additional data, or present fewer years. Do not imply the existing 2026 contract series covers Election Day.

**Deliverable:** a portfolio specification and table of contracts, dates, quantities, costs, cash and coverage by year.

## Step 5 — Establish observed and theoretical values

1. Calculate the observed portfolio value from available contract prices and cash, clearly identifying whether each input is a quote, midpoint or trade. Account for the 100-share standard contract multiplier and verify contract details.
2. Calculate theoretical contract values with a consistent Black–Scholes method using SPY price, strike, remaining maturity, interest rate, dividend assumption and IV. Document the source and timing of each input.
3. Treat Black–Scholes as an approximation for SPY options, which permit early exercise. Note the different 2026 and earlier data sources, missing 2026 bid/ask quotes and any unavailable observations.
4. Distinguish historical observed prices from theoretical prices. An IV inferred from an option's price and immediately used to reproduce that price is a consistency check, not a forecast evaluation.

**Deliverable:** observed and theoretical historical portfolio value series for the dates the data supports, with assumptions and missingness documented.

## Step 6 — Revalue portfolios with IV forecasts

1. For dates in the held-out test with usable contract observations, reprice the same fixed portfolio using next-day IV from persistence, each market-only model and each market-plus-Polymarket model.
2. Hold the pricing method, contract quantities and other assumptions constant. For a controlled historical comparison, use the actual next-day SPY price for every method. Label these values **conditional on the observed next-day SPY price**, not fully advance portfolio forecasts.
3. The model forecasts a single 30-day at-the-money IV measure, not contract-specific IV. Explain the approximation when applying it to calls, puts or contracts with different moneyness and remaining maturity. Evaluate before expiration.
4. Evaluate the portfolio only for years and dates with both held-out model forecasts and comparable subsequent contract prices. A portfolio can be illustrated in 2022 without presenting it as a 2022 held-out prediction test.

**Deliverable:** a table or chart of actual and forecast-based portfolio values on supported test dates.

## Step 7 — Compare and interpret results

1. Report IV MAE and RMSE, portfolio valuation error against available observed prices, and the dollar differences relative to the starting budget. Compare each model with its corresponding market-only version and persistence.
2. Explain whether improvements in IV accuracy translate into meaningful changes in portfolio valuation. A higher predicted portfolio value is not evidence of a more accurate forecast.
3. Describe uncertainty and limits: two primary election cycles, related daily observations, changing contract characteristics, different election-market structures, timestamp and publication assumptions, source quality and pricing approximations.
4. Avoid a trading-profit claim without a predetermined trading rule and transaction costs. Separately illustrate the required assignment scenario, including share delivery and cash obligations.

**Deliverable:** a concise findings table and a balanced conclusion, including negative or mixed results.

## Step 8 — Complete and submit the project

1. Implement the analysis in `Final_Project.ipynb`, with data checks, features, split dates, benchmarks, model comparison, portfolio illustration and interpretation. Run top to bottom in a fresh kernel. Put AI and sources disclosure in the final cell.
2. Complete the report using `project_work/report_outline.md`; explain the question, decision, data, benchmark, methods, results, surprise and limitations. Follow the course page and formatting limits.
3. Prepare the slide deck and practice the presentation and questions. Complete the peer evaluation privately and confirm all required citations and source permissions.
4. Check the course instructions and deadlines in the root README before submitting.

## Immediate team decisions

- Assign owners for the data audit, prediction models, portfolio construction and report/slides.
- Agree on the exact split dates after the coverage audit, before model tuning.
- Agree on the portfolio strategy, budget, entry rule, target moneyness and expiration rule before reviewing results.
- Decide whether to seek additional 2026 contract data and verify 2022 data, or accept the narrower coverage described above.
