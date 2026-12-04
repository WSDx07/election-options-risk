# Final project: review and next steps

Working plan for FIN 43800 / FIN 69000, Fall 2026. Based on the instructor's project outline supplied by the team, the proposal, and the current repository drafts. Checkboxes describe work to do; they do not assert that anyone has already completed it.

## What the instructor is grading

The project is graded as a whole, including the report, presentation, oral exam, and proposal for an approved own topic. The instructor emphasizes **judgment**: a fair later-period test, a justified benchmark, an explanation of what machine learning can teach beyond that benchmark, consequential choices, surprises, and limits. A careful tie with a benchmark can be a strong project. Trees are not required. Every team member must be able to explain every submitted line and choice.

**Important restrictions:** Brightspace files must stay in the course and must not be posted publicly. Do not upload course materials, the instructor's slides, or course data to a third-party AI tool. Check the terms for independently obtained data. The instructor encourages AI help for specific questions, one at a time, and requires a prompt log and disclosure. Team members are responsible for their own understanding and final work.

## Current standing and priorities

The professor suggested adding state-level election markets. The team supplied five Senate races per year for 2024 and 2026 after the elections; a consistent selection rule based on contemporaneous pre-election information has not yet been verified. The team excluded the 2022 state Senate data. This extension is exploratory: the existing 2026 test has been viewed, and more markets do not create independent election cycles or guarantee statistical significance.

The proposal contemplated outcome-specific, Polymarket-weighted election scenarios. The current portfolio application instead uses conditional theoretical valuations, including the observed next-day SPY price, and lacks comparable 2026 option quotes for an independent observed-price test. Explain this change and verify whether it is acceptable under the official course requirements.

The project asks: **Do Polymarket congressional-control prices improve forecasts of the next trading day's change in SPY 30-day implied volatility?** The practical decision is whether these prices add enough predictive information to justify using them in a volatility forecast and an illustrative options-valuation application.

- The saved primary design has 328 training, 83 validation, and 37 final-test observations. It uses 2024 and 2026 data, with a test on later dates **within the 2026 cycle**, not an unseen election. The design is retrospective, not a prospective preregistration.
- Test MAE is 0.7220 volatility points for market-only Ridge, 0.6823 for Ridge with Polymarket, and 0.6840 for persistence. The Polymarket Ridge MAE is 5.51% lower than market-only Ridge, but only 0.25% lower than persistence. The descriptive paired block interval spans zero. These are exploratory findings, not evidence of a dependable cross-election advantage or proof of no effect.
- The two Ridge versions chose different validation penalties: 100 for market-only and 1,000 with Polymarket. The primary comparison therefore evaluates separately tuned pipelines; it is not a causal estimate or a controlled single-penalty effect of the extra inputs.
- The notebook already exports fitted Ridge coefficients, reports Lasso and boosted-tree comparisons, and includes date-level errors. The project needs a clearer explanation of **what these analyses reveal about the question**, including what cannot be learned reliably. Coefficients are conditional, shrinkage-dependent associations, not causal effects.
- The proposal described election-outcome scenarios weighted by Polymarket prices. The draft instead uses conditional theoretical valuations with the observed next-day SPY price. Comparable 2026 fixed-contract end-of-day quotes are missing, so independent observed-price accuracy is not established. Explain this change and confirm whether it is acceptable for the approved proposal.
- The notebook has an AI/source disclosure, but the current disclosure does **not visibly provide the required detailed, dated, attributed prompt log**. Reconstruct the log from actual records and team recollections, mark gaps honestly, and start logging immediately. Do not invent prompts or attribute work to someone without evidence.
- The notebook, report, and slide PDFs exist. Saved checks report a successful execution and a nine-page report body, but the latest review did not independently rerun the notebook or verify every source. Human review, team understanding, and final submission remain the team's responsibility.
- The 2024 and 2026 state Senate price files and their timestamped supporting files have been collected. The [state coverage audit](senate_state_coverage_audit.md) reports **268 of 328** original training dates, **83 of 83** validation dates, and **37 of 37** test dates have all five state levels and prior-session changes. The remaining 60 training dates lack state coverage or a previous-session state price. No state-feature models have been fitted.
- Saved MAE and RMSE were independently recalculated for all seven original forecasts on the same 37 test dates. Recorded Polymarket timestamps and ages passed checks; provider IV publication time and independent NYSE calendar verification remain unresolved. A fresh-kernel run remains outstanding: Python 3.14 could not install pinned pandas and the attempted Python 3.12 setup stalled. Do not treat the audit as an independent complete notebook run.

