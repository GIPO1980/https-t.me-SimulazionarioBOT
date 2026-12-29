

def test_merge_prioritizes_independent_agreement_without_conflict_penalty():
    rows=[
        ("direction",{"symbol":"AAA","side":"LONG","price":10,"score":75,"intraday_alignment":1,"intraday_detail":["15m:1 ROC +0.5%"]}),
        ("trend",{"symbol":"AAA","side":"LONG","price":10}),
        ("candle",{"symbol":"AAA","side":"LONG","price":10}),
        ("direction",{"symbol":"BBB","side":"SHORT","price":20,"intraday_alignment":-1,"intraday_detail":["15m:-1 ROC -0.5%"]}),
        ("trend",{"symbol":"BBB","side":"SHORT","price":20}),
        ("candle",{"symbol":"BBB","side":"LONG","price":20}),
    ]
    merged=top_scanner._merge(rows)
    assert merged[0]["symbol"]=="AAA"
    assert merged[0]["score"]>merged[1]["score"]
    b=next(x for x in merged if x["symbol"]=="BBB")
    assert b["side"]=="SHORT"
    assert b["independent_confirmations"]==2
    assert b["conflicts"]==["candle: direzione opposta"]
    assert len(b["families"])==2


def test_story_contains_explicit_risk_and_target_source():
    a={"symbol":"XYZ","side":"LONG","evidence":[
        ("direction",{"score":82,"roc5":3.2,"volume_ratio":1.7},"LONG"),
        ("trend",{"tier":"BREAKOUT IN SVILUPPO","distance":1.1},"LONG")
    ],"conflicts":[]}
    levels={"price":100.0,"target":106.0,"stop":97.0,"eta":5,"kind":"ATR test","rr":2.0}
    narrative=top_scanner._story(a,levels)
    assert "rialzista" in narrative
    assert "106.000" in narrative
    assert "97.000" in narrative
    assert "ATR test" in narrative


def test_run_top_returns_report_without_forcing_png_when_no_daily_frame(monkeypatch):
    a={"symbol":"XYZ","side":"LONG","score":70,"families":{"direction","trend"},
       "sources":{"direction":{"score":70,"roc5":2,"volume_ratio":1.2},
                  "trend":{"tier":"setup","distance":1.0}},
       "evidence":[("direction",{"score":70,"roc5":2,"volume_ratio":1.2},"LONG"),
                   ("trend",{"tier":"setup","distance":1.0},"LONG")],
       "conflicts":[],"price":100}
    lv={"price":100,"target":105,"stop":97,"eta":5,"kind":"ATR test","rr":1.67,"frame":None}
    monkeypatch.setattr(top_scanner,"_collect",lambda:[("direction",{})])
    monkeypatch.setattr(top_scanner,"_collect_top_context",lambda:(None,""))
    monkeypatch.setattr(top_scanner,"_merge",lambda *args: [a])
    monkeypatch.setattr(indicator_scanners,"indicator_confirmation",lambda *args,**kwargs:{"available":False,"adjustment":0,"note":"test"})
    monkeypatch.setattr(volume_profile_vwap,"confirmation",lambda *args,**kwargs:{"available":False,"adjustment":0,"note":"test"})
    monkeypatch.setattr(top_scanner,"_levels",lambda _:lv)
    monkeypatch.setattr(top_scanner,"_chart",lambda items,path:None)
    monkeypatch.setattr(top_scanner,"_deep_review",lambda candidate:(candidate.update(deep_analysis={"eligible":True,"status":"CONFERMA MULTI-TF PIENA","note":"test"}) or candidate))
    report,path=top_scanner.run_top()
    assert "TOP TEN" in report
    assert "XYZ" in report
    assert path is None


