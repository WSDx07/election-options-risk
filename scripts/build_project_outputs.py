"""Build the report, local slide PDF, and supporting prose from executed results."""
from pathlib import Path
from textwrap import dedent
import json
from html import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.utils import ImageReader
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "project_work"
RESULTS = WORK / "results"
PDF = ROOT / "output" / "pdf"
PDF.mkdir(parents=True, exist_ok=True)
F = json.loads((RESULTS / "findings.json").read_text())
TEST = pd.read_csv(RESULTS / "final_test_results.csv")
VALIDATION = pd.read_csv(RESULTS / "validation_results.csv")
SENS = pd.read_csv(RESULTS / "sensitivity_results.csv")
PORT = pd.read_csv(RESULTS / "conditional_portfolio_summary.csv")
SPLITS = pd.read_csv(RESULTS / "split_counts.csv")
SETTINGS = json.loads((RESULTS / "selected_model_settings.json").read_text())
COVERAGE = pd.read_csv(RESULTS / "final_coverage.csv")
POSITIONS = pd.read_csv(RESULTS / "portfolio_positions.csv")

BLUE = colors.HexColor("#183B56")
ORANGE = colors.HexColor("#B36B31")
GRAY = colors.HexColor("#425466")
PALE = colors.HexColor("#EFF3F6")


def nice_model(name):
    return name.replace(" | plus_polymarket", " + Polymarket").replace(" | market", " market controls")


def usd(value):
    return ("-" if value < 0 else "") + f"${abs(value):,.2f}"


def md_table(frame, precision=4):
    return frame.to_markdown(index=False, floatfmt=f".{precision}f")


