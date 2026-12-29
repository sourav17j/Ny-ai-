
import io
import os
from typing import List, Tuple

import streamlit as st
import fitz
from PIL import Image
from google import genai
from google.genai import types

st.set_page_config(
    page_title="ICT NY Scalping AI",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
.block-container {padding-top: 1.1rem; padding-bottom: 2rem; max-width: 1100px;}
.stButton button, .stDownloadButton button {width:100%; min-height:2.8rem;}
[data-testid="stFileUploader"] {border-radius: 12px;}
.small-note {font-size: .86rem; opacity: .8;}
</style>
""", unsafe_allow_html=True)

st.title("📈 ICT NY Scalping AI")
st.caption("Major Forex + Major Crypto selective scanner • May/June 2017 ICT references • Gemini Vision")

with st.expander("How this app works", expanded=False):
    st.markdown("""
    1. Add your Gemini API key.
    2. Upload the May 2017 and June 2017 study-note PDFs.
    3. Upload your execution-timeframe chart screenshot.
    4. Optionally upload separate Daily, H4 and H1 screenshots of the same symbol for top-down bias.
    5. Select Major Forex, Major Crypto or Custom symbol, then choose one pair.
    6. Select chart timeframe and session timezone.
    7. Run the analysis. The app returns a setup assessment, not an order.

    Supported forex majors: EURUSD, GBPUSD, USDJPY, USDCHF, USDCAD, AUDUSD, NZDUSD.
    Supported crypto majors (USDT quote): BTC, ETH, BNB, XRP, SOL, ADA, DOGE, TRX, AVAX and LINK.
    """)

def get_api_key():
    key = ""
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        pass
    return key or os.getenv("GEMINI_API_KEY", "")

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input(
        "Gemini API key",
        value=get_api_key(),
        type="password",
        help="Stored only for this app session unless configured in Streamlit secrets."
    )
    # Current multimodal model IDs; actual availability depends on the API key/project.
    model_options = [
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite",
        "gemini-3.7-flash",
    ]
    model_name = st.selectbox(
        "Primary Gemini Vision model",
        model_options,
        index=0,
        help="If this model is unavailable or temporarily busy, the app tries the remaining models."
    )
    st.caption("Automatic backups: " + ", ".join(m for m in model_options if m != model_name))
    st.markdown("---")
    st.markdown("**Risk reminder**")
    st.caption("Analysis is educational. It does not execute trades or guarantee outcomes.")

st.subheader("1. Upload the two ICT reference PDFs")
pdf_col1, pdf_col2 = st.columns(2)
with pdf_col1:
    may_pdf = st.file_uploader("May 2017 – Amplified Daytrading & Scalping", type=["pdf"], key="may_pdf")
with pdf_col2:
    june_pdf = st.file_uploader("June 2017 – Community Trading Concepts", type=["pdf"], key="june_pdf")

def extract_pdf(uploaded, label: str, max_pages: int = 80) -> str:
    if uploaded is None:
        return ""
    try:
        data = uploaded.getvalue()
        doc = fitz.open(stream=data, filetype="pdf")
        chunks = []
        for idx, page in enumerate(doc):
            if idx >= max_pages:
                break
            txt = page.get_text("text").strip()
            if txt:
                chunks.append(f"[{label} | PDF page {idx+1}]\n{txt}")
        return "\n\n".join(chunks)
    except Exception as exc:
        st.error(f"Could not read {label}: {exc}")
        return ""

may_text = extract_pdf(may_pdf, "May 2017")
june_text = extract_pdf(june_pdf, "June 2017")

ready_count = int(bool(may_pdf)) + int(bool(june_pdf))
st.caption(f"Reference PDFs loaded: {ready_count}/2")
if may_pdf is None or june_pdf is None:
    st.info("Upload both PDFs to enable document-grounded analysis. The app can still inspect a chart, but it will clearly label missing reference material.")

st.subheader("2. Upload your chart screenshot")
chart_file = st.file_uploader(
    "Choose a chart image from your Android phone",
    type=["png", "jpg", "jpeg", "webp"],
    help="Use a clear screenshot with symbol, timeframe, price scale and candles visible where possible."
)

st.markdown("### Higher-timeframe bias charts")
st.caption("Upload separate screenshots for Daily, H4 and H1. These are optional individually, but all three give the strongest context. Keep the same symbol and show readable candles and price scale.")
htf_col1, htf_col2, htf_col3 = st.columns(3)
with htf_col1:
    daily_file = st.file_uploader("Daily (D1) chart", type=["png", "jpg", "jpeg", "webp"], key="daily_chart")
with htf_col2:
    h4_file = st.file_uploader("4-hour (H4) chart", type=["png", "jpg", "jpeg", "webp"], key="h4_chart")
with htf_col3:
    h1_file = st.file_uploader("1-hour (H1) chart", type=["png", "jpg", "jpeg", "webp"], key="h1_chart")


FOREX_MAJORS = [
    "EURUSD", "GBPUSD", "USDJPY", "USDCHF",
    "USDCAD", "AUDUSD", "NZDUSD",
]
CRYPTO_MAJORS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT",
    "SOLUSDT", "ADAUSDT", "DOGEUSDT", "TRXUSDT",
    "AVAXUSDT", "LINKUSDT",
]

market_type = st.radio(
    "Market universe",
    ["Major Forex", "Major Crypto", "Custom symbol"],
    horizontal=True,
    help="Choose one instrument at a time. The app analyzes the chart screenshot you upload; it does not fetch live prices."
)
if market_type == "Major Forex":
    symbol = st.selectbox("Select major forex pair", FOREX_MAJORS, index=0)
elif market_type == "Major Crypto":
    symbol = st.selectbox("Select major crypto pair", CRYPTO_MAJORS, index=0)
else:
    symbol = st.text_input("Enter custom symbol", value="XAUUSD", placeholder="e.g. XAUUSD, EURGBP, BTCUSD")

meta1, meta2 = st.columns(2)
with meta1:
    timeframe = st.selectbox("Chart timeframe", ["1 minute", "2 minutes", "3 minutes", "5 minutes", "15 minutes", "30 minutes", "1 hour", "4 hours", "Daily"], index=3)
with meta2:
    timezone = st.selectbox("Chart/session timezone", ["New York (ET)", "UTC", "India (IST)", "Other / unknown"], index=0)

extra_context = st.text_area(
    "Optional context",
    placeholder="Example: Asian range already marked; screenshot taken during New York morning. Mention any chart levels you want checked.",
    height=85,
)

st.subheader("3. Run AI analysis")

def build_prompt(may: str, june: str) -> str:
    return f"""
You are an educational ICT chart-analysis assistant. Analyze the supplied chart image using the two user-provided reference-note extracts where available.

IMPORTANT RULES:
- The May 2017 notes are the primary source for the Amplified Daytrading & Scalping framework.
- The June 2017 notes are secondary context for institutional order flow, premium/discount arrays, market structure and commercial positioning.
- Do not claim a concept is in a PDF unless it appears in the supplied extracts.
- Distinguish clearly between (A) what is visible in the screenshot, (B) what the PDFs say, and (C) your interpretation.
- Never invent prices, candle values, timestamps, Asian range boundaries, opening prices, FVG boundaries or stop/target levels.
- If chart prices or labels are unreadable, say so and do not manufacture numerical levels.
- This is a selective chart-screenshot analyzer for the chosen symbol, not an all-pairs live scanner. It does not fetch live prices.
- A screenshot alone cannot establish real-time market conditions, order-book flow, futures open interest, COT positioning or current commercial hedging. Mark these as unavailable unless explicitly visible in the chart/data.
- Do not infer a New York session time from the screenshot if its timezone/date is unknown.
- A setup is not valid merely because one ICT concept appears. Assess confluence and missing conditions.
- Never promise win rate, profit or certainty. No auto-trading or execution instructions.
- If evidence is insufficient, output NO TRADE / WAIT.

USER INPUT:
Instrument: {symbol}
Market universe selection: {market_type}
Execution chart timeframe: {timeframe}
Session timezone: {timezone}
Higher-timeframe screenshots supplied: Daily={"Yes" if daily_file else "No"}, H4={"Yes" if h4_file else "No"}, H1={"Yes" if h1_file else "No"}
Additional context: {extra_context or "None supplied"}

MAY 2017 PDF EXTRACT:
{may[:26000] if may else "NOT UPLOADED. Do not attribute rules to this PDF."}

JUNE 2017 PDF EXTRACT:
{june[:18000] if june else "NOT UPLOADED. Do not attribute rules to this PDF."}

Return the analysis in this exact structure:

# 1. Chart readability
- Symbol/timeframe visible?
- Price scale and candles readable?
- What cannot be verified?

# 2. Top-down higher-timeframe bias (Daily → H4 → H1)
For EACH timeframe screenshot actually supplied:
- Direction: bullish / bearish / neutral / unclear
- Market structure: HH/HL, LH/LL, range, or unclear
- Visible dealing range and premium/discount only if swing points are clearly visible
- Liquidity pools / obvious highs and lows
- Displacement, BOS/MSS, FVG or order block only when visually supported
- Important levels and what would invalidate the directional read
If a timeframe image was not supplied, explicitly write "Not supplied — cannot assess"; never infer it from the lower-timeframe image.
Then provide:
- Daily bias
- H4 bias
- H1 bias
- Alignment: aligned / partially aligned / conflicting / insufficient data
- Overall directional bias for the NY scalp: bullish / bearish / neutral / unknown
- Which timeframe currently has the clearest evidence and why
- What price action would confirm or invalidate the bias
Keep observed facts separate from interpretation. Do not invent prices.

# 3. May 2017 scalping checklist
Assess each as Present / Absent / Unclear / Not applicable:
- Asian Range High and Low
- Opening Price
- Price relative to Asian range and opening price
- Premium or Discount Array context
- Order Block
- Fair Value Gap
- Liquidity / stop run
- Short-term sentiment
- New York session context
For every item, explain the visual evidence. Do not mark absent if the screenshot does not show enough history.

# 4. Potential trade idea
- Decision: LONG / SHORT / NO TRADE
- Setup quality: Low / Moderate / Strong evidence (not a probability)
- Entry area: exact value only if readable and defensible; otherwise "not determinable"
- Invalidation / stop area: exact value only if defensible
- Potential targets: only visible or logically identified chart levels
- What must happen before entry
- Reasons to avoid the trade

# 5. Risk and execution checklist
- Suggested risk controls in general terms; do not prescribe a personal position size
- Is reward-to-risk measurable from the screenshot?
- What additional chart/data is required?

# 6. Final verdict
One concise paragraph. State the Daily/H4/H1 bias alignment and whether the execution chart agrees. Be conservative. If key context is missing or timeframes conflict without a clear setup, say NO TRADE / WAIT.

Cite the PDF page numbers when they can be identified from the supplied page markers. Do not fabricate page references.
"""

if st.button("🔍 Analyze chart with Gemini Vision", type="primary", disabled=(chart_file is None)):
    if not api_key:
        st.error("Add your Gemini API key in the sidebar or Streamlit secrets.")
    elif chart_file is None:
        st.warning("Upload a chart screenshot first.")
    else:
        try:
            if not symbol.strip():
                st.error("Select or enter an instrument symbol.")
                st.stop()
            image_bytes = chart_file.getvalue()
            pil_image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            client = genai.Client(api_key=api_key)
            prompt = build_prompt(may_text, june_text)
            backup_models = [m for m in model_options if m != model_name]
            models_to_try = [model_name] + backup_models
            response = None
            used_model = None
            failures = []
            with st.spinner("Gemini is inspecting the chart. Automatic backup models are enabled..."):
                for candidate_model in models_to_try:
                    try:
                        response = client.models.generate_content(
                            model=candidate_model,
                            contents=[
                                prompt,
                                "EXECUTION-TIMEFRAME CHART (the chart to assess for a scalp):",
                                types.Part.from_bytes(data=image_bytes, mime_type=chart_file.type),
                                *(
                                    [
                                        "DAILY (D1) HIGHER-TIMEFRAME CHART:",
                                        types.Part.from_bytes(data=daily_file.getvalue(), mime_type=daily_file.type),
                                    ] if daily_file else []
                                ),
                                *(
                                    [
                                        "4-HOUR (H4) HIGHER-TIMEFRAME CHART:",
                                        types.Part.from_bytes(data=h4_file.getvalue(), mime_type=h4_file.type),
                                    ] if h4_file else []
                                ),
                                *(
                                    [
                                        "1-HOUR (H1) HIGHER-TIMEFRAME CHART:",
                                        types.Part.from_bytes(data=h1_file.getvalue(), mime_type=h1_file.type),
                                    ] if h1_file else []
                                ),
                            ],
                            config=types.GenerateContentConfig(
                                temperature=0.2,
                                max_output_tokens=5000,
                            )
                        )
                        used_model = candidate_model
                        break
                    except Exception as model_exc:
                        failures.append(f"{candidate_model}: {model_exc}")
                        error_text = str(model_exc).lower()
                        # Retry another model for missing/retired models, rate limits,
                        # temporary capacity errors, and server errors. Authentication,
                        # permission, and malformed-request errors should be shown directly.
                        retryable = any(token in error_text for token in (
                            "404", "not_found", "not found", "429", "resource_exhausted",
                            "503", "unavailable", "500", "internal", "502", "bad gateway",
                            "504", "deadline", "overloaded", "capacity",
                        ))
                        if not retryable:
                            raise
            if response is None:
                raise RuntimeError(
                    "All configured Gemini models failed.\n\n" + "\n".join(failures)
                )
            st.success(f"Analysis complete using {used_model}")
            if used_model != model_name:
                st.info(f"Primary model {model_name} was unavailable; backup model {used_model} succeeded.")
            st.image(pil_image, caption="Uploaded chart", use_container_width=True)
            answer = response.text or "Gemini returned no text. Try a clearer screenshot or another supported model."
            st.markdown(answer)
            st.download_button(
                "⬇️ Download analysis as TXT",
                data=answer.encode("utf-8"),
                file_name=f"{symbol.lower()}_ict_scalping_analysis.txt",
                mime="text/plain",
            )
        except Exception as exc:
            st.error(f"Analysis failed: {exc}")
            st.info("If every model fails, verify your Gemini API key and check which models are enabled for your project in Google AI Studio. A backup model cannot bypass API-key permissions or quota restrictions.")

st.divider()
st.caption("Educational chart-analysis tool only. ICT concepts are interpreted from the uploaded notes; this is not financial advice or a trading signal service.")
