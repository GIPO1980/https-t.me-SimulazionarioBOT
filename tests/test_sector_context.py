from sector_context import sector_implications, format_sector_implications


def test_context_output_is_compact_and_has_conditional_sector_analysis():
    context={"bias":"risk-on moderato","score":67,"asof":"now","bnp":{"pages_ok":4,"fetched_at":"fresh"},
      "groups":{"Materie prime":{"WTI":{"change":2.1,"short":0.8,"stamp":"verbose timestamp","source":"Yahoo"}},
                "USA e futures":{"Nasdaq future":{"change":1.2,"short":0.6}},
                "Settori USA":{"Energia":{"change":1.4},"Tecnologia":{"change":1.0}}}}
    output=cs.format_context(context)
    assert "WTI +2.10% · Yahoo · 5 sedute" in output
    assert "WTI +2.10% · intraday" not in output
    assert "verbose timestamp" not in output
    assert "produttori" in output
    assert "trasporti" in output
    assert "XLE" in output


def test_oil_move_is_a_driver_not_a_sector_return():
    context={"groups":{"Materie prime":{"WTI":{"change":2.0},"Brent":{"change":1.8}}}}
    notes=sector_implications(context)
    oil=next(x for x in notes if x["sector"]=="Input WTI")
    assert oil["stance"]=="misto"
    assert "upstream" in oil["text"]
    assert "non è rendimento settoriale" in oil["text"]


def test_sector_overlay_sign_matches_long_short():
    context={"groups":{"USA e futures":{"Nasdaq 100":{"short":2.0}},
                     "Settori USA":{"Tecnologia":{"short":3.0},"Semiconduttori":{"short":4.0}}}}
    long_adj,_=cs.ticker_overlay("NVDA",context,"LONG")
    short_adj,_=cs.ticker_overlay("NVDA",context,"SHORT")
    assert long_adj>0
    assert short_adj<0