REPORT_SECTIONS = [
    ("Question and decision", f"""
Do Polymarket congressional-control prices improve forecasts of the next trading day's SPY
30-day at-the-money implied-volatility change? The practical decision is whether these features
add enough information to improve a small volatility forecasting model and meaningfully change
the theoretical value of fixed option positions.

The prespecified primary Ridge model with Polymarket has final-test MAE of
{F['ridge_polymarket_MAE_vol_points']:.4f} volatility percentage points, versus
{F['ridge_market_MAE_vol_points']:.4f} for the same model with market controls. This is a 5.51%
reduction relative to market-control Ridge. Persistence MAE is {F['persistence_MAE_vol_points']:.4f},
so the Polymarket model improves on this simpler benchmark by only 0.25%. The evidence for
incremental forecasting usefulness is weak on this short within-2026 test.

Goodell and Vähämaa's supplied 2012 manuscript motivates a connection between election
expectations and implied volatility. Their contemporaneous eventual-winner variables are not
real-time predictors. We instead use information dated before a subsequent IV target and compare
out-of-sample errors. The proposal's separate claim about 90% prediction accuracy is unverified
and plays no role in the empirical analysis.
"""),
    ("Data and consequential cleaning choices", """
SpyForecast supplies daily IV30 and HV20, both in decimal units. The frozen 2021-2026 extension
uses the same source and methodology, reconciles to all 642 original overlapping rows, and
provides lookback history and comparable 2022 IV. The primary targets end November 3, before
the provider's November 13, 2026 method change. Attribution: SpyForecast, spyforecast.com,
CC BY-NC-SA 4.0. Historical publication timestamps and revisions remain unverified.

Polymarket's 2024 congressional prices sum over presidential outcomes, while its 2026 event
concerns Congress directly. Raw outcome totals including Other range from 97.05% to 107.75%
in 2024 and from 95.70% to 103.40% in 2026. We preserve raw prices rather than force a probability
normalization. Detailed API timestamps are no later than noon and within the specified one-hour
cutoff, but API observation age does not verify underlying trade or quote freshness.

The provisional 2022 series uses individual trades, an undocumented source timezone, and an
inferred Republican-control residual. It appears in an explicitly separate training sensitivity.
Calling it daily data does not verify intraday availability. Only five 2028 dates overlap provider
history, so 2028 is excluded from modeling.

Lags and targets use an independent NYSE session calendar. We exclude flags 1-4 and retain
flags 0 and 5; a stricter sensitivity uses flag 0 throughout each required lookback. The missing
September 23 capture invalidates the preceding forecast target and subsequent IV lookbacks.
We never skip that date and call a later observation the next day. No missing IV or election price
is filled. The exported exclusion files list every excluded date and all applicable reasons.
"""),
    ("Timing and evaluation design", """
Forecasts are defined after current-day end-of-day provider data become available, using
Polymarket observations from that day's earlier noon cutoff. Exact publication times are not
supplied. We make no exactly-4-p.m. forecast or executable-price claim. The target is
100 times next-session IV30 minus current IV30, in volatility percentage points. Adding a
predicted change divided by 100 to current IV gives the predicted next-session IV level.

Market controls include current IV, one- and five-session IV changes, one- and five-session
SPY log returns, and provider HV20. Days until Election Day enters both versions so the
incremental comparison isolates Polymarket prices from the publicly known election calendar.
Polymarket adds Democratic, Republican and divided-control price levels and one-session
changes in the Democratic and Republican prices. All paired versions use the same eligible dates.

We fix split boundaries and small tuning grids before fitting. Ridge penalties are 0.1, 1, 10,
100 and 1000. Lasso penalties are 0.001, 0.01, 0.1 and 1. Shallow boosted trees use three fixed
combinations of depth, learning rate and estimator count, with minimum leaf size 20. Scaling
uses fitting data only. Validation MAE selects settings, after which each version is refitted
on training plus validation and frozen throughout final testing. No final-test ranking changes
the primary Ridge comparison. The design is retrospective rather than a prospective preregistration.

The final test concerns later dates within the 2026 election cycle: training already includes
earlier 2026 observations. It does not establish transfer to an unseen election. Forecasts with
targets crossing split boundaries are purged. Primary evaluation uses MAE, secondary evaluation
uses RMSE, and persistence-relative squared error supplies an additional benchmark diagnostic.
"""),
    ("Forecast findings", f"""
Across {F['primary_test_n']} forecasts dated September 1-November 2, with targets through
November 3, Polymarket Ridge lowers MAE by {abs(F['ridge_MAE_difference_vol_points']):.4f} vol
points relative to market-control Ridge. The 5.51% relative reduction should be read alongside
the 0.25% reduction relative to persistence. RMSE also improves modestly against market-control
Ridge. All prespecified versions are reported below, including losses.

Lasso produces identical forecasts with and without the added features at its validation-selected
penalty. Boosted trees show only a small paired MAE difference and both lose to persistence.
The mixed secondary results limit a broad claim that Polymarket consistently helps ML models.

A descriptive moving-block resampling exercise uses five consecutive actual-session error
differences and 2,000 seeded draws. The 95% percentile interval for Polymarket-minus-market
Ridge MAE is [{F['block_interval']['descriptive_block_interval_low']:.4f},
{F['block_interval']['descriptive_block_interval_high']:.4f}] vol points and includes zero.
This short-series interval is a dependence-aware diagnostic, not evidence across independent elections.
"""),
    ("Diagnostics and sensitivity", f"""
The cumulative squared-error graph shows when the primary models gain or lose against
persistence. Individual-date errors remain available in primary_date_errors.csv so average
performance can be traced to particular observations. These final-test diagnostics do not
trigger model retuning.

The flag-0 sensitivity requires normal current and target captures and all six IV observations
used for the five-session lookback. Both Ridge versions use identical eligible dates in that
exercise. The 2022 sensitivity adds {F['provisional_2022_rows']} provisional daily rows to
development training, uses the original selected penalties and evaluates the unchanged 37-date
primary test. It is a test of sensitivity to training composition, not validation of 2022 timing.
"""),
    ("Fixed portfolio and observed history", """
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
"""),
    ("Conditional theoretical portfolio application", f"""
Black-Scholes uses a 1.5% continuous dividend-yield assumption, a strictly prior DGS1MO
observation as a one-month rate proxy, and calendar days/365 for remaining maturity. Entry
rates reconcile to the original contract inputs. Cash earns zero. Costs are zero because this
is a valuation illustration, not a trading backtest. European Black-Scholes approximates
American SPY options and omits early exercise and precise settlement conventions.

On {F['portfolio_valuation_n']} held-out forecast dates from October 6-November 2, every method
uses the same actual next-day SPY chain spot. The comparison is conditional on that observed
price, so it is not a complete advance portfolio forecast. A single IV30 forecast is mapped
to both aging fixed contracts, ignoring term structure, skew and changing moneyness.

Relative to market-control Ridge, Polymarket Ridge changes the mean theoretical portfolio
value by {usd(F['portfolio_mean_polymarket_minus_market_usd'])}, or
{100*F['portfolio_mean_polymarket_minus_market_usd']/10000:.3f}% of the starting budget.
Its MAE against a valuation using realized next-day IV30 changes by
{usd(F['portfolio_theoretical_reference_MAE_difference_usd'])}. This reference is theoretical,
not an independently observed option price. A higher value is not evidence of higher accuracy.
Forecast IV is bounded at 0.01%-500% solely for pricing, with {F['forecast_IV_bound_hits']} bound hits.

Dividend assumptions of 0%, 1.5% and 3% and contract-IV offsets of -3, 0 and +3 vol points
show sensitivity to pricing assumptions. No election-outcome conditional shock is estimated
and no raw Polymarket price is presented as a validated scenario weight.

The chosen long straddle is not a short assignment exposure. In a separate mechanics example,
four short 781-strike calls require delivery of 400 shares and receive $312,400 if assigned.
Four short puts require purchase of 400 shares and payment of $312,400. These are gross
obligations, before premiums or hedges; the $10,000 illustration is not funding for them.
"""),
    ("Interpretation, limits, and reproducibility", """
Polymarket improves the prespecified Ridge comparison on this short sample, but the resulting
forecast barely improves on persistence. The uncertainty interval and mixed secondary-model
results support a restrained conclusion: election prices may be worth further study, while
this evidence does not establish a dependable forecasting advantage.

Daily observations are related and the primary data cover only two elections. The test is
within the 2026 cycle. Presidential/congressional market definitions differ, API prices may
be stale at the underlying-trade level, and exact provider publication times and revisions
remain unverified. The provisional 2022 series does not repair those limits. Conditional
portfolio differences combine the chosen IV proxy and pricing assumptions; missing comparable
2026 quotes prevent an independently observed option-price accuracy claim. Causation and
trading profitability have not been established.

Final_Project.ipynb contains the code, results, figures and final AI/source disclosure. It runs
top to bottom with local frozen inputs and a fixed seed. Source URLs, commits and hashes,
package versions, the fixed specification, exclusions, predictions and valuation tables are
saved alongside the project. Checks cover duplicate keys, calendar successors, lookbacks,
split purges, common model dates, fixed contract IDs, budget reconciliation, put-call parity,
a known Black-Scholes price and finite-difference vega. These checks do not audit vendor accuracy.

OpenAI Codex assisted with data inspection and source retrieval, implementation, execution,
interpretation and drafting. The team must independently review this work, confirm its full
roster, complete private peer evaluations and rehearse. Problem Set 1 was available as a
structural reference; Problem Sets 2 and 3 were not present. Submission and team verification
have not been performed by this workflow.
"""),
]

