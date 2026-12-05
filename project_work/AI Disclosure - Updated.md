# AI and Sources Disclosure

## Use of AI tools

Throughout this project, we used **ChatGPT, Gemini, and OpenAI Codex** to assist with research, data preparation, coding, and communication. Collectively, these tools helped us:

- Find potential data sources for the project.
- Clean and audit the data so that it could be used in our models.
- Structure the project process around our initial proposal and adapt that process to the data available.
- Write code for our machine learning models and scaffold the notebook according to our preset instructions for its desired format.
- Break down model outputs and identify information that could be useful in the report.
- Prepare draft versions of the report and presentation slides, which we then revised.

The AI-assisted work therefore contributed to the data preparation and auditing process, project workflow, model and notebook code, interpretation of outputs, and initial report and slide drafts. The team owns the project idea and the implementation of the specific models we selected. We reviewed the AI outputs, made our own decisions and revisions, and take responsibility for the final code, analysis, report, and slides. Before submission, we validated the data, outputs, and deliverables and ensured that we could explain the code and choices we submitted.

## AI tools and other sources

| Tool or source | Purpose and parts of the work affected |
| --- | --- |
| ChatGPT | Used alongside the other AI tools for assistance across the data sourcing and preparation, project planning, model code, notebook structure, output interpretation, and report and presentation drafting described above. |
| Gemini | Used alongside the other AI tools for assistance across the data sourcing and preparation, project planning, model code, notebook structure, output interpretation, and report and presentation drafting described above. |
| OpenAI Codex | Used alongside the other AI tools for assistance across the data sourcing and preparation, project planning, model code, notebook structure, output interpretation, and report and presentation drafting described above. |

| Polymarket Gamma API and CLOB price history | Election-market metadata and sampled historical prices for balance-of-power and state Senate data. Observation times do not establish quote freshness. |
| tanaerao/polymarket-midterms | Third-party trades used for provisional 2022 balance-of-power estimates; export timezone remains unverified. |
| Syncster historical market data | Exploratory SPY stock and options trade bars; extracted data lack noon bid/ask and vendor IV. Source accuracy and terms require review. |
| SpyForecast | End-of-day SPY IV30 and historical-volatility data joined by date; verify attribution, noncommercial and share-alike terms. |
| FRED DGS1MO | One-month Treasury yield proxy for preliminary option-IV calculations. |


## Team prompt log

The entries combine Shlok's disclosure, Brody's recovered chat history, and selected prompts from Douglas's Codex history. Brody's prompt wording and dates should be checked against the original conversation; the associated outcomes do not establish that those questions alone caused the team's choices. The available records may not cover all material prompts from every team member or tool.

| Date | Person | Tool | Exact prompt | Use or outcome |
| --- | --- | --- | --- | --- |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | can i download data for a specific event... namely "https://polymarket.com/event/balance-of-power-2026-midterms" | Identified 2026 event and markets. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | perfect... can i get the same for https://polymarket.com/event/balance-of-power-2024-election | Created 2024 daily data and aggregates. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | now for "https://polymarket.com/event/balance-of-power-2028-election" | Created 2028 data; noted missing observations. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | https://github.com/tanaerao/polymarket-midterms based on thsi github... can you make the balance of power 2022 files estimate? | Built provisional 2022 estimates; noted limitations. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | okay lets think about the noon SPY options data | Investigated intraday options sources. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | well try to get both bid-ask spread and trade prices closest to noon based on whats availaible | Extracted noon trades; no bid/ask or IV. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | merge the data into one file... the polymarket and options prices | Joined provider IV30 to election data by date. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | what if we use VIX data? | Considered VIX as a broad proxy; final use unconfirmed. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | okay now we are thinking if we can create an options portfolio using black sholes and then use ML later | Discussed pricing and forecasting in planning. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | okay then can i get the volalitylity and implied volatility of the spy options? | Informed later volatility and preliminary IV calculations. |
| 2026-12-01 | Shlok Bairagi | OpenAI Codex | okay but can we get the iv from a data source | Investigated provider end-of-day IV30. |
| 2026-12-01 | Brody Oliver | ChatGPT | where can we get this - **2022 election data:** We still need comparable Polymarket and SPY options data. | Researched historical 2022 election data, including the `tanaerao/polymarket-midterms` repository. The team subsequently used 18 provisional 2022 observations in a separate training sensitivity analysis, not the primary model. The historical source's timestamp timezone and some outcome construction remain unverified. |
| 2026-12-01 | Brody Oliver | ChatGPT | can we count 2022 as end of day and the rest as that since timezone is an issue | Considered whether standardizing observation times could improve comparability and reduce timing concerns. The team did not adopt end-of-day Polymarket observations across all years: 2024 and 2026 use noon New York time; the 2022 noon construction remains provisional because its source timezone is undocumented. |
| 2026-12-02 | Douglas Buckeridge | OpenAI Codex | can you review our outputs and scripts with our first draft of the final project notebook, the slides and the report and whether it is a feasible project and up to the standards of the project outline. do not change naything yet and simply provide feedback. our biggest concern is the lack of signficance in our results due to the limited amount of data we had to train and run our models on. | Reviewed outputs, feasibility and limitations. |
| 2026-12-02 | Douglas Buckeridge | OpenAI Codex | can you create a markdown file i can push to the github with next steps and how to proceed with the presentation and slides. | Created team next-steps file. |
| 2026-12-03 | Shlok Bairagi | OpenAI Codex | I want you to collect historical Polymarket election prediction data for swing states for 2026, 2024, and, if available, 2022. Collect and process this data in essentially the same way we did for our existing balance-of-power data. | Proposed state Senate extension. |
| 2026-12-03 | Shlok Bairagi | OpenAI Codex | Narrowing each year down to the top four or five main swing/battleground states highlighted in the earlier pre-election breakdowns gives:### 2024* Arizona* Michigan* Nevada* Pennsylvania* Wisconsin### 2026* Maine* Michigan* North Carolina* Ohio* Texas | Retrieved state data; later removed 2022 Senate series. |
| 2026-12-04 | Douglas Buckeridge | OpenAI Codex | can you update the next steps file to incorporate this new idea | Updated next steps for swing-state data. |
| 2026-12-04 | Douglas Buckeridge | OpenAI Codex | can you create a new notebook revision md file that explictly gives instructions on what changes we need to make explicitly to the notebook and the final report to incorporate the new data and make improvements to what we currently have. it should be based off the next steps md file but more specific to the notebook and the report so focusing on after step 4 onwards. | Created notebook and report revision instructions. |
| 2026-12-04 | Douglas Buckeridge | OpenAI Codex | did the state data make the ridge better or worse | Reviewed Ridge results with state data. |
| 2026-12-04 | Douglas Buckeridge | OpenAI Codex | with our current data what other questions could we answer in addition to our current findings to have a more deep report | Explored additional questions for the report. |
| 2026-12-04 | Douglas Buckeridge | OpenAI Codex | ok update the next steps and push it and make it concise and up to date. it doesnt need to contain old steps that are useless now. i feel like we are almost done so it is just reviewing and tidying | Revised next steps for final review. |
| 2026-12-04 | Douglas Buckeridge | OpenAI Codex | add any notebook or implementation changes to the next steps file and push that | Added remaining implementation steps. |
