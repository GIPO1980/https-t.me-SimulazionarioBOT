import numpy as np
import pandas as pd



def _synthetic_ohlc():
    idx=pd.date_range("2025-01-01",periods=140,freq="D",tz="UTC")
    close=pd.Series(np.linspace(80,130,len(idx)),index=idx)
    return pd.DataFrame({
        "Open":close-0.25,
        "High":close+1.2,
        "Low":close-1.1,
        "Close":close,
        "Volume":np.full(len(idx),1000),
    },index=idx)


def test_top_indicator_overlay_is_bounded_and_explanatory(monkeypatch):
    frame=_synthetic_ohlc()
    frame.attrs.update(stamp="2025-05-20 00:00 UTC",age_min=0,source="test")
    monkeypatch.setattr(indicators,"_frame",lambda *args,**kwargs:frame)
    result=indicators.indicator_confirmation("MOCK","LONG")
    assert result["available"] is True
    assert -5 <= result["adjustment"] <= 5
    assert "Ichimoku" in result["note"]
    assert "Bollinger" in result["note"]
    assert result["cloud_state"] in {"above","below","inside"}


def test_top_indicator_overlay_rejects_invalid_direction():
    result=indicators.indicator_confirmation("MOCK","SIDEWAYS")
    assert result["available"] is False
    assert result["adjustment"] == 0


def test_cloud_report_explains_kumo_edges_and_forward_conditions(monkeypatch):
    frame=_synthetic_ohlc()
    frame.attrs.update(stamp="2025-05-20 00:00 UTC",age_min=0,source="test")
    monkeypatch.setattr(indicators,"_frame",lambda *args,**kwargs:frame)
    monkeypatch.setattr(indicators,"_save_cloud_chart",lambda *args,**kwargs:"/tmp/fake-cloud.png")
    daily={"rsi":55.6,"macd_hist":0.2,"trendline":"discendente","volume_ratio":1.14}
    report={"side":"NO TRADE","valid":3,"quality":"parziale"}
    monkeypatch.setattr(indicators,"_multi_scanner",lambda symbol:(report,daily,None))
    text,path=indicators.cloud("MOCK")
    assert "bordo inferiore" in text and "bordo superiore" in text
    assert "ASPETTATIVA" in text and "bias positivo" in text
    assert "rientro nella Kumo" in text
    assert "Scarto Tenkan−Kijun" in text
    assert "divario di momentum" in text and "NON un target" in text
    assert "RSI giornaliero 55.6" in text
    assert "volumi 1.14× media" in text


def test_indicator_chart_theme_is_white_with_dark_labels():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots()
    indicators._theme(ax,"Test","subtitle")
    assert ax.get_facecolor()[:3] == (1.0,1.0,1.0)
    assert fig.get_facecolor()[:3] == (1.0,1.0,1.0)
    plt.close(fig)
