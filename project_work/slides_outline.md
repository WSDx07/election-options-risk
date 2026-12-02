# Nine minute presentation and oral preparation

## Slide 1 Election expectations and SPY options risk

Time: 0:00-0:20.

Introduce a forecast comparison and a portfolio valuation illustration. This is exploratory research. Confirm the complete team roster before submission.

Source: Final_Project.ipynb; team_project_plan.md.

## Slide 2 The gain over persistence is only 0.25%

Time: 0:20-1:10.

The choice of benchmark changes the practical interpretation. A paired Ridge gain is visible, but a nearly free persistence forecast is almost as accurate. MAE is in volatility percentage points, not option-price dollars.

Source: SpyForecast; Polymarket; final_test_results.csv.

## Slide 3 Two election cycles drive the primary study

Time: 1:10-2:10.

The 2026 market begins in 2025. Training and testing days are related observations rather than independent elections. Raw outcome totals are preserved without normalization. Comparable 2022 IV is now available, but election-price quality remains provisional.

Source: SpyForecast; Polymarket; final_coverage.csv.

## Slide 4 Predict the next actual trading session

Time: 2:10-3:10.

Exact publication times are unknown. September 22 must target September 23, whose IV is unusable, so the pair is dropped. Both feature sets include days until Election Day, preventing a simple calendar effect from being attributed to Polymarket.

Source: analysis_specification.json; split_counts.csv; NYSE calendar.

## Slide 5 Most added complexity loses to persistence

Time: 3:10-4:15.

Ridge is the primary comparison. Validation chooses each version's penalty or tree setting, with training-only scaling. Models are refit on development data and frozen for testing. Lasso's two versions make identical forecasts. Do not select a new winner using this test table.

Source: final_test_results.csv; selected_model_settings.json.

## Slide 6 The sample leaves substantial uncertainty

Time: 4:15-5:15.

Negative differences favor Polymarket. The interval crosses zero. Blocks contain consecutive actual sessions, and do not jump across excluded dates. Two thousand seeded draws describe this short sequence, not a population of independent elections.

Source: paired_error_uncertainty.json; sensitivity_results.csv.

## Slide 7 Hold the selected option contracts fixed

Time: 5:15-6:20.

We select once at entry, with common strike and expiration and no daily reselection. Wider chains recover earlier-year fixed contracts that disappeared from filtered files. The 2026 quote gate stays closed, so it cannot support an observed-price forecast test.

Source: fixed_portfolio_positions.csv; portfolio_coverage.csv; chain mirror.

## Slide 8 Forecasts change conditional theoretical values

Time: 6:20-7:30.

These differences are conditional on a realized next-day stock price, so they are not complete advance forecasts or trading profits. The error reference uses realized next-day provider IV30 in the same theoretical pricing model. A single constant-maturity IV is imperfect for aging fixed contracts.

Source: conditional_portfolio_summary.csv; FRED DGS1MO; Black-Scholes illustration.

## Slide 9 Pricing assumptions and assignment matter

Time: 7:30-8:20.

The assignment examples describe hypothetical short legs, not the actual long illustration. Cash obligations are gross of premiums and hedges. European pricing ignores early exercise, and the rate is not a matched zero-coupon curve. Assumption sensitivity can exceed small forecast-driven differences.

Source: pricing_assumption_sensitivity.csv; assignment_mechanics.csv; Options Industry Council.

## Slide 10 Further validation is needed before practical use

Time: 8:20-9:00.

Close by answering the original decision: the current evidence supports further research, not a dependable trading advantage. AI assisted implementation and drafting. The team must independently check results, confirm names, complete private evaluations and rehearse.

Source: Final_Project.ipynb findings, limits, and final AI/source disclosure.

## Oral questions to rehearse

- Why does persistence change the interpretation of the 5.51% Ridge improvement?
- Why is September 24 not the target for a September 22 forecast?
- What makes the test within-cycle rather than a new-election test?
- Why does 2022 enter only a separately labeled training sensitivity?
- What information is available at the forecast cutoff, and what publication-time evidence is missing?
- Why is realized next-day stock price allowed only for a conditional historical valuation illustration?
- Why does realized-IV30 theoretical error differ from observed option-price error?
- How could dividends, American exercise and volatility skew affect the dollar comparison?
- What does a residual election price assume, and why are raw prices not calibrated scenario weights?
- What changes if Polymarket fails to improve the benchmark on future data?

Team members must practice and answer in their own words. No rehearsal or peer evaluation has been performed by this script.
