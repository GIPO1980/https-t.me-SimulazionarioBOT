"""Volume Intelligence M5. Solo indicatori OHLCV, nessuna pretesa di order-flow."""
from __future__ import annotations
import hashlib, json, sqlite3
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd

DB_DEFAULT = Path(__file__).resolve().parents[1] / "storage" / "rdx_m5.sqlite3"


def _finite(value):
    try:
        x=float(value)
        return x if np.isfinite(x) else None
    except (TypeError,ValueError):
        return None


def analyze_volume(frame: pd.DataFrame) -> dict[str, Any]:
    required={"high","low","close","volume"}
    if not required.issubset(frame.columns) or len(frame)<2:
        raise ValueError("volume_analysis_requires_ohlcv_and_two_bars")
    f=frame.copy()
    h=pd.to_numeric(f.high,errors="coerce")
    l=pd.to_numeric(f.low,errors="coerce")
    c=pd.to_numeric(f.close,errors="coerce")
    v=pd.to_numeric(f.volume,errors="coerce").clip(lower=0)
    if not all(np.isfinite(x.to_numpy(dtype=float)).all() for x in (h,l,c,v)):
        raise ValueError("non_finite_ohlcv_for_volume_analysis")
    mean20=v.rolling(20,min_periods=5).mean()
    median20=v.rolling(20,min_periods=5).median()
    std50=v.rolling(50,min_periods=10).std(ddof=0)
    mean50=v.rolling(50,min_periods=10).mean()
    last=float(v.iloc[-1])
    rv20=last/float(mean20.iloc[-1]) if pd.notna(mean20.iloc[-1]) and mean20.iloc[-1]>0 else None
    rvmed20=last/float(median20.iloc[-1]) if pd.notna(median20.iloc[-1]) and median20.iloc[-1]>0 else None
    z50=(last-float(mean50.iloc[-1]))/float(std50.iloc[-1]) if pd.notna(std50.iloc[-1]) and std50.iloc[-1]>0 and pd.notna(mean50.iloc[-1]) else None
    direction=c.diff().fillna(0)
    obv=(np.sign(direction)*v).cumsum()
    spread=(h-l).replace(0,np.nan)
    money_flow_multiplier=((c-l)-(h-c))/spread
    cmf_num=(money_flow_multiplier.fillna(0)*v).rolling(20,min_periods=5).sum()
    cmf_den=v.rolling(20,min_periods=5).sum().replace(0,np.nan)
    cmf=cmf_num/cmf_den
    typical=(h+l+c)/3
    raw_money=typical*v
    flow=typical.diff()
    pos=raw_money.where(flow>0,0.0).rolling(14,min_periods=5).sum()
    neg=raw_money.where(flow<0,0.0).rolling(14,min_periods=5).sum()
    mfr=pos/neg.replace(0,np.nan)
    mfi=(100-100/(1+mfr)).where(neg.notna(),np.nan)
    mfi=mfi.mask((neg==0)&(pos>0),100.0).mask((pos==0)&(neg>0),0.0)
    window_v=v.tail(20)
    window_d=direction.tail(20)
    up=float(window_v[window_d>0].sum())
    down=float(window_v[window_d<0].sum())
    flat=float(window_v[window_d==0].sum())
    total=up+down+flat
    # VWAP intraday: reset per giorno di negoziazione Europe/Rome quando il timestamp è tz-aware.
    idx=pd.DatetimeIndex(f.index)
    if idx.tz is not None:
        local_dates=idx.tz_convert("Europe/Rome").date
    else:
        local_dates=idx.date
    session=pd.Series(local_dates,index=f.index)
    weighted=typical*v
    cum_num=weighted.groupby(session).cumsum()
    cum_den=v.groupby(session).cumsum().replace(0,np.nan)
    vwap=cum_num/cum_den
    last_vwap=_finite(vwap.iloc[-1])
    last_close=float(c.iloc[-1])
    obv_slope=float(obv.iloc[-1]-obv.iloc[max(0,len(obv)-6)])
    if rv20 is None: participation="INSUFFICIENT_BASELINE"
    elif rv20>=2.0: participation="HIGH_PARTICIPATION"
    elif rv20>=1.2: participation="ABOVE_NORMAL"
    elif rv20<=0.6: participation="LOW_PARTICIPATION"
    else: participation="NORMAL_PARTICIPATION"
    if z50 is None: anomaly="NOT_ASSESSABLE"
    elif z50>=2.5: anomaly="VOLUME_SPIKE"
    elif z50<=-1.5: anomaly="VOLUME_CONTRACTION"
    else: anomaly="NO_EXTREME_ANOMALY"
    if last_vwap is None: vwap_position="UNAVAILABLE"
    else: vwap_position="ABOVE_VWAP" if last_close>last_vwap else "BELOW_VWAP" if last_close<last_vwap else "AT_VWAP"
    return {
      "bars":int(len(f)),"last_volume":last,"mean20":_finite(mean20.iloc[-1]),"median20":_finite(median20.iloc[-1]),
      "rvol20":_finite(rv20),"rvol_median20":_finite(rvmed20),"volume_zscore50":_finite(z50),
      "participation":participation,"volume_anomaly":anomaly,"obv":_finite(obv.iloc[-1]),"obv_change_5":_finite(obv_slope),
      "cmf20":_finite(cmf.iloc[-1]),"mfi14":_finite(mfi.iloc[-1]),
      "up_volume20":up,"down_volume20":down,"flat_volume20":flat,
      "up_volume_share20":_finite(up/total if total>0 else None),"down_volume_share20":_finite(down/total if total>0 else None),
      "vwap_session":last_vwap,"vwap_position":vwap_position,
      "interpretation":"Proxy OHLCV: non equivale a flussi aggressor bid/ask né prova assorbimento istituzionale.",
    }


