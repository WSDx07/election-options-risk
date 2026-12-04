# Final project: next steps and Codex prompts

This document turns the first-draft review into a practical plan for completing the notebook, report, and presentation. It is a team working document, not a claim that the listed work has been completed.

## Current assessment

The project is feasible as an **exploratory forecasting case study**. The central question is whether congressional-control prices add information for forecasting next-session SPY 30-day implied-volatility changes. The available evidence does not establish a dependable forecasting advantage across elections.

On 37 final-test dates within the 2026 election cycle, Ridge with Polymarket features had MAE of 0.6823 volatility points, compared with 0.7220 for market-only Ridge and 0.6840 for persistence. The 5.51% improvement against market-only Ridge is much larger than the 0.25% improvement against persistence. The descriptive paired block interval includes zero, and the test covers only part of one election cycle. These results warrant a cautious conclusion; they do not prove that a larger sample would reveal an effect.

The professor suggested adding state-level election markets. The agreed extension focuses on competitive Senate races, selected separately by election year using pre-election information. This is exploratory: the existing 2026 test has been viewed, and more markets do not create independent election cycles or guarantee statistical significance.

The proposal contemplated outcome-specific, Polymarket-weighted election scenarios. The current portfolio application instead uses conditional theoretical valuations, including the observed next-day SPY price, and lacks comparable 2026 option quotes for an independent observed-price test. Explain this change and verify whether it is acceptable under the official course requirements.

## Suggested order of work

### 1. Confirm requirements and scope

- [ ] Compare the official assignment outline and grading rubric with the proposal, notebook, report, and slides. The repository contains the proposal and a summary of requirements, but the first review did not locate a separate official rubric.
- [ ] Confirm whether the conditional portfolio illustration is an acceptable substitute for the proposed outcome-weighted scenarios. If not, agree on a feasible revision with the instructor or team.
- [ ] Confirm the team roster, submission rules, page and slide limits, deadlines, and required disclosures against the course materials.
- [ ] Agree on the main conclusion: the results are exploratory and inconclusive about a reliable incremental forecasting advantage.

### 2. Review data, timing, and the notebook

- [ ] Have a team member independently trace the source files, election-market definitions, observation timestamps, and provider publication and revision limitations. Do not assume an API observation timestamp proves the underlying trade was fresh.
- [ ] Review the NYSE calendar, missing-session handling, split boundaries, feature construction, training-only scaling, and matching test dates. Verify that the test is described as **within the 2026 cycle**, not as a new-election test.
- [ ] Review the selected penalties: each Ridge pipeline tunes its own penalty. Describe the primary result as a comparison of tuned pipelines, not a causal or perfectly isolated effect of adding features.
- [ ] Check that persistence, absolute MAE differences, sample sizes, the uncertainty interval, and mixed secondary results appear wherever the 5.51% comparison is highlighted.
- [ ] If useful, add a clearly labeled same-penalty Ridge diagnostic and examine whether individual dates drive the result. These are exploratory checks; do not replace the primary result or use the final test to select a new model.
- [ ] Review the block interval's assumptions and limitations. Daily observations are dependent, and a short within-cycle interval cannot demonstrate reliability across elections.
- [ ] Independently run the notebook from a fresh kernel using the intended submission files and environment. Record any failures, missing dependencies, or differences from saved outputs. Keep the final disclosure accurate.

### 3. Select and collect competitive Senate markets

- [ ] Select competitive general-election Senate races separately for 2024 and 2026 using archived race ratings or forecasts published before the applicable modeling period. Record the source, publication date, selection rule, state list, and exclusions; do not select races using eventual outcomes or final-test performance.
- [ ] Identify each matching Polymarket general-election contract and verify state, candidate, party, token, resolution rules, and available dates. Exclude primaries and unverified party mappings; keep independent or ambiguous races separate rather than forcing a party label.
- [ ] Retrieve historical observations in explicit date ranges. Select the latest price at or before noon New York time for each calendar day; retain timestamps, observation age, missingness, provenance and timezone handling. Do not interpolate using later observations or assume an API timestamp proves quote freshness.
- [ ] Investigate 2022 state-race data in `tanaerao/polymarket-midterms`. Include it only in a separately labeled sensitivity if its source timestamp timezone and contract mapping can be verified; otherwise document the gap and do not present it as leakage-safe noon data.
- [ ] Prepare daily state-level files and a coverage table by election year and race, including start/end dates, missingness, stale observations, and usable race counts. Check rights before redistribution.

**Deliverable:** documented state-market files and a coverage decision before modeling. No state-level collection or validation is implied by this checklist.

### 4. Add a state-level exploratory comparison

