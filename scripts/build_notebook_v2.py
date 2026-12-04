"""Build the separate exploratory state-market notebook; original outputs stay untouched."""
from pathlib import Path
from textwrap import dedent
import importlib.util
import os
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('original_notebook', ROOT / 'scripts/build_notebook.py')
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
cells = original.cells
for c in cells:
    if c.cell_type == 'code':
        c.source = c.source.replace('*sorted(POLY.glob("*daily_probabilities*.csv"))]', '*sorted(POLY.glob("*daily_probabilities*.csv")),\n                         *sorted(POLY.glob("polymarket_*_senate_states_noon.csv")),\n                         *sorted((POLY/"Supporting Files").glob("polymarket_*_senate_states_noon_detailed.csv"))]')
    if c.cell_type == 'code' and 'OUT = ROOT / "project_work" / "results"' in c.source:
        c.source = c.source.replace('OUT = ROOT / "project_work" / "results"', 'OUT = ROOT / "project_work" / "results_v2"')
    if c.cell_type == 'code':
        c.source = c.source.replace('assert source_hash == manifest["sources"][0]["local_sha256"]', 'iv_bytes = (SPY / "spy_provider_iv30_history_2021_2026.csv").read_bytes()\nassert b"\\r" not in iv_bytes.replace(b"\\r\\n", b"")  # reject unsupported mixed CR-only endings\niv_crlf_hash = hashlib.sha256(iv_bytes.replace(b"\\r\\n", b"\\n").replace(b"\\n", b"\\r\\n")).hexdigest()\nsource_manifest_match = source_hash == manifest["sources"][0]["local_sha256"] or iv_crlf_hash == manifest["sources"][0]["local_sha256"]\nassert source_manifest_match, "IV history differs from the recorded manifest even after line-ending normalization"\nprint("IV history matches manifest:", "exact bytes" if source_hash == manifest["sources"][0]["local_sha256"] else "after CRLF line-ending conversion")')
    if c.cell_type == 'code':
        c.source = c.source.replace('"checks_passed":True', '"checks_passed":True,"source_manifest_hash_match": source_manifest_match,"source_manifest_exact_bytes_match": source_hash == manifest["sources"][0]["local_sha256"],"source_manifest_crlf_sha256": iv_crlf_hash')
        c.source = c.source.replace('All notebook checks passed. Tables and figures saved to:', 'Computational assertions passed, including line-ending-aware manifest verification. Tables and figures saved to:')
    if c.cell_type == 'markdown' and c.source.startswith('## AI and sources disclosure'):
        c.source += "\n\n**v2 state extension:** Local Polymarket Senate price files, detailed observation timestamps and metadata are described in `Polymarket Data/Supporting Files/senate_states_data_notes.md`. Race selection was retrospective; contract resolution, underlying trade freshness and rights remain to be independently verified. Codex created the v2 extension and report. The team must complete the dated, attributed prompt log from actual records; no attribution is inferred here."
    if c.cell_type == 'markdown':
        c.source = c.source.replace('Cells regenerate tables and figures in `project_work/results/`.', 'Cells regenerate tables and figures in `project_work/results_v2/`; the original results are preserved.')
        c.source = c.source.replace('source-overlap reconciliation and hashes;', 'source-overlap reconciliation and line-ending-aware source hash check;').replace('a fresh-kernel top-to-bottom execution.', 'a fresh-kernel top-to-bottom execution when this notebook is successfully run.')
