"""On-demand multi-market M15 scanner. Yahoo Finance is the sole market-data provider.

Data request policy (updated 2026-12-29): 15-minute candles covering the previous
31 calendar days (closed bars only; current incomplete bar is filtered out).
"""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any
import hashlib, json, logging, math, sqlite3
import pandas as pd
import requests, yfinance as yf

log=logging.getLogger(__name__)
INTERVAL="15m"
STEP=timedelta(minutes=15)
TELEGRAM_URL="https://api.telegram.org/bot{token}/sendMessage"

# Curated Yahoo symbols; verify actual coverage at scan time, never infer missing data.
ITALY_CORE=[
"A2A.MI","AMP.MI","BAMI.MI","BMED.MI","BPE.MI","BPSO.MI","BZU.MI","CPR.MI","DAN.MI","DIA.MI",
"ENAV.MI","ENEL.MI","ENI.MI","ERG.MI","FBK.MI","G.MI","HER.MI","IG.MI","INW.MI","IP.MI",
"ISP.MI","LDO.MI","MB.MI","MONC.MI","NEXI.MI","PIRC.MI","PRY.MI","PST.MI","RACE.MI","REC.MI",
"SFER.MI","SRG.MI","STLAM.MI","STMMI.MI","TEN.MI","TIT.MI","TRN.MI","UCG.MI","UNI.MI","IVG.MI",
"BC.MI","BFF.MI","CEM.MI","CIR.MI","DOV.MI","ELC.MI","FCT.MI","GVS.MI","IRE.MI","MAIRE.MI",
"MARR.MI","MFEA.MI","MFEB.MI","MOL.MI","OVS.MI","PHN.MI","RWAY.MI","SAF.MI","SOL.MI","WIIT.MI",
"ZV.MI","ACE.MI","ALER.MI","ALV.MI","ARIS.MI","BDB.MI","CAMP.MI","CALT.MI","CE.MI","CLAB.MI",
"CY4.MI","DGV.MI","ESI.MI","EVISO.MI","FAE.MI","FNM.MI","GPI.MI","ICG.MI","LUVE.MI","MFT.MI",
"ML.MI","NRG.MI","PAX.MI","RCS.MI","RFL.MI","RLT.MI","SAB.MI","SGC.MI","SIT.MI","STAR.MI",
"TMP.MI","TPS.MI","VNE.MI","YAC.MI","BMPS.MI","TPRO.MI","LTMC.MI","AVIO.MI","AZM.MI","CMB.MI"]
ITALY_UNIVERSE=list(dict.fromkeys(ITALY_CORE))[:100]
INDEX_UNIVERSE={"DAX":"^GDAXI","S&P 500":"^GSPC","NASDAQ Composite":"^IXIC","NASDAQ 100":"^NDX","Dow Jones":"^DJI","Russell 2000":"^RUT","NYSE Composite":"^NYA","PHLX Semiconductor":"^SOX"}

def _num(x,name):
    try: y=float(x)
    except (TypeError,ValueError) as e: raise ValueError(name+"_not_numeric") from e
    if not math.isfinite(y): raise ValueError(name+"_not_finite")
    return y

def validate_frame(frame,symbol):
    if frame is None or frame.empty: raise ValueError("yahoo_empty_response")
    cols={str(c).strip().lower():c for c in frame.columns}
    if any(k not in cols for k in ("open","high","low","close","volume")): raise ValueError("yahoo_ohlcv_schema_invalid")
    if frame.index.tz is None: raise ValueError("yahoo_timestamp_timezone_missing")
    f=frame.rename(columns={cols[k]:k for k in cols if k in ("open","high","low","close","volume")}).copy()
    f.index=f.index.tz_convert("UTC")
    if f.index.has_duplicates: raise ValueError("duplicate_timestamp")
    if not f.index.is_monotonic_increasing: raise ValueError("timestamp_order_invalid")
    for k in ("open","high","low","close","volume"):
        f[k]=pd.to_numeric(f[k],errors="coerce")
        if f[k].isna().any() or not all(math.isfinite(float(x)) for x in f[k]): raise ValueError("ohlcv_non_finite")
    if (f[["open","high","low","close"]]<=0).any().any(): raise ValueError("non_positive_price")
    if (f.volume<0).any(): raise ValueError("negative_volume")
    if (f.high<f[["open","close","low"]].max(axis=1)).any() or (f.low>f[["open","close","high"]].min(axis=1)).any(): raise ValueError("ohlc_inconsistent")
    # Le discontinuita M15 non bloccano la validazione: i gap di mercato
    # restano analizzati separatamente come informazione supplementare.
    return f

