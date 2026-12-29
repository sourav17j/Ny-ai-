# ICT NY Scalping AI — Selective Major Forex & Crypto Version

Android-friendly Streamlit screenshot analyzer using Gemini Vision and the user's May/June 2017 ICT study-note PDFs.

## Select an instrument
- **Major Forex:** EURUSD, GBPUSD, USDJPY, USDCHF, USDCAD, AUDUSD, NZDUSD
- **Major Crypto (USDT quoted):** BTCUSDT, ETHUSDT, BNBUSDT, XRPUSDT, SOLUSDT, ADAUSDT, DOGEUSDT, TRXUSDT, AVAXUSDT, LINKUSDT
- **Custom symbol:** enter another symbol manually.

This is a selective, one-chart-at-a-time analyzer. It does not automatically scan every pair or retrieve live market data. Upload the chart screenshot for the selected symbol.

## Gemini model fallback
Primary default: `gemini-3.8-flash`
Backups: `gemini-3.5-flash-lite`, `gemini-3.7-flash`

The app tries the selected model, then the remaining model IDs when a model is missing, rate-limited, overloaded or temporarily unavailable. Model access varies by API key/project. A fallback cannot bypass invalid credentials, permission denial or exhausted quota.

Google model documentation:
- https://docs.cloud.google.com/gemini/platform/models/model-versions
- https://docs.cloud.google.com/gemini/platform/models/guides/gemini-3-5-flash-lite

## Setup
1. Extract the ZIP.
2. Push `app.py` and `requirements.txt` to your GitHub repository.
3. Deploy with Streamlit Community Cloud.
4. In app Settings → Secrets, add:
   ```toml
   GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
   ```
5. Open the app on Android, upload both reference PDFs, select a pair and timeframe, upload its chart screenshot, and analyze.

## Important
- Keep API keys out of GitHub.
- The PDFs are not bundled; upload your own copies.
- Analysis is educational, not a trade instruction or financial advice.
- It does not place orders, connect to a broker, or provide a true multi-symbol live scanner.
- If screenshot labels are unclear, the app must say so rather than inventing price levels.
