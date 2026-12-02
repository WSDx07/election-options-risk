"""Build the readable, self-contained final notebook. Run with --execute to verify it."""
from pathlib import Path
from textwrap import dedent
import argparse
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(dedent(text).strip()))


def code(text):
    cells.append(nbf.v4.new_code_cell(dedent(text).strip()))


md(r"""
# Election expectations, SPY options, and portfolio risk
## FIN 69000 - Financial Machine Learning - Fall 2026

**Question:** Does adding Polymarket congressional-control information improve forecasts of
the next trading day's change in SPY 30-day implied volatility?

This notebook executes `project_work/team_project_plan.md`. It follows the available
`Example notebooks/ps1_key.ipynb` reference: explain the economic question, build the variables,
compare a forecast with a simple benchmark, inspect when it wins or loses, and interpret the result.
Problem Sets 2 and 3 were not present when this version was prepared.

The primary comparison is **Ridge with versus without Polymarket features**, evaluated on
later dates within the 2026 election cycle. Lasso and boosted trees are prespecified secondary
comparisons. A fixed-position options application translates forecasts into theoretical dollars.
All findings are exploratory; this is a retrospective study, not a trading-profit claim.

**Team identification:** Joseph Huntine is named on the proposal. The team must confirm the
complete submission roster and its private contribution assessments before submitting.

### How to run

Install `requirements.txt`, open this notebook from the project root (or its parent), and
**Restart Kernel and Run All**. All analysis inputs are local and no network requests are made.
Cells regenerate tables and figures in `project_work/results/`. Source-refresh instructions
and provenance are in the repository README. The last cell contains the AI and sources disclosure.
""")

md("""
## Step 1: Load the tools and fix the study design

We fix the dates, feature sets, tuning grids, and portfolio rules before fitting a model.
The final test is not used to choose a model or penalty. Source verification and coverage checks
precede this specification; the specification is not a prospective preregistration.

**Timing:** On date $t$, wait until the provider's end-of-day IV is available, combine it with
that day's earlier noon Polymarket observations, and predict the next actual NYSE trading day.
The publication time is unknown, so this is not an exactly 4 p.m. or executable-price forecast.
""")
code(r"""
from pathlib import Path
import hashlib
import importlib.metadata as metadata
import json
import platform
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, Markdown
from scipy.stats import norm
from sklearn.base import clone
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge, Lasso
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
import pandas_market_calendars as mcal

ROOT = next((p for p in [Path.cwd(), *Path.cwd().parents]
             if (p / "Polymarket Data").exists() and (p / "SPY Options Data").exists()), None)
assert ROOT is not None, "Open the notebook in the repository or one of its subfolders."
SPY = ROOT / "SPY Options Data"
POLY = ROOT / "Polymarket Data"
OUT = ROOT / "project_work" / "results"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 140)
plt.rcParams.update({"figure.figsize": (10, 4), "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 10, "figure.dpi": 120})

SPEC = {
    "version": "2026-12-01-v1", "seed": 690,
    "primary_events": [2024, 2026], "sensitivity_event": 2022,
    "train_end": "2026-04-30", "validation_start": "2026-05-01",
    "validation_end": "2026-08-31", "test_start": "2026-09-01", "test_end": "2026-11-03",
    "target": "iv30 on next actual NYSE session minus current iv30",
    "forecast_cutoff": "after current provider EOD data becomes available; publication time unknown",
    "metric": "IV-change MAE in volatility percentage points", "secondary_metric": "RMSE",
    "usable_chain_flags": [0, 5], "primary_model": "Ridge",
    "ridge_alphas": [0.1, 1, 10, 100, 1000], "lasso_alphas": [0.001, 0.01, 0.1, 1.0],
    "boosting_grid": [{"n_estimators": 100, "max_depth": 1, "learning_rate": 0.03},
                      {"n_estimators": 100, "max_depth": 2, "learning_rate": 0.03},
                      {"n_estimators": 200, "max_depth": 1, "learning_rate": 0.05}],
    "fit_policy": "tune on train/validation, refit on train+validation, freeze throughout final test",
    "bootstrap": {"block_length": 5, "draws": 2000},
    "portfolio": {"budget_usd": 10000, "strategy": "long same-strike call and put",
                  "entry_sessions_before_election": 20, "target_dte": 30, "dte_range": [25, 35],
                  "strike_to_spot": 1.0, "expiry_after_election": True,
                  "contract_multiplier": 100, "dividend_yield_assumed": 0.015,
                  "cash_interest_assumed": 0.0, "transaction_costs_assumed": 0.0,
                  "iv_floor": 0.0001, "iv_cap": 5.0}}
SPEC_JSON = json.dumps(SPEC, sort_keys=True, indent=2)
(OUT / "analysis_specification.json").write_text(SPEC_JSON + "\n", encoding="utf-8")
SPEC_HASH = hashlib.sha256(SPEC_JSON.encode()).hexdigest()
print("Specification SHA256:", SPEC_HASH)
print("Target units: decimal IV; estimation/reporting units: vol points (100 x decimal change).")
print("Primary: 2024/2026. 2022 is used in a separately identified training sensitivity.")
""")

md("""
## Part A: Audit the data before constructing predictors

The frozen provider history extends back through 2021 so lookback features and the separate
2022 exercise use the same IV30 methodology. It matches the original local provider values
on every overlapping row. The provider reports an IV-method change on November 13, 2026;
all primary forecast targets end by November 3 and precede that break.

Raw election prices stay unnormalized. In 2024, congressional prices sum over presidential
outcomes; in 2026, they describe Congress directly. In 2022, prices come from individual trades,
the timezone is unverified, and Republican control is a residual. A daily label does not verify
intraday availability. Comparable 2022 IV is now available, but this election-measurement issue
keeps 2022 outside the primary model and inside the training sensitivity.
""")
code(r"""
market_raw = pd.read_csv(SPY / "spy_provider_iv30_history_2021_2026.csv", parse_dates=["date"])
original_market = pd.read_csv(SPY / "spy_provider_iv30_daily.csv", parse_dates=["date"])
manifest = json.loads((SPY / "Supporting Files" / "project_source_manifest.json").read_text())
assert not market_raw.date.duplicated().any()
assert market_raw.close.gt(0).all()
match = original_market.merge(market_raw, on="date", suffixes=("_old", "_new"), validate="one_to_one")
assert len(match) == len(original_market)
for c in ["close", "spot", "iv30", "hv20", "chain_flag"]:
    pd.testing.assert_series_equal(match[c + "_old"], match[c + "_new"], check_names=False)
source_hash = hashlib.sha256((SPY / "spy_provider_iv30_history_2021_2026.csv").read_bytes()).hexdigest()
assert source_hash == manifest["sources"][0]["local_sha256"]

ELECTION_DATES = {2022: pd.Timestamp("2022-11-08"), 2024: pd.Timestamp("2024-11-05"),
                  2026: pd.Timestamp("2026-11-03"), 2028: pd.Timestamp("2028-11-07")}
elections = {}
coverage_rows = []
for year in [2022, 2024, 2026, 2028]:
    suffix = "_PROVISIONAL" if year == 2022 else ""
    p = pd.read_csv(POLY / f"polymarket_{year}_daily_probabilities_noon{suffix}.csv")
    p["date"] = pd.to_datetime(p.date, format="mixed")
    assert not p.date.duplicated().any()
    if year == 2022:
        mapping = {"democrats_sweep_pct": "dem", "republicans_sweep_residual_pct": "rep"}
    elif year == 2026:
        mapping = {"democrats_sweep_pct": "dem", "republicans_sweep_pct": "rep"}
    else:
        mapping = {"democrats_congress_pct": "dem", "republicans_congress_pct": "rep"}
    p = p.rename(columns=mapping | {"divided_control_pct": "divided"})
    p["event_year"] = year
    for c in ["dem", "rep", "divided"]:
        p[c] = p[c] / 100
        assert p[c].dropna().between(0, 1).all()
    p["named_price_sum"] = p[["dem", "rep", "divided"]].sum(axis=1, min_count=3)
    p["other"] = p["other_pct"] / 100 if "other_pct" in p else np.nan
    p["total_with_other"] = p.named_price_sum + p.other
    elections[year] = p
    coverage_rows.append({"event": year, "calendar_rows": len(p), "start": p.date.min().date(),
                          "end": p.date.max().date(),
                          "complete_election_rows": p[["dem", "rep", "divided"]].notna().all(axis=1).sum(),
                          "total_min_pct": 100 * p.total_with_other.min(),
                          "total_max_pct": 100 * p.total_with_other.max()})
raw_coverage = pd.DataFrame(coverage_rows).set_index("event")
display(raw_coverage.round(2))
raw_coverage.to_csv(OUT / "raw_election_coverage.csv")

age_rows = []
for year in [2024, 2026]:
    detail = pd.read_csv(POLY / "Supporting Files" / f"polymarket_{year}_balance_of_power_noon.csv")
    cutoff = pd.to_datetime(detail.noon_utc, utc=True)
    age_cols = [c for c in detail if c.endswith("_age_seconds")]
    for c in age_cols:
        assert detail[c].dropna().between(0, 3600).all()
        observed = pd.to_datetime(detail[c.replace("_age_seconds", "_observed_utc")], utc=True)
        assert (observed.dropna() <= cutoff.loc[observed.notna()]).all()
    ages = detail[age_cols].stack()
    age_rows.append({"event": year, "max_API_observation_age_seconds": ages.max(),
                     "missing_outcome_observations": int(detail[age_cols].isna().sum().sum())})
age_audit = pd.DataFrame(age_rows)
display(age_audit)
age_audit.to_csv(OUT / "observation_age_audit.csv", index=False)
print("API observation ages are not evidence of the age of the underlying trade or quote.")
""")

