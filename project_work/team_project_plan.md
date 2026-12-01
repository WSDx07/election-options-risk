# Team project plan: election expectations and SPY options risk

## Project goal and structure

**Primary study:** Test whether adding Polymarket congressional-control data improves forecasts of the provider's daily SPY 30-day at-the-money implied volatility (`iv30`).

**Portfolio application:** Show how competing IV forecasts change the theoretical value of a fixed hypothetical options portfolio. Compare forecasts with observed contract prices only where sufficiently comparable prices exist. Otherwise, label the exercise illustrative.

**2022:** Include the existing 2022 Polymarket series as daily data in model building where it can be joined to a comparable daily IV target and market features. The current provider IV file begins in 2024, so obtaining or constructing and validating a comparable 2022 IV series is a prerequisite. If that is not resolved, use 2022 separately as a descriptive or sensitivity exercise and proceed with the 2024–2026 primary study.

This is an exploratory forecasting and risk-valuation study. It does not establish causation or trading profits. Report negative and mixed results as well as improvements.

## 1. Audit and assemble the daily data

1. Use `SPY Options Data/spy_provider_iv30_polymarket_daily.csv` for the 2024 and 2026 election windows and `spy_provider_iv30_daily.csv` for the underlying daily SPY history. Consult the Polymarket source files and supporting notes for definitions and quality checks.
2. Use the 2022 provisional Polymarket file as a **daily** series, not as a verified noon series. Its source timestamps lack a documented timezone, and the Republican-control value is a calculated residual rather than a directly observed price. Record those facts and the different trade-based construction when describing the data. Daily labeling does not establish the precise order of intraday observations; avoid claiming the 2022 values were available at a particular time or that their timing is verified.
3. Obtain a comparable daily 2022 SPY IV30 series and underlying SPY prices before including 2022 in the primary IV model. Check its source, units, coverage, methodology and comparability with the provider series. If only a materially different IV measure is available, use it in a clearly labeled sensitivity study rather than silently combining targets. Do not substitute realized volatility for implied volatility.
4. Standardize the congressional-control variables across years. The 2024 market combines presidential and congressional outcomes; 2026 covers Congress directly; 2022 uses individual trades and a residual. Keep those differences visible. Do not silently replace missing outcomes with zero or assume prices sum to 100%.
5. Check duplicates, missingness, prices, outcome totals and observation ages where available. For provider IV, exclude unusable chain captures (flags 1–4); document the choice to retain flag 5 and consider a flag-0-only sensitivity check. Record sources, attribution and permissions.
6. **Use an SPY trading calendar to construct lags and targets.** For a forecast on date `t`, target the IV on the actual next trading day. If that required IV is missing or unusable, drop that forecast-target pair; never jump over a missing day and call a later date the next trading day. Skip rows with missing required inputs and report the number and dates excluded. Do not fill gaps merely to preserve observations.
7. Calculate SPY returns and lookback features from the full daily market series before selecting election windows. Check calendar continuity so missing market observations are not silently treated as consecutive daily returns.

**Deliverable:** A data coverage table by year, a list of excluded observations and reasons, and a clean one-row-per-trading-day dataset. The existing 2024/2026 preliminary counts and contract coverage are in `project_work/data_feasibility_audit.md`; recompute final sample counts after applying all feature and target rules.

## 2. Fix the timing, target and evaluation design

1. For 2024 and 2026, use Polymarket's same noon New York cutoff. Forecast **after the provider's end-of-day IV becomes available**, using the earlier noon Polymarket observation, and predict the next trading day's end-of-day IV. The provider does not supply a verified publication time: do not claim the forecast was made at exactly 4:00 p.m. or that it could have been traded at that price.
2. Include a claim that noon and closing Polymarket prices are similar only if the team documents the comparison, including dates, outcomes, method and results. Otherwise, state only the selected timing convention.
3. Set the primary target to `iv30[t+1] - iv30[t]`, where `t+1` is the next actual SPY trading day. IV values are decimals: 0.20 means 20%. Add the predicted change to current IV to obtain a predicted next-day IV level.
4. Candidate market features include current IV, recent IV changes, SPY returns and recent realized volatility. Candidate election features include a small set of congressional-control prices and their changes over trading days, plus days until Election Day. Define features and handle missing dates consistently across years.
5. Before tuning, fix exact chronological training, validation and final-test dates after checking usable coverage. An available design is to train on 2024 and early 2026, validate later in 2026 and test on a still-later 2026 period. If comparable 2022 IV is obtained and passes the checks in Step 1, include eligible 2022 observations in the earlier training data. Ensure every target and lag obeys the split boundaries and no future data enters features or preprocessing.
6. State the meaning of the final test prominently: because training includes part of the 2026 cycle, it asks whether the model predicts **later observations within the 2026 election period**. It is not a fully independent test on an unseen election.

**Deliverable:** A dated specification of features, eligible rows, split dates, metrics and sample counts, fixed before model tuning.

## 3. Train and evaluate the models

1. **Reference:** IV persistence—predict zero change, so the next day's IV equals today's.
2. **Primary comparison:** Ridge with Polymarket features versus Ridge with the same market-only features.
3. **Additional comparisons:** Lasso and boosted trees, each fitted with market-only features and again with the same market features plus Polymarket features.
4. Fit scaling, imputation if justified, and other preprocessing using training data only. Tune settings using training and validation data with time-ordered evaluation. Keep feature sets and models appropriately small for the sample. Use identical eligible dates within each comparison.
5. **Primary metric:** next-day IV-change mean absolute error (MAE) on the final test. **Secondary metric:** root mean squared error (RMSE). Report persistence and all prespecified model versions, including both gains and losses.
6. Fix the primary comparison and model settings using training and validation only. Do not use the final test to select a winner and then present the same result as an untouched evaluation. Daily rows in one election are related observations, not independent election cycles.

