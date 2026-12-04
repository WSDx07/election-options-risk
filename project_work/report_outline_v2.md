# Election expectations and SPY options risk - v2

Draft for team review.

## Question and decision

Do Polymarket congressional-control prices improve forecasts of the next trading day's SPY
30-day at-the-money implied-volatility change? The practical decision is whether these features
add enough information to improve a small volatility forecasting model and meaningfully change
the theoretical value of fixed option positions.

The prespecified primary Ridge model with Polymarket has final-test MAE of
0.6823 volatility percentage points, versus
0.7220 for the same model with market controls. This is a 5.51%
reduction relative to market-control Ridge. Persistence MAE is 0.6840,
so the Polymarket model improves on this simpler benchmark by only 0.25%. The evidence for
incremental forecasting usefulness is weak on this short within-2026 test.

Goodell and Vähämaa's supplied 2012 manuscript motivates a connection between election
expectations and implied volatility. Their contemporaneous eventual-winner variables are not
real-time predictors. We instead use information dated before a subsequent IV target and compare
out-of-sample errors. The proposal's separate claim about 90% prediction accuracy is unverified
and plays no role in the empirical analysis.

An exploratory extension asks whether state Senate prices add information beyond broad congressional-control prices.

## Data and consequential cleaning choices

SpyForecast supplies daily IV30 and HV20, both in decimal units. The frozen 2021-2026 extension
uses the same source and methodology, reconciles to all 642 original overlapping rows, and
provides lookback history and comparable 2022 IV. The primary targets end November 3, before
the provider's November 13, 2026 method change. Attribution: SpyForecast, spyforecast.com,
CC BY-NC-SA 4.0. Historical publication timestamps and revisions remain unverified.

Polymarket's 2024 congressional prices sum over presidential outcomes, while its 2026 event
concerns Congress directly. Raw outcome totals including Other range from 97.05% to 107.75%
in 2024 and from 95.70% to 103.40% in 2026. We preserve raw prices rather than force a probability
normalization. Detailed API timestamps are no later than noon and within the specified one-hour
cutoff, but API observation age does not verify underlying trade or quote freshness.

The provisional 2022 series uses individual trades, an undocumented source timezone, and an
inferred Republican-control residual. It appears in an explicitly separate training sensitivity.
Calling it daily data does not verify intraday availability. Only five 2028 dates overlap provider
history, so 2028 is excluded from modeling.

Lags and targets use an independent NYSE session calendar. We exclude flags 1-4 and retain
flags 0 and 5; a stricter sensitivity uses flag 0 throughout each required lookback. The missing
September 23 capture invalidates the preceding forecast target and subsequent IV lookbacks.
We never skip that date and call a later observation the next day. No missing IV or election price
is filled. The exported exclusion files list every excluded date and all applicable reasons.

## Timing and evaluation design

Forecasts are defined after current-day end-of-day provider data become available, using
Polymarket observations from that day's earlier noon cutoff. Exact publication times are not
supplied. We make no exactly-4-p.m. forecast or executable-price claim. The target is
100 times next-session IV30 minus current IV30, in volatility percentage points. Adding a
predicted change divided by 100 to current IV gives the predicted next-session IV level.

Market controls include current IV, one- and five-session IV changes, one- and five-session
SPY log returns, and provider HV20. Days until Election Day enters both versions so the
incremental comparison isolates Polymarket prices from the publicly known election calendar.
Polymarket adds Democratic, Republican and divided-control price levels and one-session
changes in the Democratic and Republican prices. All paired versions use the same eligible dates.

We fix split boundaries and small tuning grids before fitting. Ridge penalties are 0.1, 1, 10,
100 and 1000. Lasso penalties are 0.001, 0.01, 0.1 and 1. Shallow boosted trees use three fixed
combinations of depth, learning rate and estimator count, with minimum leaf size 20. Scaling
uses fitting data only. Validation MAE selects settings, after which each version is refitted
on training plus validation and frozen throughout final testing. No final-test ranking changes
the primary Ridge comparison. The design is retrospective rather than a prospective preregistration.

The final test concerns later dates within the 2026 election cycle: training already includes
earlier 2026 observations. It does not establish transfer to an unseen election. Forecasts with
targets crossing split boundaries are purged. Primary evaluation uses MAE, secondary evaluation
uses RMSE, and persistence-relative squared error supplies an additional benchmark diagnostic.

