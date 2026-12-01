# Reading summary: U.S. Presidential Elections and Implied Volatility

## Paper and why it matters for our project

**John W. Goodell and Sami Vähämaa, “U.S. Presidential Elections and Implied Volatility: The Role of Political Uncertainty.”** The supplied manuscript is dated August 13, 2012. References below use the paper’s printed page numbers; its title page has no printed page number. Source: [the supplied PDF](ssrn_id2131186_code375752.pdf).

The paper asks whether changes in election expectations are associated with changes in option-implied stock market volatility. It combines Iowa Electronic Markets (IEM) presidential election prices with the VIX, an option-implied measure of S&P 500 volatility. This makes it a useful precedent for our proposed use of Polymarket and SPY options. **Its main analysis is an explanatory association, not an out-of-sample forecasting test**, and several of its variables use the eventual election result. We should therefore adapt its ideas, not copy its specification unchanged.

## Main takeaway

Across five presidential election cycles from 1992 through 2008, the authors report that monthly increases in the market-implied probability of the **eventual winning candidate** were positively associated with monthly increases in VIX. In some specifications, this association remained after controlling for a separate measure of how close the race was. Their interpretation is that learning which candidate may win can coincide with uncertainty about future policy and its economic effects—even when uncertainty about the winner declines (pp. 3–4, 15–20).

This is a surprising result, not a universal prediction that a Democratic or Republican victory raises market volatility. The winner is defined retrospectively, the sample is small, and the analysis does not establish that election expectations cause volatility or improve future forecasts.

## Research question and motivation

The authors distinguish two types of uncertainty (pp. 8–10):

1. **Election-outcome uncertainty:** How uncertain is the identity of the winner? In a two-candidate race, a 50/50 split represents maximum uncertainty about the winner; probabilities near 0/100 represent less uncertainty.
2. **Political or policy uncertainty:** What uncertainty do investors face about the policies and economic consequences associated with a likely winner? A clearer electoral favorite can coincide with investors reassessing an administration’s likely policies.

These can move differently. A market might become more certain about the election outcome while becoming more uncertain about its economic consequences. Our project should likewise distinguish a change in *who is expected to control Congress* from a change in *how uncertain congressional control is*.

The paper’s discussion contrasts two hypotheses (pp. 8–10):

- **Election uncertainty hypothesis:** Implied volatility falls as election probabilities move away from an even split and the outcome becomes less uncertain.
- **Political uncertainty hypothesis:** Implied volatility rises as the eventual winner’s election probability increases, potentially reflecting changing expectations about future policy. This is the authors’ proposed mechanism, not an identified causal effect.

The first hypothesis can be restated more carefully as an expectation of a positive relationship between volatility and uncertainty about the winner; the paper itself describes it in terms of reduced volatility as probabilities move away from 50/50.

## Data and construction

### Election expectations

The authors use IEM prices on presidential election contracts in **1992, 1996, 2000, 2004, and 2008**, with monthly observations from February through November of each election year. Observations are marked using the first trading day of each month, so their November observation does not represent Election Day itself (pp. 10–12).

Their main election variable, `PROBWIN`, is the implied probability of the candidate who **ultimately won**. They analyze monthly percentage changes in that probability. Identifying the eventual winner requires information from after the election, so it is unsuitable as a real-time predictor for our proposed out-of-sample exercise.

They interpret contract prices as probabilities using the binary payoff structure, while simplifying away third-party candidates (p. 12). For our data, Polymarket prices likewise provide market-implied indicators, but prices need not be calibrated probabilities or sum exactly to one. Our 2028 “Other” outcome is missing, and the 2024/2028 Congress totals are sums of presidential-control combinations; they should not be assumed equivalent to direct 2026 contracts.

### Election uncertainty

The authors define an election-uncertainty measure that is highest for a 50/50 split and lowest when either candidate is certain. With `p` as the eventual winner’s probability, the measure can be written:

```text
ELECUN = 1 - |2p - 1|
```

