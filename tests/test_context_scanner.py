

def test_collect_context_builds_groups_and_regime(monkeypatch):
    monkeypatch.setattr(cs,"UNIVERSE",{
        "Asia":[("Nikkei 225","NIK")],
        "Europa":[("DAX","DAX")],
        "USA e futures":[("Nasdaq future","NQ")],
        "Materie prime":[("Rame","HG")],
        "Tassi e valute":[("Treasury 10Y yield","TNX")],
        "Settori USA":[("Tecnologia","XLK")]
    })
    def fake(symbol,timeout=12):
        return {"symbol":symbol,"change":2.0 if symbol!="TNX" else -1.0,"short":1.0,"stamp":"2026-11-26 10:00 UTC","age_min":5}
    monkeypatch.setattr(cs,"_change",fake)
    monkeypatch.setattr(cs,"collect_bnp_snapshot",lambda: {"items":{},"fetched_at":"test","pages_ok":0,"errors":[]})
    import italian_index_data
    monkeypatch.setattr(italian_index_data,"fetch_ftse_italia_mid_cap",lambda: None)
    result=cs.collect_context()
    assert result["score"]>50
    assert result["bias"] in {"risk-on moderato","risk-off moderato","misto / selettivo"}
    assert "Nikkei 225" in result["groups"]["Asia"]
    report=cs.format_context(result)
    assert "Materie prime" in report
    assert "BNP PARIBAS" in report.upper()


def test_ticker_overlay_is_bounded_and_returns_explanation():
    context={"groups":{"USA e futures":{"Nasdaq future":{"short":5.0}},
                      "Settori USA":{"Tecnologia":{"short":4.0},"Semiconduttori":{"short":3.0}}}}
    adjustment,note=cs.ticker_overlay("NVDA",context)
    assert -7<=adjustment<=7
    assert adjustment>0
    assert "benchmark" in note


def test_bnp_snapshot_is_merged_into_live_context_without_cache(monkeypatch):
    monkeypatch.setattr(cs,"UNIVERSE",{"Europa":[("DAX","DAX")],"USA e futures":[],"Asia":[],"Materie prime":[],"Tassi e valute":[],"Settori USA":[]})
    monkeypatch.setattr(cs,"_change",lambda symbol,timeout=12: {"symbol":symbol,"change":-1.0,"short":-0.5,"stamp":"Yahoo delayed","age_min":20})
    calls=[]
    def fresh():
        calls.append(1)
        return {"items":{"DAX":{"price_text":"12345","change_pct":2.7,"source_stamp":"10:05","url":"BNP"}},"fetched_at":"new snapshot","pages_ok":1,"errors":[]}
    monkeypatch.setattr(cs,"collect_bnp_snapshot",fresh)
    first=cs.collect_context(); second=cs.collect_context()
    assert len(calls)==2
    assert first["groups"]["Europa"]["DAX"]["change"]==2.7
    assert first["groups"]["Europa"]["DAX"]["bnp_price"]=="12345"
    assert "BNP PARIBAS" in cs.format_context(first)



def test_european_bank_overlay_uses_peer_quotes_and_excludes_self():
    context={"groups":{"Banche europee":{
        "BNP Paribas":{"symbol":"BNP.PA","short":9.0,"change":9.0},
        "Intesa Sanpaolo":{"symbol":"ISP.MI","short":2.0,"change":2.0},
        "UniCredit":{"symbol":"UCG.MI","short":4.0,"change":4.0},
        "Santander":{"symbol":"SAN.MC","short":-1.0,"change":-1.0},
        "Deutsche Bank":{"symbol":"DBK.DE","short":3.0,"change":3.0}}}}
    adj,note=cs.ticker_overlay("BNP.PA",context,"LONG")
    # The +9% BNP move is not counted against BNP itself: peer average is +2%.
    assert adj==2.5
    assert "peer banche europee" in note
    short_adj,_=cs.ticker_overlay("BNP.PA",context,"SHORT")
    assert short_adj<0


def test_sector_context_keeps_sector_returns_and_cross_asset_units_separate():
    from sector_context import format_sector_implications, sector_implications
    context={"groups":{
        "Settori USA":{"Tecnologia":{"change":-7.8},"Semiconduttori":{"change":-11.2},
                       "Finanziari":{"change":0.3},"Energia":{"change":-1.1},
                       "Industriali":{"change":-0.9}},
        "Materie prime":{"Gas naturale":{"change":13.8},"WTI":{"change":1.9},
                         "Brent":{"change":1.3},"Rame":{"change":0.1}},
        "Tassi e valute":{"Treasury 10Y yield":{"change":-4.7}},
        "USA e futures":{"Nasdaq 100":{"change":-5.9},"Nasdaq future":{"change":0.3}}}}
    notes=sector_implications(context)
    text=format_sector_implications(context)
    assert any(n["sector"]=="ETF Tecnologia" and n["move"]==-7.8 for n in notes)
    assert any("Gas · variazione del future" in n["text"] for n in notes)
    assert any("variazione % dell'indice" in n["text"] and "punti base" in n["text"] for n in notes)
    assert "Growth / finanziari (-4.70%)" not in text
    assert "Nasdaq/future" not in text

def test_bnp_daily_snapshot_is_explicit_bounded_confirmation_for_italian_equity():
    context={"groups":{
        "Europa":{
            "FTSE MIB":{"symbol":"FTMIB.MI","short":1.2,"change":1.2,"bnp_change_pct":2.0},
            "DAX":{"symbol":"^GDAXI","short":0.8,"change":0.8,"bnp_change_pct":1.0},
            "Euro Stoxx 50":{"symbol":"^STOXX50E","short":0.6,"change":0.6,"bnp_change_pct":1.5}},
        "Settori USA":{},"USA e futures":{},"Materie prime":{},"Tassi e valute":{},"Asia":{}}}
    adjustment,note=cs.ticker_overlay("STLAM.MI",context,"LONG")
    assert adjustment>0
    assert "BNP daily +1.50%" in note
    assert "conferma" in note
    assert "25% BNP daily" in note
    assert -6<=adjustment<=6


def test_bnp_daily_divergence_is_reported_and_does_not_overpower_peer_signal():
    context={"groups":{
        "Europa":{
            "FTSE MIB":{"symbol":"FTMIB.MI","short":1.0,"change":1.0,"bnp_change_pct":-3.0},
            "DAX":{"symbol":"^GDAXI","short":1.0,"change":1.0,"bnp_change_pct":-2.0},
            "Euro Stoxx 50":{"symbol":"^STOXX50E","short":1.0,"change":1.0,"bnp_change_pct":-1.0}},
        "Settori USA":{},"USA e futures":{},"Materie prime":{},"Tassi e valute":{},"Asia":{}}}
    adjustment,note=cs.ticker_overlay("STLAM.MI",context,"LONG")
    assert adjustment>0  # Daily BNP disagreement is a warning, not an automatic veto.
    assert "BNP daily -2.00%" in note
    assert "divergenza" in note
    assert -6<=adjustment<=6