- [ ] Keep the original IV30 target, chronological split boundaries, persistence benchmark, existing models, saved results and conclusion intact. The 2026 test has already been reviewed, so label the added comparison exploratory, not an independent new final test.
- [ ] For each day, construct the average Democratic-price level and average absolute trading-day price change across the preselected races. Retain the count of contributing races; require at least two valid races and leave incomplete aggregates missing instead of filling with zero. If fewer than two reliable races are available for an election, omit that year's expanded comparison and report the gap.
- [ ] Compare market-only, market plus congressional-control prices, and market plus congressional-control and state-race features on identical eligible dates. Recompute baseline scores on that common sample so a change in coverage is not mistaken for an improvement.
- [ ] Use Ridge for the main exploratory comparison, with Lasso and constrained boosted trees as secondary comparisons. Fit preprocessing on training data only, tune using training and validation data, and report MAE, RMSE, sample counts, differences against the congressional model and persistence, and date-level results.
- [ ] Assess uncertainty and dependence, preserve all negative or mixed results, and explain that extra state markets or daily observations do not add independent elections, guarantee statistical significance, establish causality, or validate future-election performance.
- [ ] Verify candidate-to-party mapping, token IDs, daylight-saving transitions, no post-cutoff observations, duplicate timestamps, split boundaries, identical comparison dates, missingness, and training-only preprocessing. Update notebook documentation and disclosure while preserving the original analysis and results.

**Deliverable:** clearly labeled exploratory results and a data-quality summary, or a documented explanation if coverage is insufficient.

### 5. Improve the portfolio explanation

- [ ] Explain why the scope changed from outcome-weighted scenarios to conditional theoretical values and identify any course requirement that remains unmet.
- [ ] Independently verify and investigate the saved 2024 observed-versus-theoretical portfolio pricing gap, including contract maturity, IV30 versus contract IV, dividend assumptions, quote timing, and calculation accuracy. Do not attribute the gap to any one cause before testing.
- [ ] Clearly distinguish theoretical values from observed option prices, and state that using realized next-day SPY makes the exercise conditional rather than a complete advance forecast.
- [ ] Keep the 2026 observed-price gate closed unless comparable independent fixed-contract quotes are actually obtained and checked. Do not report theoretical reference errors as observed option-price errors or trading profit.
- [ ] Explain the limits of applying IV30 to aging fixed contracts, as well as the Black–Scholes, dividend, interest-rate, and exercise assumptions. Keep the short-assignment example separate from the long-straddle position.

### 6. Revise the report and presentation

- [ ] Lead with the research question, practical decision, benchmark, and restrained result. Put the persistence comparison and uncertainty alongside the Ridge comparison.
- [ ] Make the proposal deviation and the limited independent election evidence visible in the report's main narrative.
- [ ] Reduce unnecessary technical detail where it interferes with the story, while preserving enough information to explain the design and limitations. Check the official page and formatting limits.
- [ ] Simplify dense slides and make sure table labels and figure text are readable in a classroom. Explain the main finding before showing all model results.
- [ ] Prepare a nine-minute talk and practice answers about sample size, dependence, tuning, persistence, point-in-time data, and the conditional portfolio calculation.
- [ ] Verify citations, source terms, team names, AI disclosure, and peer-evaluation requirements. Submit only after the team has reviewed the final artifacts.

## Ready-to-use prompts for Codex

Use these prompts separately so the team can review each change. Supply the official rubric or instructor feedback when available. Before any edit, ask Codex to inspect the relevant source and generated files and identify which artifacts must be regenerated. Review its changes and run the relevant checks before committing.

### Audit against the official requirements

> Read the official project outline and grading rubric in this repository, along with the proposal, notebook, report, and slides. Produce a requirement-by-requirement assessment with evidence and identify missing or uncertain requirements. Pay particular attention to the change from outcome-weighted election scenarios to conditional portfolio valuations. Do not modify files. If the official outline or rubric is missing, say so and assess only the documents actually available.

### Independently verify the notebook

> Review and independently execute `Final_Project.ipynb` from a fresh kernel using the documented environment and local inputs. Verify calendar alignment, no leakage across chronological splits, training-only preprocessing, common test dates, reported metrics, portfolio calculations, and the final disclosure. Report failures and reproducibility limitations first. Do not change the research specification or overwrite source data; explain any files execution will regenerate before running it.

### Improve the notebook's explanation

> Improve the Markdown explanations in `Final_Project.ipynb` and its authoring script so a classmate can follow the question, forecast timing, benchmark, chronological splits, results, and limitations. Keep all primary model definitions, split dates, data, and reported findings unchanged. Explain that the 2026 test is within-cycle, that the tuned Ridge pipelines can have different penalties, and that an interval containing zero does not prove no effect. Regenerate the notebook as appropriate and verify that it runs.