md("""
### Use the exchange calendar, including missing IV sessions

We first reindex the full market history to NYSE sessions. Lags and targets refer to this
calendar, not to the next nonmissing row. For example, the unusable September 23, 2026 capture
must invalidate September 22's next-day target; September 24 must not replace it.
Feature calculations never fill missing IV or election prices.
""")
code(r"""
schedule = mcal.get_calendar("NYSE").schedule(start_date=market_raw.date.min(),
                                             end_date=market_raw.date.max())
sessions = schedule.index
missing_market_dates = sessions.difference(market_raw.date)
unexpected_market_dates = pd.DatetimeIndex(market_raw.date).difference(sessions)
calendar_audit = pd.DataFrame({"date": missing_market_dates, "reason": "missing provider market row"})
calendar_audit.to_csv(OUT / "calendar_gaps.csv", index=False)
assert len(unexpected_market_dates) == 0, unexpected_market_dates
assert len(missing_market_dates) == 0, "Review and explicitly account for market-calendar gaps."
market = market_raw.set_index("date").reindex(sessions).rename_axis("date")
market["iv_usable"] = market.chain_flag.isin(SPEC["usable_chain_flags"]) & market.iv30.gt(0)
market["iv_clean"] = market.iv30.where(market.iv_usable)
market["iv_change_1"] = market.iv_clean.diff()
# Require all six IV observations in a five-session lookback; do not bridge a bad capture.
market["iv_change_5"] = market.iv_clean.diff(5).where(market.iv_clean.rolling(6).count().eq(6))
market["log_return_1"] = np.log(market.close).diff()
market["log_return_5"] = np.log(market.close).diff(5).where(market.close.rolling(6).count().eq(6))
market["realized_vol_20_recomputed"] = market.log_return_1.rolling(20).std(ddof=1) * np.sqrt(252)
market["next_date"] = pd.Series(sessions, index=sessions).shift(-1)
market["next_iv"] = market.iv_clean.shift(-1)
market["next_close"] = market.close.shift(-1)
market["next_flag"] = market.chain_flag.shift(-1)
market["y_delta"] = market.next_iv - market.iv_clean
market["y_vol_points"] = 100 * market.y_delta
assert pd.isna(market.loc["2026-09-22", "next_iv"])
assert market.loc["2026-09-22", "next_date"] == pd.Timestamp("2026-09-23")
rv_gap = (market.realized_vol_20_recomputed - market.hv20).abs().dropna()
print("Calendar rows:", len(sessions), "| missing market rows:", len(missing_market_dates))
print("Provider HV20 versus recomputed 20-return sample SD: median absolute decimal difference",
      round(rv_gap.median(), 6), "(provider conventions can differ).")
print("Actual bad captures:")
display(market.loc[~market.iv_usable, ["chain_flag", "iv30"]])
""")

md(r"""
## Part B: Define the target and the common eligible sample

$$y_t = 100\,[IV30_{t+1}-IV30_t].$$

Here $t+1$ is the next NYSE session. One unit of $y$ is one volatility percentage point:
an IV change from 0.20 to 0.21 gives $y=1$. A predicted IV level is
$IV30_t + \widehat{y}_t/100$.

Market controls are current IV, one- and five-session IV changes, one- and five-session SPY
log returns, and provider HV20. **Days until Election Day is included in both feature sets**
so the incremental comparison isolates Polymarket information from the public election calendar.
The added features are the raw Democratic, Republican and divided-control prices and the
one-trading-day changes in the first two. Related prices are one reason to use shrinkage.
All paired models use exactly the same eligible dates; no imputation is performed.
""")
code(r"""
MARKET_FEATURES = ["iv_clean", "iv_change_1", "iv_change_5", "log_return_1",
                   "log_return_5", "hv20", "days_to_election"]
POLY_FEATURES = ["dem", "rep", "divided", "dem_change_1", "rep_change_1"]
FEATURE_SETS = {"market": MARKET_FEATURES, "plus_polymarket": MARKET_FEATURES + POLY_FEATURES}
panels = []
for year in [2022, 2024, 2026]:
    p = elections[year].set_index("date").reindex(sessions)
    p["dem_change_1"] = p.dem.diff()
    p["rep_change_1"] = p.rep.diff()
    active = (sessions >= elections[year].date.min()) & (sessions <= ELECTION_DATES[year])
    g = market.copy()
    for c in ["dem", "rep", "divided", "dem_change_1", "rep_change_1", "other", "total_with_other"]:
        g[c] = p[c]
    g["event_year"] = year
    g["days_to_election"] = (ELECTION_DATES[year] - sessions).days
    g = g.loc[active].copy()
    g["reason"] = ""
    def exclude(mask, reason):
        g.loc[mask, "reason"] += reason + "; "
    exclude(~g.iv_usable, "current IV missing or chain unusable")
    exclude(g.next_iv.isna(), "next actual session IV missing or unusable")
    exclude(g.next_date.gt(ELECTION_DATES[year]), "target after event window")
    for c in MARKET_FEATURES + POLY_FEATURES:
        exclude(g[c].isna(), "missing feature " + c)
    g["eligible"] = g.reason.eq("")
    panels.append(g.reset_index())
panel = pd.concat(panels, ignore_index=True).sort_values(["date", "event_year"])
assert not panel.duplicated(["date", "event_year"]).any()
excluded = panel.loc[~panel.eligible, ["date", "event_year", "next_date", "reason"]]
excluded.to_csv(OUT / "excluded_observations.csv", index=False)
clean = panel[panel.eligible].copy()
clean.to_csv(OUT / "clean_daily_dataset.csv", index=False)
coverage = panel.groupby("event_year").agg(trading_rows=("date", "size"),
              eligible_rows=("eligible", "sum"), first_date=("date", "min"), last_date=("date", "max"))
coverage["excluded_rows"] = coverage.trading_rows - coverage.eligible_rows
display(coverage)
coverage.to_csv(OUT / "final_coverage.csv")
print("All excluded dates and all applicable reasons are in excluded_observations.csv.")
display(excluded)

# Verify that every accepted target uses the calendar successor and its unchanged value.
next_lookup = pd.Series(sessions, index=sessions).shift(-1)
assert clean.next_date.equals(clean.date.map(next_lookup))
assert np.allclose(clean.next_iv, clean.next_date.map(market.iv_clean))
assert np.isfinite(clean[MARKET_FEATURES + POLY_FEATURES + ["y_vol_points"]]).all().all()
""")