class YahooFinanceClient:
    def __init__(self,ticker_factory=None): self.ticker_factory=ticker_factory or yf.Ticker
    def fetch(self,symbol,days=31):
        """Fetch closed M15 OHLCV bars for the last 31 calendar days.

        Primary request uses explicit start/end bounds. If Yahoo rejects the
        bounded request or returns an invalid/empty frame, retry with a wider
        provider-supported period and trim locally to the same 31-day window.
        """
        if not symbol or any(c.isspace() for c in symbol): raise ValueError("symbol_invalid")
        end=datetime.now(timezone.utc); start=end-timedelta(days=days)
        ticker=self.ticker_factory(symbol)
        request_options={"interval":INTERVAL,"auto_adjust":False,"actions":False,"raise_errors":True}
        try:
            primary=ticker.history(start=start,end=end,**request_options)
            f=validate_frame(primary,symbol)
            source="bounded_start_end"
        except Exception as primary_error:
            try:
                fallback=ticker.history(period="3mo",**request_options)
                f=validate_frame(fallback,symbol)
                source="period_3mo_fallback"
                log.warning("YAHOO_M15_FALLBACK symbol=%s primary_error=%s",symbol,type(primary_error).__name__)
            except Exception as fallback_error:
                raise RuntimeError(
                    "yahoo_m15_primary_and_fallback_failed:"
                    +type(primary_error).__name__+":"
                    +type(fallback_error).__name__
                ) from fallback_error
        f=f[(f.index>=pd.Timestamp(start)) & (f.index<pd.Timestamp(end))
            & (f.index+STEP<=pd.Timestamp.now(tz="UTC"))]
        if len(f)<3: raise ValueError("insufficient_closed_bars")
        return f

