# Extra features to implement

## Supporting question: Does a better IV forecast matter for the portfolio?

The main forecasting analysis evaluates errors in volatility points. This supporting question translates competing IV forecasts into estimated dollar values for the same hypothetical options portfolio. The goal is to see whether the differences between forecasts are economically meaningful relative to the portfolio's starting budget and to the uncertainty in the pricing assumptions.

## Conceptual example

Suppose a hypothetical portfolio contains a SPY call and put, and the forecasts of next-day IV are 20.0% for persistence, 20.4% for market-only Ridge, and 20.2% for Ridge with Polymarket. If the same pricing formula and other inputs produce values of $9,900, $10,020, and $9,960, respectively, Polymarket Ridge's estimated value is $60 lower than market-only Ridge's. On a $10,000 starting budget that is 0.6%. **These numbers are illustrative only, not project results.**

## What the current notebook already does

The 2026 application holds a hypothetical long SPY call and put fixed and calculates next-day theoretical values from each IV forecast. It uses the same actual next-day SPY price, contracts, rate convention, dividend assumption, cash, and pricing method across forecasts. Using the actual next-day SPY price makes this a **conditional historical valuation**, not a complete forecast available in advance.

The saved v1 results, to be rechecked against the final notebook before reporting, are:

- Across 20 valuation dates, the Ridge-with-Polymarket portfolio value averaged approximately **$58.63 less** than market-only Ridge, or **0.59% of the $10,000 starting budget**. This is a difference between theoretical estimates, not realized loss or trading profit.
- Its average absolute valuation error against a reference calculated using the next day's provider IV30 was approximately **$26.82 lower**. That reference is itself theoretical, not an observed option price.
- Comparable fixed-contract 2026 option quotes are missing, so these figures do not establish which forecast better predicted real market portfolio value.

## Work to implement or improve

- [ ] Verify the numbers and dates against the final notebook's saved outputs. Keep the existing primary forecast results intact.
- [ ] Create a readable table or chart for persistence, market-only Ridge, Ridge with Polymarket, and the realized-next-day-IV30 theoretical reference. Show theoretical values and differences in dollars and as a percentage of the starting budget.
- [ ] Explain why the realized-next-day SPY price and realized-IV30 reference are known only in hindsight. Do not present the exercise as a fully advance forecast or an observed-price accuracy test.
- [ ] Compare differences between model-based valuations with the notebook's existing **pricing sensitivity**: dividend assumptions of 0%, 1.5%, and 3%, and contract-IV adjustments of -3, 0, and +3 volatility points. Describe these as hypothetical assumptions, not estimated election outcomes.
- [ ] Explain that one constant-maturity, near-the-money IV30 measure is only a proxy for the IV of the portfolio's individual calls and puts as their strikes move relative to SPY and their maturities shorten. Standard European Black–Scholes also approximates American-style SPY options and does not capture early exercise.
- [ ] Where fixed-contract observed quotes are available, investigate observed versus theoretical values separately. Do not treat the theoretical reference as an observed market price; leave the 2026 observed-price test unavailable unless comparable independent quotes are obtained.
- [ ] Include a short interpretation in the report: does the forecast difference appear large or small relative to the starting budget and the pricing-assumption sensitivity? Distinguish numerical observations from conclusions the available evidence cannot support.
- [ ] Keep this question separate from the proposal's outcome-weighted election scenarios, which require additional assumptions and are not yet estimated. Keep any short-option assignment illustration separate from the long portfolio.

## Relevant files

- `Final_Project_v2.ipynb` — conditional portfolio valuation and sensitivity sections.
- `project_work/results_v2/conditional_portfolio_summary.csv` — saved v2 model summary; verify figures before use.
- `project_work/results_v2/conditional_portfolio_valuations.csv` — date-level theoretical valuations.
- `project_work/results_v2/pricing_assumption_sensitivity.csv` — pricing sensitivity outputs.
- `SPY Options Data/README.md` — option data sources, coverage, and limitations.