## 1. First: protect course materials and verify permissions

- [X] Determine whether the GitHub repository is public or private and who can access it. Inspect tracked files and prior commits, not just the current working tree.
- [X] Identify the origin of `Example notebooks/ps1_key.ipynb`, `Suggested Readings/`, the proposal, and any other course-provided files. Do not assume that a paper or file may be publicly redistributed simply because it can be accessed online. Check independent data licenses, attribution, and redistribution rights, including derived data where applicable.
- [X] If a Brightspace file or other restricted material has been made public, stop further public sharing of the affected content, contact the instructor or course staff, and work out the appropriate removal or repository-privacy steps. Deleting a current file alone may not remove it from Git history. Do not rewrite shared history without coordinating with the team.
- [X] For future AI questions, do not upload or paste course materials, instructor slides, or course data into a third-party tool. Ask a narrow question using an original, sanitized example or your own description, subject to the instructor's instructions. Discuss any uncertainty with course staff.
- [X] Confirm that the own topic and team were approved. If not, resolve that with the instructor; the outline requires approval and a one-page proposal for an own topic.

## 2. Assign responsibility and build the prompt log

- [X] Assign owners for source verification, notebook and modeling, portfolio, report, slides, prompt log, peer evaluations, and submissions. Each person still reviews the whole project and practices explaining it.
- [X] Create one shared team prompt log and begin recording prompts as they are used. For each prompt whose answer shaped code, a choice, or text, record **date, person, tool, exact prompt, and one line stating whether and how the answer was used, changed, or dropped**. Routine questions whose answers did not materially shape the work do not need entries.
- [X] Recover previous material prompts from available conversation records, team notes, and Codex sessions under `~/.codex/sessions` or `codex resume`, as appropriate. Whole-chat links may supplement exact entries but do not replace them. If records are unavailable, clearly identify the gap rather than fabricate a history.
- [X] Before submission, place the team log in the notebook's **last cell**, alongside disclosure of each AI tool and other source, what it was used for, and which portions of the work came from it. Confirm the attribution reflects actual use. Protect personal or sensitive information when choosing where the working log is stored.
- [X] Review whether past AI use complied with the instructor's rules. Do not hide uncertainties; seek course guidance if necessary. The team's job now is to understand, check, and take responsibility for the work.

Prompt-log format:

| Date       | Person      | Tool or source | Exact prompt                         | What the team did with the answer          |
| ---------- | ----------- | -------------- | ------------------------------------ | ------------------------------------------ |
| YYYY-MM-DD | Actual name | Actual tool    | Exact wording copied from the record | Used, changed, or dropped; explain briefly |

This is a template, not a reconstructed entry. Log a prompt when it is used and its answer materially shapes the work.

## 3. Settle the question and explain what ML teaches

- [ ] Write a short, team-owned answer to: What decision are we informing? Why is next-day IV change relevant? What would justify using the added information over persistence?
- [ ] Explain persistence: tomorrow's IV forecast equals today's IV, so predicted change is zero. It is a credible low-complexity reference for a persistent series and is available without election features. Also explain why market-only Ridge is the comparison for incremental election information.
- [ ] Explain what the models can add in principle: combine market variables and election prices, shrink correlated inputs, and produce a forecast that changes with observed conditions. Then answer what they actually show here: the tuned Ridge comparison improves over market-only Ridge but barely over persistence; Lasso's paired predictions are identical; and the tree comparison does not show a clear practical improvement. Do not promise insight the models did not establish.
- [ ] Inspect the existing coefficient and date-error outputs to explain one or two defensible patterns. Check how scaling and regularization affect coefficient magnitudes; correlated outcome prices make individual coefficients unstable and difficult to interpret. Avoid causality, feature-importance rankings, or economic stories unsupported by the evidence.
- [ ] Choose a real surprise and explain why it matters. Candidates already in the draft are persistence nearly matching the richer model and recovering fixed-contract history from less-filtered 2022/2024 data. Use the one the team actually finds informative, and connect it to a decision or lesson.
- [ ] Use sample limitations as an explanation of **what cannot be inferred**, not as the whole explanation of results. Consider persistence, noisy election measures, benchmark strength, model shrinkage, changing market definitions, and economic reasons an effect may be weak. Distinguish possible explanations from demonstrated findings.