def analyze(symbol,frame,label=None):
    f=validate_frame(frame,symbol)
    f=f[f.index+STEP<=pd.Timestamp.now(tz="UTC")]
    if len(f)<3: raise ValueError("insufficient_closed_bars")
    c,h,l,v=f.close,f.high,f.low,f.volume
    pairs={}
    ema_series={}
    for a,b in ((2,4),(3,6),(4,8)):
        fast=c.ewm(span=a,adjust=False).mean(); slow=c.ewm(span=b,adjust=False).mean()
        key=f"{a}/{b}"
        ema_series[key]={
            "fast":[float(x) for x in fast],
            "slow":[float(x) for x in slow]
        }
        pairs[key]={"vote":"LONG" if fast.iloc[-1]>slow.iloc[-1] else "SHORT" if fast.iloc[-1]<slow.iloc[-1] else "NEUTRAL",
        "cross":"CROSS_UP" if fast.iloc[-2]<=slow.iloc[-2] and fast.iloc[-1]>slow.iloc[-1] else "CROSS_DOWN" if fast.iloc[-2]>=slow.iloc[-2] and fast.iloc[-1]<slow.iloc[-1] else "NONE",
        "ema_fast":float(fast.iloc[-1]),"ema_slow":float(slow.iloc[-1])}
    lv=sum(p["vote"]=="LONG" for p in pairs.values()); sv=sum(p["vote"]=="SHORT" for p in pairs.values())
    direction="LONG" if lv>=2 else "SHORT" if sv>=2 else "NEUTRAL"
    d=c.diff(); gain=d.clip(lower=0).ewm(alpha=1/14,adjust=False).mean(); loss=(-d.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean()
    rs=gain/loss.replace(0,float("nan")); rsi=(100-100/(1+rs)).fillna(100)
    macd=c.ewm(span=12,adjust=False).mean()-c.ewm(span=26,adjust=False).mean(); ms=macd.ewm(span=9,adjust=False).mean()
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1); atr=tr.ewm(alpha=1/14,adjust=False).mean()
    vavg=v.shift(1).rolling(20,min_periods=10).mean(); vr=float(v.iloc[-1]/vavg.iloc[-1]) if pd.notna(vavg.iloc[-1]) and vavg.iloc[-1]>0 else 0.0
    price=float(c.iloc[-1]); prior_hi=float(h.iloc[-33:-1].max()); prior_lo=float(l.iloc[-33:-1].min()); atrv=float(atr.iloc[-1])
    up=max(0,(prior_hi-price)/price*100); down=max(0,(price-prior_lo)/price*100); prox=max(.12,atrv/price*50)
    # Three-bar Fair Value Gaps (FVG), nearest zones only.
    zones=[]
    for i in range(2,len(f)):
        if l.iloc[i]>h.iloc[i-2]: zones.append({"type":"BULLISH_FVG","low":float(h.iloc[i-2]),"high":float(l.iloc[i]),"at":f.index[i].isoformat()})
        if h.iloc[i]<l.iloc[i-2]: zones.append({"type":"BEARISH_FVG","low":float(h.iloc[i]),"high":float(l.iloc[i-2]),"at":f.index[i].isoformat()})
    open_z=[]
    for z in zones:
        if z["type"]=="BULLISH_FVG" and float(l.iloc[-1])>z["low"]:
            z["distance_pct"]=0.0 if price<=z["high"] else (price-z["high"])/price*100; open_z.append(z)
        elif z["type"]=="BEARISH_FVG" and float(h.iloc[-1])<z["high"]:
            z["distance_pct"]=0.0 if price>=z["low"] else (z["low"]-price)/price*100; open_z.append(z)
    # Session opening gap relative to prior session close; Italy timestamps mapped to Rome.
    idx=f.index.tz_convert("Europe/Rome") if symbol.endswith(".MI") else f.index
    day=pd.Series(idx.date,index=f.index); today=day.iloc[-1]; td=f[day==today]; prev=f[day<today]; gap=None
    if not td.empty and not prev.empty:
        pc=float(prev.close.iloc[-1]); so=float(td.open.iloc[0]); gap_direction="UP" if so>pc else "DOWN" if so<pc else "NONE"; status="NONE" if gap_direction=="NONE" else "OPEN" if (gap_direction=="UP" and price>=so) or (gap_direction=="DOWN" and price<=so) else "CLOSED" if (gap_direction=="UP" and price<=pc) or (gap_direction=="DOWN" and price>=pc) else "PARTIALLY_RETRACED"; gap={"direction":gap_direction,"size_pct":(so-pc)/pc*100,"previous_close":pc,"session_open":so,"status":status}
    momentum="BULLISH" if macd.iloc[-1]>ms.iloc[-1] and rsi.iloc[-1]>=50 else "BEARISH" if macd.iloc[-1]<ms.iloc[-1] and rsi.iloc[-1]<=50 else "MIXED"
    breakout={"resistance":prior_hi,"support":prior_lo,"up_distance_pct":up,"down_distance_pct":down,"near_up":up<=prox,"near_down":down<=prox,"broken_up":price>prior_hi,"broken_down":price<prior_lo,"proximity_threshold_pct":prox}
    warnings=[]
    if len(f)<34: warnings.append("limited_history_indicators_provisional")
    if direction=="LONG" and momentum=="BEARISH" or direction=="SHORT" and momentum=="BULLISH": warnings.append("momentum_contrary")
    if direction=="LONG" and breakout["near_up"]: warnings.append("resistance_near")
    if direction=="SHORT" and breakout["near_down"]: warnings.append("support_near")
    status=("STRONG_LONG" if lv==3 else "LONG") if direction=="LONG" else ("STRONG_SHORT" if sv==3 else "SHORT") if direction=="SHORT" else "CONFLICT" if lv and sv else "NEUTRAL"
    return {"symbol":symbol,"label":label or symbol,"provider":"Yahoo Finance via yfinance","interval":INTERVAL,"direction":direction,"status":status,
    "votes":{"long":lv,"short":sv,"pairs":pairs},"price":price,"rsi14":float(rsi.iloc[-1]),"macd":float(macd.iloc[-1]),"macd_signal":float(ms.iloc[-1]),"atr14":atrv,"volume":float(v.iloc[-1]),"volume_ratio":vr,
    "momentum":momentum,"breakout":breakout,"nearest_fvg":sorted(open_z,key=lambda z:z["distance_pct"])[:3],"session_gap":gap,"warnings":warnings,
    "bars":len(f),"candle_open_utc":f.index[-1].isoformat(),
    "timestamps_utc":[x.isoformat() for x in f.index],
    "ema_series":ema_series}

