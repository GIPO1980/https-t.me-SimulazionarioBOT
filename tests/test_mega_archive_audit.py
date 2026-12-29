from mega_archive_audit import _parse_sha_manifest, audit_mega_readonly, format_mega_audit


def test_sha256sum_manifest_parses_nested_paths():
    raw = (
        b"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef  "
        b"daily/AAA.parquet\n"
    )
    parsed = _parse_sha_manifest(raw)
    assert parsed == {
        "daily/AAA.parquet":
        "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
    }


def test_audit_stops_without_rclone_config(monkeypatch):
    monkeypatch.delenv("RCLONE_CONFIG", raising=False)
    report = audit_mega_readonly()
    assert report["status"] == "BLOCKED"
    assert "non configurata" in report["reason"]


def test_report_never_exposes_config_values_or_paths():
    report = {
        "status": "PARTIAL",
        "rclone_version": "1.76.0",
        "config": "presente (valore non esposto)",
        "paths": [],
    }
    text = format_mega_audit(report)
    assert "valore non esposto" in text
    assert "password" not in text.lower()