def test_collect_executes_independent_scanners_concurrently(monkeypatch):
    import time
    monkeypatch.setattr(fake_scanner, "scan", lambda *args, **kwargs: [])
    for module, names in [(directional_screener,["screen"]),(trend_scanner,["scan","scan_recent_breakouts"]),(candlestick_scanner,["scan_candles"]),(fractal_scanner,["scan_fractals"])]:
        for name in names: monkeypatch.setattr(module,name,lambda *args,**kwargs: (time.sleep(.07) or []))
    start=time.monotonic()
    assert top_scanner._collect()==[]
    assert time.monotonic()-start < .35



def test_top_context_reuses_cross_asset_ispi_and_news_sources(monkeypatch):

    sample={"bias":"misto / selettivo","score":51,"groups":{},"asof":"test",
            "bnp":{"pages_ok":0,"fetched_at":"test","items":{}}}
    monkeypatch.setattr(context_scanner,"collect_context",lambda:sample)
    monkeypatch.setattr(context_scanner,"format_context",lambda _: "CONTESTO CROSS-ASSET\nSETTORI")
    monkeypatch.setattr(geopolitical_context,"collect_geopolitical_context",lambda *a: [])
    monkeypatch.setattr(geopolitical_context,"format_geopolitical_context",lambda _: "ISPI")
    monkeypatch.setattr(market_news_context,"collect_news_sources_context",lambda *a: [])
    monkeypatch.setattr(market_news_context,"format_news_sources_context",lambda _: "SCENARI ECONOMICI / REUTERS")
    context,text=top_scanner._collect_top_context()
    assert context is sample
    assert "CONTESTO CROSS-ASSET" in text
    assert "ISPI" in text
    assert "SCENARI ECONOMICI / REUTERS" in text
    assert "non può salvare una tesi invalidata" in text
    assert text.count("SETTORI") == 1
    assert "\\n" not in text


def test_merge_requires_independent_scanner_agreement_for_top():
    assert top_scanner._merge([("trend",{"symbol":"ONLY","side":"LONG","price":5,"score":99})]) == []

def test_top_ten_is_applied_after_level_validation(monkeypatch):
    # Three top-ranked signals fail level validation. Lower-ranked valid
    # candidates must fill the list rather than returning an artificially
    # short TOP assembled from a premature ten-item cutoff.
    candidates=[]
    for i in range(12):
        candidates.append({
            "symbol":f"T{i:02d}","side":"LONG","score":100-i,
            "families":{"direction","trend"},"sources":{},
            "evidence":[("direction",{"score":70,"roc5":1,"volume_ratio":1},"LONG"),
                       ("trend",{"tier":"setup","distance":1},"LONG")],
            "conflicts":[],"price":100+i,
        })
    monkeypatch.setattr(top_scanner,"_collect",lambda:[])
    monkeypatch.setattr(top_scanner,"_collect_top_context",lambda:(None,""))
    monkeypatch.setattr(top_scanner,"_merge",lambda *args:candidates)
    def levels(candidate):
        if candidate["symbol"] in {"T00","T01","T02"}:
            return None
        return {"price":candidate["price"],"target":candidate["price"]+5,
                "stop":candidate["price"]-2,"eta":4,"kind":"test","rr":2.5,
                "frame":None}
    monkeypatch.setattr(top_scanner,"_levels",levels)
    monkeypatch.setattr(top_scanner,"_deep_review",lambda candidate:(candidate.update(deep_analysis={"eligible":True,"status":"CONFERMA MULTI-TF PIENA","note":"test"}) or candidate))
    monkeypatch.setattr(top_scanner,"_chart",lambda items,path: (_ for _ in ()).throw(AssertionError("chart must not run without daily frames")))
    report,path=top_scanner.run_top()
    assert path is None
    assert all(f"T{i:02d}" in report for i in range(3,12))
    assert all(f"T{i:02d}" not in report for i in range(3))
    assert sum(f"T{i:02d}" in report for i in range(12)) == 9