class StateStore:
    def __init__(self,path):
        self.path=path; Path(path).parent.mkdir(parents=True,exist_ok=True)
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS scans(key TEXT PRIMARY KEY,payload TEXT,created TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS outbox(key TEXT PRIMARY KEY,payload TEXT,status TEXT,created TEXT,sent TEXT)")
    def record(self,result):
        key=hashlib.sha256(f"{result['symbol']}|15m|{result['candle_open_utc']}".encode()).hexdigest()
        with sqlite3.connect(self.path) as db: return db.execute("INSERT OR IGNORE INTO scans VALUES(?,?,?)",(key,json.dumps(result,sort_keys=True),datetime.now(timezone.utc).isoformat())).rowcount==1
    def queue(self,result):
        key=hashlib.sha256((result["symbol"] + "|15m|" + result["candle_open_utc"]).encode()).hexdigest()
        with sqlite3.connect(self.path) as db: db.execute("INSERT OR IGNORE INTO outbox VALUES(?,?,?, ?,NULL)",(key,json.dumps(result,sort_keys=True),"PENDING",datetime.now(timezone.utc).isoformat()))
        return key
    def pending(self):
        with sqlite3.connect(self.path) as db: return db.execute("SELECT key,payload FROM outbox WHERE status='PENDING'").fetchall()
    def sent(self,key):
        with sqlite3.connect(self.path) as db: db.execute("UPDATE outbox SET status='SENT',sent=? WHERE key=?",(datetime.now(timezone.utc).isoformat(),key))

def telegram_message(results,scan_time):
    lines=["📡 *MARKET SCANNER · M15*","Provider: Yahoo Finance / yfinance",f"Scansione UTC: {scan_time}","Voto direzionale: maggioranza 2/3 tra EMA 2/4, 3/6, 4/8 · 30 sedute precedenti",""]
    selected=[r for r in results if r["direction"]!="NEUTRAL" or r["status"]=="CONFLICT"]
    for r in selected:
        p=r["votes"]["pairs"]; b=r["breakout"]
        lines += [f"*{r['label']}* ({r['symbol']}) — *{r['status'].replace('_',' ')}*",
        f"EMA voti L {r['votes']['long']}/3 · S {r['votes']['short']}/3 | 2/4 {p['2/4']['vote']} ({p['2/4']['cross']}) · 3/6 {p['3/6']['vote']} ({p['3/6']['cross']}) · 4/8 {p['4/8']['vote']} ({p['4/8']['cross']})",
        f"Prezzo {r['price']:.4f} · RSI {r['rsi14']:.1f} · MACD {r['macd']:.4f}/{r['macd_signal']:.4f} · ATR {r['atr14']:.4f} · volume x{r['volume_ratio']:.2f} · momentum {r['momentum']}",
        f"Breakout: resistenza {b['resistance']:.4f} ({b['up_distance_pct']:.2f}%) · supporto {b['support']:.4f} ({b['down_distance_pct']:.2f}%)"]
        if r["nearest_fvg"]:
            z=r["nearest_fvg"][0]; lines.append(f"FVG: {z['type'].replace('_',' ')} {z['low']:.4f}-{z['high']:.4f} · distanza {z['distance_pct']:.2f}%")
        if r["session_gap"]: lines.append(f"Gap sessione: {r['session_gap']['direction']} {r['session_gap']['size_pct']:+.2f}% · {r['session_gap']['status']}")
        if r["warnings"]: lines.append("⚠ "+", ".join(x.replace("_"," ") for x in r["warnings"]))
        lines.append("Barra UTC: "+r["candle_open_utc"]); lines.append("")
    if not selected: lines.append("Nessun segnale LONG/SHORT concordante nella scansione.")
    lines.append("Segnali tecnici, non ordini né probabilità di profitto.")
    return "\n".join(lines)

class TelegramNotifier:
    def __init__(self,token,chat_id,session=None):
        if not token or not chat_id: raise ValueError("telegram_credentials_required")
        self.token,self.chat_id=token,chat_id; self.session=session or requests.Session()
    def send(self,message):
        # Telegram caps text messages at 4096 characters; split on line boundaries.
        chunks=[]; current=""
        for line in message.splitlines():
            if len(current)+len(line)+1>3500 and current:
                chunks.append(current); current=""
            current += ("\n" if current else "") + line
        if current: chunks.append(current)
        for chunk in chunks:
            r=self.session.post(TELEGRAM_URL.format(token=self.token),json={"chat_id":self.chat_id,"text":chunk,"parse_mode":"Markdown"},timeout=15)
            r.raise_for_status()
            if r.json().get("ok") is not True: raise RuntimeError("telegram_send_not_confirmed")

def default_universe():
    symbols=ITALY_UNIVERSE+list(INDEX_UNIVERSE.values())
    labels={s:s for s in symbols}; labels.update({v:k for k,v in INDEX_UNIVERSE.items()})
    return symbols,labels

def run_scan(symbols=None,labels=None,client=None,store=None,notifier=None,send_telegram=False):
    if symbols is None: raise ValueError("explicit_symbols_required_no_default_universe")
    symbols=list(symbols)
    labels={**(labels or {})}; client=client or YahooFinanceClient()
    results=[]; fresh=[]; errors=[]
    for symbol in list(dict.fromkeys(symbols)):
        try:
            result=analyze(symbol,client.fetch(symbol),labels.get(symbol)); results.append(result)
            is_new=store.record(result) if store else True
            if result["direction"] in ("LONG","SHORT"):
                if is_new: fresh.append(result)
                if store and send_telegram: store.queue(result)
        except Exception as exc:
            errors.append({"symbol":symbol,"error":type(exc).__name__+":"+str(exc)})
            log.warning("SYMBOL_SKIPPED %s %s",symbol,exc)
    stamp=datetime.now(timezone.utc).isoformat()
    if send_telegram and notifier:
        if store:
            pending=store.pending()
            if pending:
                items=[json.loads(payload) for key,payload in pending]
                notifier.send(telegram_message(items,stamp))
                for key,payload in pending: store.sent(key)
        elif fresh:
            notifier.send(telegram_message(fresh,stamp))
    return {"provider":"Yahoo Finance via yfinance","period":"31d","interval":INTERVAL,"scan_time_utc":stamp,"requested":len(symbols),"evaluated":len(results),"new_signals":len(fresh),"errors":errors,"results":results}