## Forecast findings

Across 37 forecasts dated September 1-November 2, with targets through
November 3, Polymarket Ridge lowers MAE by 0.0398 vol
points relative to market-control Ridge. The 5.51% relative reduction should be read alongside
the 0.25% reduction relative to persistence. RMSE also improves modestly against market-control
Ridge. All prespecified versions are reported below, including losses.

Lasso produces identical forecasts with and without the added features at its validation-selected
penalty. Boosted trees show only a small paired MAE difference and both lose to persistence.
The mixed secondary results limit a broad claim that Polymarket consistently helps ML models.

A descriptive moving-block resampling exercise uses five consecutive actual-session error
differences and 2,000 seeded draws. The 95% percentile interval for Polymarket-minus-market
Ridge MAE is [-0.0695,
0.0182] vol points and includes zero.
This short-series interval is a dependence-aware diagnostic, not evidence across independent elections.

| model                           |   MAE_vol_points |   RMSE_vol_points |   n |
|:--------------------------------|-----------------:|------------------:|----:|
| Persistence                     |           0.6840 |            0.9023 |  37 |
| Ridge | market                  |           0.7220 |            0.8929 |  37 |
| Ridge | plus_polymarket         |           0.6823 |            0.8880 |  37 |
| Lasso | market                  |           0.6854 |            0.8882 |  37 |
| Lasso | plus_polymarket         |           0.6854 |            0.8882 |  37 |
| Boosted trees | market          |           0.7228 |            0.9240 |  37 |
| Boosted trees | plus_polymarket |           0.7222 |            0.9140 |  37 |

## Exploratory state Senate comparison

The exploratory state extension asks whether competitive Senate prices add information beyond congressional-control prices. Five races per election were supplied retrospectively, and the 2026 test had already been reviewed; this is not a new independent test. For each session, the model adds the mean Democratic YES price and the mean absolute change across races from the prior actual NYSE session. At least two valid races are required for each measure. Changes are calculated before filtering, with no forward fill. The extension excludes 2022 state markets.

The matched sample has 268 training, 83 validation and 37 test observations, versus 328 training observations in the original primary analysis. We refit and tune market-only, market plus congressional, and market plus congressional plus state models on the same dates; persistence predicts zero change. Preprocessing is fitted on training data, settings are selected on validation MAE, and each pipeline is refitted on training plus validation for the previously viewed test. Thus the comparison evaluates separately tuned pipelines rather than a causal effect of state prices.

State-extended Ridge MAE is 0.6784 volatility points, compared with 0.6776 for congressional Ridge: a 0.12% increase relative to congressional MAE. It is 0.82% lower than persistence. Lasso improves slightly with state features, while boosted-tree MAE increases; both remain worse than persistence. The paired five-session block interval for state-minus-congressional Ridge MAE is [-0.0018, 0.0058] volatility points. This descriptive interval, based on a short dependent test series, is not evidence across independent elections; spanning zero does not prove no effect.

The state files provide five races in each year. The notebook verifies matching detailed and compact prices and at-or-before-noon observation times: the maximum reported observation ages are 59 seconds in 2024 and 3,487 seconds in 2026. Party labels and YES tokens were checked in the prior audit, but full resolution rules, underlying trade freshness, historical race-selection ratings and rights remain unverified. API observation timing is not proof of trade freshness. The date-level differences are uneven: the largest absolute paired error difference occurs on October 26, 2026, when the state model has 0.0562 higher absolute error. This is descriptive test inspection, not a basis for retuning. Ridge coefficients are conditional, regularized associations rather than causal effects or reliable rankings. The checked-in IV history matches the recorded manifest hash after CRLF line-ending conversion; overlapping original rows also reconcile. A fresh-kernel Python 3.12 run with all direct pinned dependency versions reproduced earlier results to floating-point precision. These checks do not independently verify vendor accuracy or publication times.

| Matched-sample model | MAE | RMSE | n |
|---|---:|---:|---:|
| Persistence | 0.6840 | 0.9023 | 37 |
| Ridge: market | 0.7082 | 0.8895 | 37 |
| Ridge: market + congressional | 0.6776 | 0.8913 | 37 |
| Ridge: market + congressional + state | 0.6784 | 0.8910 | 37 |

