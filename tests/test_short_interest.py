import short_interest as si

class FakeResponse:
    def raise_for_status(self): pass
    def json(self):
        return [
            {"symbolCode":"QTEX","settlementDate":"2026-11-13",
             "currentShortPositionQuantity":3837475,"previousShortPositionQuantity":3579634,
             "changePercent":7.2,"changePreviousNumber":257841,
             "averageDailyVolumeQuantity":3500000,"daysToCoverQuantity":1.09},
            {"symbolCode":"OTHER","settlementDate":"2026-11-13","currentShortPositionQuantity":99}
        ]

def test_finra_short_interest_normalizes_and_calculates_context(monkeypatch):
    monkeypatch.setattr(si.requests,"post",lambda *a,**k:FakeResponse())
    out=si.get_short_interest("qtex")
    assert out["available"]
    assert out["shares_short"]==3837475
    assert out["change_pct"]==7.2
    assert out["days_to_cover"]==1.09
    assert "Nessun indicatore" in out["squeeze_risk"]

def test_finra_no_matching_ticker_is_not_zero_short(monkeypatch):
    class Empty(FakeResponse):
        def json(self): return []
    monkeypatch.setattr(si.requests,"post",lambda *a,**k:Empty())
    out=si.get_short_interest("MISSING")
    assert not out["available"]
    assert "nessun record" in out["reason"]
