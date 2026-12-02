# Final project: next steps and Codex prompts

This document turns the first-draft review into a practical plan for completing the notebook, report, and presentation. It is a team working document, not a claim that the listed work has been completed.

## Current assessment

The project is feasible as an **exploratory forecasting case study**. The central question is whether congressional-control prices add information for forecasting next-session SPY 30-day implied-volatility changes. The available evidence does not establish a dependable forecasting advantage across elections.

On 37 final-test dates within the 2026 election cycle, Ridge with Polymarket features had MAE of 0.6823 volatility points, compared with 0.7220 for market-only Ridge and 0.6840 for persistence. The 5.51% improvement against market-only Ridge is much larger than the 0.25% improvement against persistence. The descriptive paired block interval includes zero, and the test covers only part of one election cycle. These results warrant a cautious conclusion; they do not prove that a larger sample would reveal an effect.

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

### 3. Improve the portfolio explanation

- [ ] Explain why the scope changed from outcome-weighted scenarios to conditional theoretical values and identify any course requirement that remains unmet.
- [ ] Clearly distinguish theoretical values from observed option prices, and state that using realized next-day SPY makes the exercise conditional rather than a complete advance forecast.
- [ ] Keep the 2026 observed-price gate closed unless comparable independent fixed-contract quotes are actually obtained and checked. Do not report theoretical reference errors as observed option-price errors or trading profit.
- [ ] Explain the limits of applying IV30 to aging fixed contracts, as well as the Black–Scholes, dividend, interest-rate, and exercise assumptions. Keep the short-assignment example separate from the long-straddle position.

### 4. Revise the report and presentation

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
- Does the instructor accept the revised portfolio scope, or is a specific scenario analysis required?
- What files and dependencies must be included for the grader to run the notebook?
- Who will check the final course instructions, complete the confidential peer evaluations, and submit each deliverable?