REFERENCES = [
    ("SpyForecast", "History of options positioning, data dictionary and CC BY-NC-SA 4.0 license. Attribution: SpyForecast, spyforecast.com. Frozen commit URLs and hashes are in project_source_manifest.json.", "https://github.com/spyforecast/History-of-options-positioning"),
    ("Polymarket", "Historical market prices and 2024/2026/2028 balance-of-power event metadata. Local notes document definitions, selection and observation ages.", "https://docs.polymarket.com/api-reference/markets/get-prices-history"),
    ("tanaerao", "Polymarket midterms trade dataset used by the provisional 2022 local construction. Timestamp timezone and underlying sharing rights remain unverified.", "https://github.com/tanaerao/polymarket-midterms"),
    ("anahatsingh-ui", "Historical end-of-day SPY option-chain preservation mirror. Mirror labels repository MIT; market-data provenance and rights not independently established.", "https://github.com/anahatsingh-ui/options-dataset-hist"),
    ("Syncster", "Historical market trade bars underlying the selected 2026 noon extract. Listed license: other. No bid/ask quotes in the local extract.", "https://huggingface.co/datasets/syncster-data/historical-market-data"),
    ("Board of Governors of the Federal Reserve System (US)", "DGS1MO, one-month constant-maturity Treasury yield, retrieved from FRED, Federal Reserve Bank of St. Louis. Percent units; prior observations serve as a rate proxy.", "https://fred.stlouisfed.org/series/DGS1MO"),
    ("Options Industry Council", "Options basics: standard contract mechanics, multiplier and exercise obligations. Black-Scholes reference linked in notebook.", "https://www.optionseducation.org/optionsoverview/options-basics"),
    ("pandas_market_calendars and scikit-learn", "Versioned NYSE calendar and implementations of Ridge, Lasso and gradient boosting. Exact package versions are recorded in reproducibility.json.", "https://pandas-market-calendars.readthedocs.io/en/latest/"),
    ("Goodell, J. W., and Vähämaa, S.", "U.S. Presidential Elections and Implied Volatility: The Role of Political Uncertainty. Supplied manuscript dated August 13, 2012. Used as motivation for association, not as evidence of forecasting performance.", None),
]


