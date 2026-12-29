# ICT NY Scalping AI – Streamlit + Gemini Vision

Android-friendly Streamlit app for screenshot-based ICT chart review using:
- May 2017 ICT Amplified Daytrading & Scalping study notes
- June 2017 ICT Community Trading Concepts study notes
- Gemini Vision for chart screenshot inspection

## Important: PDFs are uploaded by the user
The project ZIP does not redistribute the two study-note PDFs. Upload your own copies in the app under the two PDF uploaders.

## Run locally
1. Install Python 3.10 or newer.
2. Extract this ZIP.
3. Open a terminal in the project folder.
4. Run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL in your browser. On Android, the app layout is responsive; for cloud deployment, use the steps below.

## Deploy on Streamlit Community Cloud
1. Create a GitHub repository and upload `app.py` and `requirements.txt`.
2. Open Streamlit Community Cloud and deploy the repository, selecting `app.py`.
3. In the app's Settings / Secrets, add:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

4. Open the deployed app on Android Chrome.
5. Upload both PDF notes and a chart screenshot, then run the analysis.

You can also paste the API key into the sidebar for a temporary session. Do not commit API keys to GitHub.

## Suggested screenshot quality
- Include enough candles to show the relevant price swing.
- Keep the price scale visible.
- Include symbol and timeframe where possible.
- Include Asian range / opening price markings if you use them.
- State the timezone if session timing matters.

## Current limitations
- This is screenshot analysis, not a live market-data feed.
- It does not connect to a broker or place orders.
- It cannot reliably derive futures open interest, COT data, order-book flow, or commercial positioning from a normal candlestick screenshot.
- If prices or chart labels are unreadable, it should mark them as unclear rather than invent levels.
- PDF extraction reads embedded text. Some scanned/image-only pages may yield little text; the chart screenshot is still sent to Gemini Vision.

## Troubleshooting
- `ModuleNotFoundError`: run `pip install -r requirements.txt`.
- API key error: verify the key and that Gemini API access is enabled.
- Model not found: choose another Gemini model available to your account in the sidebar.
- Blank PDF context: the PDF may be image-only; a future version can add page-image extraction/OCR.


## Gemini model backups (updated)
The app now uses this model order by default:
1. `gemini-3.5-flash-lite` (primary)
2. `gemini-3.8-flash` (backup)

If a model returns a not-found/retired-model response, rate limit, temporary unavailable/capacity error, or server error, the app automatically tries the next model. The sidebar also lets you choose the primary model. The app displays which model succeeded.

A backup cannot fix an invalid API key, project permission denial, blocked API access, or exhausted quota across all models. Confirm the models available to your key in [Google AI Studio](https://aistudio.google.com/). Keep the key in Streamlit Secrets as `GEMINI_API_KEY`; never commit it to GitHub.
