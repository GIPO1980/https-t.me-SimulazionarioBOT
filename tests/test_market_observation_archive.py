import json
from datetime import datetime, timezone
from market_observation_archive import build_record, append_record


def test_record_keeps_bnp_and_delayed_quote_horizons_separate():
    context={"asof":"2026-11-26 15:00 UTC","bnp":{"fetched_at":"15:00 UTC","pages_ok":3,"errors":[]},
             "groups":{"USA e futures":{"S&P future":{"symbol":"ES=F","change":1.2,"short":0.3,
               "bnp_change_pct":1.8,"source":"BNP daily + Yahoo intraday","stamp":"14:45 UTC",
               "age_min":15,"bnp_stamp":"15:00"}}}}
    r=build_record(context,datetime(2026,11,26,15,tzinfo=timezone.utc))
    q=r["observations"][0]
    assert q["observed_change_pct"]==1.2
    assert q["short_change_pct"]==0.3
    assert q["bnp_daily_change_pct"]==1.8
    assert q["source_age_minutes"]==15
    assert "never inferred" in r["method_note"]


def test_archive_is_jsonl_idempotent_and_never_prunes_old_rows(tmp_path):
    path=tmp_path/"observations.jsonl"
    a={"captured_at":"a","observations":[]}
    b={"captured_at":"b","observations":[]}
    append_record(a,path,max_records=1)
    append_record(a,path,max_records=1)
    append_record(b,path,max_records=1)
    append_record({"captured_at":"c","observations":[]},path,max_records=1)
    rows=[json.loads(x) for x in path.read_text().splitlines()]
    assert [x["captured_at"] for x in rows]==["a","b","c"]
