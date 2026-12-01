# Polymarket balance of power: noon data

Source: https://gamma-api.polymarket.com/events?slug=balance-of-power-2026-midterms and https://docs.polymarket.com/api-reference/markets/get-prices-history. The script requests the historical YES-token series with fidelity=1 minute in six-day blocks. API history values are prices; the API documentation does not establish that these are executable quotes or actual trades. Prices are not guaranteed to be calibrated probabilities.

The CSV contains every calendar date from July 12, 2025 through November 3, 2026, the day of the election. Noon means 12:00 in America/New_York, using daylight saving time when applicable (EDT in summer and EST in winter). This is local noon, not fixed UTC-5 year-round. Weekends and holidays are retained for later alignment to the SPY trading calendar.

For each market and day the script selects the latest API-reported timestamp at or before noon, provided it is no more than 60 minutes before noon; otherwise the field is blank. Each price has its own observed UTC timestamp and age in seconds. The age refers to the API observation, not necessarily the age of an underlying quote or trade. A sampled point cannot establish a precise executable price at exactly noon; the documentation describes fidelity as minute accuracy.

The five outcomes are D Senate/D House, D Senate/R House, R Senate/D House, R Senate/R House, and Other. Divided control is the sum of the two mixed outcomes. The five prices need not sum to one; five_price_sum records their raw sum, and values have not been normalized. Consider the Other outcome and any normalization assumptions before using scenario weights.

Coverage in this download: 480 calendar rows; each of the five markets has 473 nonmissing noon observations. The first seven dates (July 12–18, 2025) are blank across all markets. Do not infer that the event did not trade on those dates: its official metadata reports opening July 11, and the source history retrieved here does not establish why the observations are missing. No independent validation of completeness or of the historical price construction has been performed.

Files: polymarket_balance_of_power_noon.csv (dataset), polymarket_event_metadata.json (identifiers and retrieval metadata), download_polymarket_noon.py (reproducible downloader). To rerun: python -m pip install requests tzdata; python download_polymarket_noon.py. Rerunning replaces the CSV and metadata. Python 3.9 or newer is required.
