import numpy as np
import pandas as pd

import volume_profile_vwap as vp


def _intraday():
    # Four regular-session groups with an upward drift and positive volume.
    idx=[]
    for day in pd.date_range("2026-01-05",periods=4,freq="B",tz="America/New_York"):
        idx.extend(pd.date_range(day.replace(hour=9,minute=30),periods=26,freq="15min"))
    close=pd.Series(np.linspace(100,106,len(idx)),index=pd.DatetimeIndex(idx))
    frame=pd.DataFrame({"Open":close-.1,"High":close+.3,"Low":close-.3,
                        "Close":close,"Volume":np.full(len(idx),1200.0)},index=close.index)
    frame.attrs["age_min"]=5
    frame.attrs["stamp"]="synthetic"
    return frame


def test_vwap_profile_returns_levels_and_bounded_confirmation():
    result=vp.calculate(_intraday(),"LONG")
    assert result["available"]
    assert result["vwap"]>0 and result["poc"]>0
    assert result["val"]<=result["poc"]<=result["vah"]
    assert result["adjustment"] in (-2,0,2)
    assert "VWAP sessione" in result["note"]
    assert "POC" in result["note"]


def test_vwap_profile_excludes_stale_intraday_data():
    frame=_intraday()
    frame.attrs["age_min"]=240
    result=vp.calculate(frame,"LONG")
    assert not result["available"]
    assert result["adjustment"]==0
    assert "datato" in result["note"]


def test_vwap_profile_does_not_claim_direction_from_poc_alone():
    result=vp.calculate(_intraday(),"SIDEWAYS")
    assert not result["available"]
    assert result["adjustment"]==0
