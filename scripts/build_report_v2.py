"""Generate a separate report from preserved primary and exploratory v2 results."""
from pathlib import Path
from textwrap import dedent
from html import escape
import importlib.util, json
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, Image
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('base_report', ROOT / 'scripts/build_project_outputs.py')
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
r = pd.read_csv(ROOT/'project_work/results_v2/state_extension_test_results.csv').set_index('model')
u = json.loads((ROOT/'project_work/results_v2/state_extension_uncertainty.json').read_text())
timing = pd.read_csv(ROOT/'project_work/results_v2/state_extension_timing_results.csv').set_index(['period','model'])
date_details = pd.read_csv(ROOT/'project_work/results_v2/state_extension_timing_date_details.csv')
rows = [('Persistence','Persistence'), ('Ridge: market','Ridge | market'), ('Ridge: market + congressional','Ridge | congress'), ('Ridge: market + congressional + state','Ridge | congress_plus_states')]
extra = f'''The exploratory state extension asks whether competitive Senate prices add information beyond congressional-control prices. Five races per election were supplied retrospectively, and the 2026 test had already been reviewed; this is not a new independent test. For each session, the model adds the mean Democratic YES price and the mean absolute change across races from the prior actual NYSE session. At least two valid races are required for each measure. Changes are calculated before filtering, with no forward fill. The extension excludes 2022 state markets.

The matched sample has 268 training, 83 validation and 37 test observations, versus 328 training observations in the original primary analysis. We refit and tune market-only, market plus congressional, and market plus congressional plus state models on the same dates; persistence predicts zero change. Preprocessing is fitted on training data, settings are selected on validation MAE, and each pipeline is refitted on training plus validation for the previously viewed test. Thus the comparison evaluates separately tuned pipelines rather than a causal effect of state prices.

State-extended Ridge MAE is {r.loc['Ridge | congress_plus_states','MAE_vol_points']:.4f} volatility points, compared with {r.loc['Ridge | congress','MAE_vol_points']:.4f} for congressional Ridge: a {100*(r.loc['Ridge | congress_plus_states','MAE_vol_points']/r.loc['Ridge | congress','MAE_vol_points']-1):.2f}% increase relative to congressional MAE. It is {100*(1-r.loc['Ridge | congress_plus_states','MAE_vol_points']/r.loc['Persistence','MAE_vol_points']):.2f}% lower than persistence. Lasso improves slightly with state features, while boosted-tree MAE increases; both remain worse than persistence. The paired five-session block interval for state-minus-congressional Ridge MAE is [{u['lower']:.4f}, {u['upper']:.4f}] volatility points. This descriptive interval, based on a short dependent test series, is not evidence across independent elections; spanning zero does not prove no effect.

The state files provide five races in each year. The notebook verifies matching detailed and compact prices and at-or-before-noon observation times: the maximum reported observation ages are 59 seconds in 2024 and 3,487 seconds in 2026. Party labels and YES tokens were checked in the prior audit, but full resolution rules, underlying trade freshness, historical race-selection ratings and rights remain unverified. API observation timing is not proof of trade freshness. The date-level differences are uneven: the largest absolute paired error difference occurs on October 26, 2026, when the state model has 0.0562 higher absolute error. This is descriptive test inspection, not a basis for retuning. Ridge coefficients are conditional, regularized associations rather than causal effects or reliable rankings. The checked-in IV history matches the recorded manifest hash after CRLF line-ending conversion; overlapping original rows also reconcile. A fresh-kernel Python 3.12 run with all direct pinned dependency versions reproduced earlier results to floating-point precision. These checks do not independently verify vendor accuracy or publication times.'''
timing_text = f'''Our secondary question is: How does forecast performance change as Election Day approaches, and are the overall results driven by a few particular days? For forecast dates 31-63 calendar days before the November 3 election (September 1-October 2; 16 eligible forecasts), congressional and state Ridge MAE were {timing.loc[('31-63 days','Ridge | congress'),'MAE_vol_points']:.4f} and {timing.loc[('31-63 days','Ridge | congress_plus_states'),'MAE_vol_points']:.4f}. Within 1-30 days (October 5-November 2; 21 eligible forecasts), the respective MAEs were {timing.loc[('1-30 days','Ridge | congress'),'MAE_vol_points']:.4f} and {timing.loc[('1-30 days','Ridge | congress_plus_states'),'MAE_vol_points']:.4f}. Both models had lower average errors in the later group, while state features slightly increased MAE in both groups. The groups differ in market conditions and size, so this does not establish that proximity improved forecasts.

The largest absolute paired difference was October 26, when state Ridge's absolute error exceeded congressional Ridge by {date_details.loc[date_details.date.eq('2026-10-26'),'state_minus_congress_absolute_error'].iloc[0]:.4f} volatility points, contributing {date_details.loc[date_details.date.eq('2026-10-26'),'state_minus_congress_contribution_to_total_mae'].iloc[0]:.4f} points to the 37-day average. Other large daily differences favor the state model, partly offsetting this contribution. The 30-day cutoff and influential-date review were chosen after seeing the test; the small, dependent groups cover one election cycle. They are descriptive, do not establish causality, and cannot support retuning or model selection on the same test.'''
sections=[]
for heading, text in base.REPORT_SECTIONS:
    text=dedent(text).strip()
    if heading == 'Question and decision': text += '\n\nAn exploratory extension asks whether state Senate prices add information beyond broad congressional-control prices.'
    if heading == 'Conditional theoretical portfolio application': text += '\n\nThe approved proposal contemplated election-outcome scenarios weighted by market prices; this illustration instead uses the observed next-day SPY price and does not estimate outcome-specific shocks. Instructor acceptance of the revised scope remains unconfirmed.'
    if heading == 'Interpretation, limits, and reproducibility':
        text=text.split('\n\nOpenAI Codex assisted')[0] + '\n\nOpenAI Codex assisted with analysis and drafting; the team must independently review the work and complete its dated prompt log.'
        text=text.replace('Final_Project.ipynb contains', 'Final_Project_v2.ipynb contains').replace('It runs\ntop to bottom with local frozen inputs and a fixed seed.', 'It was executed with local inputs, a fixed seed, Python 3.12.14 and the pinned direct dependencies. Its IV input matches the recorded manifest hash after line-ending conversion.')
    sections.append((heading,text))
    if heading == 'Forecast findings': sections.append(('Exploratory state Senate comparison',extra)); sections.append(('Forecast timing and influential dates',timing_text))