Examples: `p = 0.50` gives `ELECUN = 1`; `p = 0.90` gives `0.20`; and `p = 0` or `1` gives `0`. The measure is symmetric: 49/51 and 51/49 yield the same value, although which candidate leads changes. The paper uses changes in this measure in its regressions (pp. 12–13).

**Project application:** The basic idea is useful, but our congressional outcomes have more than two categories. We should not automatically apply this binary formula to all outcomes or silently treat missing “Other” as zero. If we use a multi-outcome concentration or uncertainty measure, define it in advance, examine missingness and the fact that prices may not sum to one, and state any normalization assumptions. A simpler initial approach is to use a small set of clearly defined changes in Congress-control prices.

### Market uncertainty

The paper uses **VIX**, calculated from S&P 500 index options, as an approximately 30-day option-implied measure of market volatility (p. 11). Its main dependent variable is the monthly percentage change in VIX. VIX is related to our SPY options question, but it is an index based on SPX options, not the implied volatility of a particular SPY option.

Our desired dataset is a noon, approximately one-month SPY options series. The current local options files are trade bars and do **not** supply historical bid/ask quotes or implied volatility. The paper motivates an IV target but does not solve that data gap. If we switch to VIX, we must explicitly revise the target and acknowledge the difference.

## Empirical design

The authors fit panel regressions across election cycles. Their main specification relates monthly percentage changes in VIX to contemporaneous changes in the eventual winner’s probability, controls, a lagged VIX change, and election-cycle effects (pp. 10–15).

They include variables intended to account for broader economic and financial conditions, including changes in inflation, consumer confidence, unemployment, corporate credit spreads, aggregate earnings, the S&P 500, and dividends. They also discuss a Republican-winner indicator and election-specific fixed or random effects. A lagged VIX change is included because volatility can mean-revert. Not every control appears in every specification.

For our project, the general lesson is to compare election variables against a credible market-information benchmark. A baseline could use information available by the cutoff, such as recent SPY returns, realized volatility, and lagged IV where available. Add election features to the same baseline and compare genuinely **future** IV changes on held-out dates. This is a proposed adaptation, not the paper’s design.

**Timing distinction:** The paper uses same-month election and VIX changes. Such a specification examines contemporaneous association and can mix information arriving throughout the month; it does not establish that election changes observed at the start of a period predict subsequent volatility. Our noon features must be available at or before the prediction time, and the target must occur afterward. Macroeconomic series, if used, must be aligned to their actual release times rather than the period they describe.

## Findings

### 1. Probability of the eventual winner

The authors report positive coefficients on changes in `PROBWIN` across their main specifications (pp. 15–17; Table 3, p. 30). Table 3 reports:

| Model | Coefficient on winner-probability change | Reported p-value | Observations |
| --- | ---: | ---: | ---: |
| 1 | 0.59 | 0.01 | 39 |
| 2 | 0.64 | 0.00 as rounded in the table | 39 |
| 3 | 0.69 | 0.08 | 39 |

The authors interpret Model 1 as roughly a 0.6% increase in VIX associated with a 1% increase in the eventual winner’s probability, **in the paper’s percentage-change specification**. This is not the same as a one-percentage-point change in probability. The fuller Model 3 has weaker reported significance, at the 10% rather than 5% level. These are in-sample associations, not forecast performance or causal effects.

### 2. Election uncertainty and party

When the authors include the separate election-uncertainty measure, its coefficient is not statistically significant in the two specifications discussed; the winner-probability change remains positive and significant at the 5% level in the joint model (p. 17; Table 4, p. 31). A Republican-winner indicator is also statistically insignificant in the reported model. This does not prove that uncertainty or party never matters; the small sample limits precision.

### 3. Alternative specifications

The authors run two additional checks (pp. 17–19):

- **Residualized election expectations:** They regress the winner-probability change on lagged economic variables, then use the residual in alternative VIX regressions. The estimated association remains positive. This reduces dependence on the specific included controls in that exercise, but residualization alone does not remove all confounding or prove causality.
- **Alternative transformations:** They use first differences for variables expressed in percentage terms and logarithmic changes for other controls. The winner-probability coefficient remains positive in the reported models.