def write_supporting_prose():
    report_md = "# Election expectations and SPY options risk\n\nDraft for team review. FIN 69000, Fall 2026.\n\n"
    for heading, text in REPORT_SECTIONS:
        report_md += f"## {heading}\n\n{dedent(text).strip()}\n\n"
        if heading == "Forecast findings":
            report_md += md_table(TEST[["model", "MAE_vol_points", "RMSE_vol_points", "n"]]) + "\n\n"
    report_md += "## References\n\n" + "\n\n".join(
        f"{a.rstrip('.')}. {b}" + (f" [Source]({u})." if u else "") for a,b,u in REFERENCES)
    (WORK / "report_outline.md").write_text(report_md + "\n", encoding="utf-8")
    (WORK / "data_and_methods.md").write_text(dedent(f"""
        # Data and methods

        The executed specification is `results/analysis_specification.json`; its SHA256 is
        `{F['specification_sha256']}`. See notebook Parts A-D for the executable definitions.

        Primary data: 2024/2026 noon Polymarket prices and provider end-of-day SPY IV30.
        Expanded 2021-2026 provider history matches all 642 original overlapping rows. The
        comparable 2022 IV permits a separate training sensitivity, but its provisional election
        timestamps and Republican residual keep it outside the primary sample. No 2028 modeling.

        The target is next actual NYSE session IV change. The model cutoff is after current
        provider EOD data become available; exact publication time is unknown. Flags 1-4 are
        excluded, flag 5 retained; all lags and targets use the full calendar without filling gaps.
        Both feature sets include public election timing. Added variables are raw congressional
        prices and their one-session changes. Features and penalty grids are fixed in the specification.

        Training: {F['training_n']} rows through April 30, 2026. Validation: {F['validation_n']}
        rows from May through August. Final test: {F['primary_test_n']} rows from September 1,
        with targets through November 3. Boundary targets are purged. Fit preprocessing only on
        fitting data, choose settings using validation MAE, refit on train plus validation and
        freeze models through the final test. Ridge is primary; Lasso and shallow boosting are
        secondary. The final test is within the 2026 cycle.

        MAE and RMSE use volatility percentage points. Both paired versions use the same dates.
        Full exclusions, clean rows, selected settings, all validation and final results, predictions,
        strict-flag and provisional-2022 sensitivities are in `results/`. The final notebook cell
        records source attribution and unresolved timing, provenance and sharing-rights limits.
        Raw prices are not normalized. Future target values never enter feature construction.
    """).strip()+"\n", encoding="utf-8")
    portfolio_text = "# Portfolio application\n\n" + "\n\n".join(dedent(t).strip() for h,t in REPORT_SECTIONS if "portfolio" in h.lower())
    portfolio_text += "\n\nSee `results/portfolio_positions.csv`, `portfolio_coverage.csv`, `portfolio_entry_greeks.csv`, `conditional_portfolio_valuations.csv`, `pricing_assumption_sensitivity.csv`, and `assignment_mechanics.csv` for the reproducible tables.\n"
    (WORK / "portfolio_scenarios.md").write_text(portfolio_text,encoding="utf-8")
    (WORK / "disclosure.md").write_text(dedent("""
        # AI and sources disclosure

        The final cell of Final_Project.ipynb is the complete disclosure and source list.
        OpenAI Codex assisted with source inspection and retrieval, data processing, the fixed
        study specification, model and pricing code, execution checks, interpretation and drafting.
        Available reference: Example notebooks/ps1_key.ipynb. Problem Sets 2 and 3 were absent.

        Source attribution, frozen commit URLs and hashes are recorded in the notebook and
        SPY Options Data/Supporting Files/project_source_manifest.json. Provider data attribution:
        SpyForecast, spyforecast.com, CC BY-NC-SA 4.0. Other sources and unresolved provenance,
        timing and sharing-rights limits are listed in the notebook's final cell.

        Automated checks and fresh-kernel execution were performed. Team members must review
        the analysis independently, confirm the submission roster and report their actual AI use
        and verification. No student review, rehearsal, submission or private peer assessment
        has been invented or performed on the team's behalf.
    """).strip()+"\n",encoding="utf-8")
    (WORK / "execution_status.md").write_text(dedent(f"""
        # Project execution status

        Implemented and run: data audit, calendar alignment, exclusions, fixed specification,
        chronological splits, persistence, paired Ridge/Lasso/boosting, final-test diagnostics,
        flag-0 sensitivity, 2022 training sensitivity, fixed positions, recovered earlier-year
        histories, Black-Scholes values and Greeks, conditional 2026 valuations, pricing
        sensitivities, assignment example, final notebook disclosure, report and presentation drafts.

        Primary result: {F['primary_conclusion']} The Polymarket model improves on persistence
        by only 0.25%, and the descriptive block interval includes zero. The 2026 observed-price
        gate remains closed. No causal or trading-profit conclusion is supported.

        Human completion: confirm all team names, independently review the notebook and source
        terms, complete private peer evaluations, rehearse the 9-minute talk and oral questions,
        and submit through Brightspace. Report deadline: December 5, 2026, 11:59 p.m. EST.
        Slides deadline: December 7, 2026, 8:00 a.m. EST. Course details are from the root README.

        Reference limitation: only Problem Set 1 was available. Problem Sets 2 and 3 have not
        been claimed as reviewed. The presentation service could not initialize the editable
        Spaces artifact; local presentation files are the fallback.
    """).strip()+"\n",encoding="utf-8")


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="ReportBody",fontName="Helvetica",fontSize=12,leading=16,spaceAfter=10))
styles.add(ParagraphStyle(name="ReportTitle",fontName="Helvetica-Bold",fontSize=20,leading=24,spaceAfter=14,textColor=BLUE))
styles.add(ParagraphStyle(name="ReportHeading",fontName="Helvetica-Bold",fontSize=15,leading=19,spaceAfter=12,textColor=BLUE))
styles.add(ParagraphStyle(name="ReportCell",fontName="Helvetica",fontSize=12,leading=15))