refs=base.REFERENCES+[('Polymarket state Senate markets','Local state-market files, metadata, timestamps, and coverage audit; contract rules and sharing rights remain to be independently verified.','https://docs.polymarket.com/api-reference/markets/get-prices-history')]
md='# Election expectations and SPY options risk - v2\n\nDraft for team review.\n\n'
for h,t in sections:
    md+=f'## {h}\n\n{t}\n\n'
    if h=='Forecast findings':
        md += base.md_table(base.TEST[['model', 'MAE_vol_points', 'RMSE_vol_points', 'n']]) + '\n\n'
    if h=='Exploratory state Senate comparison':
        md+='| Matched-sample model | MAE | RMSE | n |\n|---|---:|---:|---:|\n'
        for label,key in rows: md+=f"| {label} | {r.loc[key,'MAE_vol_points']:.4f} | {r.loc[key,'RMSE_vol_points']:.4f} | {int(r.loc[key,'n'])} |\n"
        md+='\n'
md+='## References\n\n'+'\n\n'.join(f'{a}. {b}'+(f' [Source]({url}).' if url else '') for a,b,url in refs)+'\n'
(ROOT/'project_work/report_outline_v2.md').write_text(md,encoding='utf-8')
body=ParagraphStyle('body',fontName='Helvetica',fontSize=12,leading=15,spaceAfter=7)
head=ParagraphStyle('head',fontName='Helvetica-Bold',fontSize=14,leading=17,spaceBefore=8,spaceAfter=7,keepWithNext=True,textColor=colors.HexColor('#183B56'))
title=ParagraphStyle('title',fontName='Helvetica-Bold',fontSize=18,leading=22,spaceAfter=12,textColor=colors.HexColor('#183B56'))
small=ParagraphStyle('cell',fontName='Helvetica',fontSize=12,leading=14)
caption=ParagraphStyle('caption',fontName='Helvetica',fontSize=10.5,leading=13,spaceBefore=4,spaceAfter=10,textColor=colors.HexColor('#425466'))
def figure(name, width, height, text):
    return KeepTogether([Image(str(ROOT/'project_work/results_v2/figures'/name),width=width,height=height),Paragraph(escape(text),caption)])
