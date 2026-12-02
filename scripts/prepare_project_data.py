"""Freeze source inputs needed by the final notebook; run from the repository root.

Network access is required here, but not when rerunning Final_Project.ipynb.
Existing research inputs are preserved. Attribution and hashes accompany new inputs.
"""
from datetime import datetime, timezone
import argparse
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import urllib.request

import pandas as pd
import pandas_market_calendars as mcal

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "SPY Options Data"
SUPPORT = DATA / "Supporting Files"
ELECTIONS = {2022: "2022-11-08", 2024: "2024-11-05", 2026: "2026-11-03"}
RULE = {"budget_usd": 10000, "sessions_before_election": 20,
        "target_dte": 30, "min_dte": 25, "max_dte": 35,
        "target_strike_to_spot": 1.0, "multiplier": 100,
        "strategy": "long same-strike same-expiration call and put",
        "expiry_rule": "closest to 30 calendar days, strictly after Election Day",
        "tie_break": "earlier expiration, then lower strike",
        "dividend_yield_assumption": 0.015}


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "election-options-research"})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()


def latest_commit(repository):
    return json.loads(fetch(f"https://api.github.com/repos/{repository}/commits/main"))["sha"]


def select_positions(inputs, sessions):
    """Selection uses entry-date information and the fixed rule, never model results."""
    positions = []
    for year, election_string in ELECTIONS.items():
        election = pd.Timestamp(election_string)
        entry = sessions[sessions < election][-RULE["sessions_before_election"]]
        candidates = inputs[(inputs.date == entry)
                            & inputs.days_to_expiration.between(RULE["min_dte"], RULE["max_dte"])
                            & (inputs.expiration > election)].copy()
        candidates["entry_price"] = (candidates.option_last_trade if year == 2026
                                     else candidates.bid_ask_midpoint)
        valid = candidates.entry_price.gt(0)
        if year != 2026:
            valid &= candidates.bid.gt(0) & candidates.ask.ge(candidates.bid)
        candidates = candidates[valid]
        pairs = candidates.groupby(["expiration", "strike"]).filter(
            lambda group: set(group.option_type) == {"call", "put"})
        if pairs.empty:
            raise ValueError(f"No eligible fixed straddle for {year}")
        pairs["expiry_distance"] = (pairs.days_to_expiration - RULE["target_dte"]).abs()
        expiry = pairs.sort_values(["expiry_distance", "expiration"]).iloc[0].expiration
        pairs = pairs[pairs.expiration == expiry].copy()
        pairs["strike_distance"] = (pairs.strike / pairs.spy_price - 1).abs()
        strike = pairs.sort_values(["strike_distance", "strike"]).iloc[0].strike
        chosen = pairs[pairs.strike == strike].copy()
        assert len(chosen) == 2 and chosen.contract_id.nunique() == 2
        one_unit_cost = RULE["multiplier"] * chosen.entry_price.sum()
        quantity = int(RULE["budget_usd"] // one_unit_cost)
        assert quantity > 0
        chosen["quantity"] = quantity
        chosen["event_year"] = year
        chosen["election_date"] = election
        chosen["entry_date"] = entry
        chosen["cash_usd"] = RULE["budget_usd"] - quantity * one_unit_cost
        chosen["price_basis"] = "noon trade bar" if year == 2026 else "end-of-day bid/ask midpoint"
        positions.append(chosen)
    return pd.concat(positions, ignore_index=True)


def freeze_rates(manifest):
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS1MO&cosd=2021-01-01&coed=2026-11-13"
    # FRED rejects or stalls some custom user agents; use its ordinary CSV request.
    with urllib.request.urlopen(url, timeout=30) as response:
        body = response.read()
    rates = pd.read_csv(StringIO(body.decode()), parse_dates=["observation_date"])
    rates = rates[rates.observation_date.between("2021-01-01", "2026-11-13")]
    path = DATA / "treasury_dgs1mo_2021_2026.csv"
    rates.to_csv(path, index=False, date_format="%Y-%m-%d")
    item = {"url": url, "raw_sha256": sha256(body).hexdigest(), "local_file": path.name,
            "local_sha256": sha256(path.read_bytes()).hexdigest(),
            "attribution": "Board of Governors of the Federal Reserve System (US), DGS1MO, retrieved from FRED",
            "license": "FRED series tagged public domain; citation requested"}
    manifest["sources"] = [s for s in manifest["sources"] if s.get("local_file") != path.name] + [item]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rates-only", action="store_true")
    args = parser.parse_args()
    SUPPORT.mkdir(exist_ok=True)
    if args.rates_only:
        path = SUPPORT / "project_source_manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        freeze_rates(manifest)
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print("Frozen Treasury history ready through the election valuation window.")
        return
    calendar = mcal.get_calendar("NYSE").schedule(start_date="2021-01-01", end_date="2026-11-13")
    sessions = calendar.index
    manifest = {"retrieved_utc": datetime.now(timezone.utc).isoformat(),
                "calendar": "NYSE via pandas_market_calendars", "portfolio_rule": RULE,
                "sources": []}
    provider_sha = latest_commit("spyforecast/History-of-options-positioning")
    provider_url = f"https://raw.githubusercontent.com/spyforecast/History-of-options-positioning/{provider_sha}/data/SPY.csv"
    body = fetch(provider_url)
    provider = pd.read_csv(StringIO(body.decode()), parse_dates=["date"])
    provider = provider.loc[provider.date.between("2021-01-01", "2026-11-13"),
                            ["date", "close", "spot", "iv30", "hv20", "chain_flag"]]
    original = pd.read_csv(DATA / "spy_provider_iv30_daily.csv", parse_dates=["date"])
    comparison = original.merge(provider, on="date", suffixes=("_old", "_new"), validate="one_to_one")
    for column in ["close", "spot", "iv30", "hv20", "chain_flag"]:
        a, b = comparison[column + "_old"], comparison[column + "_new"]
        assert ((a - b).abs().fillna(0) < 1e-10).all() and (a.isna() == b.isna()).all()
    assert len(comparison) == len(original)
    missing = sessions.difference(provider.date)
    assert len(missing) == 0, missing
    provider_path = DATA / "spy_provider_iv30_history_2021_2026.csv"
    provider.to_csv(provider_path, index=False, date_format="%Y-%m-%d")
    manifest["sources"].append({"url": provider_url, "commit": provider_sha,
        "raw_sha256": sha256(body).hexdigest(), "local_file": provider_path.name,
        "license": "CC BY-NC-SA 4.0", "attribution": "SpyForecast, spyforecast.com",
        "existing_overlap_rows": len(comparison), "overlap_values_match": True})
    inputs = pd.read_csv(DATA / "spy_black_scholes_contract_inputs_2022_2024_2026.csv",
                         parse_dates=["date", "expiration"])
    positions = select_positions(inputs, sessions)
    positions.to_csv(DATA / "fixed_portfolio_positions.csv", index=False, date_format="%Y-%m-%d")
    mirror_sha = latest_commit("anahatsingh-ui/options-dataset-hist")
    base_url = f"https://raw.githubusercontent.com/anahatsingh-ui/options-dataset-hist/{mirror_sha}/spy"
    underlying_bytes = fetch(base_url + "/underlying_prices.parquet")
    underlying = pd.read_parquet(BytesIO(underlying_bytes))
    underlying["date"] = pd.to_datetime(underlying.date)
    underlying = underlying[["date", "close"]].rename(columns={"close": "spy_price"})
    histories = []
    for year in [2022, 2024]:
        url = f"{base_url}/options_{year}.parquet"
        print(f"Downloading unrestricted {year} chain history...", flush=True)
        body = fetch(url)
        frame = pd.read_parquet(BytesIO(body))
        selected = positions[positions.event_year == year]
        history = frame[frame.contract_id.isin(selected.contract_id)].copy()
        history["date"] = pd.to_datetime(history.date)
        history["expiration"] = pd.to_datetime(history.expiration)
        history = history[(history.date >= selected.entry_date.iloc[0])
                          & (history.date <= pd.Timestamp(ELECTIONS[year]))]
        history = history.merge(underlying, on="date", how="left", validate="many_to_one")
        history["event_year"] = year
        history["price_basis"] = "end-of-day bid/ask midpoint"
        history["observed_price"] = (history.bid + history.ask) / 2
        history["quote_usable"] = history.bid.gt(0) & history.ask.ge(history.bid)
        histories.append(history[["date", "event_year", "contract_id", "expiration", "strike", "type",
                                  "observed_price", "bid", "ask", "spy_price", "price_basis", "quote_usable"]])
        manifest["sources"].append({"url": url, "commit": mirror_sha,
            "raw_sha256": sha256(body).hexdigest(), "retained_rows": len(history),
            "license": "mirror labels repository MIT; underlying market-data rights not independently established",
            "purpose": "fixed-contract descriptive history only"})
    selected = positions[positions.event_year == 2026]
    history = inputs[inputs.contract_id.isin(selected.contract_id)
                     & (inputs.date >= selected.entry_date.iloc[0])].copy()
    history = history.rename(columns={"option_type": "type", "option_last_trade": "observed_price"})
    history["event_year"] = 2026
    history["price_basis"] = "noon trade bar; not comparable to end-of-day target"
    history["quote_usable"] = False
    histories.append(history[["date", "event_year", "contract_id", "expiration", "strike", "type",
                              "observed_price", "bid", "ask", "spy_price", "price_basis", "quote_usable"]])
    pd.concat(histories, ignore_index=True).to_csv(DATA / "fixed_portfolio_observed_history.csv", index=False,
                                                date_format="%Y-%m-%d")
    freeze_rates(manifest)
    for item in manifest["sources"]:
        if "local_file" in item:
            item["local_sha256"] = sha256((DATA / item["local_file"]).read_bytes()).hexdigest()
    (SUPPORT / "project_source_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("Frozen inputs ready; positions selected without inspecting model results.")
    print(positions[["event_year", "entry_date", "contract_id", "entry_price", "quantity", "cash_usd"]].to_string(index=False))


if __name__ == "__main__":
    main()
