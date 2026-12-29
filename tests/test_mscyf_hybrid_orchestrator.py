import pandas as pd
import mscyf_hybrid_orchestrator as hybrid


class FakeBridge:
    def __init__(self, status="RESOLVED"):
        self.status = status
        self.calls = []
    def resolve(self, ticker):
        self.calls.append(("resolve", ticker))
        return {"status": self.status, "listing_id": "L1" if self.status == "RESOLVED" else None,
                "identity_status": "IDENTITY_REVIEW_REQUIRED"}
    def get_bundle(self, listing_id, *args):
        self.calls.append(("bundle", listing_id))
        return {"m1_canonical": [{"timestamp":"2026-12-19T10:00:00Z","open":10,"high":11,
                 "low":9,"close":10,"volume":100}], "daily":[], "hourly":[]}
    def close(self):
        pass


def test_online_is_queried_even_when_listing_is_in_mscyf(monkeypatch):
    calls = []
    idx = pd.DatetimeIndex(["2026-12-19T10:00:00Z"])
    fresh = pd.DataFrame({"Open":[10],"High":[12],"Low":[9],"Close":[11],"Volume":[200]}, index=idx)
    class Result:
        status = "ONLINE_PROVIDER_ONLY"
        frame = fresh
    monkeypatch.setattr(hybrid, "interrogate_online", lambda ticker, intervals: calls.append((ticker, intervals)) or {"1m":Result()})
    bridge = FakeBridge()
    result = hybrid.MSCYFHybridOrchestrator(bridge).load("EXM", intervals=("1m",))
    assert calls == [("EXM", ("1m",))]
    assert result["resolver_status"] == "RESOLVED"
    assert result["freshness"] == "ONLINE_1M_UPDATED_IN_MEMORY"
    assert len(result["m1"]) == 1
    assert result["m1"].iloc[0]["Close"] == 11
    assert result["persistence"] == "MEMORY_ONLY"


def test_online_is_still_queried_when_listing_is_absent(monkeypatch):
    calls = []
    class Result:
        status = "ONLINE_NO_DATA"
        frame = pd.DataFrame()
    monkeypatch.setattr(hybrid, "interrogate_online", lambda ticker, intervals: calls.append(ticker) or {"1m":Result()})
    result = hybrid.MSCYFHybridOrchestrator(FakeBridge("NOT_FOUND")).load("OUT", intervals=("1m",))
    assert calls == ["OUT"]
    assert result["listing_id"] is None
    assert result["freshness"] == "ONLINE_NO_DATA"



def test_non_premium_uses_online_historical_context_and_today_1m(monkeypatch):
    calls = []
    idx = pd.DatetimeIndex(["2026-12-19T10:00:00Z"])
    frame = pd.DataFrame(
        {"Open": [10], "High": [11], "Low": [9], "Close": [10], "Volume": [100]},
        index=idx,
    )

    class Result:
        status = "ONLINE_PROVIDER_ONLY"
        def __init__(self):
            self.frame = frame

    def fake(ticker, intervals):
        calls.append((ticker, intervals))
        return {tf: Result() for tf in intervals}

    monkeypatch.setattr(hybrid, "_premium_catalog_symbols", lambda: set())
    monkeypatch.setattr(hybrid, "interrogate_online", fake)
    result = hybrid.MSCYFHybridOrchestrator(FakeBridge("NOT_FOUND")).load("OUT")

    assert calls == [("OUT", ("1d", "1h", "1m"))]
    assert result["universe"] == "NON_PREMIUM"
    assert result["history_source"] == "ONLINE_PROVIDER"
    assert result["daily"].equals(frame)
    assert result["hourly"].equals(frame)
    assert result["today_1m_status"] == "ONLINE_PROVIDER_ONLY"


def test_premium_never_falls_back_to_online_historical_context(monkeypatch):
    calls = []

    class Result:
        status = "ONLINE_PROVIDER_ONLY"
        frame = pd.DataFrame()

    def fake(ticker, intervals):
        calls.append((ticker, intervals))
        return {"1m": Result()}

    monkeypatch.setattr(hybrid, "_premium_catalog_symbols", lambda: {"PREM"})
    monkeypatch.setattr(hybrid, "interrogate_online", fake)
    orchestrator = hybrid.MSCYFHybridOrchestrator(FakeBridge("NOT_FOUND"))
    result = orchestrator.load("PREM")

    assert calls == [("PREM", ("1m",))]
    assert result["universe"] == "PREMIUM"
    assert result["history_source"] == "MSCYF_UNAVAILABLE"
    assert result["history_status"] == "PREMIUM_ARCHIVE_UNAVAILABLE"
    assert result["daily"].empty