def test_candle_reserve_requires_strong_fresh_higher_and_lower_timeframes():
    patterns={
        "4h":{"strength":3,"age_min":12},
        "15m":{"strength":2,"age_min":4},
        "5m":{"strength":2,"age_min":3},
    }
    valid={"symbol":"CANDLE","side":"LONG","price":25.2,"score":88,
           "patterns":patterns,"agree":["4h","15m","5m"],"opp":[]}
    assert len(top_scanner._reserve_candle_candidates([("candle",valid)]))==1
    stale={**valid,"patterns":{**patterns,"5m":{"strength":2,"age_min":80}}}
    opposing={**valid,"opp":["60m"]}
    assert not top_scanner._reserve_candle_candidates([("candle",stale)])
    assert not top_scanner._reserve_candle_candidates([("candle",opposing)])


def test_cloud_bands_reserve_requires_aligned_fresh_indicators(monkeypatch):
    strong={"available":True,"age_min":20,"cloud_state":"above","tenkan":12.5,
            "kijun":11.8,"squeeze":False,"price":12.2,"adjustment":4}
    monkeypatch.setattr(indicator_scanners,"indicator_confirmation",lambda symbol,side:strong)
    records=[("direction",{"symbol":"CBX","side":"LONG","price":12.1,"score":76,"intraday_alignment":1,"intraday_detail":["15m:1 ROC +0.5%"]})]
    result=top_scanner._reserve_indicator_candidates(records)
    assert len(result)==1 and result[0]["exceptional_indicator"]
    monkeypatch.setattr(indicator_scanners,"indicator_confirmation",
                        lambda symbol,side:{**strong,"age_min":240})
    assert not top_scanner._reserve_indicator_candidates(records)
    monkeypatch.setattr(indicator_scanners,"indicator_confirmation",
                        lambda symbol,side:{**strong,"tenkan":10.0,"kijun":11.0})
    assert not top_scanner._reserve_indicator_candidates(records)


def test_top_reserve_requires_risk_reward_and_labels_exception(monkeypatch):
    candidate={"symbol":"CBX","side":"LONG","score":84,"families":{"cloud_bands_reserve"},
               "sources":{},"evidence":[],"conflicts":[],"price":12.2,
               "exceptional_indicator":True}
    monkeypatch.setattr(top_scanner,"_collect",lambda:[("trend",{"symbol":"CBX","side":"LONG"})])
    monkeypatch.setattr(top_scanner,"_collect_top_context",lambda:(None,""))
    monkeypatch.setattr(top_scanner,"_merge",lambda *args:[])
    monkeypatch.setattr(top_scanner,"_reserve_candle_candidates",lambda records:[])
    monkeypatch.setattr(top_scanner,"_reserve_indicator_candidates",lambda records,context:[candidate])
    monkeypatch.setattr(top_scanner,"_levels",lambda a:{"price":12.2,"target":13.0,"stop":11.8,
                "eta":3,"kind":"test","rr":2.0,"frame":None})
    monkeypatch.setattr(top_scanner,"_chart",lambda items,path:None)
    report,path=top_scanner.run_top()
    assert "Cloud + Bands convergenti" in report
    assert "CBX" in report



def test_trend_and_breakout_are_one_independent_family():
    rows=[
        ("trend",{"symbol":"AAA","side":"LONG","price":10,"score":80}),
        ("breakout",{"symbol":"AAA","side":"LONG","price":10,"score":95}),
    ]
    assert top_scanner._merge(rows)==[]


def test_opposite_records_from_same_directional_motor_do_not_count_twice():
    rows=[
        ("direction",{"symbol":"AAA","side":"LONG","price":10,"score":90,"intraday_alignment":1,"intraday_detail":["15m:1 ROC +0.5%"]}),
        ("direction",{"symbol":"AAA","side":"SHORT","price":10,"score":88,"intraday_alignment":-1,"intraday_detail":["15m:-1 ROC -0.5%"]}),
        ("trend",{"symbol":"AAA","side":"LONG","price":10,"score":85}),
    ]
    assert top_scanner._merge(rows)==[]


