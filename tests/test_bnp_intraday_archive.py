import json
from datetime import datetime, timezone
import pytest


def test_record_preserves_capture_vs_provider_time_and_full_quote():
    snap={"fetched_at":"2026-11-26 08:45 UTC","pages_ok":2,"errors":["x"],
          "items":{"DAX":{"page":"Indici","price_text":"23000","change_pct":0.8,
          "source_stamp":"timestamp non individuato","url":"https://example.test","extra":"preserve-me"}},
          "raw_matches":[{"name":"DAX","page":"Overview","raw_row":"DAX | 23001 | +0.9%"}]}
    r=make_record(snap,datetime(2026,11,26,8,45,tzinfo=timezone.utc))
    assert r["captured_at"]=="2026-11-26T08:45:00+00:00"
    q=r["observations"][0]
    assert q["daily_change_pct"]==0.8
    assert q["source_timestamp_parsed"] is False
    assert q["raw_quote"]["extra"]=="preserve-me"
    assert r["raw_matches"][0]["raw_row"]=="DAX | 23001 | +0.9%"
    assert "not necessarily" in r["interpretation"]


def test_archive_is_append_only_idempotent_and_hash_chained(tmp_path):
    p=tmp_path/"bnp.jsonl"
    old=make_record({"items":{}},datetime(2026,1,1,tzinfo=timezone.utc))
    a=make_record({"items":{}},datetime(2026,11,25,tzinfo=timezone.utc))
    b=make_record({"items":{}},datetime(2026,11,26,tzinfo=timezone.utc))
    append_record(old,p,retention_days=1)
    append_record(a,p,retention_days=1)
    append_record(a,p,retention_days=1)
    append_record(b,p,retention_days=1)
    rows=[json.loads(s) for s in p.read_text().splitlines()]
    assert [x["captured_at"] for x in rows]==[old["captured_at"],a["captured_at"],b["captured_at"]]
    assert rows[0]["previous_hash"] is None
    assert rows[1]["previous_hash"]==rows[0]["record_hash"]
    assert rows[2]["previous_hash"]==rows[1]["record_hash"]
    assert verify_archive(p)==(True,3,[])


def test_archive_preserves_existing_malformed_line(tmp_path):
    p=tmp_path/"bnp.jsonl"
    p.write_text("legacy-corrupt-row" + chr(10),encoding="utf-8")
    record=make_record({"items":{}},datetime(2026,11,26,tzinfo=timezone.utc))
    append_record(record,p)
    rows=p.read_text(encoding="utf-8").splitlines()
    assert rows[0]=="legacy-corrupt-row"
    assert json.loads(rows[1])["captured_at"]==record["captured_at"]
    assert verify_archive(p)[0] is False


def test_empty_bnp_capture_is_rejected_before_archive_write():
    with pytest.raises(RuntimeError, match="zero priced rows"):
        validate_snapshot({
            "raw_matches": [],
            "page_diagnostics": {"Indici": {"http_status": 200, "table_rows": 0, "priced_rows": 0}},
        })


def test_bnp_capture_with_priced_rows_passes_validation():
    assert validate_snapshot({
        "raw_matches": [{"name": "DAX", "price_text": "25.000", "price_field": "previous_close"}],
    }) == 1
