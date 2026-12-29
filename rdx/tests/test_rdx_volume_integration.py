import numpy as np
import pandas as pd


def test_rdx_source_has_volume_and_archive_hooks():
    from pathlib import Path
    s=Path('rdx_strategy_pro.py').read_text(encoding='utf-8')
    assert 'analyze_volume(f)' in s
    assert 'archive: bool = False' in s
    assert 'VOLUME INTELLIGENCE · PARTECIPAZIONE' in s
    d=Path('telegram_discovery.py').read_text(encoding='utf-8')
    assert 'item.get(\"display_name\") or symbol, None, True' in d


def test_volume_metrics_consistent_with_dataframe():
    from rdx.engine.volume_intelligence import analyze_volume
    n=80; idx=pd.date_range('2026-12-01',periods=n,freq='5min',tz='UTC')
    close=np.linspace(10,11,n)
    f=pd.DataFrame({'open':close-.01,'high':close+.02,'low':close-.02,'close':close,'volume':np.full(n,100.)},index=idx)
    r=analyze_volume(f)
    assert r['last_volume']==100.0
    assert abs(r['rvol20']-1.0)<1e-9