def _connect(db_path: str|Path=DB_DEFAULT):
    path=Path(db_path); path.parent.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(path)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript('''
    CREATE TABLE IF NOT EXISTS samples(
      sample_id TEXT PRIMARY KEY, symbol TEXT NOT NULL, timeframe TEXT NOT NULL,
      source TEXT NOT NULL, first_bar_utc TEXT NOT NULL, last_bar_utc TEXT NOT NULL,
      bar_count INTEGER NOT NULL, acquired_at_utc TEXT NOT NULL, frame_sha256 TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS bars(
      sample_id TEXT NOT NULL REFERENCES samples(sample_id) ON DELETE CASCADE,
      timestamp_utc TEXT NOT NULL, open REAL NOT NULL, high REAL NOT NULL,
      low REAL NOT NULL, close REAL NOT NULL, volume REAL NOT NULL,
      PRIMARY KEY(sample_id,timestamp_utc)
    );
    CREATE INDEX IF NOT EXISTS idx_rdx_samples_symbol_last ON samples(symbol,last_bar_utc);
    ''')
    return con


def persist_sample(symbol: str, frame: pd.DataFrame, source: str="Yahoo Discovery selected dataframe", db_path: str|Path=DB_DEFAULT) -> dict[str,Any]:
    cols=["open","high","low","close","volume"]
    if not symbol or not set(cols).issubset(frame.columns) or frame.empty:
        raise ValueError("invalid_sample_for_rdx_archive")
    f=frame[cols].copy()
    canonical=f.to_csv(index=True,float_format="%.12g",lineterminator="\n").encode()
    frame_hash=hashlib.sha256(canonical).hexdigest()
    sample_id=hashlib.sha256((symbol.strip()+"|M5|"+frame_hash).encode()).hexdigest()
    def iso(x):
        t=pd.Timestamp(x)
        if t.tzinfo is None: t=t.tz_localize("UTC")
        else: t=t.tz_convert("UTC")
        return t.isoformat()
    first,last=iso(f.index[0]),iso(f.index[-1])
    from datetime import datetime,timezone
    con=_connect(db_path)
    try:
        with con:
            con.execute("INSERT OR IGNORE INTO samples VALUES(?,?,?,?,?,?,?,?,?)",(sample_id,symbol.strip(),"M5",source,first,last,len(f),datetime.now(timezone.utc).isoformat(),frame_hash))
            con.executemany("INSERT OR IGNORE INTO bars VALUES(?,?,?,?,?,?,?)",[
              (sample_id,iso(ts),float(row.open),float(row.high),float(row.low),float(row.close),float(row.volume))
              for ts,row in f.iterrows()
            ])
        count=con.execute("SELECT COUNT(*) FROM bars WHERE sample_id=?",(sample_id,)).fetchone()[0]
        return {"sample_id":sample_id,"frame_sha256":frame_hash,"db_path":str(Path(db_path)),"bars_stored":int(count),"reused_existing_sample":count==len(f)}
    finally: con.close()