story=[Paragraph('Election expectations and SPY options risk - v2',title),Paragraph('Draft for team review',body)]
for h,t in sections:
    paragraphs = t.split('\n\n')
    story.append(KeepTogether([Paragraph(escape(h),head), Paragraph(escape(' '.join(paragraphs[0].split())),body)]))
    for para in paragraphs[1:]: story.append(KeepTogether([Paragraph(escape(' '.join(para.split())),body)]))
    if h=='Data and consequential cleaning choices':
        story.append(figure('data_overview.png',445,260,'Figure 1. SPY implied and historical volatility and raw congressional-control prices by election window. Source: v2 notebook, original primary data.'))
    if h=='Forecast findings':
        original_rows = [['Original forecast', 'MAE', 'RMSE', 'n']]
        for _, row in base.TEST.iterrows():
            original_rows.append([str(row['model']).replace(' | plus_polymarket',' + Polymarket').replace(' | market',' market'), f"{row['MAE_vol_points']:.4f}", f"{row['RMSE_vol_points']:.4f}", str(int(row['n']))])
        original_table = Table([[Paragraph(escape(v),small) for v in line] for line in original_rows], colWidths=[265,70,70,40], repeatRows=1)
        original_table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#EFF3F6')),('GRID',(0,0),(-1,-1),.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.append(KeepTogether([original_table,Paragraph('Table 1. Original forecast results on 37 test dates; models use 328 training rows. Source: original final_test_results.csv.',caption)]))
    if h=='Exploratory state Senate comparison':
        data=[['Matched-sample model','MAE','RMSE','n']]+[[label,f"{r.loc[key,'MAE_vol_points']:.4f}",f"{r.loc[key,'RMSE_vol_points']:.4f}",str(int(r.loc[key,'n']))] for label,key in rows]
        table=Table([[Paragraph(escape(v),small) for v in line] for line in data],colWidths=[270,65,65,45],repeatRows=1)
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#EFF3F6')),('GRID',(0,0),(-1,-1),.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        story.append(KeepTogether([table,Paragraph('Table 2. Matched-sample extension; all models use 268 training rows and 37 test dates. MAE and RMSE are volatility points.',caption)]))
    if h=='Forecast timing and influential dates':
        story.append(figure('state_timing_and_influence.png',445,160,'Figure 2. MAE by forecast period and five largest paired daily error differences. Positive daily differences favor congressional Ridge. The 30-day split and selected dates are exploratory. Source: v2 notebook.'))
    if h=='Diagnostics and sensitivity':
        story.append(figure('forecast_diagnostics.png',445,283,'Figure 3. Original primary forecasts and cumulative squared-error gain relative to persistence. Higher cumulative gain indicates lower cumulative squared error. Connected observations can span excluded dates. Source: v2 notebook.'))
        sens=base.SENS[['exercise','model','MAE_vol_points','n']].copy()
        sens['exercise']=sens['exercise'].replace({'flag_0_only':'Strict flags','add_provisional_2022_training':'Add 2022'})
        sens['model']=sens['model'].map(base.nice_model)
        sv=[['Sensitivity','Ridge forecast','MAE','n']]+[[str(row.exercise),str(row.model),f'{row.MAE_vol_points:.4f}',str(row.n)] for row in sens.itertuples()]
        st=Table([[Paragraph(escape(str(v)),small) for v in row] for row in sv],colWidths=[100,215,85,45],repeatRows=1)
        st.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#EFF3F6')),('GRID',(0,0),(-1,-1),.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.append(KeepTogether([st,Paragraph('Table 3. Original-study sensitivities, not tests of state features. Source: sensitivity_results.csv.',caption)]))
    if h=='Fixed portfolio and observed history':
        positions=base.POSITIONS.groupby('event_year').first().reset_index()
        pv=[['Event','Entry','Strike','Expiry','Pairs','Cash']]+[[str(int(row.event_year)),str(row.entry_date),str(int(row.strike)),str(row.expiration),str(int(row.quantity)),f'${row.cash_usd:.0f}'] for row in positions.itertuples()]
        pt=Table([[Paragraph(escape(str(v)),small) for v in row] for row in pv],colWidths=[51,92,61,92,65,84],repeatRows=1)
        pt.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#EFF3F6')),('GRID',(0,0),(-1,-1),.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.append(KeepTogether([pt,Paragraph('Table 4. Fixed hypothetical positions selected before fitting. Source: portfolio_positions.csv.',caption)]))
        story.append(figure('fixed_portfolio_history.png',445,137,'Figure 4. Fixed-contract values: observed midpoints and IV30-based theory in 2022 and 2024, and theory plus only the entry trade in 2026. These are descriptive, not an independent 2026 price test. Source: v2 notebook.'))
    if h=='Conditional theoretical portfolio application':
        story.append(figure('conditional_portfolio.png',445,178,'Figure 5. Conditional theoretical portfolio valuation. All methods use the observed next-day SPY price; the reference is theoretical rather than an independently observed option quote. Source: v2 notebook.'))
story.extend([PageBreak(),Paragraph('References',head)])
for a,b,url in refs: story.append(Paragraph(escape(a+'. '+b+(' '+url if url else '')),body))
def footer(canvas,doc):
    canvas.setFont('Helvetica',9);canvas.drawRightString(540,35,str(doc.page))
path=ROOT/'output/pdf/Election_Options_Report_v2.pdf'
SimpleDocTemplate(str(path),leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=72).build(story,onFirstPage=footer,onLaterPages=footer)
print(path)