## 4. Verify the design and results without reusing the test for selection

- [ ] Independently trace source provenance, definitions, timing, missingness, selection, and who or what is absent from the data. Verify claims about prior work, including what the cited paper actually studied and how the team's question differs. Check publication-time and historical-revision limitations.
- [ ] Recheck NYSE-session alignment, missing-session handling, lags, target boundaries, common eligible dates, training-only preprocessing, validation tuning, and the frozen test. Confirm that target dates and features were available under the stated cutoff; acknowledge where that cannot be verified.
- [ ] Recalculate the results from saved test predictions, including MAE, RMSE, sample counts, the 5.51% paired Ridge difference, and the 0.25% difference from persistence. Review all model results, not just favorable ones.
- [ ] Assess the block-resampling method, including its treatment of excluded dates, and report its result as a short-series descriptive uncertainty diagnostic. The interval crossing zero does not establish no effect. Thirty-seven correlated dates are not 37 independent elections; adding more dates in the same cycle does not by itself solve cross-election generalization.
- [ ] If genuinely useful, inspect whether results depend on a few dates or on penalty choices. Label any checks designed after seeing the test **exploratory**. A same-penalty check answers a different, narrower question; do not substitute it for the primary result or select a new model on the same test. Additional tuning or redesign requires a truly new untouched test for a fresh confirmatory claim, if such data are available.
- [ ] Have a team member run the submitted notebook top to bottom from a fresh kernel in a clean environment. Confirm inputs and dependencies will be available to the grader, document commands and discrepancies, and verify the disclosure is the last cell. Notebook execution regenerates outputs: check which files will change before running it.

## Competitive Senate race extension

### Competitive Senate market data

- [ ] Verify archived race ratings or forecasts and their publication dates for the team-supplied 2024 and 2026 races. The lists were supplied retrospectively; record this and do not claim ex-ante selection unless independently established. Do not revise races based on model performance.
- [ ] Independently verify each matched general-election contract, including state, candidate, party, token, full resolution rules, and dates. The local audit checked party labels and YES outcomes in stored metadata, not every resolution rule. Exclude primaries and unverified mappings; keep ambiguous races separate.
- [X] Retrieve 2024/2026 historical observations in explicit date ranges and select the latest API observation at or before noon New York time. The compact files and detailed timestamp/age files are available; the API timestamp is not proof that the underlying quote or trade is fresh.
- [X] Restrict the state Senate extension to 2024 and 2026; the team excluded the 2022 state Senate files because their timing could not be verified. The separate 2022 balance-of-power sensitivity is unchanged.
- [X] Prepare daily state-level files and a coverage audit by year, race, party, and split; include reported observation ages and date-level overlap. See `senate_state_coverage_audit.md` and `results/senate_state_coverage_by_market.csv`, `senate_state_overlap_by_split.csv`, and `senate_state_overlap_dates.csv`.
- [ ] Independently verify contract resolution rules, actual underlying trade/quote freshness, selection ratings and cutoff dates, and source rights before redistribution. The local audit checked party wording, YES token mapping and API observation timestamps, but did not independently establish these remaining items.

**Status:** The documented files and overlap audit exist. The coverage supports an exploratory comparison on the common sample; pre-election race selection, resolution rules, trade freshness and permissions remain unverified. State-feature modeling has not begun.

### State-level exploratory comparison

**Modeling idea:** Test whether competitive Senate state markets add information beyond the existing market and congressional-control inputs for forecasting the next trading session's change in SPY IV30. Add this as a clearly labeled notebook extension and preserve the original analysis. The state features summarize the average Democratic contract price and the average magnitude of its prior-session movement across the selected races; the latter measures market movement, not a directional shift. Keep the contributing race count and require at least two valid races for each aggregate. Construct changes on the full trading-session calendar before filtering to model dates, without filling missing observations or using future prices.

