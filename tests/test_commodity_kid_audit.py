from datetime import datetime, timezone

import yaml

from commodity_kid_audit import audit_registry, parse_last_trading_day


def test_parse_only_explicit_last_trading_day():
    assert parse_last_trading_day("Ultimo giorno di negoziazione: 29/11/2026") == "2026-11-29"
    assert parse_last_trading_day("Last trading day - 30.12.2026") == "2026-12-30"
    assert parse_last_trading_day("Data di scadenza: 30/12/2026") is None


def test_missing_kid_url_stays_blocked_and_never_enables_collection(tmp_path):
    registry = tmp_path / "commodities.yaml"
    registry.write_text(yaml.safe_dump({
        "collection_enabled": False,
        "instruments": {
            "natural_gas": {
                "isin": "IT0005732695",
                "display_name": "Natural Gas",
                "kid_pdf_url": None,
                "status": "BLOCKED",
            }
        },
    }), encoding="utf-8")
    output = tmp_path / "audit.jsonl"

    rows = audit_registry(
        registry_path=registry,
        output_path=output,
        now=datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc),
    )

    assert rows[0]["status"] == "BLOCKED_KID_URL_MISSING"
    assert rows[0]["last_trading_day"] is None
    assert rows[0]["collection_enabled"] is False
    assert output.exists()


def test_kid_date_must_match_vorvel_last_trading_date(monkeypatch, tmp_path):
    import commodity_kid_audit

    registry = tmp_path / "commodities.yaml"
    registry.write_text(yaml.safe_dump({
        "collection_enabled": False,
        "instruments": {
            "natural_gas": {
                "isin": "IT0005732695",
                "display_name": "Natural Gas",
                "kid_pdf_url": "https://images.fineco.it/cert/IT0005732695_k.pdf",
                "vorvel_product_url": "https://vorvel.example/product",
                "last_trading_day": "2026-12-23",
                "last_trading_day_source": "Vorvel product detail",
                "candidate_future": {"contract_code": "NGF27"},
                "status": "BLOCKED",
            }
        },
    }), encoding="utf-8")

    class FakePage:
        text = "Data di fine negoziazioni 23/12/2026 Underlying NGF27 Status Active"
        def raise_for_status(self):
            return None

    class FakePdf:
        content = b"%PDF-1.7 fake-pdf"
        def raise_for_status(self):
            return None

    monkeypatch.setattr(commodity_kid_audit, "_pdf_text", lambda payload: "Ultimo giorno di negoziazione: 23/12/2026")
    def fake_get(url, **kwargs):
        return FakePage() if "vorvel" in url else FakePdf()

    rows = commodity_kid_audit.audit_registry(
        registry_path=registry,
        output_path=tmp_path / "audit.jsonl",
        now=datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc),
        get=fake_get,
    )
    assert rows[0]["status"] == "KID_VORVEL_CROSSCHECK_OK"
    assert rows[0]["last_trading_day"] == "2026-12-23"
    assert rows[0]["contract_mapping_match"] is True
    assert rows[0]["collection_enabled"] is False
