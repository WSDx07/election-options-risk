"""Generate a separate report from preserved primary and exploratory v2 results."""
from pathlib import Path
from textwrap import dedent
from html import escape
import importlib.util, json
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('base_report', ROOT / 'scripts/build_project_outputs.py')
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
r = pd.read_csv(ROOT/'project_work/results_v2/state_extension_test_results.csv').set_index('model')
u = json.loads((ROOT/'project_work/results_v2/state_extension_uncertainty.json').read_text())
rows = [('Persistence','Persistence'), ('Ridge: market','Ridge | market'), ('Ridge: market + congressional','Ridge | congress'), ('Ridge: market + congressional + state','Ridge | congress_plus_states')]
extra = f'''The exploratory state extension asks whether competitive Senate prices add information beyond congressional-control prices. Five races per election were supplied retrospectively, and the 2026 test had already been reviewed; this is not a new independent test. For each session, the model adds the mean Democratic YES price and the mean absolute change across races from the prior actual NYSE session. At least two valid races are required for each measure. Changes are calculated before filtering, with no forward fill. The extension excludes 2022 state markets.

The matched sample has 268 training, 83 validation and 37 test observations, versus 328 training observations in the original primary analysis. We refit and tune market-only, market plus congressional, and market plus congressional plus state models on the same dates; persistence predicts zero change. Preprocessing is fitted on training data, settings are selected on validation MAE, and each pipeline is refitted on training plus validation for the previously viewed test. Thus the comparison evaluates separately tuned pipelines rather than a causal effect of state prices.

State-extended Ridge MAE is {r.loc['Ridge | congress_plus_states','MAE_vol_points']:.4f} volatility points, compared with {r.loc['Ridge | congress','MAE_vol_points']:.4f} for congressional Ridge: a {100*(r.loc['Ridge | congress_plus_states','MAE_vol_points']/r.loc['Ridge | congress','MAE_vol_points']-1):.2f}% increase relative to congressional MAE. It is {100*(1-r.loc['Ridge | congress_plus_states','MAE_vol_points']/r.loc['Persistence','MAE_vol_points']):.2f}% lower than persistence. Lasso improves slightly with state features, while boosted-tree MAE increases; both remain worse than persistence. The paired five-session block interval for state-minus-congressional Ridge MAE is [{u['lower']:.4f}, {u['upper']:.4f}] volatility points. This descriptive interval, based on a short dependent test series, is not evidence across independent elections; spanning zero does not prove no effect.

The state files provide five races in each year. The notebook verifies matching detailed and compact prices and at-or-before-noon observation times: the maximum reported observation ages are 59 seconds in 2024 and 3,487 seconds in 2026. Party labels and YES tokens were checked in the prior audit, but full resolution rules, underlying trade freshness, historical race-selection ratings and rights remain unverified. API observation timing is not proof of trade freshness. The date-level differences are uneven: the largest absolute paired error difference occurs on October 26, 2026, when the state model has 0.0562 higher absolute error. This is descriptive test inspection, not a basis for retuning. Ridge coefficients are conditional, regularized associations rather than causal effects or reliable rankings. The IV history's current SHA256 differs from the saved source manifest, although overlapping original rows reconcile; investigate provenance before submission. The v2 notebook ran in a fresh kernel using locally installed package versions that differ from the pinned requirements, so reproduce with the intended environment before submission.'''
sections=[]
for heading, text in base.REPORT_SECTIONS:
    text=dedent(text).strip()
    if heading == 'Question and decision': text += '\n\nAn exploratory extension asks whether state Senate prices add information beyond broad congressional-control prices.'
    if heading == 'Conditional theoretical portfolio application': text += '\n\nThe approved proposal contemplated election-outcome scenarios weighted by market prices; this illustration instead uses the observed next-day SPY price and does not estimate outcome-specific shocks. Instructor acceptance of the revised scope remains unconfirmed.'
    if heading == 'Interpretation, limits, and reproducibility':
        text=text.replace('Final_Project.ipynb contains', 'Final_Project_v2.ipynb contains').replace('It runs\ntop to bottom with local frozen inputs and a fixed seed.', 'It was executed with local inputs and a fixed seed; its IV input hash does not match the saved manifest and needs investigation.')
    sections.append((heading,text))
    if heading == 'Forecast findings': sections.append(('Exploratory state Senate comparison',extra))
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
story=[Paragraph('Election expectations and SPY options risk - v2',title),Paragraph('Draft for team review',body)]
for h,t in sections:
    story.append(Paragraph(escape(h),head))
    for para in t.split('\n\n'): story.append(KeepTogether([Paragraph(escape(' '.join(para.split())),body)]))
    if h=='Forecast findings':
        original_rows = [['Original forecast', 'MAE', 'RMSE', 'n']]
        for _, row in base.TEST.iterrows():
            original_rows.append([str(row['model']).replace(' | plus_polymarket',' + Polymarket').replace(' | market',' market'), f"{row['MAE_vol_points']:.4f}", f"{row['RMSE_vol_points']:.4f}", str(int(row['n']))])
        original_table = Table([[Paragraph(escape(v),small) for v in line] for line in original_rows], colWidths=[265,70,70,40], repeatRows=1)
        original_table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#EFF3F6')),('GRID',(0,0),(-1,-1),.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.append(KeepTogether([original_table,Spacer(1,8)]))
    if h=='Exploratory state Senate comparison':
        data=[['Matched-sample model','MAE','RMSE','n']]+[[label,f"{r.loc[key,'MAE_vol_points']:.4f}",f"{r.loc[key,'RMSE_vol_points']:.4f}",str(int(r.loc[key,'n']))] for label,key in rows]
        table=Table([[Paragraph(escape(v),small) for v in line] for line in data],colWidths=[270,65,65,45],repeatRows=1)
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#EFF3F6')),('GRID',(0,0),(-1,-1),.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        story.append(KeepTogether([table,Spacer(1,8)]))
story.extend([PageBreak(),Paragraph('References',head)])
for a,b,url in refs: story.append(Paragraph(escape(a+'. '+b+(' '+url if url else '')),body))
def footer(canvas,doc):
    canvas.setFont('Helvetica',9);canvas.drawRightString(540,35,str(doc.page))
path=ROOT/'output/pdf/Election_Options_Report_v2.pdf'
SimpleDocTemplate(str(path),leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=60).build(story,onFirstPage=footer,onLaterPages=footer)
print(path)
