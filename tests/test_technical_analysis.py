import numpy as np
import pandas as pd
from technical_analysis import stats,resample_4h

def sample(n=160):
    idx=pd.date_range("2025-01-01",periods=n,freq="h",tz="UTC")
    close=np.linspace(100,130,n)+np.sin(np.arange(n)/4)
    return pd.DataFrame({"Open":close-.2,"High":close+1,"Low":close-1,"Close":close,"Volume":np.full(n,1000)},index=idx)

def test_indicators_and_fibonacci():
    x=stats(sample())
    assert x["ok"] and x["direction"]=="BULL" and "61.8%" in x["fib"] and x["volume_ratio"]>0

def test_four_hour_resampling():
    x=resample_4h(sample())
    assert x is not None and len(x)<=40 and set(["Open","High","Low","Close","Volume"]).issubset(x.columns)


def test_daily_fetch_uses_stooq_only_when_yahoo_unavailable(monkeypatch):
    import technical_analysis as ta
    class YahooEmpty:
        def history(self, **kwargs):
            return pd.DataFrame()
    class FakeTicker:
        def __init__(self, symbol):
            self.symbol = symbol
        def history(self, **kwargs):
            return YahooEmpty().history(**kwargs)
    class FakeYahoo:
        Ticker = FakeTicker
    backup = sample(160).rename_axis("Date")
    backup.attrs["source"] = "Stooq EOD (backup)"
    import market_data_hub as hub
    hub.clear_cache()
    monkeypatch.setattr(ta, "yf", FakeYahoo)
    monkeypatch.setattr(hub, "_provider_history", lambda *args, **kwargs: pd.DataFrame())
    monkeypatch.setattr(ta, "_stooq_daily", lambda symbol: backup.copy())
    got = ta.fetch("QTEX", "2y", "1d")
    assert got is not None and got.attrs["source"] == "Stooq EOD (backup)"


def test_wyckoff_report_shows_confirmed_count_and_eight_items():
    from technical_analysis import wyckoff
    data=sample(160)
    result=stats(data)
    lines=wyckoff(data,result)
    assert lines[0].startswith("📊 *Wyckoff:")
    assert "/8 conferme*" in lines[0]
    assert len(lines)==9
    assert all("euristica" not in line.lower() for line in lines)


def test_projection_price_axis_has_ten_inner_ticks_per_major_gap():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from projections import _price_axis_ticks
    fig,ax=plt.subplots()
    ax.set_ylim(10,20)
    _price_axis_ticks(ax)
    major=ax.get_yticks()
    minor=ax.yaxis.get_minorticklocs()
    for low,high in zip(major[:-1],major[1:]):
        inner=[v for v in minor if low < v < high]
        assert len(inner)==10
    plt.close(fig)