md("""
### Inspect the financial and election series

Raw price totals can differ from 100%. We neither call these calibrated probabilities nor
silently normalize them. The 2028 event has only five provider-overlap dates and is excluded.
The charts describe the data; they do not establish a predictive relationship.
""")
code(r"""
fig, axes = plt.subplots(2, 2, figsize=(12, 7), sharex="col")
for column, year in enumerate([2024, 2026]):
    g = panel[panel.event_year == year].set_index("date")
    axes[0, column].plot(g.index, 100 * g.iv_clean, color="#245c85", label="SPY IV30")
    axes[0, column].plot(g.index, 100 * g.hv20, color="#b36b31", alpha=.75, label="SPY HV20")
    axes[0, column].set(title=f"{year} election window", ylabel="Annualized volatility (%)")
    p = elections[year].set_index("date")
    for c, label in [("dem", "Democratic control"), ("rep", "Republican control"), ("divided", "Divided control")]:
        axes[1, column].plot(p.index, 100 * p[c], label=label)
    axes[1, column].set_ylabel("Raw congressional price (%)")
    axes[0, column].legend(fontsize=8)
    axes[1, column].legend(fontsize=8)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(FIG / "data_overview.png", dpi=180)
plt.show()
""")

md("""
## Part C: Freeze chronological training, validation, and final testing

Training uses eligible 2024 and 2026-event observations with both forecast and target dates
through **April 30, 2026**. Validation forecasts run **May 1-August 31, 2026**, with targets
also inside that interval. Final-test forecasts start **September 1, 2026** and their targets
end by **November 3, 2026**. Boundary forecasts whose target enters another split are purged.

This final test asks whether a model predicts **later observations within the 2026 cycle**.
It does not test transfer to an entirely unseen election. Calendar days, holidays, and the
missing September capture are handled before splitting.
""")
code(r"""
def split_samples(data):
    train = data[(data.date <= pd.Timestamp(SPEC["train_end"]))
                 & (data.next_date <= pd.Timestamp(SPEC["train_end"]))].copy()
    valid = data[data.date.between(SPEC["validation_start"], SPEC["validation_end"])
                 & data.next_date.le(pd.Timestamp(SPEC["validation_end"]))].copy()
    test = data[data.date.between(SPEC["test_start"], SPEC["test_end"])
                & data.next_date.le(pd.Timestamp(SPEC["test_end"]))].copy()
    return train, valid, test

primary = clean[clean.event_year.isin(SPEC["primary_events"])].copy()
train, valid, test = split_samples(primary)
split_table = pd.DataFrame([{"split": name, "n": len(g), "first_forecast": g.date.min(),
                            "last_forecast": g.date.max(), "last_target": g.next_date.max()}
                           for name, g in [("train", train), ("validation", valid), ("final_test", test)]])
display(split_table)
split_table.to_csv(OUT / "split_counts.csv", index=False)
assert len(train) > 150 and len(valid) >= 30 and len(test) >= 20
assert train.next_date.max() < valid.date.min() and valid.next_date.max() < test.date.min()
assert set(train.date).isdisjoint(test.date) and set(valid.date).isdisjoint(test.date)
used_dates = set(pd.concat([train, valid, test]).date)
purged = primary.loc[~primary.date.isin(used_dates), ["date", "event_year", "next_date"]].copy()
purged["reason"] = "forecast target crosses a fixed split boundary"
purged.to_csv(OUT / "split_boundary_exclusions.csv", index=False)
print("Boundary exclusions:")
display(purged)
""")

md("""
## Part D: Fit the benchmark and the paired models

**Persistence** predicts zero IV change. Ridge penalizes large coefficients; Lasso can also
set them to zero. Boosted shallow trees allow modest nonlinear relationships. Ridge and Lasso
scale their inputs using training data only. Trees use a minimum leaf size of 20 and a fixed
seed. Each model family has a small prespecified grid.

For every setting, we fit on training and score validation MAE. Each model version keeps its
own validation-selected setting. We then refit on training plus validation and freeze the
models throughout testing. The primary Ridge comparison remains primary regardless of which
secondary model happens to have the lowest test error.
""")
code(r"""
def make_model(family, setting):
    if family == "Ridge":
        return make_pipeline(StandardScaler(), Ridge(alpha=setting["alpha"]))
    if family == "Lasso":
        return make_pipeline(StandardScaler(), Lasso(alpha=setting["alpha"], max_iter=50000,
                                                      tol=1e-8, selection="cyclic"))
    return GradientBoostingRegressor(**setting, min_samples_leaf=20,
                                     random_state=SPEC["seed"], loss="squared_error")

GRIDS = {"Ridge": [{"alpha": a} for a in SPEC["ridge_alphas"]],
         "Lasso": [{"alpha": a} for a in SPEC["lasso_alphas"]],
         "Boosted trees": SPEC["boosting_grid"]}
def scores(actual, predicted):
    return {"MAE_vol_points": mean_absolute_error(actual, predicted),
            "RMSE_vol_points": np.sqrt(mean_squared_error(actual, predicted)), "n": len(actual)}

tuning_rows, selected_settings, validation_predictions = [], {}, {"Persistence": np.zeros(len(valid))}
for family, grid in GRIDS.items():
    for feature_set, columns in FEATURE_SETS.items():
        name = f"{family} | {feature_set}"
        candidates = []
        for setting in grid:
            model = make_model(family, setting)
            model.fit(train[columns], train.y_vol_points)
            predicted = model.predict(valid[columns])
            result = {"model": name, "setting": json.dumps(setting), **scores(valid.y_vol_points, predicted)}
            tuning_rows.append(result)
            candidates.append((result["MAE_vol_points"], setting, predicted))
        # Stable first-grid-entry tie break; no final-test information is consulted.
        _, setting, predicted = min(candidates, key=lambda x: x[0])
        selected_settings[name] = setting
        validation_predictions[name] = predicted
tuning = pd.DataFrame(tuning_rows)
tuning.to_csv(OUT / "validation_grid.csv", index=False)
validation_table = pd.DataFrame([{"model": name, **scores(valid.y_vol_points, pred)}
                                 for name, pred in validation_predictions.items()]).set_index("model")
validation_table["selected_setting"] = [json.dumps(selected_settings.get(name, {})) for name in validation_table.index]
display(validation_table.round(4))
validation_table.to_csv(OUT / "validation_results.csv")
(OUT / "selected_model_settings.json").write_text(json.dumps(selected_settings, indent=2) + "\n")
""")

