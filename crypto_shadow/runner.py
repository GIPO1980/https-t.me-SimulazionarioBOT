"""Flask HTTP API: discovery and scans run only after explicit user requests."""
import hmac, logging, os, threading, time
from collections import OrderedDict
from flask import Flask, jsonify, request, send_file
from .monitor import INDEX_UNIVERSE, StateStore, TelegramNotifier, default_universe, run_scan
from .discovery import YahooDiscovery, workbook_bytes

logging.basicConfig(level=os.getenv("LOG_LEVEL","INFO").upper())
app=Flask(__name__)
_lock=threading.Lock()
_search_lock=threading.Lock()
_search_cache=OrderedDict()
_SEARCH_CACHE_TTL=300
_SEARCH_CACHE_MAX=8
_discovery=YahooDiscovery()

def _authorized():
    expected=os.getenv("SCANNER_API_KEY","").strip()
    if not expected: return False
    supplied=request.headers.get("X-API-Key","")
    return hmac.compare_digest(supplied, expected)

def _discover_cached(query):
    key=query.casefold().strip()
    now=time.monotonic()
    with _search_lock:
        cached=_search_cache.get(key)
        if cached and now-cached[0] < _SEARCH_CACHE_TTL:
            _search_cache.move_to_end(key)
            return cached[1]
        result=_discovery.search(query)
        _search_cache[key]=(now,result)
        _search_cache.move_to_end(key)
        while len(_search_cache)>_SEARCH_CACHE_MAX:
            _search_cache.popitem(last=False)
        return result

@app.get("/")
@app.get("/health")
def health():
    return jsonify({"service":"market-scanner-m15","status":"ready","mode":"on-demand","provider":"Yahoo Finance via yfinance","interval":"15m","period":"31d"})

@app.get("/api/help")
def help_api():
    return jsonify({
        "service":"Yahoo Finance instrument discovery",
        "usage":"GET /api/search?q=company%20or%20ticker",
        "examples":["Stellantis","rame","oro","FTSE MIB","NASDAQ 100","ADR Apple"],
        "categories":["equities","ADR/GDR","OTC","ETF/ETC/funds","indices","commodities","futures","currencies","crypto","other provider instruments"],
        "workflow":["search returns provider candidates and metadata","choose the exact listing/instrument","explicitly submit its Yahoo symbol to POST /api/scan"],
        "search_side_effects":{"m15_downloaded":False,"telegram_sent":False},
        "provider_limit":"Up to 100 quote results requested from Yahoo; actual coverage and result limits remain provider-controlled."
    })

@app.get("/api/search")
def search_api():
    if not _authorized(): return jsonify({"error":"api_key_required_or_invalid"}),401
    query=(request.args.get("q") or "").strip()
    if not query: return jsonify({"error":"query_required"}),400
    if len(query)>160: return jsonify({"error":"query_too_long_max_160"}),400
    result=_discover_cached(query)
    payload={k:v for k,v in result.items() if not k.startswith("_")}
    if result.get("provider_error"): return jsonify(payload),502
    return jsonify(payload)

@app.get("/api/search/export.xlsx")
def search_export_xlsx():
    if not _authorized(): return jsonify({"error":"api_key_required_or_invalid"}),401
    query=(request.args.get("q") or "").strip()
    if not query: return jsonify({"error":"query_required"}),400
    if len(query)>160: return jsonify({"error":"query_too_long_max_160"}),400
    result=_discover_cached(query)
    if result.get("provider_error"): return jsonify({k:v for k,v in result.items() if not k.startswith("_")}),502
    safe_name="".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in query)[:48] or "search"
    output=workbook_bytes(result)
    return send_file(output,mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                     as_attachment=True,download_name=f"yahoo_discovery_{safe_name}.xlsx")

@app.get("/api/universe")
def legacy_universe():
    # Compatibility only: this endpoint is not used by Help, discovery or scan defaults.
    symbols,labels=default_universe()
    return jsonify({"legacy":True,"not_a_product_universe":True,
        "italy_count":len([s for s in symbols if s.endswith(".MI")]),
        "italy_symbols":[{"symbol":s,"label":labels.get(s,s)} for s in symbols if s.endswith(".MI")],
        "indices":[{"label":k,"symbol":v} for k,v in INDEX_UNIVERSE.items()]})

@app.post("/api/scan")
def scan():
    if not _authorized(): return jsonify({"error":"api_key_required_or_invalid"}),401
    body=request.get_json(silent=True) or {}
    symbols=body.get("symbols")
    if symbols is None:
        return jsonify({"error":"explicit_symbols_required_no_default_universe"}),400
    if not isinstance(symbols,list) or not symbols or len(symbols)>110 or not all(isinstance(s,str) and s.strip() for s in symbols):
        return jsonify({"error":"symbols_must_be_nonempty_string_list_max_110"}),400
    send_telegram=bool(body.get("telegram",False))
    if send_telegram and os.getenv("SCANNER_TELEGRAM_ENABLED","false").lower() not in ("1","true","yes","on"):
        return jsonify({"error":"telegram_output_not_enabled"}),403
    notifier=None
    if send_telegram:
        token=os.getenv("TELEGRAM_BOT_TOKEN","").strip()
        chat=os.getenv("TELEGRAM_CHAT_ID","").strip()
        if not token or not chat: return jsonify({"error":"telegram_credentials_missing"}),503
        notifier=TelegramNotifier(token,chat)
    path=os.getenv("SCANNER_STATE_PATH","/tmp/market_scanner.sqlite")
    store=StateStore(path)
    with _lock:
        try:
            result=run_scan(symbols=symbols,store=store,notifier=notifier,send_telegram=send_telegram)
            return jsonify(result)
        except Exception:
            app.logger.exception("SCAN_FAILED")
            return jsonify({"error":"scan_failed"}),502
