import numpy as np
import pandas as pd

def build_signal(df, fomc_dates):
    close=df["Close"].dropna()
    if len(close)<60: raise ValueError("At least 60 daily observations are needed.")
    ret=close.pct_change()
    sma20=close.rolling(20).mean().iloc[-1]
    sma50=close.rolling(50).mean().iloc[-1]
    mom=(close.iloc[-1]/close.iloc[-21]-1)*100
    vol=ret.tail(20).std()*np.sqrt(252)*100
    trend=0.0
    trend += 1 if close.iloc[-1]>sma20 else -1
    trend += 1 if sma20>sma50 else -1
    trend += 1 if mom>0 else -1
    score=trend/3
    # Transparent score-to-confidence mapping, not a statistically calibrated probability.
    confidence=min(78, max(52, 50+abs(score)*18+min(abs(mom),5)*1.2))
    if score>0.32: bias="BULLISH"; action="LONG BIAS"
    elif score<-.32: bias="BEARISH"; action="SHORT BIAS"
    else: bias="NEUTRAL"; action="WAIT"
    regime="TRENDING" if abs(score)>=.66 else "MIXED / RANGE"
    price=float(close.iloc[-1])
    stop=price*(0.985 if bias=="BULLISH" else 1.015)
    target=price*(1.03 if bias=="BULLISH" else .97)
    if bias=="NEUTRAL": stop=price*.985; target=price*1.015
    reason=f"Price vs 20-day SMA: {'above' if price>sma20 else 'below'}; 20-day vs 50-day trend: {'positive' if sma20>sma50 else 'negative'}; 20-day momentum: {mom:+.2f}%. This rule-based score is not a calibrated win probability."
    return {"bias":bias,"action":action,"confidence":confidence,"regime":regime,"trend_score":score,"momentum":mom,"volatility":vol,"stop_price":stop,"target_price":target,"reason":reason}

def position_size(equity,risk_pct,price,stop_pct):
    risk_cash=equity*risk_pct/100
    distance=price*stop_pct/100
    qty=risk_cash/distance if distance>0 else 0
    return qty,risk_cash

def backtest_event_strategy(df, dates):
    if not dates:return pd.DataFrame()
    close=df["Close"].dropna()
    rows=[]
    for d in dates:
        # Use last available close on/after event date; event window is 1 trading session after announcement to 5 sessions later.
        idx=close.index.searchsorted(pd.Timestamp(d).tz_localize(None))
        if idx+5>=len(close) or idx>=len(close):continue
        start=float(close.iloc[idx])
        end=float(close.iloc[idx+5])
        rows.append({"event_date":close.index[idx].date().isoformat(),"entry":start,"exit_5d":end,"return_pct":(end/start-1)*100})
    return pd.DataFrame(rows)
