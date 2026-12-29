# ICT NY Scalping AI — Selective Major Forex & Crypto + Top-Down HTF Bias

Android-friendly Streamlit screenshot analyzer using Gemini Vision and the user's May/June 2017 ICT study-note PDFs.

## Select an instrument
- Major Forex: EURUSD, GBPUSD, USDJPY, USDCHF, USDCAD, AUDUSD, NZDUSD
- Major Crypto (USDT quoted): BTCUSDT, ETHUSDT, BNBUSDT, XRPUSDT, SOLUSDT, ADAUSDT, DOGEUSDT, TRXUSDT, AVAXUSDT, LINKUSDT
- Custom symbol: enter another symbol manually.

## Top-down timeframe analysis
Upload separate chart screenshots for:
1. Daily (D1) — broad directional context
2. 4-hour (H4) — intermediate structure and dealing range
3. 1-hour (H1) — nearer-term directional structure
4. Execution chart — the timeframe you selected for the scalp (e.g. 1m, 5m, 15m)

Daily, H4 and H1 uploads are optional individually. The report explicitly marks missing timeframes as not supplied and does not guess their bias. Use the same symbol and a readable price scale on every screenshot. The app compares alignment/conflict across D1 → H4 → H1 → execution chart.

This is a selective, one-instrument-at-a-time screenshot analyzer. It does not automatically scan all pairs or retrieve live market data.

## Gemini model fallback
The app uses the configured primary Gemini model and tries the configured backup model IDs on supported transient/model-not-found errors. Model availability depends on your Google AI Studio project and API key. Fallback cannot bypass invalid credentials, permissions or exhausted quota.

## Setup
1. Extract the ZIP.
2. Push `app.py` and `requirements.txt` to your GitHub repository.
3. Deploy with Streamlit Community Cloud.
4. In app Settings → Secrets, add:
   ```toml
   GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
   ```
5. Upload your May and June reference PDFs, choose a pair, upload the execution chart and any D1/H4/H1 charts, then analyze.

## Important
- Keep API keys out of GitHub.
- The PDFs are not bundled; upload your own copies.
- The model interprets uploaded screenshots; it does not fetch live candles.
- Use matching symbols and preferably matching chart providers across timeframes.
- Educational only; not a trade instruction, financial advice, broker connection or auto-trading system.
