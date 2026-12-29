import pytest
from m15_market_fabric_bootstrap import DatabaseBootstrapError,bootstrap_market_fabric

def test_database_creation_requires_two_explicit_gates(tmp_path,monkeypatch):
    monkeypatch.delenv("M15_ALLOW_DB_CREATE",raising=False)
    with pytest.raises(DatabaseBootstrapError,match="confirmation"):
        bootstrap_market_fabric(tmp_path/"fabric.sqlite",confirm_create=False)
    with pytest.raises(DatabaseBootstrapError,match="must_be_YES"):
        bootstrap_market_fabric(tmp_path/"fabric.sqlite",confirm_create=True)
    assert not (tmp_path/"fabric.sqlite").exists()

def test_explicit_creation_builds_and_verifies_schema(tmp_path,monkeypatch):
    monkeypatch.setenv("M15_ALLOW_DB_CREATE","YES")
    result=bootstrap_market_fabric(tmp_path/"fabric.sqlite",confirm_create=True)
    assert result["status"]=="CREATED_AND_VERIFIED"
    assert result["verification"]["valid"] is True
    assert result["market_data_downloaded"] is False and result["mega_written"] is False

def test_existing_invalid_database_is_never_repaired(tmp_path,monkeypatch):
    import sqlite3
    monkeypatch.setenv("M15_ALLOW_DB_CREATE","YES")
    path=tmp_path/"fabric.sqlite";c=sqlite3.connect(path);c.execute("CREATE TABLE unrelated(x)");c.commit();c.close()
    result=bootstrap_market_fabric(path,confirm_create=True)
    assert result["status"]=="EXISTING_INVALID_NO_REPAIR"
    c=sqlite3.connect(path)
    assert c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()==[("unrelated",)]
    c.close()