These checks show sensitivity to modeling choices, not an independent out-of-sample test. The paper’s Table 3 regressions use 39 observations across five cycles; Table 5 uses 38. More intraday or daily observations in our project would not make election cycles independent.

## What we can use in our project

### Research framing

Use the paper to motivate why prediction-market prices and option-implied volatility might move together, and why a sharper election forecast does not necessarily mean lower financial-market uncertainty. Present the paper’s proposed policy-uncertainty explanation as an interpretation, not a proven mechanism.

### Features

At noon on each SPY trading day, consider changes since the prior SPY trading day in:

- Democratic control of both chambers;
- Republican control of both chambers; and/or
- the two divided-control outcomes, or their sum.

Choose a limited set before modeling because outcome prices are related and the dataset covers only a small number of cycles. Avoid using the **eventual winner** as a real-time feature. Do not force the raw prices to sum to 100% without documenting a defensible treatment of Other, missing data, and market frictions.

The 2024 and 2028 Congress measures sum across presidential outcomes; the 2026 event directly concerns congressional outcomes. This mismatch can reflect different contract design, liquidity and measurement, so treat cross-year comparisons cautiously.

### Benchmark and test

A fair baseline should predict the same future IV target using the same SPY and volatility controls as the election model, but without election features. Choose the time horizon and error metric, establish chronological train/validation/test dates before modeling, tune using training and validation only, and evaluate the final test once. Explain what a tie or loss teaches about the usefulness of the election variables.

The article offers a literature benchmark for *association and controls*. It does not supply an out-of-sample performance benchmark for our data, and its reported in-sample R² cannot be directly compared with our eventual test score.

### Portfolio illustration

The paper supports considering election-related uncertainty when discussing financial risk, but it does not estimate the P&L of our options portfolio or provide scenario weights. For that part of the project, define the positions, valuation date, pricing assumptions, and source of SPY/IV scenarios separately. If using Polymarket prices as weights, explain normalization and missing outcomes; show sensitivity rather than presenting them as exact probabilities. Treat the assignment example as a separate contract-mechanics illustration.

## Limitations and cautions for our report

- **Small number of events:** Five historical election cycles in the paper and fewer complete cycles in our local data limit generalization. Daily rows are not independent elections.
- **Hindsight:** The paper’s winner variable and Republican-winner dummy depend on the eventual result. They cannot be used at prediction time before an unresolved election.
- **Association is not causation:** News about the economy, campaigns, and markets can influence election prices and volatility at the same time. Controls and residualization do not rule out every confounder.
- **Outcome and measurement differ:** The paper studies presidential elections, IEM contracts and VIX; we study congressional-control prices, Polymarket and potentially SPY option IV.
- **Price quality and missingness:** Market prices can be affected by liquidity and may not be calibrated probabilities. Our event files contain missing values and raw sums that can differ from 100%.
- **Modeling and data availability:** The local SPY extract lacks IV and bid/ask quotes, does not cover the last days before the 2026 election, and selects only contracts with trades in the sampled window. A feasibility assessment must precede a promised IV regression.
- **Reported precision:** Some coefficients have weaker significance in fuller models; the result should not be described as equally strong in every specification.

## Suggested use in our report

Possible paraphrase, subject to the team’s own review: Goodell and Vähämaa examine the relationship between prediction-market presidential election expectations and option-implied volatility and report a positive contemporaneous association between changes in the eventual winner’s probability and changes in VIX. Our project adapts the broader question to congressional control and tests whether information available at noon adds **out-of-sample predictive value** for a subsequent SPY volatility measure.

Cite the specific version or published version the team actually uses. The manuscript metadata here is taken from the supplied PDF; publication details should be checked before finalizing the bibliography. The paper does not substantiate the proposal’s separate claim that 90% of individual Senate-race predictions were correct.
