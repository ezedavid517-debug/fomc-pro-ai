import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from fomcpro.data import load_market_data, load_fomc_dates, load_fred_series
from fomcpro.engine import build_signal, backtest_event_strategy, position_size
from fomcpro.ai import ai_commentary

st.set_page_config(page_title="FOMC PRO AI", page_icon="📈", layout="wide")
st.markdown("""
<style>
.stApp {background:#080d17;color:#e5edf8}
[data-testid="stSidebar"] {background:#0d1625}
.block-container {padding-top:1.2rem;max-width:1500px}
.metric-card {background:#111d2e;border:1px solid #23334a;border-radius:12px;padding:15px}
h1,h2,h3 {color:#e8f1ff}
small,.muted {color:#8ea4bf}
div[data-testid="stMetric"] {background:#111d2e;border:1px solid #23334a;padding:12px;border-radius:10px}
.stButton>button {background:#1c65d1;color:white;border:0;border-radius:8px}
</style>
""", unsafe_allow_html=True)

st.title("📈 FOMC PRO AI")
st.caption("MACRO EVENT INTELLIGENCE  •  MARKET REGIME  •  RISK-FIRST SIGNALS")
with st.sidebar:
    st.header("Control Center")
    asset = st.selectbox("Signal instrument", ["SPY","QQQ","TLT","GLD","UUP","EURUSD=X","BTC-USD"])
    period = st.selectbox("History window", ["2y","5y","10y"], index=1)
    refresh = st.button("↻ Refresh market data", use_container_width=True)
    st.divider()
    st.subheader("Risk controls")
    capital = st.number_input("Account equity (USD)", min_value=100.0, value=10000.0, step=500.0)
    risk_pct = st.slider("Risk per trade (%)", 0.1, 2.0, 0.5, 0.1)
    stop_pct = st.slider("Stop distance (%)", 0.25, 5.0, 1.5, 0.25)
    max_daily = st.slider("Daily loss limit (%)", 0.5, 5.0, 2.0, 0.25)
    no_trade = st.toggle("NO-TRADE mode", value=False)
    st.caption("Signals only. No broker connection or order execution.")

@st.cache_data(ttl=900, show_spinner=False)
def market(ticker, span):
    return load_market_data(ticker, span)

try:
    with st.spinner("Loading free market data…"):
        prices = market(asset, period)
    if prices.empty:
        st.error("No market data returned. Check internet access or try another instrument.")
        st.stop()
except Exception as e:
    st.error(f"Market data error: {e}")
    st.stop()

fomc_dates, calendar_source = load_fomc_dates()
signal = build_signal(prices, fomc_dates)
latest = prices.iloc[-1]
prev = prices.iloc[-2] if len(prices)>1 else latest
change = (latest["Close"]/prev["Close"]-1)*100 if prev["Close"] else 0
last_date = prices.index[-1].strftime("%d %b %Y")

c1,c2,c3,c4 = st.columns(4)
c1.metric(f"{asset} last close", f"${latest['Close']:,.2f}", f"{change:+.2f}%")
c2.metric("Market regime", signal["regime"])
c3.metric("Signal bias", signal["bias"])
c4.metric("Model confidence", f"{signal['confidence']:.0f}%")
st.caption(f"Latest daily bar: {last_date} • Market data via Yahoo Finance/yfinance (may be delayed).")

left,right = st.columns([1.55,1])
with left:
    st.subheader("Market structure")
    st.line_chart(prices[["Close"]].rename(columns={"Close":asset}), height=300)
    st.subheader("Signal dashboard")
    a,b,c = st.columns(3)
    a.metric("Trend score", f"{signal['trend_score']:+.2f}")
    b.metric("Momentum (20d)", f"{signal['momentum']:+.2f}%")
    c.metric("Realized volatility", f"{signal['volatility']:.2f}%")
    st.write(signal["reason"])
with right:
    st.subheader("Trade plan")
    st.metric("Suggested stance", "NO TRADE" if no_trade else signal["action"])
    st.metric("Reference price", f"${latest['Close']:,.2f}")
    st.metric("Illustrative stop", f"${signal['stop_price']:,.2f}")
    st.metric("Illustrative target", f"${signal['target_price']:,.2f}")
    qty, risk_cash = position_size(capital, risk_pct, latest["Close"], stop_pct)
    st.metric("Position size (units)", f"{qty:,.4f}")
    st.metric("Planned risk", f"${risk_cash:,.2f}")
    st.caption(f"Daily loss guardrail: ${capital*max_daily/100:,.2f}. Stop/target are planning estimates, not broker orders.")

st.divider()
t1,t2,t3,t4 = st.tabs(["FOMC calendar","Event backtest","OpenAI analyst","Economic data"])
with t1:
    st.subheader("Federal Reserve meeting dates")
    st.caption(f"Calendar source: {calendar_source}. Confirm dates on the Federal Reserve website before trading.")
    if fomc_dates:
        future=[d for d in fomc_dates if d.date() >= datetime.now(timezone.utc).date()]
        st.dataframe(pd.DataFrame({"Meeting date (UTC)": [d.strftime("%Y-%m-%d") for d in future[:12]]}), use_container_width=True, hide_index=True)
    else:
        st.warning("Calendar could not be loaded. Event-sensitive signals are disabled until dates are available.")
with t2:
    st.subheader("Historical event study")
    st.caption("Measures instrument returns around the available FOMC announcement dates. This is descriptive, not a promise of future performance.")
    if st.button("Run event backtest"):
        with st.spinner("Calculating event windows…"):
            result=backtest_event_strategy(prices, fomc_dates)
        if result.empty:
            st.warning("Not enough matching historical event data for this instrument.")
        else:
            x,y,z=st.columns(3)
            x.metric("Events analysed",str(len(result)))
            y.metric("Average event-window return",f"{result['return_pct'].mean():+.2f}%")
            z.metric("Positive event windows",f"{(result['return_pct']>0).mean()*100:.1f}%")
            st.dataframe(result.tail(30),use_container_width=True,hide_index=True)
with t3:
    st.subheader("AI macro commentary")
    st.caption("OpenAI API is optional and billed separately from ChatGPT. The AI explains supplied market data; it does not create guaranteed forecasts.")
    ai_key = st.text_input("OpenAI API key (session only)", type="password", key="openai_key")
    if st.button("Generate AI analysis"):
        with st.spinner("Asking OpenAI…"):
            answer=ai_commentary(asset, signal, latest["Close"], last_date, ai_key)
        st.markdown(answer)
with t4:
    st.subheader("FRED macro indicators (optional free API key)")
    fred_key=st.text_input("FRED API key (optional)", type="password", help="Get a free key from fred.stlouisfed.org")
    series=st.selectbox("Indicator",["FEDFUNDS","CPIAUCSL","UNRATE","DGS10","DGS2","VIXCLS"])
    if st.button("Load FRED series"):
        data=load_fred_series(series,fred_key)
        if data.empty: st.warning("No data. Add a valid FRED key or check the series ID.")
        else:
            st.line_chart(data.set_index("date")["value"])
            st.dataframe(data.tail(12),use_container_width=True,hide_index=True)

st.divider()
st.markdown("**Risk notice:** This software is for research and education. It can lose money; probabilities and technical signals are uncertain. Always verify quotes, event dates, liquidity, spreads and contract specifications. I’m not a financial advisor.")