def paragraph(text, style="ReportBody"):
    return Paragraph(escape(text).replace("\n"," "),styles[style])


def report_table(frame, widths):
    data=[[paragraph(str(c),"ReportCell") for c in frame.columns]]
    for row in frame.itertuples(index=False,name=None):
        data.append([paragraph(str(v),"ReportCell") for v in row])
    table=Table(data,colWidths=widths,repeatRows=1,hAlign="LEFT")
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),PALE),("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LINEBELOW",(0,0),(-1,0),.6,GRAY),("LINEBELOW",(0,-1),(-1,-1),.6,GRAY)]))
    return table


def section(story,index):
    heading,text=REPORT_SECTIONS[index]
    story.append(paragraph(heading,"ReportHeading"))
    for part in dedent(text).strip().split("\n\n"): story.append(paragraph(part))


def report_footer(c,doc):
    c.saveState();c.setFont("Helvetica",9);c.setFillColor(GRAY)
    c.drawString(72,42,"FIN 69000 - Draft for team review - December 1, 2026")
    c.drawRightString(540,42,str(doc.page));c.restoreState()


def build_report():
    path=PDF/"Election_Options_Report.pdf"
    doc=SimpleDocTemplate(str(path),pagesize=(612,792),leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=72,
                          title="Election expectations and SPY options risk",author="FIN 69000 project team; roster to confirm")
    story=[paragraph("Election expectations and SPY options risk","ReportTitle"),
           paragraph("FIN 69000 - Fall 2026. Draft for independent team review.")]
    section(story,0)
    story.append(PageBreak());section(story,1)
    c=COVERAGE[["event_year","trading_rows","eligible_rows","excluded_rows"]].copy()
    c.columns=["Event","Trading rows","Eligible","Excluded"]
    story.extend([report_table(c,[90,126,126,126]),Spacer(1,8),paragraph("2022 rows enter only the training sensitivity. All exclusions are available by date and reason.")])
    story.append(PageBreak());section(story,2)
    split=SPLITS[["split","n","first_forecast","last_target"]].copy()
    split.columns=["Split","n","First forecast","Last target"]
    story.append(report_table(split,[105,45,159,159]))
    story.append(PageBreak());section(story,3)
    result=TEST[["model","MAE_vol_points","RMSE_vol_points","n"]].copy()
    result["model"]=result.model.map(nice_model)
    for col in ["MAE_vol_points","RMSE_vol_points"]:result[col]=result[col].map(lambda v:f"{v:.4f}")
    result.columns=["Forecast","MAE (vol pts)","RMSE (vol pts)","n"]
    story.append(report_table(result,[225,100,100,43]))
    story.append(PageBreak());section(story,4)
    image=Image(str(RESULTS/"figures/forecast_diagnostics.png"),width=443,height=282)
    story.append(image)
    sens=SENS[["exercise","model","MAE_vol_points","n"]].copy()
    sens["exercise"]=sens.exercise.replace({"flag_0_only":"Flag 0 only","add_provisional_2022_training":"Add 2022 training"})
    sens["model"]=sens.model.map(nice_model);sens["MAE_vol_points"]=sens.MAE_vol_points.map(lambda v:f"{v:.4f}")
    sens.columns=["Sensitivity","Forecast","MAE (vol pts)","n"]
    story.extend([Spacer(1,8),report_table(sens,[120,205,100,43])])
    story.append(PageBreak());section(story,5)
    p=POSITIONS.groupby("event_year").first().reset_index()[["event_year","entry_date","strike","expiration","quantity","cash_usd"]]
    p.columns=["Event","Entry","Strike","Expiration","Pairs","Cash ($)"]
    story.append(report_table(p,[44,100,58,100,51,115]))
    story.append(PageBreak());section(story,6)
    ps=PORT.loc[~PORT.model.eq("Realized next IV30 theoretical reference"),["model","mean_value_usd","MAE_vs_realized_IV30_theory_usd"]].copy()
    ps["model"]=ps.model.map(nice_model)
    for c in ps.columns[1:]:ps[c]=ps[c].map(lambda v:f"{v:,.2f}")
    ps.columns=["Forecast","Mean theory value ($)","MAE vs theory ($)"]
    story.extend([PageBreak(),paragraph("Conditional valuation results","ReportHeading"),
                  paragraph("The twenty dates use identical fixed contracts and observed next-day stock prices. Errors below use the realized-IV30 theoretical reference, not observed option prices."),
                  report_table(ps,[225,120,123]),Spacer(1,12),
                  Image(str(RESULTS/"figures/conditional_portfolio.png"),width=468,height=187)])
    story.append(PageBreak());section(story,7)
    story.append(PageBreak());story.append(paragraph("References","ReportHeading"))
    for author,description,url in REFERENCES:
        link=f' <link href="{escape(url)}" color="#245C85">Source</link>.' if url else ""
        story.append(Paragraph(escape(author.rstrip(".")+". "+description)+link,styles["ReportBody"]))
    doc.build(story,onFirstPage=report_footer,onLaterPages=report_footer)
    print("Saved",path.relative_to(ROOT))