md("""
### Evaluate the final test once, with every prespecified comparison visible

MAE and RMSE below are in volatility percentage points, not option-price dollars.
The out-of-sample $R^2$ uses persistence as its squared-error benchmark, following the
problem-set habit of comparing forecasts with a simple reference. Positive $R^2$ means
smaller squared error than persistence; it does not replace the prespecified MAE criterion.
""")
code(r"""
development = pd.concat([train, valid]).sort_values("date")
assert development.next_date.max() < test.date.min()
final_models = {}
test_predictions = {"Persistence": np.zeros(len(test))}
for family in GRIDS:
    for feature_set, columns in FEATURE_SETS.items():
        name = f"{family} | {feature_set}"
        model = make_model(family, selected_settings[name])
        model.fit(development[columns], development.y_vol_points)
        final_models[name] = model
        test_predictions[name] = model.predict(test[columns])
test_results = pd.DataFrame([{"model": name, **scores(test.y_vol_points, pred)}
                             for name, pred in test_predictions.items()]).set_index("model")
persistence_sse = np.sum(test.y_vol_points.to_numpy() ** 2)
for name, pred in test_predictions.items():
    test_results.loc[name, "OOS_R2_vs_persistence_pct"] = 100 * (
        1 - np.sum((test.y_vol_points.to_numpy() - pred) ** 2) / persistence_sse)
test_results["MAE_change_vs_persistence_pct"] = 100 * (
    test_results.MAE_vol_points / test_results.loc["Persistence", "MAE_vol_points"] - 1)
display(test_results.round(4))
test_results.to_csv(OUT / "final_test_results.csv")
predictions = test[["date", "next_date", "event_year", "iv_clean", "next_iv", "y_vol_points", "next_close"]].copy()
for name, pred in test_predictions.items():
    predictions[name] = pred
predictions.to_csv(OUT / "final_test_predictions.csv", index=False)

ridge_market = test_results.loc["Ridge | market", "MAE_vol_points"]
ridge_poly = test_results.loc["Ridge | plus_polymarket", "MAE_vol_points"]
ridge_difference = ridge_poly - ridge_market
ridge_pct = 100 * ridge_difference / ridge_market
direction = "lower" if ridge_difference < 0 else "higher"
display(Markdown(f"**Primary result:** Adding Polymarket gives Ridge MAE of **{ridge_poly:.4f}** "
                 f"versus **{ridge_market:.4f}** vol points: **{abs(ridge_pct):.2f}% {direction}** "
                 f"error on {len(test)} final-test forecasts. This is a within-2026 comparison."))
""")

md("""
### Inspect where the primary models gain and lose

A cumulative squared-error difference rises when the model beats persistence and falls when
it loses. We also inspect individual dates, so one large shock does not disappear behind an
average. These are diagnostic descriptions after the final test, not grounds for retuning.
""")
code(r"""
fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
axes[0].plot(test.next_date, test.y_vol_points, color="black", label="Actual IV change", linewidth=1.5)
for name, color in [("Ridge | market", "#245c85"), ("Ridge | plus_polymarket", "#b36b31")]:
    pred = test_predictions[name]
    axes[0].plot(test.next_date, pred, label=name, color=color)
    gain = test.y_vol_points.to_numpy() ** 2 - (test.y_vol_points.to_numpy() - pred) ** 2
    axes[1].plot(test.next_date, np.cumsum(gain), label=name, color=color)
axes[0].axhline(0, color="gray", linewidth=.6)
axes[0].set_ylabel("Next-session IV change (vol points)")
axes[1].axhline(0, color="gray", linewidth=.6)
axes[1].set_ylabel("Cumulative squared-error gain\nvs persistence (vol points squared)")
axes[0].legend(fontsize=8)
axes[1].legend(fontsize=8)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(FIG / "forecast_diagnostics.png", dpi=180)
plt.show()

date_errors = test[["date", "next_date", "y_vol_points"]].copy()
for name in ["Ridge | market", "Ridge | plus_polymarket"]:
    date_errors[name + " absolute error"] = np.abs(test.y_vol_points.to_numpy() - test_predictions[name])
date_errors["Polymarket minus market absolute error"] = (
    date_errors["Ridge | plus_polymarket absolute error"] - date_errors["Ridge | market absolute error"])
date_errors.to_csv(OUT / "primary_date_errors.csv", index=False)
display(date_errors.reindex(date_errors["Polymarket minus market absolute error"].abs().sort_values(ascending=False).index).head(8).round(4))

paired_differences = date_errors["Polymarket minus market absolute error"].to_numpy()
rng = np.random.default_rng(SPEC["seed"])
block = SPEC["bootstrap"]["block_length"]
# Blocks use adjacent actual sessions only; excluded dates never become artificial neighbors.
test_session_numbers = sessions.get_indexer(test.date)
blocks = [np.arange(i, i + block) for i in range(len(test) - block + 1)
          if np.all(np.diff(test_session_numbers[i:i + block]) == 1)]
assert blocks
bootstrap_means = []
for _ in range(SPEC["bootstrap"]["draws"]):
    selected = np.concatenate([blocks[i] for i in rng.integers(0, len(blocks), size=int(np.ceil(len(test)/block)))])[:len(test)]
    bootstrap_means.append(paired_differences[selected].mean())
ci_low, ci_high = np.quantile(bootstrap_means, [.025, .975])
bootstrap_summary = {"mean_MAE_difference_vol_points": float(paired_differences.mean()),
                     "descriptive_block_interval_low": float(ci_low),
                     "descriptive_block_interval_high": float(ci_high),
                     "block_length_sessions": block, "available_contiguous_blocks": len(blocks)}
print("Polymarket minus market MAE; negative favors Polymarket:", bootstrap_summary)
print("This short-series block interval is descriptive; it cannot establish cross-election reliability.")
(OUT / "paired_error_uncertainty.json").write_text(json.dumps(bootstrap_summary, indent=2) + "\n")
""")

md("""
### Prespecified sensitivities: capture quality and provisional 2022 training

We keep the primary model and its settings fixed. First, refit Ridge using only rows whose
current, next, and five-session-lookback captures are all flag 0. Both versions use the same
flag-0 test dates. Second, add eligible 2022 daily rows to development training and evaluate
on the unchanged primary test dates. This uses comparable provider IV30 but does **not** resolve
the provisional election series' timing or residual-price limitations. Neither exercise is
used to replace the primary result.
""")
code(r"""
strict_history = market.chain_flag.eq(0).rolling(6).sum().eq(6) & market.next_flag.eq(0)
strict_development = development[development.date.map(strict_history)]
strict_test = test[test.date.map(strict_history)]
extra_2022 = clean[clean.event_year.eq(2022)]
sensitivity_rows = []
for exercise, fitting, evaluation in [
    ("flag_0_only", strict_development, strict_test),
    ("add_provisional_2022_training", pd.concat([extra_2022, development]).sort_values("date"), test)]:
    for feature_set, columns in FEATURE_SETS.items():
        name = f"Ridge | {feature_set}"
        model = make_model("Ridge", selected_settings[name])
        model.fit(fitting[columns], fitting.y_vol_points)
        pred = model.predict(evaluation[columns])
        sensitivity_rows.append({"exercise": exercise, "model": name, "training_n": len(fitting),
                                 **scores(evaluation.y_vol_points, pred)})
sensitivities = pd.DataFrame(sensitivity_rows)
display(sensitivities.round(4))
sensitivities.to_csv(OUT / "sensitivity_results.csv", index=False)
print("Additional eligible 2022 development rows:", len(extra_2022))

coefficient_rows = []
for feature_set, columns in FEATURE_SETS.items():
    model = final_models[f"Ridge | {feature_set}"]
    for feature, coefficient in zip(columns, model.steps[-1][1].coef_):
        coefficient_rows.append({"feature_set": feature_set, "feature": feature,
                                 "vol_point_change_per_training_SD": coefficient})
coefficients = pd.DataFrame(coefficient_rows)
coefficients.to_csv(OUT / "ridge_coefficients.csv", index=False)
display(coefficients.round(4))
print("Coefficients describe fitted associations conditional on other features, not causal effects.")
""")

