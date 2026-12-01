import pandas as pd, pyarrow.parquet as pq, glob
from pathlib import Path
p=Path('Polymarket Data'); events={}
for y in (2024,2026,2028):
 df=pd.read_csv(p/f'polymarket_{y}_daily_probabilities_noon.csv');df['date']=pd.to_datetime(df['date']).dt.date
 for _,r in df.iterrows():events[(y,r['date'])]=r.to_dict()
s=pq.read_table('spy_underlying_source.parquet').to_pandas();s['local']=pd.to_datetime(s.ts,utc=True).dt.tz_convert('America/New_York');s=s[(s.local.dt.hour==11)&(s.local.dt.minute==59)].copy();s['date']=s.local.dt.date;s=s.sort_values('local').drop_duplicates('date',keep='last');spot=dict(zip(s.date,s.close));del s
selected=[]
for file in glob.glob('spy_options_*_source.parquet'):
 print('Scanning',file,flush=True)
 for b in pq.ParquetFile(file).iter_batches(batch_size=250000):
  x=b.to_pandas();t=pd.to_datetime(x.ts,utc=True).dt.tz_convert('America/New_York'); mask=(t.dt.hour==11)&(t.dt.minute>=55)&(t.dt.minute<=59);x=x[mask].copy();t=t[mask]
  if x.empty:continue
  x['date']=t.dt.date;x=x[x.date.isin(spot)]
  if x.empty:continue
  x['dte']=(pd.to_datetime(x.expiry)-pd.to_datetime(x.date)).dt.days;x=x[x.dte.between(20,40)]
  if x.empty:continue
  x['spot']=x.date.map(spot);x=x[(x.strike-x.spot).abs()<=12]
  x=x[x.date.map(lambda d:any((y,d) in events for y in (2024,2026,2028)))]
  if not x.empty:selected.append(x)
if not selected:raise Exception('No data')
df=pd.concat(selected,ignore_index=True); df['distance']=(df.dte-30).abs(); df=df.sort_values(['date','distance','expiry']); exp=df.drop_duplicates('date')[['date','expiry']];df=df.merge(exp,on=['date','expiry']);df['dist_strike']=(df.strike-df.spot).abs();df=df.sort_values(['date','dist_strike','strike']);strikes=df[['date','strike']].drop_duplicates().groupby('date').head(3);df=df.merge(strikes,on=['date','strike']);df=df.sort_values('ts').drop_duplicates(['date','expiry','strike','right'],keep='last');df['bar_end_utc']=pd.to_datetime(df.ts,utc=True)+pd.Timedelta(minutes=1);df['age_seconds']=(pd.to_datetime(df.date.astype(str)+' 12:00:00').dt.tz_localize('America/New_York').dt.tz_convert('UTC')-df.bar_end_utc).dt.total_seconds();df['bid']=None;df['ask']=None;df['implied_volatility']=None
out=Path('SPY Options Data');out.mkdir(exist_ok=True);df.sort_values(['date','strike','right']).to_csv(out/'spy_noon_option_trade_bars.csv',index=False)
parts=[]
for y in (2024,2026,2028):
 a=pd.read_csv(p/f'polymarket_{y}_daily_probabilities_noon.csv');a['date']=pd.to_datetime(a.date).dt.date;b=df[df.date.map(lambda d:d.year in ([2024] if y==2024 else ([2025,2026] if y==2026 else [2026,2027,2028])))];joined=b.merge(a,on='date',how='inner');joined['event_year']=y;parts.append(joined)
pd.concat(parts,ignore_index=True).to_csv(out/'spy_options_polymarket_joined.csv',index=False)
print('Rows',len(df),'days',df.date.nunique(),'range',df.date.min(),df.date.max(),flush=True)
print('by year',df.groupby(df.date.map(lambda x:x.year)).date.nunique().to_dict(),flush=True)