The main comparison is three separately fitted and validation-tuned Ridge pipelines on identical eligible dates: (1) market-only, (2) market plus congressional-control, and (3) market plus congressional-control and state features. Compare each with the zero-change persistence benchmark. The coverage audit identifies 268 training, 83 validation, and 37 test dates for this common sample; verify those counts in the modeling run. Report the original 328-training-date analysis separately because its training sample differs. Since the test has already been viewed and race selection was retrospective, describe the extension and its uncertainty as exploratory.

- [ ] Keep the original IV30 target, chronological split boundaries, persistence benchmark, existing models, saved results and conclusion intact. The 2026 test has already been reviewed, so label the added comparison exploratory, not an independent new final test.
- [ ] For each day, construct the average Democratic-price level and average absolute trading-day price change across the preselected races. Retain the count of contributing races; require at least two valid races and leave incomplete aggregates missing instead of filling with zero. If fewer than two reliable races are available for an election, omit that year's expanded comparison and report the gap.
- [ ] Compare market-only, market plus congressional-control prices, and market plus congressional-control and state-race features on identical eligible dates. Refit and retune all baselines on the common 268 training dates, use the same 83 validation and 37 test dates, and report the original 328-training-date results separately so changed coverage is not mistaken for improvement.
- [ ] Use Ridge for the main exploratory comparison, with Lasso and constrained boosted trees as secondary comparisons. Fit preprocessing on training data only, tune using training and validation data, and report MAE, RMSE, sample counts, differences against the congressional model and persistence, and date-level results.
- [ ] Assess uncertainty and dependence, preserve all negative or mixed results, and explain that extra state markets or daily observations do not add independent elections, guarantee statistical significance, establish causality, or validate future-election performance.
- [ ] Verify candidate-to-party mapping, token IDs, daylight-saving transitions, no post-cutoff observations, duplicate timestamps, split boundaries, identical comparison dates, missingness, and training-only preprocessing. Update notebook documentation and disclosure while preserving the original analysis and results.

**Deliverable:** clearly labeled exploratory results and a data-quality summary, or a documented explanation if coverage is insufficient.

## 5. Resolve and explain the portfolio scope

- [ ] Compare the approved proposal with the current portfolio section and determine whether outcome-weighted scenarios are required. If needed, ask the instructor whether the defensible conditional illustration is acceptable; do not represent approval as already granted.
- [ ] State the scope change plainly: the current application uses model-implied volatility and the realized next-day SPY price to illustrate theoretical fixed-position values. It does not estimate outcome-specific shocks or validated probability-weighted gains and losses.
- [ ] Explain the fixed positions, price observations, and assumptions. The 2026 observed-price gate remains closed unless comparable, independently observed fixed-contract prices are obtained and checked. Do not call a theoretical reference an observed option price or a trading profit.
- [ ] Explain that common IV30 is an imperfect proxy for aging call and put contracts; Black–Scholes, dividend yield, rate, European exercise, transaction costs, and price timing are consequential assumptions. Keep the separate hypothetical short assignment example distinct from the long straddle.
- [ ] If the team develops an additional scenario exercise, identify assumptions and sensitivity clearly. Do not invent historical outcome-conditioned returns or call raw market prices calibrated probabilities without support.

### Additional portfolio checks

- [ ] Explain why the scope changed from outcome-weighted scenarios to conditional theoretical values and identify any course requirement that remains unmet.
- [ ] Independently verify and investigate the saved 2024 observed-versus-theoretical portfolio pricing gap, including contract maturity, IV30 versus contract IV, dividend assumptions, quote timing, and calculation accuracy. Do not attribute the gap to any one cause before testing.
- [ ] Clearly distinguish theoretical values from observed option prices, and state that using realized next-day SPY makes the exercise conditional rather than a complete advance forecast.
- [ ] Keep the 2026 observed-price gate closed unless comparable independent fixed-contract quotes are actually obtained and checked. Do not report theoretical reference errors as observed option-price errors or trading profit.
- [ ] Explain the limits of applying IV30 to aging fixed contracts, as well as the Black–Scholes, dividend, interest-rate, and exercise assumptions. Keep the short-assignment example separate from the long-straddle position.