def test_two_concordant_families_keep_one_opposing_family_as_visible_conflict():
    rows=[
        ("direction",{"symbol":"AAA","side":"LONG","price":10,"score":90,"intraday_alignment":1,"intraday_detail":["15m:1 ROC +0.5%"]}),
        ("trend",{"symbol":"AAA","side":"LONG","price":10,"score":85}),
        ("candle",{"symbol":"AAA","side":"SHORT","price":10,"score":80}),
    ]
    merged=top_scanner._merge(rows)
    assert len(merged)==1
    assert merged[0]["side"]=="LONG"
    assert merged[0]["independent_confirmations"]==2
    assert merged[0]["conflicts"]==["candle: direzione opposta"]
    assert "contraria" in merged[0]["selection_note"]



def test_top_story_discloses_opposing_motor_instead_of_hiding_it():
    candidate={"symbol":"XYZ","side":"LONG","score":70,
               "evidence":[("direction",{"score":80,"roc5":2.0,"volume_ratio":1.2},"LONG")],
               "conflicts":["candle: direzione opposta"]}
    levels={"price":100.0,"target":106.0,"stop":97.0,"eta":5,"kind":"ATR test","rr":2.0}
    narrative=top_scanner._story(candidate,levels)
    assert "conferme contrarie" in narrative
    assert "consenso non è unanime" in narrative



def test_final_deep_review_uses_multi_timeframe_report_and_updates_status(monkeypatch):
    import technical_analysis
    frames={tf:{"direction":"BULL","rsi":61.5,"macd_hist":0.4,"volume_ratio":1.3}
            for tf in ("Weekly","Daily","4H","1H","15m","5m","1m")}
    report={"side":"LONG","valid":6,"quality":"buona","missing":[],
            "stats":frames,"consob_pnc":{"available":False}}
    monkeypatch.setattr(technical_analysis,"analyze",lambda symbol:(report,None))
    candidate={"symbol":"XYZ","side":"LONG","score":80,"families":{"direction","trend"}}
    result=top_scanner._deep_review(candidate)
    assert result["deep_analysis"]["status"]=="CONFERMA MULTI-TF PIENA"
    assert result["deep_analysis"]["timeframes"]["Daily"]=="BULL"
    assert result["score"]==80
    assert "RSI Daily 61.5" in result["deep_analysis"]["note"]



def test_final_review_labels_full_but_conflicting_timeframes_correctly(monkeypatch):
    import technical_analysis
    frames={tf:{"direction":("BULL" if tf in ("Weekly","Daily","4H") else "BEAR"),
                "rsi":48.0,"macd_hist":-0.1,"volume_ratio":1.0}
            for tf in ("Weekly","Daily","4H","1H","15m","5m","1m")}
    report={"side":"NO TRADE","valid":6,"quality":"buona","missing":[],
            "stats":frames,"consob_pnc":{"available":False}}
    monkeypatch.setattr(technical_analysis,"analyze",lambda symbol:(report,None))
    candidate={"symbol":"XYZ","side":"LONG","score":80,"families":{"direction","trend"}}
    result=top_scanner._deep_review(candidate)
    assert result["deep_analysis"]["status"]=="TIMEFRAME DISCORDANTI (6/6)"
    assert result["deep_analysis"]["eligible"] is False
    assert result["score"]==80



