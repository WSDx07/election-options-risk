"""Independent checks of saved research artifacts; no model fitting or network access."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import xml.etree.ElementTree as ET

import nbformat
import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "project_work/results"


def main():
    nb = nbformat.read(ROOT / "Final_Project.ipynb", as_version=4)
    nbformat.validate(nb)
    code = [cell for cell in nb.cells if cell.cell_type == "code"]
    assert code and all(cell.execution_count is not None for cell in code)
    assert [cell.execution_count for cell in code] == list(range(1, len(code) + 1))
    assert not [o for cell in code for o in cell.outputs if o.output_type == "error"]
    assert "AI and sources disclosure" in nb.cells[-1].source
    assert not any("TODO" in cell.source for cell in nb.cells)
    assert not any("http" in cell.source or "requests" in cell.source for cell in code)

    spec = json.loads((OUT / "analysis_specification.json").read_text())
    findings = json.loads((OUT / "findings.json").read_text())
    record = json.loads((OUT / "reproducibility.json").read_text())
    assert record["checks_passed"]
    for name, expected in record["input_sha256"].items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    canonical = json.dumps(spec, sort_keys=True, indent=2)
    assert sha256(canonical.encode()).hexdigest() == findings["specification_sha256"]

    market = pd.read_csv(ROOT / "SPY Options Data/spy_provider_iv30_history_2021_2026.csv", parse_dates=["date"]).set_index("date")
    calendar = mcal.get_calendar("NYSE").schedule(start_date=market.index.min(), end_date=market.index.max()).index
    successor = dict(zip(calendar[:-1], calendar[1:]))
    clean = pd.read_csv(OUT / "clean_daily_dataset.csv", parse_dates=["date", "next_date"])
    assert not clean.duplicated(["date", "event_year"]).any()
    assert (clean.next_date == clean.date.map(successor)).all()
    assert np.allclose(clean.next_iv, clean.next_date.map(market.iv30))
    assert clean.next_date.map(market.chain_flag).isin([0, 5]).all()
    assert not clean.date.eq(pd.Timestamp("2026-09-22")).any()
    # Reconstruct market inputs directly from raw calendar positions, independently of notebook features.
    for row in clean.itertuples():
        i = calendar.get_loc(row.date)
        assert np.isclose(row.log_return_1, np.log(market.loc[row.date,"close"] / market.loc[calendar[i-1],"close"]))
        assert np.isclose(row.iv_change_5, market.loc[row.date,"iv30"] - market.loc[calendar[i-5],"iv30"])
        assert market.loc[calendar[i-5:i+1],"chain_flag"].isin([0,5]).all()
    predictions = pd.read_csv(OUT / "final_test_predictions.csv", parse_dates=["date", "next_date"])
    assert predictions.date.ge(pd.Timestamp(spec["test_start"])).all()
    assert predictions.next_date.le(pd.Timestamp(spec["test_end"])).all()
    assert predictions.date.nunique() == findings["primary_test_n"]
    actual = 100 * (predictions.next_date.map(market.iv30).to_numpy() - predictions.date.map(market.iv30).to_numpy())
    assert np.allclose(actual, predictions.y_vol_points)
    results = pd.read_csv(OUT / "final_test_results.csv").set_index("model")
    assert len(results) == 7
    for name, row in results.iterrows():
        error = actual - predictions[name].to_numpy()
        assert np.isclose(np.mean(np.abs(error)), row.MAE_vol_points)
        assert np.isclose(np.sqrt(np.mean(error**2)), row.RMSE_vol_points)
        assert len(error) == row.n
    for split in ["2026-04-30", "2026-08-31"]:
        boundary = pd.read_csv(OUT / "split_boundary_exclusions.csv", parse_dates=["date", "next_date"])
        assert boundary.date.eq(split).any()

    positions = pd.read_csv(OUT / "portfolio_positions.csv", parse_dates=["entry_date", "expiration", "election_date"])
    for year, group in positions.groupby("event_year"):
        assert group.contract_id.nunique() == 2 and set(group.option_type) == {"call", "put"}
        assert group.strike.nunique() == 1 and group.expiration.nunique() == 1
        assert group.expiration.gt(group.election_date).all()
        assert np.isclose((group.entry_price*group.quantity*100).sum()+group.cash_usd.iloc[0],10000)
        if year in [2022, 2024]:
            # Check the chosen expiry/strike against the wider original file, not the delta-filtered input.
            wide = pd.read_csv(ROOT / f"SPY Options Data/spy_options_near_money_{year}.csv", parse_dates=["date", "expiration"])
            entry = group.entry_date.iloc[0]
            wide = wide[(wide.date == entry) & wide.days_to_expiration.between(25,35)
                        & (wide.expiration > group.election_date.iloc[0]) & wide.bid.gt(0) & wide.ask.ge(wide.bid)]
            common = wide.groupby(["expiration","strike"]).filter(lambda g: set(g.type) == {"call","put"})
            chosen_dte = (group.expiration.iloc[0] - entry).days
            assert abs(chosen_dte-30) == min(abs(common.days_to_expiration-30))
            same_expiry = common[common.expiration == group.expiration.iloc[0]]
            spot = group.spy_price.iloc[0]
            assert np.isclose(abs(group.strike.iloc[0]-spot), abs(same_expiry.strike-spot).min())
    values = pd.read_csv(OUT / "conditional_portfolio_valuations.csv", parse_dates=["forecast_date","valuation_date"])
    assert len(values) == findings["portfolio_valuation_n"] * 8
    assert (values.valuation_date == values.forecast_date.map(successor)).all()
    assert values.groupby("forecast_date").actual_next_spot.nunique().eq(1).all()
    assert not findings["observed_2026_price_gate"]

    report = PdfReader(ROOT / "output/pdf/Election_Options_Report.pdf")
    reference_page = next(i for i,p in enumerate(report.pages) if "\nReferences\n" in p.extract_text())
    assert reference_page <= 10, "Course limit: at most ten body pages, excluding references."
    assert all(len(p.extract_text().strip()) > 100 for p in report.pages)
    report_text = "\n".join(p.extract_text() for p in report.pages)
    for number in [findings["ridge_market_MAE_vol_points"],findings["ridge_polymarket_MAE_vol_points"]]:
        assert f"{number:.4f}" in report_text
    slide_pdf = PdfReader(ROOT / "output/pdf/Election_Options_Slides.pdf")
    assert len(slide_pdf.pages) == 10
    content = json.loads((OUT / "presentation_content.json").read_text())
    assert sum(s["seconds"] for s in content) == 540

    presentation = ROOT / "output/presentation/Election_Options_Slides.pptx"
    ns = {"a":"http://schemas.openxmlformats.org/drawingml/2006/main",
          "p":"http://schemas.openxmlformats.org/presentationml/2006/main"}
    with ZipFile(presentation) as z:
        slide_parts = [n for n in z.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        note_parts = [n for n in z.namelist() if n.startswith("ppt/notesSlides/notesSlide") and n.endswith(".xml")]
        assert len(slide_parts) == 10 and len(note_parts) == 10
        native_tables = sum(len(ET.fromstring(z.read(n)).findall(".//a:tbl", ns)) for n in slide_parts)
        assert native_tables == 5
        for n in note_parts:
            text = " ".join(t.text or "" for t in ET.fromstring(z.read(n)).findall(".//a:t",ns))
            assert "Notes" in text and "Sources" in text
    summary = {"notebook_code_cells_executed":len(code), "primary_test_dates":len(predictions),
               "metrics_recomputed":True, "calendar_and_split_checks":True,
               "budget_and_wider_source_selection_checks":True,
               "report_body_pages":reference_page,"report_reference_pages":len(report.pages)-reference_page,
               "presentation_slides":10,"native_tables":native_tables,"speaking_seconds":540,
               "native_PowerPoint_execution_verified":False,"passed":True}
    (OUT / "independent_checks.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))


if __name__ == "__main__":
    main()
