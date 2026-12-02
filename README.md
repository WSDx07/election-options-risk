# Election Expectations and SPY Options Risk

**FIN 69000 · Fall 2026 · Custom final project**
Proposal: Joseph Huntine · November 22, 2026
Team members: **TODO: add names**

## Project question

Do changes in Polymarket expectations about congressional control help predict subsequent changes in the implied volatility of SPY options, beyond information in SPY returns and recent volatility? We will compare an election-variable model against a benchmark without those variables, then explore implications for a hypothetical options portfolio.

**Status:** The project plan is implemented in `Final_Project.ipynb` and has run top to bottom in a fresh kernel. On 37 final-test dates within the 2026 cycle, adding Polymarket reduces Ridge IV-change MAE from 0.7220 to 0.6823 volatility percentage points (5.51%), but improves on persistence by only 0.25%. The descriptive block interval includes zero. Results support a cautious exploratory conclusion. The 2026 portfolio is a conditional theoretical illustration because comparable fixed-contract end-of-day quotes remain unavailable. See `project_work/execution_status.md` for completed work and remaining team tasks.

## Custom project proposal

> This project would examine the relationship between election expectations, options prices, and portfolio risk. The idea was motivated by an article reporting that approximately 90% of Polymarket’s predictions for individual U.S. Senate races were correct. We propose investigating whether prediction-market data provides useful information for modeling financial market behavior.
>
> The analysis would focus on Polymarket’s expectations for the overall balance of power in Congress, including Democratic control of both chambers, Republican control of both chambers, and divided control. We would use regression to assess whether changes in these expectations help predict changes in the implied volatility of options on one U.S. equity ETF, accounting for ETF returns and recent market volatility. Comparing models with and without election variables would help determine whether Polymarket data adds predictive value.
>
> We would divide the data into three chronological ranges. The earliest range would be used to train the model, a later range to evaluate results and refine model choices, and the most recent range for a final test on previously unseen observations. The date boundaries would be established before modeling to preserve an independent final test.
>
> We would then apply the analysis to a hypothetical options portfolio. Historical stock-price and volatility changes would inform scenarios for different combinations of House and Senate control. Portfolio repricing would estimate potential gains and losses, with Polymarket odds providing weights for the scenario outcomes. An additional assignment scenario would illustrate potential share-delivery obligations and cash requirements.
>
> A central feasibility concern is whether Polymarket’s blockchain records provide sufficient historical coverage, trading activity, and independent observations to train and evaluate the model reliably. Numerous transactions within one election cycle may still contain limited variation in election expectations. We would first assess the available data and its overlap with historical options prices. If coverage is limited, the project would be presented as an exploratory election case study, with conclusions scoped to the available evidence.

The 90% claim is motivation from the original proposal; its underlying article and calculation still need to be sourced and checked.

## Files and data

- `Final_Project.ipynb` — executed notebook with data audits, calendar alignment, chronological splits, paired models, sensitivity checks, fixed-contract portfolio valuation, interpretation, and the required AI/source disclosure in its final cell. Its instructional structure follows the available `Example notebooks/ps1_key.ipynb`; Problem Sets 2 and 3 were not found.
- `Polymarket Data/` — daily noon election prices, supporting metadata, and a data-specific README. The 2024 and 2028 events include the presidency, while 2026 covers Congress; Congress-only sums are constructed differently across events.
- `SPY Options Data/` — original extracts plus frozen provider IV30 history for 2021–2026, Treasury rates, fixed portfolio positions, recovered 2022/2024 contract histories, and source provenance. The earlier noon extract remains a separate, limited source.
- `project_work/results/` — specification, complete exclusions, clean daily data, validation and final-test tables, per-date forecasts, portfolio values, figures, source hashes, and package versions.
- `project_work/` — report draft, data/methods record, portfolio explanation, disclosure, nine-minute speaking notes and oral-practice questions. Private peer evaluation remains a team responsibility.
- `output/pdf/` — report and 10-slide presentation drafts for team review; the report uses 12-point body text and standard margins. References are separate from the main body.
- `output/presentation/` — editable local presentation fallback with speaker notes.
- `ML Final Project Proposal.pdf` — original proposal.

The raw SPY Parquet files are excluded from Git because of their size and unverified redistribution terms. Source data and derived outputs retain their source-specific terms; no data, submission, or presentation has been published by this workflow. Provider attribution: **SpyForecast, spyforecast.com**, CC BY-NC-SA 4.0.

## Reproduce the analysis

Verified with Python 3.13. Install the recorded dependencies:

```powershell
python -m pip install -r requirements.txt
```

Open `Final_Project.ipynb` and restart the kernel and run all cells. Frozen local inputs make the notebook independent of network access. To rebuild and execute it from the readable authoring script, then regenerate the report and slide PDF:

```powershell
python scripts/build_notebook.py --execute
python scripts/build_project_outputs.py
python scripts/check_project.py
```

Source refresh is a separate, network-dependent action: `python scripts/prepare_project_data.py` downloads pinned source snapshots, reconciles provider overlap, applies the fixed entry rules and rebuilds derived inputs. It downloads approximately 115 MB of option-chain data but retains only the selected contract histories. Refreshing may change results and requires renewed review. The manifest records commits, URLs, hashes and portfolio selection rules. The notebook and analysis outputs do not require the JavaScript presentation builder; that optional builder uses the Codex presentation runtime documented in `scripts/build_presentation.mjs`.

The primary sample uses 2024/2026. Comparable provider 2022 IV is now available, but the provisional Polymarket construction enters only the separately labeled training sensitivity. The final test concerns later dates in an already partly observed 2026 election cycle, rather than an unseen election. Team members must verify the full roster and sources, independently review the work, complete confidential peer evaluations, rehearse, and submit the required files themselves.

## Course deliverables and deadlines

- **Report:** PDF, at most 10 pages, 12-point font and standard margins; references excluded, appendix at most 5 focused pages. Due **Saturday, December 5, 2026, 11:59 p.m. EST** on Brightspace.
- **One notebook:** submitted with report, runs top to bottom on a fresh kernel, with AI and sources disclosure in the last cell.
- **Peer evaluation:** submitted with report; evaluate teammates' contributions.
- **Slides:** one PDF, due **Monday, December 7, 2026, 8:00 a.m. EST** on Brightspace.
- **Presentation and oral exam:** in class December 7 or 9 as assigned; all attend both days. Present for 9 minutes, then answer questions for about 11 minutes. Practice together.

The report should address the question and decision, a justified benchmark and what ML adds; data sources and missingness; consequential choices; a surprise and what it taught; and the limits of the evidence. One team submits each deliverable. The course instructions say late final-project work is not accepted.
