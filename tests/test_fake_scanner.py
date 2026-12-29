import pandas as pd

def test_detects_upside_false_break_and_close_back_inside():
    rows=[]
    for i in range(20):
        rows.append({"Open":10,"High":10.2,"Low":9.8,"Close":10,"Volume":100})
    rows.append({"Open":10,"High":10.5,"Low":9.9,"Close":10.1,"Volume":250})
    f=pd.DataFrame(rows,index=pd.date_range("2026-01-01",periods=len(rows),freq="5min"))
    result=detect_frame("TEST",f)
    assert result and result[0]["side"]=="SHORT"
    assert result[0]["level"]==10.2 and result[0]["reentry"]==10.1

def test_no_event_when_break_holds_outside():
    rows=[{"Open":10,"High":10.2,"Low":9.8,"Close":10,"Volume":100} for _ in range(20)]
    rows.append({"Open":10.3,"High":10.5,"Low":10.25,"Close":10.4,"Volume":200})
    assert detect_frame("TEST",pd.DataFrame(rows))==[]

def test_archive_is_append_only_and_deduplicates(tmp_path):
    e={"symbol":"TEST","timestamp":"2026-01-01T10:00","side":"SHORT","level":10}
    p=tmp_path/"fake.jsonl"
    assert append_events([e],p)==1
    assert append_events([e],p)==0
    assert len(read_archive(p))==1
