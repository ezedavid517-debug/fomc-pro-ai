# FOMC PRO AI — Android-friendly research terminal

A Streamlit web dashboard for FOMC-aware market research, rule-based trade bias, event-window analysis, optional FRED macro series, and optional OpenAI commentary.

## What it does
- Downloads daily prices using Yahoo Finance via `yfinance` (free, delayed/subject to provider availability).
- Attempts to retrieve FOMC meeting dates from the Federal Reserve calendar page.
- Calculates transparent trend/momentum/volatility indicators and a LONG BIAS / SHORT BIAS / WAIT label.
- Shows illustrative stop/target levels and position sizing from user-entered equity and risk.
- Runs a simple historical five-session event-window study on available FOMC dates.
- Optional FRED economic series using a free FRED API key.
- Optional OpenAI commentary through the Responses API.

## Important limitations
- This is analysis + signals only. It does not connect to a broker, send orders, or monitor accounts.
- No signal is a calibrated probability of profit. The displayed confidence is a heuristic score, explicitly not a win probability.
- The event study is descriptive and not a complete event-driven trading backtest: it does not model spreads, slippage, fees, execution timing, or overlapping macro events.
- FOMC calendar scraping may fail if the Federal Reserve changes its page structure. Verify dates against the official Fed calendar.
- Yahoo Finance data can be delayed, incomplete, adjusted, or unavailable. Never use it as an execution quote.
- OpenAI API calls cost money separately from ChatGPT. You can use the dashboard without OpenAI.
- Not financial advice. Test ideas on paper before risking money.

## Install on Android (Termux)
1. Install **Termux** from F-Droid or the official Termux GitHub releases (avoid outdated Play Store builds).
2. Open Termux and run:

```bash
pkg update && pkg upgrade -y
pkg install python git -y
python -m pip install --upgrade pip
```

3. Download this ZIP to your phone, extract it, then in Termux `cd` into the extracted `FOMC_PRO_AI` folder. If the ZIP is in Downloads:

```bash
termux-setup-storage
cd ~/storage/downloads
unzip FOMC_PRO_AI.zip
cd FOMC_PRO_AI
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Start the dashboard:

```bash
streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

6. Open Chrome on the same phone and visit:

`http://127.0.0.1:8501`

Keep Termux running while using the dashboard. Android battery optimization or closing Termux can stop it. This is a local dashboard, not a public website or 24/7 server.

## OpenAI setup
1. Create an API key at https://platform.openai.com/api-keys.
2. In Termux, set it for the current session:

```bash
export OPENAI_API_KEY="YOUR_KEY_HERE"
export OPENAI_MODEL="gpt-5.5"
```

3. Restart Streamlit in that same Termux session. If the model is not enabled for your API account, set `OPENAI_MODEL` to a model listed in your OpenAI API project.
4. Do not share the key, paste it into public code, or commit it to GitHub.

## Optional FRED data
Get a free API key from https://fred.stlouisfed.org/docs/api/api_key.html and enter it in the Economic Data tab. Without a key, market signals still work.

## Risk-control workflow
- Start with NO-TRADE mode enabled.
- Use 0.25%–0.5% account risk per idea while testing; the app default is 0.5%.
- Treat the stop distance as a planning assumption; actual gap risk can exceed it.
- Set a daily loss limit and stop trading when reached. The app displays the limit but cannot enforce it at a broker.
- Avoid entering immediately before/after FOMC if spreads or volatility are abnormal.
- Paper trade and log at least 30–50 signals before evaluating usefulness.
- Never risk money you cannot afford to lose.

## Project structure
```text
FOMC_PRO_AI/
  app.py
  requirements.txt
  .env.example
  fomcpro/
    __init__.py
    data.py
    engine.py
    ai.py
```

## Data and API references
- Federal Reserve FOMC calendars: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
- FRED API: https://fred.stlouisfed.org/docs/api/fred/
- OpenAI Responses API: https://developers.openai.com/api/docs/quickstart
- yfinance: https://github.com/ranaroussi/yfinance
