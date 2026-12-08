import requests
import pandas as pd
import yfinance as yf
from bs4 import BeautifulSoup
from datetime import datetime, timezone

def load_market_data(ticker, period="5y"):
    df=yf.download(ticker, period=period, interval="1d", auto_adjust=True, progress=False, threads=False)
    if df is None or df.empty: return pd.DataFrame()
    if isinstance(df.columns,pd.MultiIndex): df.columns=df.columns.get_level_values(0)
    df=df.rename_axis("Date").reset_index()
    df["Date"]=pd.to_datetime(df["Date"]).dt.tz_localize(None)
    df=df.set_index("Date")
    if "Close" not in df: return pd.DataFrame()
    return df.dropna(subset=["Close"])

def load_fomc_dates():
    url="https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
    try:
        r=requests.get(url,timeout=15,headers={"User-Agent":"Mozilla/5.0 FOMC-Research-Dashboard"})
        r.raise_for_status()
        soup=BeautifulSoup(r.text,"html.parser")
        found=set()
        # The Fed calendar lists date ranges; select the second day (statement day) where range is available.
        for node in soup.select("div.row"):
            txt=" ".join(node.stripped_strings)
            import re
            matches=re.findall(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})(?:[-–]\s*(\d{1,2}))?,?\s*(20\d{2})",txt)
            for month,a,b,year in matches:
                day=int(b or a)
                try: found.add(datetime.strptime(f"{month} {day} {year}","%B %d %Y").replace(tzinfo=timezone.utc))
                except: pass
        if found: return sorted(found),url
    except Exception: pass
    return [], "Federal Reserve calendar unavailable (no fallback dates used)"

def load_fred_series(series_id, api_key):
    if not api_key: return pd.DataFrame()
    url="https://api.stlouisfed.org/fred/series/observations"
    try:
        r=requests.get(url,params={"series_id":series_id,"api_key":api_key,"file_type":"json"},timeout=20)
        r.raise_for_status()
        obs=r.json().get("observations",[])
        df=pd.DataFrame(obs)
        if df.empty:return df
        df["date"]=pd.to_datetime(df["date"])
        df["value"]=pd.to_numeric(df["value"],errors="coerce")
        return df.dropna(subset=["value"])[["date","value"]]
    except Exception:return pd.DataFrame()
