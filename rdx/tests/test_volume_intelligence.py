import sqlite3
import numpy as np
import pandas as pd
from rdx.engine.volume_intelligence import analyze_volume, persist_sample


def frame(n=160):
    idx=pd.date_range('2026-12-01 08:00',periods=n,freq='5min',tz='UTC')
    close=100+np.cumsum(np.sin(np.arange(n)/5)*0.08+0.01)
    vol=1000+100*np.sin(np.arange(n)/7)+np.arange(n)%11*8
    vol[-1]=vol[-1]*3
    return pd.DataFrame({'open':close-0.03,'high':close+0.12,'low':close-0.12,'close':close,'volume':vol},index=idx)


def test_volume_metrics_are_finite_and_classified():
    r=analyze_volume(frame())
    assert r['bars']==160
    assert r['rvol20'] is not None and r['rvol20']>0
    assert r['participation'] in {'HIGH_PARTICIPATION','ABOVE_NORMAL','NORMAL_PARTICIPATION','LOW_PARTICIPATION','INSUFFICIENT_BASELINE'}
    assert r['volume_anomaly'] in {'VOLUME_SPIKE','VOLUME_CONTRACTION','NO_EXTREME_ANOMALY','NOT_ASSESSABLE'}
    assert r['up_volume20']>=0 and r['down_volume20']>=0


def test_volume_analysis_discloses_ohlcv_proxy_limit():
    assert 'non equivale' in analyze_volume(frame())['interpretation']


def test_persist_sample_is_idempotent_and_preserves_bar_count(tmp_path):
    f=frame(60); db=tmp_path/'rdx.sqlite3'
    a=persist_sample('STLAM.MI',f,db_path=db)
    b=persist_sample('STLAM.MI',f,db_path=db)
    assert a['sample_id']==b['sample_id']
    con=sqlite3.connect(db)
    assert con.execute('select count(*) from samples').fetchone()[0]==1
    assert con.execute('select count(*) from bars').fetchone()[0]==60
    con.close()


def test_same_bars_different_symbol_create_separate_samples(tmp_path):
    f=frame(30); db=tmp_path/'rdx.sqlite3'
    a=persist_sample('STLAM.MI',f,db_path=db)
    b=persist_sample('OTHER.MI',f,db_path=db)
    assert a['sample_id']!=b['sample_id']