def test_run_top_excludes_candidate_invalidated_by_final_multi_timeframe_review(monkeypatch):
    candidate={"symbol":"JPM","side":"SHORT","score":84,
               "families":{"direction","candle"},"sources":{},
               "evidence":[("direction",{"score":80},"SHORT"),
                           ("candle",{"score":82},"SHORT")],
               "conflicts":[],"price":317.7}
    levels={"price":317.7,"target":307.13,"stop":329.5,"eta":2,
            "kind":"ATR test","rr":0.9,"frame":None}
    monkeypatch.setattr(top_scanner,"_collect",lambda:[])
    monkeypatch.setattr(top_scanner,"_collect_top_context",lambda:(None,""))
    monkeypatch.setattr(top_scanner,"_merge",lambda *args:[candidate])
    monkeypatch.setattr(top_scanner,"_levels",lambda _:levels)
    monkeypatch.setattr(indicator_scanners,"indicator_confirmation",
                        lambda *args,**kwargs:{"available":False,"adjustment":0,"note":"test"})
    monkeypatch.setattr(volume_profile_vwap,"confirmation",
                        lambda *args,**kwargs:{"available":False,"adjustment":0,"note":"test"})
    monkeypatch.setattr(mrc_top,"reconcile",lambda candidates,limit=10:{"input_count":len(candidates),"shortlist":[]})
    monkeypatch.setattr(top_scanner,"_deep_review",
                        lambda item:(item.update(deep_analysis={
                            "eligible":False,"status":"TIMEFRAME DISCORDANTI (6/6)",
                            "note":"NO TRADE: timeframe decisionali non concordi"}) or item))
    import top_registry
    monkeypatch.setattr(top_registry,"record_top_cycle",lambda *args,**kwargs:None)
    report,path=top_scanner.run_top()
    assert path is None
    assert "TOP TEN — NESSUN SETUP OPERATIVO VALIDO" in report
    assert "ESCLUSI DOPO REVISIONE MULTI-TF" in report
    assert "JPM SHORT" in report
    assert "SETUP CON CONFERME" not in report
    assert "Prezzo 317.700" not in report


def test_potential_fallback_requires_explicit_aligned_15m_and_reuses_snapshot():
    records = [
        ("direction", {
            "symbol": "AAA", "side": "LONG", "price": 10, "score": 82,
            "stop": 9, "target2": 12, "intraday_alignment": 1,
            "intraday_detail": ["15m:1 ROC +1.2%", "5m:1 ROC +0.4%"],
        }),
        ("direction", {
            "symbol": "BBB", "side": "LONG", "price": 20, "score": 90,
            "stop": 19, "target2": 22, "intraday_alignment": 1,
            "intraday_detail": ["5m:1 ROC +0.5%"],
        }),
        ("direction", {
            "symbol": "CCC", "side": "LONG", "price": 30, "score": 91,
            "stop": 29, "target2": 32, "intraday_alignment": -1,
            "intraday_detail": ["15m:-1 ROC -1.0%"],
        }),
    ]
    result = top_scanner._potential_candidates(records)
    assert [x["symbol"] for x in result] == ["AAA"]
    assert result[0]["independent_confirmations"] == 1
    assert result[0]["potential_label"].startswith("IN OSSERVAZIONE")
    levels = top_scanner._potential_levels(result[0])
    assert levels["rr"] == 2
    assert levels["source_validated"] is False


def test_potential_fallback_rejects_opposite_15m_directions_for_same_symbol():
    records = [
        ("direction", {"symbol": "DUAL", "side": "LONG", "price": 10, "score": 80,
                       "stop": 9, "target2": 12, "intraday_alignment": 1,
                       "intraday_detail": ["15m:1 ROC +1%"]}),
        ("direction", {"symbol": "DUAL", "side": "SHORT", "price": 10, "score": 85,
                       "stop": 11, "target2": 8, "intraday_alignment": -1,
                       "intraday_detail": ["15m:-1 ROC -1%"]}),
    ]
    assert top_scanner._potential_candidates(records) == []


def test_weak_incomplete_candidates_are_separate_from_top_fallback():
    records = [
        ("direction", {"symbol": "WEAK", "side": "LONG", "score": 62,
                       "intraday_alignment": 1, "intraday_detail": ["5m:1 ROC +0.2%"]}),
        ("direction", {"symbol": "VALID", "side": "LONG", "score": 80,
                       "intraday_alignment": 1, "intraday_detail": ["15m:1 ROC +0.8%"]}),
    ]
    weak = top_scanner._weak_watchlist(records)
    assert [x["symbol"] for x in weak] == ["WEAK"]
    assert "15m" in weak[0]["reason"]


