import sqlite3

import pytest



def _db(path, m1=False):
    conn = sqlite3.connect(path)
    conn.executescript("""
      CREATE TABLE instruments(id TEXT PRIMARY KEY, name TEXT, isin TEXT, source_ticker TEXT, source_status TEXT);
      CREATE TABLE listings(id TEXT PRIMARY KEY, instrument_id TEXT, ticker TEXT, market TEXT, currency TEXT,
        quote_type TEXT, listing_kind TEXT, origin TEXT, mapping_status TEXT, provider_status TEXT,
        approved INTEGER, evidence TEXT, last_check TEXT);
    """)
    conn.execute("INSERT INTO instruments VALUES('I1','Example','ISIN1','EXM','REVIEW')")
    conn.execute("INSERT INTO listings VALUES('L1','I1','EXM','XETR','EUR','EQUITY','PRIMARY','CATALOG','REVIEW_REQUIRED','PROVIDER_DATA_OK_REVIEW_IDENTITY',0,'{}','')")
    if m1:
        conn.executescript("""
          CREATE TABLE M1WEEK_BARS_V2(listing_id TEXT,timestamp TEXT,open REAL,high REAL,low REAL,close REAL,volume REAL);
          CREATE TABLE M1WEEK_STAGING_V2(listing_id TEXT,timestamp TEXT,open REAL,high REAL,low REAL,close REAL,volume REAL);
        """)
        conn.execute("INSERT INTO M1WEEK_BARS_V2 VALUES('L1','2026-12-18T10:00:00Z',10,11,9,10.5,100)")
        conn.execute("INSERT INTO M1WEEK_STAGING_V2 VALUES('L1','2026-12-18T10:01:00Z',10,11,9,10.5,100)")
    else:
        conn.executescript("""
          CREATE TABLE bars(listing_id TEXT,timeframe TEXT,timestamp TEXT,open REAL,high REAL,low REAL,close REAL,adj_close REAL,volume REAL);
        """)
        conn.execute("INSERT INTO bars VALUES('L1','1d','2026-12-18T00:00:00Z',10,11,9,10.5,10.5,100)")
    conn.commit()
    conn.close()


def test_adapter_reads_daily_and_canonical_m1_but_keeps_staging_separate(tmp_path):
    daily, m1 = tmp_path / "daily.sqlite", tmp_path / "m1.sqlite"
    _db(daily)
    _db(m1, m1=True)
    with MSCYFData(daily, m1) as data:
        assert data.get_daily("L1")[0]["close"] == 10.5
        canonical = data.get_m1("L1")
        assert len(canonical) == 1
        assert canonical[0]["timestamp"] == "2026-12-18T10:00:00Z"
        assert data.get_m1("L1", start="2026-12-18T10:01:00Z") == []
        assert data.get_m1("L1", end="2026-12-18T09:59:00Z") == []
        assert data.get_m1_staging("L1")[0]["data_status"] == "NOT_CERTIFIED"
        assert data.resolve_ticker("EXM")[0]["listing_id"] == "L1"

    with MSCYFScannerBridge(MSCYFData(daily, m1)) as bridge:
        bundle = bridge.get_bundle("L1")
        assert bundle["availability"] == "M1_ONLY"
        assert len(bundle["m1_canonical"]) == 1
        assert bundle["m1_staging"] == []
        assert bundle["m1_staging_status"] == "NOT_PRESENT"


def test_adapter_connections_are_read_only(tmp_path):
    daily, m1 = tmp_path / "daily.sqlite", tmp_path / "m1.sqlite"
    _db(daily)
    _db(m1, m1=True)
    with MSCYFData(daily, m1) as data:
        with pytest.raises(sqlite3.OperationalError):
            data._m1.execute("DELETE FROM M1WEEK_BARS_V2")


def test_resolver_never_picks_first_of_ambiguous_ticker(tmp_path):
    daily, m1 = tmp_path / "daily.sqlite", tmp_path / "m1.sqlite"
    _db(daily)
    _db(m1, m1=True)
    with sqlite3.connect(daily) as conn:
        conn.execute("INSERT INTO instruments VALUES('I2','Example 2','ISIN2','EXM','REVIEW')")
        conn.execute("INSERT INTO listings VALUES('L2','I2','EXM','MIL','EUR','EQUITY','PRIMARY','CATALOG','REVIEW_REQUIRED','PROVIDER_DATA_OK_REVIEW_IDENTITY',0,'{}','')")
    with MSCYFScannerBridge(MSCYFData(daily, m1)) as bridge:
        assert bridge.resolve("EXM")["status"] == "AMBIGUOUS"
        assert bridge.resolve("EXM")["listing_id"] is None