**Deliverable:** Validation and final-test tables, including sample counts and the prespecified Ridge comparison, plus an honest interpretation.

## 4. Construct hypothetical fixed options portfolios

1. Before inspecting model results, choose one strategy, starting budget, entry date relative to Election Day, target strike relative to SPY (`K/S`), target days to expiration and expiration selection rule. A long near-the-money call and put with an expiration after Election Day is a possible example, not a final selection.
2. Apply the same selection rules to 2022, 2024 and 2026 where data permits. Select whole contracts, record the entry-price convention and retain unused capital as cash. Verify the contract multiplier and report delta, vega and theta where available or consistently calculated.
3. Select each contract **once at entry** and hold its contract ID and quantity fixed. The combined contract-input file filters 2022/2024 contracts by remaining maturity and delta, so a contract can disappear from that extract while still trading. Retrieve the same contract from a less restrictive source for subsequent evaluation dates; verify actual coverage and prices. Daily reselection would be a different rolling strategy.
4. The current 2026 individual option extract ends October 23, before Election Day, and contains noon trades without bid/ask quotes. The 2022/2024 source uses end-of-day option data. Check and document price basis, source provenance and timestamp differences before comparing years.

**Deliverable:** A table of chosen contracts, entry dates, quantities, costs, cash, sensitivities, price sources and actual coverage. If fixed-contract histories cannot be obtained, limit the portfolio to an explicitly labeled illustration.

## 5. Establish observed and theoretical values

1. Where available, calculate observed portfolio values from prices for the same fixed contracts and cash. Identify whether prices are quotes, midpoints or trades; check for invalid quotes and avoid treating a midpoint as guaranteed executable.
2. Calculate theoretical values consistently using Black–Scholes with SPY price, strike, remaining maturity, interest rate, dividend assumption and IV. Document units, sources, timing and assumptions. SPY options allow early exercise, so European Black–Scholes is an approximation.
3. Distinguish observed and theoretical values. Reproducing a price using IV inferred from that same price is a consistency check, not an independent forecast test. The prior one-month Treasury rate in the contract file is a proxy; dividends are not supplied and must be assumed or sourced.

**Deliverable:** An assumptions table and observed/theoretical values for dates with usable inputs, with missing dates visible.

## 6. Apply model forecasts to the portfolio: decision gate

1. On eligible held-out dates, use the persistence forecast, each market-only forecast and each market-plus-Polymarket forecast to calculate next-day theoretical values for the same fixed positions. Hold the pricing method, contract quantities and other assumptions constant.
2. For a controlled historical comparison, use the actual next-day SPY price for every method. Label the values **conditional on the observed next-day SPY price**; they are not fully advance forecasts or evidence of a tradable strategy.
3. Applying a single forecast of constant-maturity IV30 to a contract is a simplifying assumption: it ignores call/put IV differences, the contract's maturity decreases while IV30 remains a 30-day measure, and IV30 can become a poorer proxy if the strike moves away from the money. Where feasible, use a sensitivity analysis to show how alternative IV assumptions affect values.
4. **Observed-price decision gate:** Compare theoretical values with later observed prices only for fixed contracts and dates with sufficiently comparable, independently observed prices. Valuation error combines IV-forecast error with pricing-model error, IV30 proxy error and measurement differences; do not attribute the entire error to the ML model.
5. **2026 decision gate:** If comparable 2026 contract prices cannot be obtained, report the 2026 IV forecast test and present the portfolio exercise as an illustration. Do not claim a validated 2026 improvement in option-price forecasts. The existing noon trade prices can support a narrower exploratory check, clearly labeled as trades and not equivalent to the earlier end-of-day bid/ask midpoints.
6. A 2022 portfolio can be illustrated independently; call it a held-out model evaluation only if valid out-of-sample forecasts and comparable subsequent contract prices actually exist.

**Deliverable:** A forecast-based theoretical valuation comparison, plus an observed-price comparison only where the decision gate is met.

## 7. Interpret and communicate results

1. Report primary Ridge IV-change MAE, secondary RMSE, persistence and all prespecified additional model comparisons. Separately report portfolio valuation differences in dollars and relative to starting budget, and observed-price errors only where supported.
2. Explain whether improved IV accuracy translates into a meaningful difference for the selected portfolio. A higher predicted portfolio value does not mean a more accurate forecast.
3. State limitations: few election cycles, correlated daily observations, the within-2026 test, year-to-year market-definition and timing differences, missing data, contract coverage, pricing assumptions and IV30 proxy error.
4. Avoid trading-profit claims without a predetermined trading rule and transaction costs. Separately illustrate the required assignment scenario, including share delivery and cash obligations.

**Deliverable:** A balanced findings table and conclusion, including negative or mixed results.

## 8. Complete the project

1. Implement data checks, features, chronological splits, benchmarks, models, portfolio illustration and interpretation in `Final_Project.ipynb`. Run it top to bottom in a fresh kernel and place the AI and sources disclosure in the last cell.
2. Complete the report using `project_work/report_outline.md`; address the question, decision, benchmark, methods, results, surprise and limitations. Follow the course page and formatting limits.
3. Prepare slides, practice the presentation and questions, complete the peer evaluation privately, and verify citations and permissions. Check the course instructions and deadlines in the root README.

## Immediate team decisions

- Assign owners for the daily data, models, fixed-contract history, and report/slides.
- Find and validate comparable 2022 daily IV; if unavailable, proceed with the primary 2024–2026 model and a separate 2022 exercise.
- Fix exact split dates and the primary Ridge specification before tuning.
- Choose the portfolio strategy and selection rules before examining results, then determine whether less restrictive fixed-contract histories and comparable 2026 quotes can be obtained.