def test_collect_skips_candlestick_chart_and_dataframe_payload_for_top(monkeypatch):
    called = {}
    monkeypatch.setattr(directional_screener, "screen", lambda *a, **k: [])
    monkeypatch.setattr(trend_scanner, "scan", lambda *a, **k: [])
    monkeypatch.setattr(trend_scanner, "scan_recent_breakouts", lambda *a, **k: [])
    def candles(*args, **kwargs):
        called.update(kwargs)
        return []
    monkeypatch.setattr(candlestick_scanner, "scan_candles", candles)
    monkeypatch.setattr(fake_scanner, "scan", lambda *a, **k: [])
    monkeypatch.setattr(top_scanner, "_top_equity_universe", lambda: ["AAA", "BBB"])
    top_scanner._collect()
    assert called == {
        "generate_charts": False,
        "include_chart_data": False,
        "symbols": ["AAA", "BBB"],
    }


def test_merge_requires_aligned_closed_15m_before_consensus_can_enter_top():
    trend=("trend",{"symbol":"AAA","side":"LONG","price":10,"score":90})
    direction_without_15m=("direction",{"symbol":"AAA","side":"LONG","price":10,"score":90,
                                        "intraday_alignment":1,"intraday_detail":["5m:1 ROC +0.5%"]})
    assert top_scanner._merge([direction_without_15m,trend])==[]
    direction_with_15m=("direction",{"symbol":"AAA","side":"LONG","price":10,"score":90,
                                     "intraday_alignment":1,"intraday_detail":["15m:1 ROC +0.5%"]})
    assert len(top_scanner._merge([direction_with_15m,trend]))==1


def test_collect_attaches_direction_requested_side_to_screener_records(monkeypatch):
    monkeypatch.setattr(directional_screener,"screen",
                        lambda side,*args,**kwargs:[{"symbol":"AAA","price":10,"score":80}])
    monkeypatch.setattr(trend_scanner,"scan",lambda *a,**k:[])
    monkeypatch.setattr(trend_scanner,"scan_recent_breakouts",lambda *a,**k:[])
    monkeypatch.setattr(candlestick_scanner,"scan_candles",lambda *a,**k:[])
    monkeypatch.setattr(fake_scanner,"scan",lambda *a,**k:[])
    rows=top_scanner._collect()
    directional=[item for source,item in rows if source=="direction"]
    assert {item["side"] for item in directional}=={"LONG","SHORT"}


def test_candle_reserve_does_not_accept_5m_as_substitute_for_15m():
    patterns={"4h":{"strength":3,"age_min":12},"5m":{"strength":2,"age_min":3}}
    item={"symbol":"NO15","side":"LONG","price":25.2,"score":88,
          "patterns":patterns,"agree":["4h","5m"],"opp":[]}
    assert top_scanner._reserve_candle_candidates([("candle",item)])==[]


def test_collect_passes_filtered_equity_universe_to_candlestick_scanner(monkeypatch):
    monkeypatch.setattr(top_scanner, "_top_equity_universe", lambda: ["AAA", "BBB"])
    monkeypatch.setattr(directional_screener, "screen", lambda *args, **kwargs: [])
    monkeypatch.setattr(trend_scanner, "scan", lambda *args, **kwargs: [])
    monkeypatch.setattr(trend_scanner, "scan_recent_breakouts", lambda *args, **kwargs: [])
    monkeypatch.setattr(fake_scanner, "scan", lambda *args, **kwargs: [])
    captured = {}
    monkeypatch.setattr(candlestick_scanner, "scan_candles",
                        lambda *args, **kwargs: (captured.update(kwargs) or []))
    assert top_scanner._collect() == []
    assert captured["symbols"] == ["AAA", "BBB"]
