from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "config" / "commodities_premium.yaml"


def test_four_commodity_identities_are_stable_and_product_mappings_are_versioned():
    config = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
    policy = config["identity_policy"]

    assert policy["stable_underlying_keys"] == [
        "natural_gas", "gold", "crude_oil", "silver"
    ]
    assert policy["isin_is_versioned_product_identifier"] is True
    assert policy["future_contract_is_versioned_mapping"] is True
    assert policy["auto_adopt_new_isin"] is False
    assert policy["auto_adopt_new_future"] is False
    assert policy["preserve_superseded_product_versions"] is True
    assert policy["require_effective_dates_for_version_changes"] is True
    assert policy["history_policy"] == "APPEND_ONLY"


def test_all_four_commodity_products_remain_fail_closed():
    config = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))

    assert config["collection_enabled"] is False
    assert set(config["instruments"]) == {
        "natural_gas", "gold", "crude_oil", "silver"
    }
    for instrument in config["instruments"].values():
        assert instrument["status"] == "BLOCKED"
        assert instrument["candidate_future"]["approved"] is False