cells[0].source = cells[0].source.replace('Install `requirements.txt`,', 'Use Python 3.12 with `requirements.txt`; see `project_work/v2_reproducibility.md` for the verified clean run. Then')
cells[0].source = cells[0].source.replace('# Election expectations, SPY options, and portfolio risk', '# Election expectations, SPY options, and portfolio risk - v2') + '\n\n**v2 extension:** The state-market comparison below is exploratory: the 2026 test was previously viewed and races were supplied retrospectively. Original results are retained for comparison.'
text = '''
## Exploratory extension: competitive Senate markets

The state-level question is whether state prices add predictive information beyond market and congressional-control inputs. The five 2024 and five 2026 races were supplied retrospectively, and the 2026 test was previously inspected. This is not an independent test. We use the average Democratic YES price and the average absolute one-session change across races, retaining contributor counts and requiring at least two for each feature. State prices are raw percentages divided by 100. We align to the existing full NYSE calendar before calculating differences, so a missing session cannot be skipped. Forecasts remain after the provider's current-day IV becomes available; its exact publication time is unknown.

The audit in `project_work/senate_state_coverage_audit.md` checked party labels, YES token mappings, API observation timestamps and coverage. Full resolution rules, underlying trade or quote freshness, selection ratings and their availability, and rights remain unverified. An API timestamp does not prove the last trade was fresh. The state extension excludes 2022. More state prices do not add independent election cycles or establish causality.
'''
program = r'''
state_frames = []
state_audit = []
for year in [2024, 2026]:
    raw = pd.read_csv(POLY / f"polymarket_{year}_senate_states_noon.csv", parse_dates=["date"])
    assert raw.date.is_unique
    detail = pd.read_csv(POLY / "Supporting Files" / f"polymarket_{year}_senate_states_noon_detailed.csv", parse_dates=["date"])
    assert detail.date.is_unique and detail.date.equals(raw.date)
    cutoff = pd.to_datetime(detail.noon_new_york, utc=True)
    local = cutoff.dt.tz_convert("America/New_York")
    assert local.dt.hour.eq(12).all() and local.dt.minute.eq(0).all()
    assert local.dt.tz_localize(None).dt.normalize().equals(detail.date)
    pct_cols = [c for c in raw if c.endswith("_pct")]
    assert raw[pct_cols].equals(detail[pct_cols])
    max_age = 0
    for col in pct_cols:
        prefix = col.removesuffix("_pct")
        observed = pd.to_datetime(detail[prefix + "_observed_utc"], utc=True)
        age = detail[prefix + "_age_seconds"]
        assert observed.notna().equals(detail[col].notna()) and age.notna().equals(observed.notna())
        assert age.dropna().between(0, 3600).all()
        assert np.allclose((cutoff - observed).dt.total_seconds().dropna(), age.dropna())
        max_age = max(max_age, age.max())
    state_audit.append({"event_year": year, "rows": len(raw), "party_series": len(pct_cols), "missing_prices": int(raw[pct_cols].isna().sum().sum()), "max_observation_age_seconds": max_age})
    cols = [c for c in raw.columns if c.endswith("_dem_pct")]
    assert len(cols) == 5 and raw[cols].apply(lambda x: x.dropna().between(0, 100).all()).all()
    states = raw.set_index("date")[cols].reindex(sessions) / 100
    changes = states.diff().abs()
    n_level = states.notna().sum(axis=1)
    n_change = changes.notna().sum(axis=1)
    frame = pd.DataFrame({"date": sessions, "event_year": year,
                          "state_dem_mean": states.mean(axis=1).where(n_level >= 2).to_numpy(),
                          "state_abs_change_mean": changes.mean(axis=1).where(n_change >= 2).to_numpy(),
                          "state_level_count": n_level.to_numpy(), "state_change_count": n_change.to_numpy()})
    state_frames.append(frame)
state_audit = pd.DataFrame(state_audit)
display(state_audit)
state_audit.to_csv(OUT / "state_extension_timestamp_audit.csv", index=False)
state_features = pd.concat(state_frames, ignore_index=True)
assert not state_features.duplicated(["date", "event_year"]).any()
state_joined = primary.merge(state_features, on=["date", "event_year"], how="left", validate="one_to_one")
state_joined["state_exclusion"] = np.where(state_joined.state_dem_mean.isna(), "insufficient state price levels; ", "") + np.where(state_joined.state_abs_change_mean.isna(), "insufficient prior-session changes; ", "")
state_joined.to_csv(OUT / "state_extension_eligible_and_exclusions.csv", index=False)
state_clean = state_joined[state_joined.state_exclusion.eq("")].copy()
s_train, s_valid, s_test = split_samples(state_clean)
state_counts = pd.DataFrame([{"split": label, "n": len(frame)} for label, frame in [("train", s_train), ("validation", s_valid), ("test", s_test)]])
display(state_counts)
state_counts.to_csv(OUT / "state_extension_split_counts.csv", index=False)
assert len(s_train) > 150 and len(s_valid) >= 30 and len(s_test) >= 20
assert s_train.next_date.max() < s_valid.date.min() and s_valid.next_date.max() < s_test.date.min()
state_sets = {"market": MARKET_FEATURES, "congress": MARKET_FEATURES + POLY_FEATURES,
              "congress_plus_states": MARKET_FEATURES + POLY_FEATURES + ["state_dem_mean", "state_abs_change_mean"]}
s_development = pd.concat([s_train, s_valid]).sort_values("date")
s_preds = {"Persistence": np.zeros(len(s_test))}
s_grid, s_settings = [], {}
for family, grid in GRIDS.items():
    for label, columns in state_sets.items():
        name = f"{family} | {label}"
        candidates = []
        for setting in grid:
            model = make_model(family, setting)
            model.fit(s_train[columns], s_train.y_vol_points)
            pred = model.predict(s_valid[columns])
            mae = mean_absolute_error(s_valid.y_vol_points, pred)
            s_grid.append({"model": name, "setting": json.dumps(setting), "validation_MAE": mae})
            candidates.append((mae, setting))
        _, setting = min(candidates, key=lambda x: x[0])
        s_settings[name] = setting
        model = make_model(family, setting)
        model.fit(s_development[columns], s_development.y_vol_points)
        s_preds[name] = model.predict(s_test[columns])
s_results = pd.DataFrame([{"model": name, **scores(s_test.y_vol_points, pred)} for name, pred in s_preds.items()]).set_index("model")
s_results["MAE_diff_vs_persistence"] = s_results.MAE_vol_points - s_results.loc["Persistence", "MAE_vol_points"]
s_results["MAE_pct_vs_persistence"] = 100 * s_results.MAE_diff_vs_persistence / s_results.loc["Persistence", "MAE_vol_points"]
display(s_results.round(4))
s_results.to_csv(OUT / "state_extension_test_results.csv")
pd.DataFrame(s_grid).to_csv(OUT / "state_extension_validation_grid.csv", index=False)
(OUT / "state_extension_selected_settings.json").write_text(json.dumps(s_settings, indent=2) + "\n")
s_dates = s_test[["date", "next_date", "event_year", "y_vol_points", "state_dem_mean", "state_abs_change_mean", "state_level_count", "state_change_count"]].copy()
for name, pred in s_preds.items():
    s_dates[name + " prediction"] = pred
    s_dates[name + " absolute error"] = np.abs(s_test.y_vol_points.to_numpy() - pred)
s_dates["state_minus_congress_absolute_error"] = s_dates["Ridge | congress_plus_states absolute error"] - s_dates["Ridge | congress absolute error"]
s_dates.to_csv(OUT / "state_extension_test_predictions.csv", index=False)
print("Largest absolute date contributions to the state-minus-congress MAE difference (descriptive, not for model selection):")
display(s_dates.loc[s_dates.state_minus_congress_absolute_error.abs().nlargest(5).index, ["date", "state_minus_congress_absolute_error"]])
base = s_results.loc["Ridge | congress", "MAE_vol_points"]
extended = s_results.loc["Ridge | congress_plus_states", "MAE_vol_points"]
print(f"State minus congressional Ridge MAE: {extended - base:+.4f} vol points ({100*(extended/base-1):+.2f}% of congressional MAE).")
print("Percentage differences versus persistence use persistence MAE as the denominator.")
# Descriptive paired moving-block resampling; blocks may not cross missing NYSE sessions.
session_number = pd.Series(np.arange(len(sessions)), index=sessions)
indices = s_test.date.map(session_number).to_numpy()
errors = np.abs(s_test.y_vol_points.to_numpy() - s_preds["Ridge | congress_plus_states"]) - np.abs(s_test.y_vol_points.to_numpy() - s_preds["Ridge | congress"])
blocks = [np.arange(i, i+5) for i in range(len(errors)-4) if np.all(np.diff(indices[i:i+5]) == 1)]
if blocks:
    rng = np.random.default_rng(SPEC["seed"])
    draws = np.array([np.mean(errors[np.concatenate([blocks[i] for i in rng.integers(len(blocks), size=int(np.ceil(len(errors)/5)))])[:len(errors)]]) for _ in range(2000)])
    interval = np.quantile(draws, [.025, .975])
    print(f"Descriptive 5-session block interval, state minus congress MAE: [{interval[0]:.4f}, {interval[1]:.4f}] vol points; not evidence across independent elections.")
    (OUT / "state_extension_uncertainty.json").write_text(json.dumps({"difference": float(extended-base), "lower": float(interval[0]), "upper": float(interval[1]), "draws": 2000, "block_length": 5}, indent=2) + "\n")
else:
    print("No consecutive five-session blocks available; uncertainty interval not computed.")
'''
pos = next(i for i,c in enumerate(cells) if c.cell_type == 'markdown' and c.source.startswith('## Part E:'))
cells[pos:pos] = [nbf.v4.new_markdown_cell(dedent(text).strip()), nbf.v4.new_code_cell(dedent(program).strip()), nbf.v4.new_markdown_cell('The state-extended Ridge and congressional-only Ridge use the same validation-selected penalty in this run. The state result should be read against both the congressional-only model and persistence. A small MAE difference may be driven by a few dates; the saved errors show those contributions. Ridge coefficients describe conditional, regularized associations, and correlated prices and shrinkage make them unsuitable as causal effects or definitive rankings. The state data add detail within the same two election cycles, not independent election tests. Contract resolution, ex-ante race selection, underlying trade freshness and rights remain unresolved.'), nbf.v4.new_markdown_cell('The original portfolio application below retains the original forecasts. It is conditional on observed next-day SPY, not a complete advance portfolio forecast or observed 2026 trading result. The proposed outcome-weighted scenarios are not estimated; instructor acceptance of the changed scope remains to be confirmed.')]
timing_text = r"""
## Exploratory secondary question: forecast timing and influential dates

**How does forecast performance change as Election Day approaches, and are the overall results driven by a few particular days?** We describe the already-viewed 2026 test using forecast dates 31-63 versus 1-30 calendar days before November 3. The 30-day boundary was chosen after the test was reviewed and is illustrative, not a validated threshold. Both periods contain the same eligible dates for each forecast; unavailable sessions are not filled. MAE is in volatility points. The periods differ in sample size and conditions, and this is one election cycle, so the comparison does not establish an election-proximity effect or identify a new model to deploy.

A date's contribution to the overall state-minus-congressional MAE difference is its paired absolute-error difference divided by all 37 test dates. Positive values favor congressional Ridge and negative values favor the state extension. Ranking by absolute difference is a descriptive review of the held-out test, not a feature-selection or retuning procedure.
"""
timing_code = r"""
timing = s_dates.copy().sort_values("date")
timing["days_before_election"] = (ELECTION_DATES[2026] - timing.date).dt.days
assert timing.date.is_unique and timing.days_before_election.between(1, 63).all()
timing["period"] = np.where(timing.days_before_election <= 30, "1-30 days", "31-63 days")
timing_models = ["Persistence", "Ridge | market", "Ridge | congress", "Ridge | congress_plus_states"]
period_rows = []
for period in ["31-63 days", "1-30 days"]:
    group = timing[timing.period == period]
    for name in timing_models:
        period_rows.append({"period": period, "n": len(group), "first_date": group.date.min(), "last_date": group.date.max(), "model": name, "MAE_vol_points": group[name + " absolute error"].mean(), "RMSE_vol_points": np.sqrt(np.mean((group.y_vol_points - group[name + " prediction"]) ** 2))})
period_results = pd.DataFrame(period_rows)
assert period_results.groupby("period").n.nunique().eq(1).all()
display(period_results.round(4))
period_results.to_csv(OUT / "state_extension_timing_results.csv", index=False)
timing["state_minus_congress_contribution_to_total_mae"] = timing.state_minus_congress_absolute_error / len(timing)
influential = timing.loc[timing.state_minus_congress_absolute_error.abs().nlargest(5).index, ["date", "days_before_election", "period", "state_minus_congress_absolute_error", "state_minus_congress_contribution_to_total_mae"]]
display(influential.round(5))
timing.to_csv(OUT / "state_extension_timing_date_details.csv", index=False)
assert np.isclose(timing.state_minus_congress_contribution_to_total_mae.sum(), s_results.loc["Ridge | congress_plus_states", "MAE_vol_points"] - s_results.loc["Ridge | congress", "MAE_vol_points"])
fig, axes = plt.subplots(1, 2, figsize=(12, 4.3))
labels = ["Persistence", "Market Ridge", "Congress Ridge", "+ state Ridge"]
positions = np.arange(len(labels)); width = .36
for offset, period, color in [(-width/2, "31-63 days", "#245c85"), (width/2, "1-30 days", "#b36b31")]:
    values = period_results.set_index(["period", "model"]).loc[[(period, name) for name in timing_models], "MAE_vol_points"].to_numpy()
    axes[0].bar(positions + offset, values, width, label=period, color=color)
axes[0].set_xticks(positions, labels, rotation=25, ha="right")
axes[0].set_ylabel("MAE (volatility points)")
axes[0].set_title("Performance by forecast period")
axes[0].legend(title="Days before Election Day", fontsize=8, loc="lower left")
axes[0].set_ylim(bottom=0)
plot_dates = influential.sort_values("date")
axes[1].bar(plot_dates.date.dt.strftime("%b %d"), plot_dates.state_minus_congress_absolute_error, color=np.where(plot_dates.state_minus_congress_absolute_error.gt(0), "#b36b31", "#245c85"))
axes[1].axhline(0, color="#555555", linewidth=.8)
axes[1].set_ylabel("State minus congressional absolute error\n(volatility points)")
axes[1].set_title("Five largest absolute daily differences")
fig.tight_layout()
fig.savefig(FIG / "state_timing_and_influence.png", dpi=180, bbox_inches="tight")
plt.show()
print("Interpretation: the subgroup comparison and selected dates are descriptive, use the already-viewed test, and are not evidence of causality or out-of-cycle generalization.")
"""
timing_pos = next(i for i,c in enumerate(cells) if c.cell_type == "markdown" and c.source.startswith("## Part E:"))
cells[timing_pos:timing_pos] = [nbf.v4.new_markdown_cell(dedent(timing_text).strip()), nbf.v4.new_code_cell(dedent(timing_code).strip())]
cells[0].source += "\n\n**Secondary question:** How does forecast performance change as Election Day approaches, and are the overall results driven by a few particular days? See the exploratory timing and influential-dates section after the state comparison."
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python", "version": "3.10"}})
path = ROOT / 'Final_Project_v2.ipynb'
nbf.write(nb, path)
if __name__ == '__main__':
    from nbclient import NotebookClient
    try:
        NotebookClient(nb, timeout=300, kernel_name=os.environ.get('V2_KERNEL_NAME', 'python3'), resources={'metadata': {'path': str(ROOT)}}).execute()
    finally:
        nbf.write(nb, path)
    print('Saved and executed', path)