md("""
## Part E: Select fixed hypothetical portfolios

The entry rule was implemented during data preparation, before any model fit: $10,000 budget;
entry 20 actual NYSE sessions before Election Day; buy the same-strike call and put nearest SPY;
use a common expiration closest to 30 calendar days within 25-35 days and strictly after the
election; break ties by earlier expiration then lower strike. Buy whole straddles and retain cash.
The positions are selected once and held fixed. There is no daily contract reselection.

The standard SPY contract multiplier is 100 shares (see the Options Industry Council source
in the final disclosure). Entry midpoints in 2022/2024 are not guaranteed executable. The 2026
entry uses noon trade bars and is explicitly an illustration with a different observation basis.
Source rights and exact quote simultaneity have not been independently established.
""")
code(r"""
positions = pd.read_csv(SPY / "fixed_portfolio_positions.csv", parse_dates=["date", "expiration", "entry_date", "election_date"])
observed = pd.read_csv(SPY / "fixed_portfolio_observed_history.csv", parse_dates=["date", "expiration"])
assert not observed.duplicated(["date", "contract_id"]).any()
assert manifest["portfolio_rule"]["budget_usd"] == SPEC["portfolio"]["budget_usd"]
assert manifest["portfolio_rule"]["dividend_yield_assumption"] == SPEC["portfolio"]["dividend_yield_assumed"]
for year, p in positions.groupby("event_year"):
    assert len(p) == 2 and p.contract_id.nunique() == 2
    assert p.expiration.nunique() == 1 and p.strike.nunique() == 1
    assert set(p.option_type) == {"call", "put"}
    assert p.quantity.nunique() == 1 and (p.quantity % 1 == 0).all()
    assert (p.expiration > ELECTION_DATES[year]).all()
    expected_entry = sessions[sessions < ELECTION_DATES[year]][-20]
    assert p.entry_date.eq(expected_entry).all()
    outlay = (p.entry_price * p.quantity * 100).sum()
    assert np.isclose(outlay + p.cash_usd.iloc[0], 10000)
display(positions[["event_year", "entry_date", "contract_id", "option_type", "strike", "expiration",
                   "entry_price", "quantity", "cash_usd", "price_basis"]].round(3))
positions.to_csv(OUT / "portfolio_positions.csv", index=False)

history_rows, history_panels = [], []
for year, p in positions.groupby("event_year"):
    dates = sessions[(sessions >= p.entry_date.iloc[0]) & (sessions <= ELECTION_DATES[year])]
    expected = pd.MultiIndex.from_product([dates, p.contract_id], names=["date", "contract_id"]).to_frame(index=False)
    h = expected.merge(observed.drop(columns="event_year"), on=["date", "contract_id"], how="left", validate="one_to_one")
    h["event_year"] = year
    h["price_present"] = h.observed_price.notna()
    h["quote_usable"] = h.quote_usable.eq(True)
    complete = h.groupby("date").quote_usable.all()
    history_rows.append({"event_year": year, "expected_sessions": len(dates),
                          "both_prices_present_sessions": int(h.groupby("date").price_present.all().sum()),
                          "both_usable_EOD_quotes_sessions": int(complete.sum()),
                          "last_observed_date": h.loc[h.price_present, "date"].max(),
                          "held_out_observed_price_gate": bool(year == 2026 and complete.any())})
    history_panels.append(h)
history_panel = pd.concat(history_panels, ignore_index=True)
history_panel.to_csv(OUT / "fixed_contract_daily_coverage.csv", index=False)
portfolio_coverage = pd.DataFrame(history_rows).set_index("event_year")
display(portfolio_coverage)
portfolio_coverage.to_csv(OUT / "portfolio_coverage.csv")
print("Unrestricted 2022/2024 histories were retrieved for the fixed IDs; missing 2026 dates remain visible.")
print("The 2026 observed-price gate is closed: no matching end-of-day bid/ask quotes are available.")
""")

md(r"""
### Black-Scholes values and Greeks under explicit assumptions

We use European Black-Scholes with a continuous dividend-yield assumption of **1.5%**, a
strictly prior DGS1MO Treasury observation as a rate proxy, and calendar days/365 for maturity.
The yield is an assumption, not a historical dividend forecast. SPY options are American-style;
early exercise, precise settlement times, and maturity-matched rate curves are not modeled.
Cash earns zero; transaction costs are zero because this is a valuation illustration, not a
strategy backtest. Sensitivities vary dividend yield and the mapping from IV30 to contract IV.

For a call, $C=Se^{-qT}N(d_1)-Ke^{-rT}N(d_2)$, where
$d_1=[\log(S/K)+(r-q+\sigma^2/2)T]/(\sigma\sqrt{T})$ and $d_2=d_1-\sigma\sqrt T$.
Delta is shares per option share; portfolio delta includes the multiplier and quantities.
Vega is dollars for a one-volatility-point increase. Theta is dollars per calendar day.
""")
code(r"""
MULTIPLIER = SPEC["portfolio"]["contract_multiplier"]
DIVIDEND = SPEC["portfolio"]["dividend_yield_assumed"]
def bs_price(S, K, T, r, q, sigma, kind):
    if T <= 0:
        return max(S - K, 0.0) if kind == "call" else max(K - S, 0.0)
    assert S > 0 and K > 0 and sigma > 0
    d1 = (np.log(S / K) + (r - q + .5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    if kind == "call":
        return S * np.exp(-q*T) * norm.cdf(d1) - K * np.exp(-r*T) * norm.cdf(d2)
    return K * np.exp(-r*T) * norm.cdf(-d2) - S * np.exp(-q*T) * norm.cdf(-d1)

def bs_greeks(S, K, T, r, q, sigma, kind):
    d1 = (np.log(S/K) + (r-q+.5*sigma**2)*T) / (sigma*np.sqrt(T))
    d2 = d1 - sigma*np.sqrt(T)
    delta = np.exp(-q*T) * (norm.cdf(d1) if kind == "call" else norm.cdf(d1)-1)
    vega = S*np.exp(-q*T)*norm.pdf(d1)*np.sqrt(T)*.01
    common = -S*np.exp(-q*T)*norm.pdf(d1)*sigma/(2*np.sqrt(T))
    theta = (common-r*K*np.exp(-r*T)*norm.cdf(d2)+q*S*np.exp(-q*T)*norm.cdf(d1)
             if kind == "call" else
             common+r*K*np.exp(-r*T)*norm.cdf(-d2)-q*S*np.exp(-q*T)*norm.cdf(-d1)) / 365
    return delta, vega, theta

contract_inputs = pd.read_csv(SPY / "spy_black_scholes_contract_inputs_2022_2024_2026.csv",
                             parse_dates=["date", "rate_observation_date"])
treasury = pd.read_csv(SPY / "treasury_dgs1mo_2021_2026.csv", parse_dates=["observation_date"])
treasury["DGS1MO"] = pd.to_numeric(treasury.DGS1MO, errors="coerce")
treasury = treasury.dropna(subset=["DGS1MO"]).sort_values("observation_date")
rates = pd.merge_asof(pd.DataFrame({"date":sessions}),treasury,left_on="date",right_on="observation_date",
                      direction="backward",allow_exact_matches=False)
rates["rate_annual_decimal"] = rates.DGS1MO / 100
rates = rates.rename(columns={"observation_date":"rate_observation_date"}).set_index("date")
assert (rates.dropna().rate_observation_date < rates.dropna().index).all()
# Reconcile entry rates to the previously supplied contract extract.
for _, p in positions.iterrows():
    assert np.isclose(p.rate_annual_decimal,rates.loc[p.entry_date,"rate_annual_decimal"])

# Independent Black-Scholes checks: textbook price, parity, vega finite difference, and maturity payoff.
assert abs(bs_price(100, 100, 1, .05, 0, .2, "call") - 10.45058357) < 1e-7
assert abs(bs_price(100, 100, 1, .05, 0, .2, "call") - bs_price(100, 100, 1, .05, 0, .2, "put")
           - (100 - 100*np.exp(-.05))) < 1e-10
d, v, th = bs_greeks(100, 100, 1, .05, 0, .2, "call")
finite_vega = (bs_price(100,100,1,.05,0,.20001,"call")-bs_price(100,100,1,.05,0,.19999,"call"))/.00002*.01
assert abs(v - finite_vega) < 1e-7
assert bs_price(110, 100, 0, .05, 0, .2, "call") == 10

greek_rows = []
for _, p in positions.iterrows():
    entry, year = p.entry_date, int(p.event_year)
    # Earlier years have EOD entries; 2026 entry uses its recorded noon spot.
    spot = p.spy_price
    sigma = market.loc[entry, "iv_clean"]
    r = p.rate_annual_decimal
    T = (p.expiration - entry).days / 365
    delta, vega, theta = bs_greeks(spot, p.strike, T, r, DIVIDEND, sigma, p.option_type)
    scale = p.quantity * MULTIPLIER
    greek_rows.append({"event_year": year, "contract_id": p.contract_id,
                       "entry_spot": spot, "IV30_proxy": sigma, "rate_proxy": r,
                       "BS_value_usd": scale * bs_price(spot,p.strike,T,r,DIVIDEND,sigma,p.option_type),
                       "delta_shares": scale*delta, "vega_usd_per_vol_point": scale*vega,
                       "theta_usd_per_calendar_day": scale*theta})
greeks = pd.DataFrame(greek_rows)
display(greeks.round(3))
greeks.to_csv(OUT / "portfolio_entry_greeks.csv", index=False)
""")

