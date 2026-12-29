import pandas as pd
import market_data_fallback as md


def test_stooq_symbol_mapping_uses_provider_market_suffixes():
    assert md.stooq_symbol("AAPL") == "aapl.us"
    assert md.stooq_symbol("STLAM.MI") == "stlam.it"
    assert md.stooq_symbol("AIR.PA") == "air.fr"
    assert md.stooq_symbol("BRK.B") == "brk-b.us"
    assert md.stooq_symbol("CL=F") is None


def test_stooq_daily_parses_csv_and_marks_source(monkeypatch):
    dates = pd.date_range(pd.Timestamp.now().normalize() - pd.Timedelta(days=40), periods=40, freq="D")
    csv = "Date,Open,High,Low,Close,Volume\n" + "\n".join(
        f"{day:%Y-%m-%d},10,11,9,10.5,1000" for day in dates
    )
    class Response:
        text = csv
        def raise_for_status(self): pass
    monkeypatch.setattr(md.requests, "get", lambda *a, **k: Response())
    md._CACHE.clear()
    frame = md.stooq_daily("AAPL", min_rows=35)
    assert frame is not None and len(frame) == 40
    assert frame.attrs["provider"] == "Stooq"
    assert frame.attrs["source"] == "Stooq EOD (fallback)"
    assert list(frame.columns) == ["Open", "High", "Low", "Close", "Volume"]