## 6. Revise the notebook, report, and slides

### Notebook

- [ ] Make the research question, timing, comparison, modeling choices, outputs, and interpretation understandable to a classmate without depending on external script comments. Check that the authoring script and generated notebook agree.
- [ ] Explain the economic meaning of MAE in volatility points and why the 5.51% and 0.25% comparisons answer different questions. Show mixed results and caveats near the headline result.
- [ ] Add concise, evidence-bounded interpretation of what the models did and did not teach, including the benchmark's strength and limitations of coefficients. Remove unnecessary complexity that the team cannot explain.
- [ ] Verify the source list, prompt log, and AI disclosure in the last cell. Preserve accurate attribution and a reproducible run.

### Report

Organize around the instructor's five questions, not a tour of algorithms:

1. **Question and decision:** explain the question, reasonable benchmark, and what ML can learn beyond it.
2. **Data:** sources, coverage, missing observations, differences across years, and relevant prior work.
3. **Choices:** timing, features, chronological splits, tuning, missingness, evaluation, and portfolio assumptions; explain why they matter.
4. **Surprise:** present a real result that challenged an expectation and the lesson learned.
5. **Limits:** address dependence, few cycles, within-2026 testing, uncertainty, source timing, the portfolio scope, and claims the evidence cannot support.

- [ ] Keep the report at most **10 pages**, 12-point font, standard margins; references do not count and an optional focused appendix may add at most five pages. Check the generated PDF visually, including references and figure readability.
- [ ] Explain that a near-tie with a strong benchmark is meaningful and present conclusions in proportion to the evidence. Check all report numbers against the final notebook.

### Presentation and oral exam

- [ ] Create a nine-minute narrative: question and decision; data and timing; benchmark and choices; what the models reveal; main results and uncertainty; portfolio illustration; surprise and limits. Simplify dense tables and make sources and labels readable from a classroom.
- [ ] Ensure each team member can explain every part, including why the test is fair, why persistence is reasonable, what the model learned, what the bootstrap does, what the penalty difference means, and why conditional valuations are not trading results.
- [ ] Rehearse together **out loud and timed more than once**. Practice approximately 11 minutes of questions and make sure answers reflect each person's own understanding.
- [ ] Check editable slides and the final PDF for numerical consistency, legibility, and rendering issues.

## 7. Submission checklist

- [ ] Confirm the actual roster and approved topic; agree on one responsible submitter and backup for each deliverable.
- [ ] Report PDF: at most 10 body pages, 12-point font, standard margins; references excluded, appendix at most five focused pages. Submit with **one Jupyter notebook** and peer evaluations by **Saturday, December 5, 2026, 11:59 p.m. EST** on Brightspace.
- [ ] Notebook: clean-kernel top-to-bottom run; final cell includes sources, AI disclosure, and the team prompt log. Confirm any required supporting files are available under course rules.
- [ ] Peer evaluation: each person evaluates teammates' contributions. Complete it privately and accurately; do not invent assessments.
- [ ] Slides: one PDF due **Monday, December 7, 2026, 8:00 a.m. EST** on Brightspace regardless of presentation day.
- [ ] Presentation and oral exam: assigned December 7 or 9; everyone attends both days. Confirm the assignment and the use of the classroom computer.
- [ ] Verify each submission was received. The outline says final-project work is not accepted late.

## Narrow prompts for Codex

The instructor asks for specific questions, one at a time. These prompts are starting points: use them one at a time, adapt them to the team's actual question, and log the **exact prompt actually used** if its answer materially shapes code, a choice, or text. Do not upload or paste course materials, instructor slides, or course data into a third-party AI tool. When asking about code or concepts, use a sanitized example or your own description where necessary. A team member should review and understand every answer before using it.

### Understanding the benchmark

> In a next-day volatility-change forecasting problem, explain why predicting zero change can be a reasonable benchmark. Give two reasons it could be difficult to beat and one limitation of the benchmark.

### Audit and collect competitive Senate markets

> Inspect the existing project and source documentation, then select competitive general-election Senate races separately for 2024 and 2026 using archived ratings available before the modeling period. Record the selection cutoff, all exclusions, party and token mappings, timestamps, missingness and rights. Retrieve daily at-or-before-noon New York observations with source timestamps and age flags. Exclude 2022 state Senate races from the extension. Never interpolate using future prices. Prepare data and coverage documentation; report gaps without inventing observations.