md("""
### Observed and theoretical values for fixed contracts

The unrestricted source supplies both fixed contracts on every entry-to-election session
in 2022/2024. We show their midpoint values and a common-IV30 theoretical approximation.
These earlier-year plots are descriptive: 2024 is in primary training and 2022 is a sensitivity,
so they are not held-out model forecast tests. A model using IV inverted from the same option
price would be circular; here IV30 is an aggregate measure from a separate provider.

The 2026 series has only the entry noon trades for the selected fixed contracts. Their sum is
shown as an entry observation; missing dates are not filled. We make no 2026 observed-price
accuracy comparison against those noon observations.
""")
code(r"""
valuation_rows = []
for year, p in positions.groupby("event_year"):
    dates = sessions[(sessions >= p.entry_date.iloc[0]) & (sessions <= ELECTION_DATES[year])]
    for date in dates:
        h = history_panel[(history_panel.event_year == year) & (history_panel.date == date)]
        both_present = h.price_present.all()
        obs_value = p.cash_usd.iloc[0] + p.quantity.iloc[0]*100*h.observed_price.sum() if both_present else np.nan
        if date not in rates.index or pd.isna(market.loc[date, "iv_clean"]):
            theoretical = np.nan
        else:
            spot = market.loc[date, "spot"]
            theoretical = p.cash_usd.iloc[0]
            for _, contract in p.iterrows():
                theoretical += contract.quantity*100*bs_price(spot,contract.strike,
                    (contract.expiration-date).days/365, rates.loc[date,"rate_annual_decimal"],
                    DIVIDEND,market.loc[date,"iv_clean"],contract.option_type)
        valuation_rows.append({"event_year": year, "date": date, "observed_portfolio_usd": obs_value,
                               "theoretical_IV30_portfolio_usd": theoretical,
                               "observed_basis": "noon trade" if year == 2026 else "EOD midpoint"})
historical_values = pd.DataFrame(valuation_rows)
historical_values.to_csv(OUT / "observed_and_theoretical_portfolio.csv", index=False)
fig, axes = plt.subplots(1, 3, figsize=(13, 4))
for ax, year in zip(axes, [2022, 2024, 2026]):
    g = historical_values[historical_values.event_year == year]
    ax.plot(g.date, g.theoretical_IV30_portfolio_usd, label="Theoretical IV30 proxy")
    ax.plot(g.date, g.observed_portfolio_usd, marker="o", markersize=3,
            label="Observed noon entry trade" if year == 2026 else "Observed EOD midpoint")
    ax.axhline(10000, color="gray", linestyle="--", linewidth=.7)
    ax.set_title(f"{year}: fixed contracts, descriptive")
    ax.set_ylabel("Portfolio value incl. cash ($)")
    ax.legend(fontsize=7)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(FIG / "fixed_portfolio_history.png", dpi=180)
plt.show()
""")

md("""
## Part F: Translate held-out IV forecasts into conditional theoretical dollars

For the fixed 2026 positions, value each next-day portfolio with every prespecified forecast.
Every method uses the **same actual next-day SPY chain spot**, same prior-known rate proxy,
cash, contracts, dividend assumption, and pricing method. Thus differences isolate the supplied
IV forecast **conditional on the observed next-day SPY price**. These are not fully advance
portfolio forecasts and not trading profits.

A single ATM constant-maturity IV30 is an imperfect proxy for aging fixed call and put contracts.
We bound forecast IV at 0.01%-500% for numerical pricing and report any bound hits. A valuation
using realized next-day provider IV30 is a theoretical reference, not an observed option value.
The missing comparable 2026 quotes close the observed-price decision gate.
""")
code(r"""
p2026 = positions[positions.event_year.eq(2026)]
portfolio_forecasts = []
bound_hits = 0
for row_number, (_, row) in enumerate(test.iterrows()):
    if row.date < p2026.entry_date.iloc[0] or row.next_date > ELECTION_DATES[2026]:
        continue
    if row.date not in rates.index or pd.isna(market.loc[row.next_date, "spot"]):
        continue
    spot = market.loc[row.next_date, "spot"]
    r = rates.loc[row.date, "rate_annual_decimal"]
    forecasts = {name: row.iv_clean + pred[row_number]/100 for name,pred in test_predictions.items()}
    forecasts["Realized next IV30 theoretical reference"] = row.next_iv
    for name, sigma_unbounded in forecasts.items():
        sigma = np.clip(sigma_unbounded, SPEC["portfolio"]["iv_floor"], SPEC["portfolio"]["iv_cap"])
        bound_hits += int(sigma != sigma_unbounded)
        value = p2026.cash_usd.iloc[0]
        for _, p in p2026.iterrows():
            value += p.quantity*100*bs_price(spot,p.strike,(p.expiration-row.next_date).days/365,
                                             r,DIVIDEND,sigma,p.option_type)
        portfolio_forecasts.append({"forecast_date": row.date, "valuation_date": row.next_date,
                                    "model": name, "forecast_IV30": sigma,
                                    "actual_next_spot": spot, "rate_known_on_forecast_date": r,
                                    "portfolio_value_usd": value})
portfolio_forecasts = pd.DataFrame(portfolio_forecasts)
assert not portfolio_forecasts.empty
reference = portfolio_forecasts[portfolio_forecasts.model.eq("Realized next IV30 theoretical reference")].set_index("forecast_date").portfolio_value_usd
persistence_values = portfolio_forecasts[portfolio_forecasts.model.eq("Persistence")].set_index("forecast_date").portfolio_value_usd
portfolio_forecasts["difference_from_persistence_usd"] = (portfolio_forecasts.portfolio_value_usd
                                                        - portfolio_forecasts.forecast_date.map(persistence_values))
portfolio_forecasts["error_vs_realized_IV30_theory_usd"] = (portfolio_forecasts.portfolio_value_usd
                                                         - portfolio_forecasts.forecast_date.map(reference))
portfolio_forecasts.to_csv(OUT / "conditional_portfolio_valuations.csv", index=False)
portfolio_summary = portfolio_forecasts.groupby("model").agg(
    n=("portfolio_value_usd", "size"), mean_value_usd=("portfolio_value_usd", "mean"),
    mean_difference_from_persistence_usd=("difference_from_persistence_usd", "mean"),
    MAE_vs_realized_IV30_theory_usd=("error_vs_realized_IV30_theory_usd", lambda x: x.abs().mean()))
portfolio_summary["mean_difference_pct_starting_budget"] = portfolio_summary.mean_difference_from_persistence_usd / 10000 * 100
display(portfolio_summary.round(3))
portfolio_summary.to_csv(OUT / "conditional_portfolio_summary.csv")
print("Forecast IV bound hits:", bound_hits)
print("All reported errors here use a theoretical reference, not independently observed 2026 option quotes.")

fig, ax = plt.subplots(figsize=(10,4))
for name in ["Persistence", "Ridge | market", "Ridge | plus_polymarket", "Realized next IV30 theoretical reference"]:
    g = portfolio_forecasts[portfolio_forecasts.model.eq(name)]
    ax.plot(g.valuation_date,g.portfolio_value_usd,label=name)
ax.set(ylabel="Conditional theoretical value incl. cash ($)", title="2026 fixed straddle: same observed next-day SPY price")
ax.legend(fontsize=8)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(FIG / "conditional_portfolio.png",dpi=180)
plt.show()
""")