## Forecast timing and influential dates

Our secondary question is: How does forecast performance change as Election Day approaches, and are the overall results driven by a few particular days? For forecast dates 31-63 calendar days before the November 3 election (September 1-October 2; 16 eligible forecasts), congressional and state Ridge MAE were 0.7377 and 0.7381. Within 1-30 days (October 5-November 2; 21 eligible forecasts), the respective MAEs were 0.6318 and 0.6328. Both models had lower average errors in the later group, while state features slightly increased MAE in both groups. The groups differ in market conditions and size, so this does not establish that proximity improved forecasts.

The largest absolute paired difference was October 26, when state Ridge's absolute error exceeded congressional Ridge by 0.0562 volatility points, contributing 0.0015 points to the 37-day average. Other large daily differences favor the state model, partly offsetting this contribution. The 30-day cutoff and influential-date review were chosen after seeing the test; the small, dependent groups cover one election cycle. They are descriptive, do not establish causality, and cannot support retuning or model selection on the same test.

## Diagnostics and sensitivity

The cumulative squared-error graph shows when the primary models gain or lose against
persistence. Individual-date errors remain available in primary_date_errors.csv so average
performance can be traced to particular observations. These final-test diagnostics do not
trigger model retuning.

The flag-0 sensitivity requires normal current and target captures and all six IV observations
used for the five-session lookback. Both Ridge versions use identical eligible dates in that
exercise. The 2022 sensitivity adds 18 provisional daily rows to
development training, uses the original selected penalties and evaluates the unchanged 37-date
primary test. It is a test of sensitivity to training composition, not validation of 2022 timing.

## Fixed portfolio and observed history

Before fitting models, we selected a hypothetical $10,000 long straddle in each year. Entry
is 20 NYSE sessions before Election Day. Call and put share one strike closest to entry SPY
and one expiration closest to 30 calendar days within 25-35 days, strictly after the election.
Ties favor earlier expiration and lower strike. Whole straddles are purchased, cash is retained,
and contract IDs and quantities remain fixed. The standard multiplier is 100 shares.

The 2022/2024 entry convention is an end-of-day bid/ask midpoint. The 2026 convention is a
noon trade-bar close, with unknown within-minute timing and no spread information. These
are different observation bases, and midpoint execution is not guaranteed. The selected 2026
position is four 781-strike November 6 calls and four matching puts, entered October 6 at
the recorded trade prices, with $552 cash remaining.

A useful surprise was that contracts disappearing from the filtered extracts could be recovered
from the unrestricted 2022/2024 chains. Both fixed legs have usable source quotes on all 21
entry-through-election sessions in each earlier year. Those histories are descriptive: 2024
is in primary training and 2022 is a sensitivity. For 2026, only the two entry trades are present
for these fixed IDs. Its comparable end-of-day observed-price decision gate remains closed.

## Conditional theoretical portfolio application

Black-Scholes uses a 1.5% continuous dividend-yield assumption, a strictly prior DGS1MO
observation as a one-month rate proxy, and calendar days/365 for remaining maturity. Entry
rates reconcile to the original contract inputs. Cash earns zero. Costs are zero because this
is a valuation illustration, not a trading backtest. European Black-Scholes approximates
American SPY options and omits early exercise and precise settlement conventions.

On 20 held-out forecast dates from October 6-November 2, every method
uses the same actual next-day SPY chain spot. The comparison is conditional on that observed
price, so it is not a complete advance portfolio forecast. A single IV30 forecast is mapped
to both aging fixed contracts, ignoring term structure, skew and changing moneyness.

Relative to market-control Ridge, Polymarket Ridge changes the mean theoretical portfolio
value by -$58.63, or
-0.586% of the starting budget.
Its MAE against a valuation using realized next-day IV30 changes by
-$26.82. This reference is theoretical,
not an independently observed option price. A higher value is not evidence of higher accuracy.
Forecast IV is bounded at 0.01%-500% solely for pricing, with 0 bound hits.

Dividend assumptions of 0%, 1.5% and 3% and contract-IV offsets of -3, 0 and +3 vol points
show sensitivity to pricing assumptions. No election-outcome conditional shock is estimated
and no raw Polymarket price is presented as a validated scenario weight.