### Add optional, clearly exploratory diagnostics

> Inspect the current Ridge evaluation and propose a small number of meaningful diagnostics for whether the paired result is sensitive to penalty choice or individual test dates. If feasible, implement a same-penalty comparison and a date-level influence summary as clearly labeled exploratory analyses. Preserve the existing primary specification, selected settings, test results, and conclusions; do not select a new winner on the final test. Explain what each diagnostic can and cannot establish and verify the calculations.

### Audit and collect competitive Senate markets

> Inspect the existing project and source documentation, then select competitive general-election Senate races separately for 2024 and 2026 using archived ratings available before the modeling period. Record the selection cutoff, all exclusions, party and token mappings, timestamps, missingness and rights. Retrieve daily at-or-before-noon New York observations with source timestamps and age flags. Investigate 2022 but use it as a separate sensitivity only if timezone and mapping are verified. Never interpolate using future prices. Prepare data and coverage documentation; report gaps without inventing observations.

### Compare the state-level extension

> Preserve the existing primary results and split dates. Add an explicitly exploratory comparison of market-only, market plus congressional-control, and market plus congressional-control plus state-race features, using the same eligible dates. Build average Democratic-price and average absolute change features using at least two valid preselected races; retain contributing counts. Fit preprocessing on training data only, tune Ridge on validation data with Lasso and constrained boosting as secondary models, and report MAE, RMSE, coverage and comparisons with persistence. The 2026 test has already been viewed: do not call it a new independent test or imply extra state markets resolve limited independent elections. Check token mapping, timezones, cutoff, missingness and split leakage.

### Investigate portfolio pricing gap

> Independently review the fixed-contract 2024 observed and theoretical portfolio values and verify their calculations. Investigate maturity mismatch, contract-specific versus IV30 volatility, quote timing, dividend assumptions and other documented pricing limitations. Report the findings as descriptive; do not invent observed 2026 quotes or treat theoretical values as realized trading profits. Preserve existing primary results.

### Review uncertainty and sample limitations

> Review the existing five-session block-resampling code and interpretation. Check how gaps, block construction, and resampling are handled, and explain the limits of inference with 37 dependent test observations from one election cycle. Suggest or implement only justified, clearly labeled sensitivity checks, without claiming cross-election significance or presenting exploratory results as preregistered. Preserve the original primary analysis.

### Clarify the portfolio application

> Review the proposal's portfolio scenarios against the actual notebook and report. Improve the explanation of why the project uses conditional theoretical valuations instead of outcome-weighted scenarios, and distinguish forecast IV, realized next-day SPY, theoretical reference values, and independently observed option prices. Preserve the closed 2026 observed-price gate unless independently verified comparable quotes are available. Do not invent scenario probabilities, option prices, or trading profits.

### Revise the report

> Revise the final project report for clarity and concision using the notebook and saved results as the source of truth. Lead with the question, persistence benchmark, main findings, and uncertainty; explain the limited number of election cycles and the portfolio scope change. Retain the methods, sources, disclosure, and material limitations. Follow the verified course page and formatting rules, regenerate the PDF using the existing workflow, and check the rendered pages and numerical consistency.

### Improve the presentation and speaking notes

> Review the slide deck, slide PDF, and speaking notes against the final notebook and report. Improve the nine-minute story, readability, and explanation of persistence, the uncertainty interval, within-cycle testing, and the conditional portfolio illustration. Keep the claims and numbers consistent with verified outputs. Preserve an editable presentation and regenerate the slide PDF using the repository's supported workflow. Inspect rendered slides for clipping and readability, and report any tools or checks that were unavailable.

### Final consistency and submission review

> Perform a read-only final review of the notebook, report, slide deck, slide PDF, and recorded submission requirements. Check numerical consistency, sample sizes, citations, disclosure, roster placeholders, reproducibility, and whether any claim exceeds the evidence. List concrete issues by priority and identify requirements that cannot be verified from the available course materials. Do not submit, publish, or change files.

## Team decisions still needed

- Who will independently validate the data, modeling, report, and slides?
- Which archived pre-election ratings and cutoff dates will determine competitive Senate-race selection for each year?
- Who will collect and verify state-market data and check source permissions?
- Does the instructor accept the revised portfolio scope, or is a specific scenario analysis required?
- What files and dependencies must be included for the grader to run the notebook?
- Who will check the final course instructions, complete the confidential peer evaluations, and submit each deliverable?
