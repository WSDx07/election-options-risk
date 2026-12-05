# AI and Sources Disclosure — bmoliver20

## Individual AI use

I used ChatGPT to investigate the availability of historical 2022 election-market data and to evaluate whether differing observation times across election years could affect the project's data comparability. These were research and methodological questions, rather than requests for ChatGPT to edit the project's repository.

## Individual prompt log

| Date | Person | Tool | Exact prompt | Use or outcome |
| --- | --- | --- | --- | --- |
| 2026-12-01 | Brody Oliver | ChatGPT | where can we get this - **2022 election data:** We still need comparable Polymarket and SPY options data. | Researched historical 2022 election data, including the `tanaerao/polymarket-midterms` repository. The team subsequently used 18 provisional 2022 observations in a separate training sensitivity analysis, not the primary model. The historical source's timestamp timezone and some outcome construction remain unverified. |
| 2026-12-01 | Brody Oliver | ChatGPT | can we count 2022 as end of day and the rest as that since timezone is an issue | Considered whether standardizing observation times could improve comparability and reduce timing concerns. The team did not adopt end-of-day Polymarket observations across all years: 2024 and 2026 use noon New York time; the 2022 noon construction remains provisional because its source timezone is undocumented. |

## Source referenced

- [tanaerao/polymarket-midterms](https://github.com/tanaerao/polymarket-midterms) — historical 2022 election-market trade records used by the project's provisional 2022 data construction.

## Review note

The prompt text and dates above are drawn from recovered chat-history wording and should be checked against the original conversation before final submission. The project outcomes reflect the repository's documented data notes and sensitivity analysis; they do not establish that these questions alone caused the team's final implementation.

This file is intended for teammate review and incorporation into the shared AI disclosure and final notebook prompt log.