The chosen long straddle is not a short assignment exposure. In a separate mechanics example,
four short 781-strike calls require delivery of 400 shares and receive $312,400 if assigned.
Four short puts require purchase of 400 shares and payment of $312,400. These are gross
obligations, before premiums or hedges; the $10,000 illustration is not funding for them.

The approved proposal contemplated election-outcome scenarios weighted by market prices; this illustration instead uses the observed next-day SPY price and does not estimate outcome-specific shocks. Instructor acceptance of the revised scope remains unconfirmed.

## Interpretation, limits, and reproducibility

Polymarket improves the prespecified Ridge comparison on this short sample, but the resulting
forecast barely improves on persistence. The uncertainty interval and mixed secondary-model
results support a restrained conclusion: election prices may be worth further study, while
this evidence does not establish a dependable forecasting advantage.

Daily observations are related and the primary data cover only two elections. The test is
within the 2026 cycle. Presidential/congressional market definitions differ, API prices may
be stale at the underlying-trade level, and exact provider publication times and revisions
remain unverified. The provisional 2022 series does not repair those limits. Conditional
portfolio differences combine the chosen IV proxy and pricing assumptions; missing comparable
2026 quotes prevent an independently observed option-price accuracy claim. Causation and
trading profitability have not been established.

Final_Project_v2.ipynb contains the code, results, figures and final AI/source disclosure. It was executed with local inputs, a fixed seed, Python 3.12.14 and the pinned direct dependencies. Its IV input matches the recorded manifest hash after line-ending conversion. Source URLs, commits and hashes,
package versions, the fixed specification, exclusions, predictions and valuation tables are
saved alongside the project. Checks cover duplicate keys, calendar successors, lookbacks,
split purges, common model dates, fixed contract IDs, budget reconciliation, put-call parity,
a known Black-Scholes price and finite-difference vega. These checks do not audit vendor accuracy.

OpenAI Codex assisted with analysis and drafting; the team must independently review the work and complete its dated prompt log.

## References

SpyForecast. History of options positioning, data dictionary and CC BY-NC-SA 4.0 license. Attribution: SpyForecast, spyforecast.com. Frozen commit URLs and hashes are in project_source_manifest.json. [Source](https://github.com/spyforecast/History-of-options-positioning).

Polymarket. Historical market prices and 2024/2026/2028 balance-of-power event metadata. Local notes document definitions, selection and observation ages. [Source](https://docs.polymarket.com/api-reference/markets/get-prices-history).

tanaerao. Polymarket midterms trade dataset used by the provisional 2022 local construction. Timestamp timezone and underlying sharing rights remain unverified. [Source](https://github.com/tanaerao/polymarket-midterms).

anahatsingh-ui. Historical end-of-day SPY option-chain preservation mirror. Mirror labels repository MIT; market-data provenance and rights not independently established. [Source](https://github.com/anahatsingh-ui/options-dataset-hist).

Syncster. Historical market trade bars underlying the selected 2026 noon extract. Listed license: other. No bid/ask quotes in the local extract. [Source](https://huggingface.co/datasets/syncster-data/historical-market-data).

Board of Governors of the Federal Reserve System (US). DGS1MO, one-month constant-maturity Treasury yield, retrieved from FRED, Federal Reserve Bank of St. Louis. Percent units; prior observations serve as a rate proxy. [Source](https://fred.stlouisfed.org/series/DGS1MO).

Options Industry Council. Options basics: standard contract mechanics, multiplier and exercise obligations. Black-Scholes reference linked in notebook. [Source](https://www.optionseducation.org/optionsoverview/options-basics).

pandas_market_calendars and scikit-learn. Versioned NYSE calendar and implementations of Ridge, Lasso and gradient boosting. Exact package versions are recorded in reproducibility.json. [Source](https://pandas-market-calendars.readthedocs.io/en/latest/).

Goodell, J. W., and Vähämaa, S.. U.S. Presidential Elections and Implied Volatility: The Role of Political Uncertainty. Supplied manuscript dated August 13, 2012. Used as motivation for association, not as evidence of forecasting performance.

Polymarket state Senate markets. Local state-market files, metadata, timestamps, and coverage audit; contract rules and sharing rights remain to be independently verified. [Source](https://docs.polymarket.com/api-reference/markets/get-prices-history).
