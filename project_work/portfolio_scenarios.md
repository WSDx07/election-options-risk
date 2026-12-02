# Portfolio application

Before fitting models, we selected a hypothetical $10,000 long straddle in each year. Entry
is 20 NYSE sessions before Election Day. Call and put share one strike closest to entry SPY
and one expiration closest to 30 calendar days within 25-35 days, strictly after the election.
Ties favor earlier expiration and lower strike. Whole straddles are purchased, cash is retained,
and contract IDs and quantities remain fixed. The standard multiplier is 100 shares.

The 2022/2024 entry convention is an end-of-day bid/ask midpoint. The 2026 convention is a
noon trade-bar close, with unknown within-minute timing and no spread information. These
are different observation bases, and midpoint execution is not guaranteed. The selected 2026
position is four 781-strike November 6 calls and four matching puts, entered October 6 at
the recorded trade prices, with $552 cash remaining.

A useful surprise was that contracts disappearing from the filtered extracts could be recovered
from the unrestricted 2022/2024 chains. Both fixed legs have usable source quotes on all 21
entry-through-election sessions in each earlier year. Those histories are descriptive: 2024
is in primary training and 2022 is a sensitivity. For 2026, only the two entry trades are present
for these fixed IDs. Its comparable end-of-day observed-price decision gate remains closed.

Black-Scholes uses a 1.5% continuous dividend-yield assumption, a strictly prior DGS1MO
observation as a one-month rate proxy, and calendar days/365 for remaining maturity. Entry
rates reconcile to the original contract inputs. Cash earns zero. Costs are zero because this
is a valuation illustration, not a trading backtest. European Black-Scholes approximates
American SPY options and omits early exercise and precise settlement conventions.

On 20 held-out forecast dates from October 6-November 2, every method
uses the same actual next-day SPY chain spot. The comparison is conditional on that observed
price, so it is not a complete advance portfolio forecast. A single IV30 forecast is mapped
to both aging fixed contracts, ignoring term structure, skew and changing moneyness.

Relative to market-control Ridge, Polymarket Ridge changes the mean theoretical portfolio
value by -$58.63, or
-0.586% of the starting budget.
Its MAE against a valuation using realized next-day IV30 changes by
-$26.82. This reference is theoretical,
not an independently observed option price. A higher value is not evidence of higher accuracy.
Forecast IV is bounded at 0.01%-500% solely for pricing, with 0 bound hits.

Dividend assumptions of 0%, 1.5% and 3% and contract-IV offsets of -3, 0 and +3 vol points
show sensitivity to pricing assumptions. No election-outcome conditional shock is estimated
and no raw Polymarket price is presented as a validated scenario weight.

The chosen long straddle is not a short assignment exposure. In a separate mechanics example,
four short 781-strike calls require delivery of 400 shares and receive $312,400 if assigned.
Four short puts require purchase of 400 shares and payment of $312,400. These are gross
obligations, before premiums or hedges; the $10,000 illustration is not funding for them.

See `results/portfolio_positions.csv`, `portfolio_coverage.csv`, `portfolio_entry_greeks.csv`, `conditional_portfolio_valuations.csv`, `pricing_assumption_sensitivity.csv`, and `assignment_mechanics.csv` for the reproducible tables.