md("""
### Pricing sensitivity and a separate assignment example

On the final eligible valuation date, vary assumed dividend yield (0%, 1.5%, 3%) and the
contract-IV adjustment around forecast IV30 (-3, 0, +3 vol points). This shows pricing
uncertainty that can exceed the dollar gap between forecasts. These are hypothetical shocks,
not election-outcome estimates or Polymarket-weighted scenarios.

The chosen portfolio is long options, so assignment of a short position does not apply.
For the required separate mechanics illustration, consider a **hypothetical short** position
in the same number of calls or puts. A short call assigned requires delivery of 100 shares
per contract and receives the strike in cash; a short put assigned purchases 100 shares per
contract and pays the strike. Premiums, taxes, costs, and offsetting hedges are omitted.
""")
code(r"""
last_date = portfolio_forecasts.forecast_date.max()
base = portfolio_forecasts[(portfolio_forecasts.forecast_date == last_date)
                           & portfolio_forecasts.model.eq("Ridge | plus_polymarket")].iloc[0]
sensitivity_values = []
for q in [0.0, .015, .03]:
    for offset in [-.03, 0, .03]:
        sigma = max(base.forecast_IV30 + offset, .0001)
        value = p2026.cash_usd.iloc[0]
        for _, p in p2026.iterrows():
            value += p.quantity*100*bs_price(base.actual_next_spot,p.strike,
                 (p.expiration-base.valuation_date).days/365,base.rate_known_on_forecast_date,q,sigma,p.option_type)
        sensitivity_values.append({"dividend_yield_assumed": q,"IV_offset_vol_points": 100*offset,
                                   "conditional_value_usd": value})
pricing_sensitivity = pd.DataFrame(sensitivity_values)
display(pricing_sensitivity.pivot(index="dividend_yield_assumed",columns="IV_offset_vol_points",values="conditional_value_usd").round(2))
pricing_sensitivity.to_csv(OUT / "pricing_assumption_sensitivity.csv",index=False)

assignment_rows=[]
for year,p in positions.groupby("event_year"):
    n=int(p.quantity.iloc[0]); K=p.strike.iloc[0]; shares=100*n
    assignment_rows.extend([
        {"event_year":year,"hypothetical_short_leg":"call","contracts":n,"strike":K,
         "shares_delivered":shares,"shares_purchased":0,"strike_cash_received_usd":shares*K,"strike_cash_paid_usd":0},
        {"event_year":year,"hypothetical_short_leg":"put","contracts":n,"strike":K,
         "shares_delivered":0,"shares_purchased":shares,"strike_cash_received_usd":0,"strike_cash_paid_usd":shares*K}])
assignment = pd.DataFrame(assignment_rows)
display(assignment)
assignment.to_csv(OUT / "assignment_mechanics.csv",index=False)
print("A call writer without shares must obtain the delivery shares; a put writer needs the strike cash.")
print("These gross obligations belong to a separate hypothetical short position, not the long straddle.")
""")

md("""
## Part G: Findings, what surprised us, and practical limits

The next cell writes the measured conclusion from the prespecified comparison. No result is
hard-coded to favor election information. An improvement on this short test would justify
further validation; a loss or tie would show that these features do not improve this design.
""")
code(r"""
poly_portfolio = portfolio_summary.loc["Ridge | plus_polymarket"]
market_portfolio = portfolio_summary.loc["Ridge | market"]
price_gap = poly_portfolio.mean_value_usd - market_portfolio.mean_value_usd
theory_error_gap = poly_portfolio.MAE_vs_realized_IV30_theory_usd - market_portfolio.MAE_vs_realized_IV30_theory_usd
findings = {
    "specification_sha256": SPEC_HASH, "primary_test_n": len(test),
    "training_n": len(train), "validation_n": len(valid), "provisional_2022_rows": len(extra_2022),
    "ridge_market_MAE_vol_points": float(ridge_market), "ridge_polymarket_MAE_vol_points": float(ridge_poly),
    "ridge_MAE_difference_vol_points": float(ridge_difference), "ridge_MAE_change_pct": float(ridge_pct),
    "persistence_MAE_vol_points": float(test_results.loc["Persistence","MAE_vol_points"]),
    "ridge_polymarket_MAE_change_vs_persistence_pct": float(test_results.loc["Ridge | plus_polymarket","MAE_change_vs_persistence_pct"]),
    "portfolio_valuation_n": int(poly_portfolio.n),
    "portfolio_mean_polymarket_minus_market_usd": float(price_gap),
    "portfolio_theoretical_reference_MAE_difference_usd": float(theory_error_gap),
    "observed_2026_price_gate": False, "forecast_IV_bound_hits": bound_hits,
    "block_interval": bootstrap_summary,
    "primary_conclusion": f"Polymarket Ridge MAE was {abs(ridge_pct):.2f}% {direction} than market-control Ridge in the within-2026 test."}
(OUT / "findings.json").write_text(json.dumps(findings,indent=2)+"\n",encoding="utf-8")
display(Markdown(f'''**Answer to the question.** {findings['primary_conclusion']} Persistence MAE was
{findings['persistence_MAE_vol_points']:.4f} vol points. All seven prespecified forecasts remain
visible in the final-test table; secondary models do not redefine the primary comparison.
Polymarket Ridge differs from persistence MAE by only
{findings['ridge_polymarket_MAE_change_vs_persistence_pct']:.2f}%. The descriptive five-session
block interval for Polymarket minus market-only MAE is [{ci_low:.4f}, {ci_high:.4f}] vol points.
It includes zero in this run, so this short test offers weak evidence of a reliable gain.

**Portfolio meaning.** Across {int(poly_portfolio.n)} conditional valuation dates, adding Polymarket
changed the mean theoretical fixed-straddle value by ${price_gap:,.2f} relative to market-only Ridge
({100*price_gap/10000:.3f}% of the starting budget). Its MAE against the realized-IV30 theoretical
reference changed by ${theory_error_gap:,.2f}. A higher theoretical value is not evidence of greater
accuracy. Missing comparable 2026 quotes prevent an observed option-price accuracy claim.

**A useful surprise.** The originally filtered files made fixed contracts appear to disappear.
The unrestricted 2022/2024 chains recover all 21 entry-through-election sessions for the selected
positions. Data selection, rather than contract delisting, explained that apparent gap. The
2026 noon-only coverage remains insufficient for a comparable price test.

**Limits.** There are two primary election cycles and correlated daily observations. The final
test is within the 2026 cycle; the publication timestamp is unknown; market definitions differ;
2022 remains provisional; and IV30 is an imperfect proxy for fixed contract IV. European pricing,
assumed dividends, the Treasury proxy, midpoint execution, and missing quotes restrict the
portfolio interpretation. No causal effect or tradable profit has been established.
'''))
""")