def make_slides():
    result_rows=[[nice_model(r.model),f"{r.MAE_vol_points:.4f}",f"{r.RMSE_vol_points:.4f}"] for r in TEST.itertuples()]
    portfolio_gap=F["portfolio_mean_polymarket_minus_market_usd"]
    slides=[
        {"title":"Election expectations and SPY options risk","subtitle":"Does Polymarket improve next-day implied-volatility forecasts?",
         "body":["FIN 69000 - Financial Machine Learning","December 1, 2026"],"seconds":20,
         "notes":"Introduce a forecast comparison and a portfolio valuation illustration. This is exploratory research. Confirm the complete team roster before submission.","source":"Final_Project.ipynb; team_project_plan.md"},
        {"title":"The gain over persistence is only 0.25%","subtitle":"Primary Ridge comparison on 37 later observations within the 2026 cycle",
         "table":{"columns":["Forecast","MAE (vol points)"],"rows":[["Market-control Ridge","0.7220"],["Ridge + Polymarket","0.6823"],["IV persistence","0.6840"]]},
         "body":["5.51% lower MAE than market-control Ridge","Short-series uncertainty interval includes zero"],"seconds":50,
         "notes":"The choice of benchmark changes the practical interpretation. A paired Ridge gain is visible, but a nearly free persistence forecast is almost as accurate. MAE is in volatility percentage points, not option-price dollars.","source":"SpyForecast; Polymarket; final_test_results.csv"},
        {"title":"Two election cycles drive the primary study","subtitle":"Calendar alignment and missingness reduce the available daily sample",
         "table":{"columns":["Event","Trading dates","Eligible rows","Role"],"rows":[["2024","135","133","Primary"],["2026","331","317","Primary"],["2022","62","18","Training sensitivity"]]},
         "body":["2022 has unverified timestamps and a residual price","2028 has only five overlapping dates"],"seconds":60,
         "notes":"The 2026 market begins in 2025. Training and testing days are related observations rather than independent elections. Raw outcome totals are preserved without normalization. Comparable 2022 IV is now available, but election-price quality remains provisional.","source":"SpyForecast; Polymarket; final_coverage.csv"},
        {"title":"Predict the next actual trading session","subtitle":"Forecast after provider EOD data become available, using earlier noon election prices",
         "table":{"columns":["Split","Forecast period","Rows"],"rows":[["Training","2024-Apr 2026","328"],["Validation","May-Aug 2026","83"],["Final test","Sep-Nov 2026","37"]]},
         "body":["Target: next-session IV30 minus current IV30","Purge split boundaries and unusable target sessions"],"seconds":60,
         "notes":"Exact publication times are unknown. September 22 must target September 23, whose IV is unusable, so the pair is dropped. Both feature sets include days until Election Day, preventing a simple calendar effect from being attributed to Polymarket.","source":"analysis_specification.json; split_counts.csv; NYSE calendar"},
        {"title":"Most added complexity loses to persistence","subtitle":"Every prespecified forecast remains visible, with identical final-test dates",
         "table":{"columns":["Forecast","MAE (vol pts)","RMSE (vol pts)"],"rows":result_rows},"seconds":65,
         "notes":"Ridge is the primary comparison. Validation chooses each version's penalty or tree setting, with training-only scaling. Models are refit on development data and frozen for testing. Lasso's two versions make identical forecasts. Do not select a new winner using this test table.","source":"final_test_results.csv; selected_model_settings.json"},
        {"title":"The sample leaves substantial uncertainty","subtitle":"Five-session descriptive block interval for paired Ridge MAE difference",
         "body":["Polymarket minus market MAE: -0.0398 vol points","95% interval: -0.0695 to +0.0182 vol points","Flag-0 and 2022-training checks preserve the paired direction","Daily observations do not establish cross-election reliability"],"seconds":60,
         "notes":"Negative differences favor Polymarket. The interval crosses zero. Blocks contain consecutive actual sessions, and do not jump across excluded dates. Two thousand seeded draws describe this short sequence, not a population of independent elections.","source":"paired_error_uncertainty.json; sensitivity_results.csv"},
        {"title":"Hold the selected option contracts fixed","subtitle":"A $10,000 long straddle entered 20 NYSE sessions before each election",
         "table":{"columns":["Event","Strike","Expiration","Pairs","Cash"],"rows":[["2022","358","Nov 9","4","$190"],["2024","573","Nov 8","4","$760"],["2026","781","Nov 6","4","$552"]]},
         "body":["Recovered 21 observed sessions in 2022 and 2024","2026 has only entry noon trades for the fixed IDs"],"seconds":65,
         "notes":"We select once at entry, with common strike and expiration and no daily reselection. Wider chains recover earlier-year fixed contracts that disappeared from filtered files. The 2026 quote gate stays closed, so it cannot support an observed-price forecast test.","source":"fixed_portfolio_positions.csv; portfolio_coverage.csv; chain mirror"},
        {"title":"Forecasts change conditional theoretical values","subtitle":"Twenty 2026 valuations use the same observed next-day SPY price for every method",
         "body":[f"Polymarket minus market mean value: {usd(portfolio_gap)}",f"MAE versus realized-IV30 theory changes by {usd(F['portfolio_theoretical_reference_MAE_difference_usd'])}",
                 "1.5% assumed dividend yield and prior Treasury rate proxy","Observed-price accuracy remains untested"],"seconds":70,
         "notes":"These differences are conditional on a realized next-day stock price, so they are not complete advance forecasts or trading profits. The error reference uses realized next-day provider IV30 in the same theoretical pricing model. A single constant-maturity IV is imperfect for aging fixed contracts.","source":"conditional_portfolio_summary.csv; FRED DGS1MO; Black-Scholes illustration"},
        {"title":"Pricing assumptions and assignment matter","subtitle":"European pricing approximates American SPY contracts",
         "body":["Vary dividends from 0% to 3% and contract IV by +/-3 vol points","Separate short-call example: deliver 400 shares, receive $312,400","Separate short-put example: buy 400 shares, pay $312,400","The chosen long straddle has no short-position assignment"],"seconds":50,
         "notes":"The assignment examples describe hypothetical short legs, not the actual long illustration. Cash obligations are gross of premiums and hedges. European pricing ignores early exercise, and the rate is not a matched zero-coupon curve. Assumption sensitivity can exceed small forecast-driven differences.","source":"pricing_assumption_sensitivity.csv; assignment_mechanics.csv; Options Industry Council"},
        {"title":"Further validation is needed before practical use","subtitle":"A small Ridge gain on one short test supports a cautious conclusion",
         "body":["Persistence nearly matches the Polymarket model","Test future elections and verify publication-time availability","Obtain comparable fixed-contract quotes for 2026","Keep conditional valuation separate from observed-price accuracy"],"seconds":40,
         "notes":"Close by answering the original decision: the current evidence supports further research, not a dependable trading advantage. AI assisted implementation and drafting. The team must independently check results, confirm names, complete private evaluations and rehearse.","source":"Final_Project.ipynb findings, limits, and final AI/source disclosure"},
    ]
    assert sum(s["seconds"] for s in slides)==540
    (RESULTS/"presentation_content.json").write_text(json.dumps(slides,indent=2)+"\n",encoding="utf-8")
    notes="# Nine minute presentation and oral preparation\n\n"
    elapsed=0
    for i,s in enumerate(slides,1):
        start=elapsed;elapsed+=s["seconds"]
        notes+=f"## Slide {i} {s['title']}\n\nTime: {start//60}:{start%60:02d}-{elapsed//60}:{elapsed%60:02d}.\n\n{s['notes']}\n\nSource: {s['source']}.\n\n"
    notes+="""## Oral questions to rehearse

- Why does persistence change the interpretation of the 5.51% Ridge improvement?
- Why is September 24 not the target for a September 22 forecast?
- What makes the test within-cycle rather than a new-election test?
- Why does 2022 enter only a separately labeled training sensitivity?
- What information is available at the forecast cutoff, and what publication-time evidence is missing?
- Why is realized next-day stock price allowed only for a conditional historical valuation illustration?
- Why does realized-IV30 theoretical error differ from observed option-price error?
- How could dividends, American exercise and volatility skew affect the dollar comparison?
- What does a residual election price assume, and why are raw prices not calibrated scenario weights?
- What changes if Polymarket fails to improve the benchmark on future data?

Team members must practice and answer in their own words. No rehearsal or peer evaluation has been performed by this script.
"""
    (WORK/"slides_outline.md").write_text(notes,encoding="utf-8")
    return slides


