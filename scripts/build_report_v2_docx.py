"""Create an editable Word version of the current v2 report and its saved evidence."""
from pathlib import Path
import re
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT/'project_work'
RESULTS = WORK/'results_v2'
outline = (WORK/'report_outline_v2.md').read_text(encoding='utf-8')
chunks = re.split(r'(?m)^## ', outline)
sections = []
for chunk in chunks[1:]:
    heading, text = chunk.split('\n',1)
    sections.append((heading.strip(),text.strip()))

doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
styles=doc.styles
normal=styles['Normal']; normal.font.name='Arial';normal.font.size=Pt(12)
normal.paragraph_format.space_after=Pt(2);normal.paragraph_format.line_spacing=1.0
for name,size in [('Title',20),('Heading 1',15)]:
 st=styles[name];st.font.name='Arial';st.font.size=Pt(size);st.font.bold=True;st.font.color.rgb=RGBColor.from_string('000000' if name=='Title' else '183B56')
 st.paragraph_format.space_before=Pt(8);st.paragraph_format.space_after=Pt(5);st.paragraph_format.keep_with_next=True
caption=styles['Caption'];caption.font.name='Arial';caption.font.size=Pt(10);caption.font.color.rgb=RGBColor.from_string('425466');caption.paragraph_format.space_after=Pt(7)
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
footer.add_run('FIN 69000  |  Draft for team review  |  ')
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
doc.add_paragraph('Election expectations and SPY options risk',style='Title')
doc.add_paragraph('Version 2  |  Draft for team review')

def add_caption(text):doc.add_paragraph(text,style='Caption')
def add_fig(name,width,caption_text):
 p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
 p.add_run().add_picture(str(RESULTS/'figures'/name),width=Inches(width))
 add_caption(caption_text)
def add_table(headers, rows, caption_text):
 t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.style='Light Shading Accent 1';t.autofit=True
 for cell,val in zip(t.rows[0].cells,headers):cell.text=str(val)
 for values in rows:
  cells=t.add_row().cells
  for cell,val in zip(cells,values):cell.text=str(val)
 for row in t.rows:
  for cell in row.cells:
   for paragraph in cell.paragraphs:
    paragraph.paragraph_format.space_after=Pt(0)
    for run in paragraph.runs:run.font.name='Arial';run.font.size=Pt(10.5)
 add_caption(caption_text)
def blocks(text):
 text=re.sub(r'(?m)^\|.*(?:\n\|.*)*\n?', '', text)
 for raw in re.split(r'\n\s*\n',text):
  para=' '.join(raw.split())
  if para:yield re.sub(r'\[Source\]\((https?://[^)]+)\)',r'Source: \1',para)

for heading,text in sections:
 if heading=='References':doc.add_page_break()
 doc.add_heading(heading,level=1)
 for para in blocks(text):doc.add_paragraph(para)
 if heading=='Data and consequential cleaning choices':
  add_fig('data_overview.png',6.1,'Figure 1. SPY implied and historical volatility and raw congressional-control prices by election window. Source: v2 notebook, original primary data.')
 if heading=='Forecast findings':
  df=pd.read_csv(RESULTS/'final_test_results.csv')
  rows=[[str(r.model).replace(' | plus_polymarket',' + Polymarket').replace(' | market',' market'),f'{r.MAE_vol_points:.4f}',f'{r.RMSE_vol_points:.4f}',int(r.n)] for r in df.itertuples()]
  add_table(['Original forecast','MAE','RMSE','n'],rows,'Table 1. Original forecast results on 37 test dates; models use 328 training rows. Values are volatility points.')
 if heading=='Exploratory state Senate comparison':
  df=pd.read_csv(RESULTS/'state_extension_test_results.csv').set_index('model'); names=[('Persistence','Persistence'),('Ridge: market','Ridge | market'),('Ridge: market + congressional','Ridge | congress'),('Ridge: congressional + state','Ridge | congress_plus_states')]
  rows=[[label,f"{df.loc[key,'MAE_vol_points']:.4f}",f"{df.loc[key,'RMSE_vol_points']:.4f}",int(df.loc[key,'n'])] for label,key in names]
  add_table(['Matched-sample model','MAE','RMSE','n'],rows,'Table 2. Matched-sample extension; all models use 268 training rows and 37 test dates. Values are volatility points.')
 if heading=='Forecast timing and influential dates':
  add_fig('state_timing_and_influence.png',6.1,'Figure 2. MAE by forecast period and five largest paired daily error differences. Positive daily differences favor congressional Ridge. The 30-day split and selected dates are exploratory.')
 if heading=='Diagnostics and sensitivity':
  add_fig('forecast_diagnostics.png',5.75,'Figure 3. Original primary forecasts and cumulative squared-error gain relative to persistence. Higher cumulative gain indicates lower cumulative squared error. Connected observations can span excluded dates.')
  df=pd.read_csv(RESULTS/'sensitivity_results.csv');rows=[]
  for r in df.itertuples():rows.append([{'flag_0_only':'Strict flags','add_provisional_2022_training':'Add 2022'}.get(r.exercise,r.exercise),r.model.replace(' | plus_polymarket',' + Polymarket').replace(' | market',' market'),f'{r.MAE_vol_points:.4f}',int(r.n)])
  add_table(['Sensitivity','Ridge forecast','MAE','n'],rows,'Table 3. Original-study sensitivities, not tests of state features.')
 if heading=='Fixed portfolio and observed history':
  df=pd.read_csv(RESULTS/'portfolio_positions.csv').groupby('event_year').first().reset_index()
  rows=[[int(r.event_year),r.entry_date,int(r.strike),r.expiration,int(r.quantity),f'${r.cash_usd:.0f}'] for r in df.itertuples()]
  add_table(['Event','Entry','Strike','Expiry','Pairs','Cash'],rows,'Table 4. Fixed hypothetical positions selected before fitting.')
  add_fig('fixed_portfolio_history.png',6.1,'Figure 4. Fixed-contract values: observed midpoints and IV30-based theory in 2022 and 2024, and theory plus only the entry trade in 2026. These are descriptive, not an independent 2026 price test.')
 if heading=='Conditional theoretical portfolio application':
  add_fig('conditional_portfolio.png',6.1,'Figure 5. Conditional theoretical portfolio valuations use the observed next-day SPY price. The reference is theoretical, not an independently observed option quote.')
path=ROOT/'output/docx/Election_Options_Report_v2.docx';doc.save(path);print('Saved',path)
