# Final project next steps

The v2 notebook, report, and slides are ready for **team review and tidying**. Preserve the original deliverables for comparison. Avoid adding new analyses unless the team identifies a specific requirement or material error that makes one necessary.

## Current v2 files

- Notebook: `Final_Project_v2.ipynb`.
- Report: `output/pdf/Election_Options_Report_v2.pdf`; editable version: `output/docx/Election_Options_Report_v2.docx`.
- Slides: `output/pdf/Election_Options_Slides_v2.pdf`; editable version: `output/presentation/Election_Options_Slides_v2.pptx`.
- Team disclosure and prompt log: `project_work/AI Disclosure.md` or `project_work/AI Disclosure.docx`. Choose one shared working copy so entries do not diverge.
- Original-versus-v2 review: `project_work/V2_COMPARISON_REVIEW.md`. Clean-run instructions: `project_work/v2_reproducibility.md`.

The PDF report currently has **10 body pages plus references**, so recheck its length after edits. The Word report and PowerPoint are editable working copies: if the team edits them, regenerate and check the final PDFs and reconcile them with the notebook. The Word report's figures are images.

## Finish the notebook and analysis review

- [ ] Have a teammate run `Final_Project_v2.ipynb` from a fresh kernel using the documented Python 3.12 and pinned dependencies. Confirm the grader will have the necessary local inputs, check generated outputs, and keep the AI disclosure as the last cell. The prior clean run passed; the recorded IV hash difference was traced to LF versus CRLF line endings. Hash agreement does not establish vendor accuracy.
- [ ] Make the v2 notebook easier to follow: add a short Part G summary of the state and election-timing findings alongside the original result. Explain the matched-sample comparisons, the small subgroup sizes, and why the timing analysis is exploratory. If helpful, split the state-extension code into smaller labeled cells. Edit `scripts/build_notebook_v2.py`, regenerate the v2 notebook, and review changed outputs; preserve the original notebook.
- [ ] Explain the near-tie with persistence and the small effect of adding state prices. Possible explanations include small day-to-day IV changes, overlapping information in congressional and state prices, aggregation across races, and Ridge shrinkage. Present these as hypotheses unless the analysis directly supports them, not as established causes.
- [ ] Keep the existing Ridge, Lasso, boosted-tree, and persistence comparisons. If a material correction requires changing a model after reviewing the test, label the revised analysis exploratory and do not describe the same test as a fresh independent evaluation.
- [ ] Independently review the date alignment, missing-session handling, split boundaries, training-only preprocessing, and common comparison dates. Verify the state contracts' party/token mappings and resolution rules, source and redistribution rights, and any available evidence on race selection and underlying trade/quote freshness. Verify provider IV publication timing if possible; otherwise keep the limitation explicit.
- [ ] Confirm that the notebook, report, and slides agree on numbers and conclusions. In the matched 37-date test, congressional Ridge MAE is **0.6776**, state-extended Ridge is **0.6784**, and persistence is **0.6840** volatility points. The state extension and the 30-day timing comparison are exploratory: the 2026 test was already viewed, the race list was retrospective, and the groups cover one election cycle. Do not claim causality or reliable future-election performance.

## Finish the disclosure and team review

- [ ] Complete the shared [AI disclosure and prompt log](AI%20Disclosure.md) using **actual** tools, sources, people, dates, exact material prompts, and how each answer was used, changed, or dropped. Replace or remove the fictional examples; identify missing records honestly. Copy the verified disclosure and log into the submitted notebook's **last cell**.
- [ ] Confirm the approved topic, team roster, individual responsibilities, and any remaining source permissions. Do not upload course materials, instructor slides, or course data to third-party AI tools; check data-sharing rights before sharing other material.
- [ ] Review the portfolio section: the current illustration uses observed next-day SPY in a conditional theoretical valuation, while the proposal contemplated outcome-weighted scenarios. Confirm whether the instructor accepts that scope. Investigate the 2024 observed-versus-theoretical pricing gap; retain the limitation that comparable 2026 observed option prices are unavailable.
- [ ] Have each team member review the full submission and explain the question, persistence benchmark, split and tuning, state result, timing analysis, uncertainty, and portfolio limits. Rehearse the presentation aloud and time it; agree on a genuine takeaway or surprise.

## Final deliverables and submission

- [ ] Check the final report against the course instructions: **at most 10 body pages**, 12-point font and standard margins; references excluded, with any optional appendix at most five pages. Inspect figure readability and ensure all reported values match the final notebook.
- [ ] Check the slide PDF for legibility and consistency with the final report and notebook. Confirm the final notebook runs top to bottom and its last cell contains the verified sources, AI disclosure, and prompt log. Complete peer evaluations privately.
- [ ] Confirm current deadlines and submission instructions in Brightspace. The team's existing checklist records **report PDF, one notebook, and peer evaluations: Saturday, December 5, 2026, 11:59 p.m. EST**, and **slide PDF: Monday, December 7, 2026, 8:00 a.m. EST**. Assign a submitter and backup, then verify receipt.
- [ ] Before committing or sharing, inspect the diff and exclude unrelated or restricted files and sensitive prompt-log details. Do not assume that deleting a file removes it from Git history.