def draw_wrapped(c,text,x,y,width,size=20,color=GRAY,leading=None):
    leading=leading or size*1.35
    p=Paragraph(escape(text),ParagraphStyle("Slide",fontName="Helvetica",fontSize=size,leading=leading,textColor=color))
    _,height=p.wrap(width,1000);p.drawOn(c,x,y-height);return y-height


def build_slide_pdf(slides):
    path=PDF/"Election_Options_Slides.pdf"
    c=canvas.Canvas(str(path),pagesize=(960,540))
    c.setTitle("Election expectations and SPY options risk")
    for i,s in enumerate(slides):
        c.setFillColor(colors.white);c.rect(0,0,960,540,fill=1,stroke=0)
        if i==0:
            c.setFont("Helvetica-Bold",38);c.setFillColor(BLUE)
            c.drawString(54,352,"Election expectations")
            c.drawString(54,302,"and SPY options risk")
            draw_wrapped(c,s["subtitle"],56,245,840,23)
            c.setFont("Helvetica",18);c.setFillColor(GRAY)
            c.drawString(56,126,s["body"][0]);c.drawString(56,94,s["body"][1])
        else:
            c.setFont("Helvetica-Bold",28);c.setFillColor(BLUE)
            assert c.stringWidth(s["title"],"Helvetica-Bold",28)<=852
            c.drawString(54,479,s["title"])
            draw_wrapped(c,s["subtitle"],54,447,852,18)
            y=382
            if "table" in s:
                table=s["table"];cols=table["columns"];data=[cols]+table["rows"]
                widths=([475]+[(852-475)/(len(cols)-1)]*(len(cols)-1)) if len(cols)>2 and i==4 else [852/len(cols)]*len(cols)
                cellstyle=ParagraphStyle("SlideCell",fontName="Helvetica",fontSize=17,leading=21,textColor=GRAY)
                t=Table([[Paragraph(escape(str(v)),cellstyle) for v in row] for row in data],colWidths=widths)
                t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),PALE),("VALIGN",(0,0),(-1,-1),"TOP"),
                    ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
                    ("LINEBELOW",(0,0),(-1,0),.6,GRAY)]))
                _,height=t.wrap(852,400);t.drawOn(c,54,y-height);y-=height+30
            for text in s.get("body",[]):
                y=draw_wrapped(c,text,58,y,844,20)-18
            assert y>=52,(i,y)
            c.setFont("Helvetica",9);c.setFillColor(GRAY)
            c.drawString(54,24,"Source: "+s["source"])
            c.drawRightString(906,24,str(i+1))
        c.showPage()
    c.save();print("Saved",path.relative_to(ROOT))


if __name__=="__main__":
    write_supporting_prose()
    build_report()
    build_slide_pdf(make_slides())
