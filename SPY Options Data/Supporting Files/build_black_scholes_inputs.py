"""Build a compact, mixed-source SPY contract dataset. Run from project root."""
from pathlib import Path
import pandas as pd

folder = Path('SPY Options Data')
underlying = pd.read_parquet('/tmp/election_spy_underlying.parquet')
underlying = underlying[['date', 'close']].rename(columns={'close': 'spy_price'})
parts = []
for year in (2022, 2024):
    d = pd.read_csv(folder / f'spy_options_near_money_{year}.csv')
    d = d[d.days_to_expiration.between(25, 35) & d.delta.abs().between(.4, .6)].copy()
    d = d.rename(columns={'type': 'option_type', 'implied_volatility': 'iv_annual_decimal', 'last': 'option_last_trade'})
    d = d.merge(underlying, on='date', how='left', validate='many_to_one')
    d['iv_method'] = 'provider_contract_iv'
    d['observation_basis'] = 'provider_end_of_day'
    parts.append(d)

d = pd.read_csv(folder / 'spy_options_noon_trades_2026_no_iv.csv')
d = d.rename(columns={'underlying':'symbol', 'expiry':'expiration', 'right':'option_type', 'dte':'days_to_expiration', 'spot':'spy_price', 'close':'option_last_trade'})
d['option_type'] = d.option_type.map({'C':'call', 'P':'put'})
d['contract_id'] = ('SPY' + pd.to_datetime(d.expiration).dt.strftime('%y%m%d')
                    + d.option_type.map({'call':'C', 'put':'P'})
                    + (d.strike * 1000).round().astype(int).astype(str).str.zfill(8))
iv = pd.read_csv(folder / 'spy_option_estimated_iv_noon.csv')
iv = iv.rename(columns={'expiry':'expiration', 'right':'option_type'})
iv['option_type'] = iv.option_type.map({'C':'call', 'P':'put'})
keys = ['date','expiration','strike','option_type']
d = d.merge(iv[keys+['estimated_trade_iv_pct','iv_status']], on=keys, how='left', validate='one_to_one')
d['iv_annual_decimal'] = d.estimated_trade_iv_pct / 100
d['iv_method'] = d.iv_status.map({'estimated':'estimated_from_trade_european_bs_zero_dividend'}).fillna('unavailable')
d['observation_basis'] = 'noon_trade_bar'
parts.append(d)

data = pd.concat(parts, ignore_index=True)
rates = pd.read_csv('/tmp/election_dgs1mo.csv', parse_dates=['observation_date'])
rates['DGS1MO'] = pd.to_numeric(rates.DGS1MO, errors='coerce')
rates = rates.dropna(subset=['DGS1MO']).sort_values('observation_date')
data['date'] = pd.to_datetime(data.date)
data = pd.merge_asof(data.sort_values('date'), rates, left_on='date', right_on='observation_date', direction='backward', allow_exact_matches=False)
data['rate_annual_decimal'] = data.DGS1MO / 100
data = data.rename(columns={'observation_date':'rate_observation_date'})
data['time_to_expiry_years_approx'] = data.days_to_expiration / 365
cols = ['date','symbol','contract_id','option_type','expiration','strike','days_to_expiration','time_to_expiry_years_approx','spy_price','option_last_trade','bid','ask','bid_ask_midpoint','iv_annual_decimal','iv_method','delta','volume','rate_annual_decimal','rate_observation_date','observation_basis']
data = data.reindex(columns=cols).sort_values(['date','expiration','option_type','strike'])
data.to_csv(folder / 'spy_black_scholes_contract_inputs_2022_2024_2026.csv', index=False, date_format='%Y-%m-%d')
print(data.groupby([data.date.dt.year,'iv_method'], dropna=False).size())
print('missing spot:', data.spy_price.isna().sum(), 'missing rate:', data.rate_annual_decimal.isna().sum())
