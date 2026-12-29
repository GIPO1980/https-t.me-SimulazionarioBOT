import consob_short_positions as pnc

def test_consob_sum_matches_issuer_and_labels_delayed_pnc(monkeypatch):
    rows=[
        {"regulator":"CONSOB","issuer":"ACME SPA","isin":"IT0000000001","percentage":1.25,"position_date":"2026-11-20","status":"open"},
        {"regulator":"CONSOB","issuer":"ACME SPA","isin":"IT0000000001","percentage":0.75,"position_date":"2026-11-22","status":"open"},
        {"regulator":"FINRA","issuer":"ACME SPA","isin":"IT0000000001","percentage":90,"status":"open"},
        {"regulator":"CONSOB","issuer":"OTHER SPA","isin":"IT0000000002","percentage":4,"status":"open"},
    ]
    monkeypatch.setattr(pnc,"_load",lambda:(rows,"gen-test"))
    out=pnc.get_consob_short_positions("ACME.MI",issuer_name="ACME SPA",isin="IT0000000001")
    assert out["available"]
    assert out["aggregate_pct"]==2.0
    assert out["holders_count"]==2
    assert out["data_generation"]=="gen-test"
    assert "squeeze non automatico" in out["squeeze_risk"]

def test_no_issuer_match_is_not_reported_as_zero(monkeypatch):
    monkeypatch.setattr(pnc,"_load",lambda:([],"gen-empty"))
    out=pnc.get_consob_short_positions("UNKNOWN")
    assert not out["available"]
    assert "non abbinato" in out["reason"]
