import bisect,csv,datetime as dt,json,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]; SUPPORT=ROOT/'Supporting Files'; UTC=dt.timezone.utc; NY=ZoneInfo('America/New_York')
YEARS={2024:{"start":"2024-04-04","end":"2024-11-05","states":{"arizona":("500614","500615"),"michigan":("255448","255449"),"nevada":("500105","500106"),"pennsylvania":("500108","500109"),"wisconsin":("500111","500112")}},2026:{"start":"2025-10-14","end":"2026-11-03","states":{"maine":("630772","630773"),"michigan":("630805","630806"),"north_carolina":("630883","630884"),"ohio":("631057","631058"),"texas":("630963","630964")}}}
def get(url,params):
 for i in range(5):
  try:
   r=requests.get(url,params=params,timeout=60);r.raise_for_status();return r.json()
  except (requests.RequestException,ValueError):
   if i==4:raise
   time.sleep(2**i)
def main():
 jobs=[];meta={};series={}
 for year,config in YEARS.items():
  for state,ids in config['states'].items():
   for party,mid in zip(('dem','rep'),ids):
    m=get('https://gamma-api.polymarket.com/markets/'+mid,{});outcomes=json.loads(m['outcomes']);tokens=json.loads(m['clobTokenIds'])
    if 'Yes' not in outcomes or ('democra' if party=='dem' else 'republican') not in m['question'].lower():raise ValueError((year,state,party,m['question'],outcomes))
    token=tokens[outcomes.index('Yes')];key=(year,state,party);series[key]=[];meta[str(year)+'_'+state+'_'+party]={'market_id':mid,'question':m['question'],'outcome':'Yes','token_id':token,'start_date':m.get('startDate')}
    a=dt.datetime.fromisoformat(config['start']).replace(tzinfo=UTC)-dt.timedelta(days=1);end=dt.datetime.fromisoformat(config['end']).replace(tzinfo=UTC)+dt.timedelta(days=2)
    while a<end:
     b=min(a+dt.timedelta(days=6),end);jobs.append((key,token,int(a.timestamp()),int(b.timestamp())));a=b
 def fetch(job):
  key,t,a,b=job;return key,get('https://clob.polymarket.com/prices-history',{'market':t,'startTs':a,'endTs':b,'fidelity':1})['history']
 with ThreadPoolExecutor(max_workers=6) as pool:
  for i,f in enumerate(as_completed([pool.submit(fetch,j) for j in jobs]),1):
   key,rows=f.result();series[key].extend((row['t'],row['p']) for row in rows)
   if i%100==0:print('Fetched',i,'of',len(jobs),flush=True)
 for key in series:series[key]=sorted(set(series[key]))
 for year,config in YEARS.items():
  first=dt.date.fromisoformat(config['start']);end=dt.date.fromisoformat(config['end']);rows=[]
  for day in (first+dt.timedelta(days=i) for i in range((end-first).days+1)):
   noon=dt.datetime.combine(day,dt.time(12),NY);ts=int(noon.timestamp());row={'date':str(day),'weekday':day.strftime('%A'),'noon_new_york':noon.isoformat()}
   for state in config['states']:
    for party in ('dem','rep'):
     s=series[(year,state,party)];i=bisect.bisect_right(s,(ts,float('inf')))-1;point=s[i] if i>=0 and ts-s[i][0]<=3600 else None
     row[state+'_'+party+'_pct']=round(point[1]*100,4) if point else '';row[state+'_'+party+'_observed_utc']=dt.datetime.fromtimestamp(point[0],UTC).isoformat() if point else '';row[state+'_'+party+'_age_seconds']=ts-point[0] if point else '' 
   rows.append(row)
  with (SUPPORT/f'polymarket_{year}_senate_states_noon_detailed.csv').open('w',encoding='utf-8',newline='') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
  fields=['date','weekday','noon_new_york']+[st+'_'+party+'_pct' for st in config['states'] for party in ('dem','rep')]
  with (ROOT/f'polymarket_{year}_senate_states_noon.csv').open('w',encoding='utf-8',newline='') as f:
   w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
  print(year,'days',len(rows),'; nonmissing', {st+'_'+party:sum(r[st+'_'+party+'_pct']!='' for r in rows) for st in config['states'] for party in ('dem','rep')},flush=True)
 meta['_retrieved_utc']=dt.datetime.now(UTC).isoformat();(SUPPORT/'senate_states_market_metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
if __name__=='__main__':main()