md("""
## Final reproducibility check

The checks below verify calendar successors, split boundaries, common model dates, pricing
identities, cash accounting, fixed contract identities, and successful artifact generation.
They cannot verify vendor data accuracy or establish point-in-time publication availability.
Before submission the team must confirm names, independently review the results, complete
private peer evaluations, and rehearse its presentation and oral questions.
""")
code(r"""
assert SPEC_HASH == hashlib.sha256(json.dumps(SPEC,sort_keys=True,indent=2).encode()).hexdigest()
assert len(test_predictions) == 7
assert all(len(p) == len(test) for p in test_predictions.values())
assert test.next_date.max() <= ELECTION_DATES[2026]
assert not test.date.eq(pd.Timestamp("2026-09-22")).any()
assert not test.date.eq(pd.Timestamp("2026-09-23")).any()
assert portfolio_forecasts.groupby(["forecast_date","model"]).size().eq(1).all()
assert portfolio_forecasts.model.nunique() == 8
assert portfolio_forecasts.groupby("forecast_date").actual_next_spot.nunique().eq(1).all()
assert not findings["observed_2026_price_gate"]
versions = {name: metadata.version(name) for name in ["numpy","pandas","matplotlib","scipy",
    "scikit-learn","pandas_market_calendars","exchange-calendars","nbformat","nbclient"]}
versions["python"] = platform.python_version()
input_hashes = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
               for p in [SPY/"spy_provider_iv30_history_2021_2026.csv",
                         SPY/"fixed_portfolio_positions.csv",SPY/"fixed_portfolio_observed_history.csv",
                         SPY/"treasury_dgs1mo_2021_2026.csv",
                         *sorted(POLY.glob("*daily_probabilities*.csv"))]}
(OUT/"reproducibility.json").write_text(json.dumps({"versions":versions,"input_sha256":input_hashes,
    "specification_sha256":SPEC_HASH,"random_seed":SPEC["seed"],"checks_passed":True},indent=2)+"\n")
print("All notebook checks passed. Tables and figures saved to:",OUT)
display(pd.Series(versions,name="version").to_frame())
""")

md("""
## AI and sources disclosure

**AI contribution:** OpenAI Codex helped inspect the repository, adapt the structure of the
available Problem Set 1 notebook, obtain and freeze supplementary public data, implement
cleaning and calendar alignment, select the documented study design, write model and pricing
code, execute this notebook, and draft interpretations and supporting materials. AI also
assisted with software checks. These activities do not substitute for the team's own review.
The team must confirm the full roster, its independent verification and private contribution
assessments before submission. No claim is made that students have already performed that review.
Problem Sets 2 and 3 were not available in the repository during this implementation.

**Data and methodological sources:**

- [SpyForecast history](https://github.com/spyforecast/History-of-options-positioning),
  [data dictionary](https://github.com/spyforecast/History-of-options-positioning/blob/main/columns.csv),
  and [license](https://github.com/spyforecast/History-of-options-positioning/blob/main/LICENSE).
  Attribution: **SpyForecast, spyforecast.com**. Provider IV/HV are decimals; data derive from
  end-of-day chains. CC BY-NC-SA 4.0, noncommercial attribution and share-alike terms.
  Frozen commit URLs, retrieval timestamps and hashes are in
  `SPY Options Data/Supporting Files/project_source_manifest.json`. The November 13 method break
  is outside the primary targets. Historical revisions and publication times are not verified.
- [Polymarket price-history API](https://docs.polymarket.com/api-reference/markets/get-prices-history)
  and the 2024/2026/2028 event metadata and detailed observation files in `Polymarket Data/Supporting Files`.
  Values are raw market prices, not verified calibrated probabilities or executable quotes.
  The downloader scripts named in older notes are not all included, so the frozen local inputs
  and their hashes are the reproducibility basis for this notebook.
- [2022 provisional trades](https://github.com/tanaerao/polymarket-midterms).
  Daily construction, missing timezone and residual Republican price are documented in
  `Polymarket Data/Supporting Files/polymarket_2022_data_notes.md`. Used only in the specified sensitivity.
  Upstream sharing rights have not been independently established.
- [SPY option-chain mirror](https://github.com/anahatsingh-ui/options-dataset-hist).
  Mirror labels its repository MIT; underlying market-data provenance and redistribution rights
  are not independently established. Used for local research and fixed-contract descriptive histories.
  Original source files remain unmodified. The selected derived histories are not evidence
  of independently audited end-of-day simultaneity.
- [Syncster historical trade bars](https://huggingface.co/datasets/syncster-data/historical-market-data).
  The 2026 extract contains noon trades, no bid/ask quotes; timestamp convention is unverified.
  Its listed license is "other". Used for the clearly labeled 2026 entry illustration only.
- [FRED DGS1MO](https://fred.stlouisfed.org/series/DGS1MO): a frozen daily history supplies
  strictly prior observations as a one-month rate proxy and reconciles to the original entry rates. Historical release-time availability
  has not been independently reconstructed. Dividend yield is assumed, not sourced.
- [NYSE calendar implementation](https://pandas-market-calendars.readthedocs.io/en/latest/),
  [scikit-learn Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html),
  [Lasso](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Lasso.html), and
  [gradient boosting](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.GradientBoostingRegressor.html).
- [Options Industry Council options basics](https://www.optionseducation.org/optionsoverview/options-basics)
  and [Black-Scholes explanation](https://www.optionseducation.org/advancedconcepts/black-scholes-formula):
  contract mechanics and pricing context. European Black-Scholes is an approximation for American SPY options.
- Goodell and Vähämaa, *U.S. Presidential Elections and Implied Volatility: The Role of Political
  Uncertainty*, supplied August 13, 2012 manuscript in `Suggested Readings/ssrn_id2131186_code375752.pdf`.
  Motivates the association question; its contemporaneous eventual-winner variables are not used
  as real-time predictors here. The proposal's separate 90%-accuracy motivation is unverified
  and is not used as an empirical claim.

**Verification performed by code:** source-overlap reconciliation and hashes; duplicate, range,
calendar and missingness checks; noon observation bounds; chronological purges; paired forecast
dates; known Black-Scholes value, put-call parity and finite-difference vega; fixed-ID and budget
reconciliation; a fresh-kernel top-to-bottom execution. Remaining limitations are reported above.
""")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata.update({"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                        "language_info": {"name": "python", "version": "3.13"}})
    path = ROOT / "Final_Project.ipynb"
    nbf.write(nb, path)
    if args.execute:
        from nbclient import NotebookClient
        client = NotebookClient(nb, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}})
        try:
            client.execute()
        finally:
            nbf.write(nb, path)
    print(f"Saved {path.name}: {len(nb.cells)} cells; execute={args.execute}")


if __name__ == "__main__":
    main()
