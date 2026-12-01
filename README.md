# Election Expectations and SPY Options Risk

**FIN 69000 · Fall 2026 · Custom final project**
Proposal: Joseph Huntine · November 22, 2026
Team members: **TODO: add names**

## Project question

Do changes in Polymarket expectations about congressional control help predict subsequent changes in the implied volatility of SPY options, beyond information in SPY returns and recent volatility? We will compare an election-variable model against a benchmark without those variables, then explore implications for a hypothetical options portfolio.

**Status:** Data exploration and project setup. No fitted model, results, or conclusion should be inferred from the files in this repository. Our current SPY options extract contains trade bars, not bid/ask quotes or implied volatility. Obtaining suitable historical noon IV or defensibly estimating it is a critical unresolved feasibility issue.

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

- `Final_Project.ipynb` — main notebook, with runnable data inventory and placeholders for the analysis. The final cell is reserved for the required AI and sources disclosure.
- `Polymarket Data/` — daily noon election prices, supporting metadata, and a data-specific README. The 2024 and 2028 events include the presidency, while 2026 covers Congress; Congress-only sums are constructed differently across events.
- `SPY Options Data/` — exploratory noon trade-bar extracts and methodology. These lack option quotes and IV; the source extract stops before the 2026 election.
- `project_work/` — placeholders and a concise game plan for the report, analysis, presentation, disclosure, and peer evaluation.
- `ML Final Project Proposal.pdf` — original proposal.

The raw SPY Parquet files are excluded from Git because of their size and unverified redistribution terms.

## Course deliverables and deadlines

- **Report:** PDF, at most 10 pages, 12-point font and standard margins; references excluded, appendix at most 5 focused pages. Due **Saturday, December 5, 2026, 11:59 p.m. EST** on Brightspace.
- **One notebook:** submitted with report, runs top to bottom on a fresh kernel, with AI and sources disclosure in the last cell.
- **Peer evaluation:** submitted with report; evaluate teammates' contributions.
- **Slides:** one PDF, due **Monday, December 7, 2026, 8:00 a.m. EST** on Brightspace.
- **Presentation and oral exam:** in class December 7 or 9 as assigned; all attend both days. Present for 9 minutes, then answer questions for about 11 minutes. Practice together.

The report should address the question and decision, a justified benchmark and what ML adds; data sources and missingness; consequential choices; a surprise and what it taught; and the limits of the evidence. One team submits each deliverable. The course instructions say late final-project work is not accepted.
