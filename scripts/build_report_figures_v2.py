"""Build the paired-date state-market diagnostic from saved v2 predictions."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
d=pd.read_csv(ROOT/'project_work/results_v2/state_extension_test_predictions.csv',parse_dates=['date']).sort_values('date')
y=d['state_minus_congress_absolute_error']
fig,ax=plt.subplots(figsize=(10.2,3.2))
ax.bar(d['date'],y,width=1.1,color=['#b36b31' if x>0 else '#245c85' for x in y])
ax.axhline(0,color='#555555',linewidth=.8)
ax.set_ylabel('Difference in absolute error\n(volatility points)',fontsize=11)
ax.set_xlabel('Forecast date, 2026',fontsize=11)
ax.set_title('State-extended Ridge minus congressional Ridge',fontsize=12,weight='bold')
ax.grid(axis='y',alpha=.2); ax.tick_params(axis='both',labelsize=10)
ax.text(.01,.95,'Above zero: state model has higher error',transform=ax.transAxes,fontsize=10,va='top')
fig.autofmt_xdate(rotation=20);fig.tight_layout()
path=ROOT/'project_work/results_v2/figures/state_paired_errors.png';fig.savefig(path,dpi=200,bbox_inches='tight');plt.close(fig)
print(path)
