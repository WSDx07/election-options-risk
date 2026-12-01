# 2028 balance of power: noon data

Source: https://gamma-api.polymarket.com/events?slug=balance-of-power-2028-election and https://docs.polymarket.com/api-reference/markets/get-prices-history. The download covers November 7, 2026 through the most recent noon New York time when the script runs. Weekend days are retained. Noon means 12:00 America/New_York, including daylight saving time when applicable.

The CSV contains eight political combinations of presidential, Senate and House control, along with Other. Congressional control totals sum the two named presidential outcomes for each pair of chamber outcomes; they exclude Other and cannot establish complete probabilities for the congressional outcomes. There are also 50 generic option placeholders in the event metadata; all were inactive and not accepting orders when downloaded. They are excluded from these sums and recorded in the metadata.

In the initial download all eight named series have 25 noon observations; Other has none. The Other column and the total that requires it remain blank: missing is not zero. Raw named outcome prices need not sum to 100%, and were not normalized; sums can be materially above or below 100%. They should not be used directly as complete scenario weights without further investigation.

The API is queried with fidelity=1 minute, in six-day blocks. Each selected point is the latest API observation at or before noon, at most one hour old; each source timestamp and its age is in the detailed CSV. Observation age does not reveal the age of the underlying quote or trade. The prices are market-implied indicators, not guaranteed calibrated probabilities or executable quotes.

Run python download_polymarket_2028_noon.py to refresh both CSVs and metadata, overwriting those files. Requires Python 3.9+, requests and timezone data (python -m pip install requests tzdata). The event remains unresolved and the series grows as days pass.