### Compare the state-level extension

> Preserve the existing primary results and split dates. Add an explicitly exploratory comparison of market-only, market plus congressional-control, and market plus congressional-control plus state-race features, using the same eligible dates. Build average Democratic-price and average absolute change features using at least two valid preselected races; retain contributing counts. Fit preprocessing on training data only, tune Ridge on validation data with Lasso and constrained boosting as secondary models, and report MAE, RMSE, coverage and comparisons with persistence. The 2026 test has already been viewed: do not call it a new independent test or imply extra state markets resolve limited independent elections. Check token mapping, timezones, cutoff, missingness and split leakage.

### Investigate portfolio pricing gap

> Independently review the fixed-contract 2024 observed and theoretical portfolio values and verify their calculations. Investigate maturity mismatch, contract-specific versus IV30 volatility, quote timing, dividend assumptions and other documented pricing limitations. Report the findings as descriptive; do not invent observed 2026 quotes or treat theoretical values as realized trading profits. Preserve existing primary results.

### Interpreting the tuned Ridge comparison

> Two Ridge pipelines use the same test dates but choose different penalties on earlier validation data. What does their out-of-sample error comparison measure, and why does it not isolate a causal effect of the additional features?

### Understanding a coefficient

> Explain how to interpret a Ridge coefficient when the predictor was standardized, and how regularization and correlated predictors limit comparisons of coefficient magnitudes. Use a small made-up example.

### Reviewing time splits

> Explain how to prevent a next-session target from crossing chronological training, validation, and test boundaries. Use a small fabricated example with a missing trading day.

### Evaluating uncertainty

> Explain what a moving-block bootstrap of paired forecast-error differences is trying to preserve, and what an interval from a short, single-event test cannot establish. Use invented numbers.

### Examining date-level influence

> Given a table of dates and paired absolute forecast errors, show how to calculate the contribution of each date to the average error difference. Explain why inspecting the held-out test cannot be used to select a new primary model and still call that test untouched.

### Clarifying the portfolio calculation

> Explain the distinction between an advance option-value forecast and a theoretical valuation that uses the realized next-day underlying price. List the assumptions needed to interpret each, using a hypothetical example.

### Checking a single implementation detail

> Explain this short, sanitized code snippet line by line and identify whether scaling is fit only on training data. [Insert only the minimum code needed, after checking the instructor's AI and data restrictions.]

### Strengthening the report's argument

> Given these independently written bullet points and verified summary numbers, suggest a concise explanation of what a model adds beyond a persistence benchmark and what remains uncertain. Do not invent findings or sources. [Insert the team's own summary, not course materials.]

### Practicing the oral exam

> Ask me one oral-exam question at a time about chronological forecast evaluation, benchmark choice, model interpretation, or conditional valuation. After I answer, identify any reasoning gaps and let me try again. Use a fictional example.

### Final consistency check

> Using only the independently verified summary numbers I provide, suggest a checklist for checking that a notebook, report, and slides use consistent sample counts, units, benchmark comparisons, and limitations. Do not infer missing results. [Provide a sanitized summary.]

## Before committing changes

- [ ] Inspect `git status` and `git diff`; stage only intended files and exclude unrelated files such as `.DS_Store`.
- [ ] Check source and course-material sharing restrictions before making any repository public or pushing restricted files. Confirm the prompt log contains no information the team should not share.
- [ ] Have another team member review substantive changes and confirm that the generated artifacts match the final notebook and that every material AI prompt is recorded.

## Team decisions still needed

- Confirm the previously assigned owners for independent validation and submission remain current; sections 1 and 2 are marked complete by the team.
- Who will independently validate the data, modeling, report, and slides?
- Which archived pre-election ratings and cutoff dates will determine competitive Senate-race selection for each year?
- Who will collect and verify state-market data and check source permissions?
- Does the instructor accept the revised portfolio scope, or is a specific scenario analysis required?
- What files and dependencies must be included for the grader to run the notebook?
- Who will check the final course instructions, complete the confidential peer evaluations, and submit each deliverable?
