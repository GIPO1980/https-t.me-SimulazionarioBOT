"""SQLite metadata schema for the append-only Market Fabric evidence store.

Raw OHLCV payloads live in immutable, manifest-addressed MEGA objects; this
database stores normalized identities, relationships, coverage and evidence
indexes. No provider or remote-storage side effects occur in this module.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_VERSION = 1

_TABLES = {
    "schema_meta": """
        CREATE TABLE IF NOT EXISTS schema_meta (
            schema_version INTEGER PRIMARY KEY,
            installed_at TEXT NOT NULL,
            description TEXT NOT NULL
        )
    """,
    "source_registry": """
        CREATE TABLE IF NOT EXISTS source_registry (
            source_id TEXT PRIMARY KEY,
            source_name TEXT NOT NULL,
            source_type TEXT NOT NULL,
            base_url TEXT,
            access_mode TEXT NOT NULL,
            schema_name TEXT,
            schema_version TEXT,
            timezone_name TEXT,
            status TEXT NOT NULL CHECK (status IN
                ('QUALIFIED','PARTIAL','UNAVAILABLE','RETIRED','UNVERIFIED')),
            checked_at TEXT NOT NULL,
            details_json TEXT NOT NULL,
            recorded_at TEXT NOT NULL
        )
    """,
    "issuers": """
        CREATE TABLE IF NOT EXISTS issuers (
            issuer_id TEXT PRIMARY KEY,
            issuer_name TEXT NOT NULL,
            country_code TEXT,
            source_name TEXT NOT NULL,
            source_url TEXT,
            valid_from TEXT,
            valid_to TEXT,
            recorded_at TEXT NOT NULL,
            supersedes_id TEXT
        )
    """,
    "sector_taxonomy": """
        CREATE TABLE IF NOT EXISTS sector_taxonomy (
            taxonomy_id TEXT PRIMARY KEY,
            taxonomy_name TEXT NOT NULL,
            taxonomy_version TEXT NOT NULL,
            sector_code TEXT NOT NULL,
            sector_name TEXT NOT NULL,
            parent_sector_code TEXT,
            source_name TEXT NOT NULL,
            source_url TEXT,
            valid_from TEXT,
            valid_to TEXT,
            recorded_at TEXT NOT NULL,
            UNIQUE(taxonomy_name, taxonomy_version, sector_code)
        )
    """,
    "issuer_sector_tags": """
        CREATE TABLE IF NOT EXISTS issuer_sector_tags (
            tag_assignment_id TEXT PRIMARY KEY,
            issuer_id TEXT NOT NULL REFERENCES issuers(issuer_id),
            taxonomy_id TEXT REFERENCES sector_taxonomy(taxonomy_id),
            tag_code TEXT NOT NULL,
            tag_type TEXT NOT NULL CHECK (tag_type IN ('PRIMARY_SECTOR','SUBSECTOR','THEMATIC','OPERATIONAL')),
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL,
            valid_from TEXT NOT NULL,
            valid_to TEXT,
            recorded_at TEXT NOT NULL,
            supersedes_id TEXT
        )
    """,
    "instruments": """
        CREATE TABLE IF NOT EXISTS instruments (
            instrument_id TEXT PRIMARY KEY,
            issuer_id TEXT REFERENCES issuers(issuer_id),
            instrument_name TEXT NOT NULL,
            asset_class TEXT NOT NULL CHECK (asset_class IN
                ('INDEX','VOLATILITY_INDEX','COMMODITY_FUTURE','EQUITY','ADR','FIXED_LEVERAGE_UNDERLYING')),
            isin TEXT,
            source_name TEXT NOT NULL,
            source_url TEXT,
            quality_status TEXT NOT NULL CHECK (quality_status IN
                ('VERIFIED','PARTIAL','STALE','UNAVAILABLE','INVALID','CONFLICTED')),
            valid_from TEXT,
            valid_to TEXT,
            recorded_at TEXT NOT NULL,
            supersedes_id TEXT
        )
    """,
    "listings": """
        CREATE TABLE IF NOT EXISTS listings (
            listing_id TEXT PRIMARY KEY,
            instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            ticker TEXT NOT NULL,
            mic TEXT,
            market_name TEXT NOT NULL,
            currency TEXT,
            isin TEXT,
            provider_name TEXT NOT NULL,
            provider_symbol TEXT NOT NULL,
            tradingview_symbol TEXT,
            instrument_kind TEXT CHECK (instrument_kind IS NULL OR instrument_kind IN
                ('CASH','SPOT','CONTINUOUS_FUTURE','CONTRACT')),
            session_timezone TEXT,
            source_name TEXT NOT NULL,
            source_url TEXT,
            quality_status TEXT NOT NULL CHECK (quality_status IN
                ('VERIFIED','PARTIAL','STALE','UNAVAILABLE','INVALID','CONFLICTED')),
            valid_from TEXT,
            valid_to TEXT,
            recorded_at TEXT NOT NULL,
            supersedes_id TEXT,
            UNIQUE(provider_name, provider_symbol, market_name, currency, valid_from)
        )
    """,
    "instrument_aliases": """
        CREATE TABLE IF NOT EXISTS instrument_aliases (
            alias_id TEXT PRIMARY KEY,
            instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            listing_id TEXT REFERENCES listings(listing_id),
            alias_value TEXT NOT NULL,
            alias_type TEXT NOT NULL CHECK (alias_type IN
                ('TICKER','PROVIDER_SYMBOL','TRADINGVIEW_SYMBOL','NAME','ISIN','OTHER')),
            valid_from TEXT NOT NULL,
            valid_to TEXT,
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL,
            recorded_at TEXT NOT NULL,
            supersedes_id TEXT
        )
    """,
    "identity_quarantine": """
        CREATE TABLE IF NOT EXISTS identity_quarantine (
            candidate_id TEXT PRIMARY KEY,
            source_id TEXT REFERENCES source_registry(source_id),
            source_record_id TEXT,
            raw_identity_json TEXT NOT NULL,
            reason_code TEXT NOT NULL,
            recorded_at TEXT NOT NULL
        )
    """,
    "quarantine_resolutions": """
        CREATE TABLE IF NOT EXISTS quarantine_resolutions (
            resolution_id TEXT PRIMARY KEY,
            candidate_id TEXT NOT NULL REFERENCES identity_quarantine(candidate_id),
            resolution_status TEXT NOT NULL CHECK (resolution_status IN
                ('ACCEPTED','REJECTED','STILL_AMBIGUOUS')),
            instrument_id TEXT REFERENCES instruments(instrument_id),
            listing_id TEXT REFERENCES listings(listing_id),
            rationale TEXT NOT NULL,
            source_name TEXT NOT NULL,
            source_url TEXT,
            resolved_at TEXT NOT NULL
        )
    """,
    "index_memberships": """
        CREATE TABLE IF NOT EXISTS index_memberships (
            membership_id TEXT PRIMARY KEY,
            member_instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            index_instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            member_listing_id TEXT REFERENCES listings(listing_id),
            valid_from TEXT NOT NULL,
            valid_to TEXT,
            weight REAL,
            weight_as_of TEXT,
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL,
            verified_at TEXT NOT NULL,
            quality_status TEXT NOT NULL CHECK (quality_status IN
                ('VERIFIED','PARTIAL','STALE','UNAVAILABLE','INVALID','CONFLICTED')),
            recorded_at TEXT NOT NULL,
            supersedes_id TEXT
        )
    """,
    "benchmark_assignments": """
        CREATE TABLE IF NOT EXISTS benchmark_assignments (
            assignment_id TEXT PRIMARY KEY,
            underlying_instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            underlying_listing_id TEXT REFERENCES listings(listing_id),
            index_instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            benchmark_role TEXT NOT NULL CHECK (benchmark_role IN
                ('PRIMARY','SECONDARY','SECTOR','REGIONAL','GLOBAL')),
            valid_from TEXT NOT NULL,
            valid_to TEXT,
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL,
            verified_at TEXT NOT NULL,
            quality_status TEXT NOT NULL CHECK (quality_status IN
                ('VERIFIED','PARTIAL','STALE','UNAVAILABLE','INVALID','CONFLICTED')),
            recorded_at TEXT NOT NULL,
            supersedes_id TEXT
        )
    """,
    "market_relations": """
        CREATE TABLE IF NOT EXISTS market_relations (
            relation_id TEXT PRIMARY KEY,
            source_instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            target_instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            relation_type TEXT NOT NULL,
            relation_sign TEXT CHECK (relation_sign IS NULL OR relation_sign IN ('POSITIVE','NEGATIVE','UNKNOWN')),
            valid_from TEXT NOT NULL,
            valid_to TEXT,
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL,
            verified_at TEXT NOT NULL,
            quality_status TEXT NOT NULL CHECK (quality_status IN
                ('VERIFIED','PARTIAL','STALE','UNAVAILABLE','INVALID','CONFLICTED')),
            recorded_at TEXT NOT NULL,
            supersedes_id TEXT
        )
    """,
    "universe_memberships": """
        CREATE TABLE IF NOT EXISTS universe_memberships (
            universe_membership_id TEXT PRIMARY KEY,
            instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            listing_id TEXT REFERENCES listings(listing_id),
            universe_code TEXT NOT NULL,
            valid_from TEXT NOT NULL,
            valid_to TEXT,
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL,
            verified_at TEXT NOT NULL,
            quality_status TEXT NOT NULL CHECK (quality_status IN
                ('VERIFIED','PARTIAL','STALE','UNAVAILABLE','INVALID','CONFLICTED')),
            recorded_at TEXT NOT NULL,
            supersedes_id TEXT
        )
    """,
    "data_manifests": """
        CREATE TABLE IF NOT EXISTS data_manifests (
            manifest_sha256 TEXT PRIMARY KEY CHECK (length(manifest_sha256)=64),
            manifest_type TEXT NOT NULL,
            schema_version TEXT NOT NULL,
            source_name TEXT NOT NULL,
            source_url TEXT,
            listing_id TEXT REFERENCES listings(listing_id),
            timeframe TEXT,
            interval_start_utc TEXT,
            interval_end_utc TEXT,
            record_count INTEGER NOT NULL CHECK (record_count >= 0),
            byte_size INTEGER NOT NULL CHECK (byte_size >= 0),
            object_path TEXT NOT NULL,
            content_sha256 TEXT NOT NULL CHECK (length(content_sha256)=64),
            created_at TEXT NOT NULL,
            verified_remote_at TEXT,
            verification_status TEXT NOT NULL CHECK (verification_status IN
                ('LOCAL_ONLY','UPLOADED_UNVERIFIED','VERIFIED','MISMATCH','UNAVAILABLE')),
            run_id TEXT NOT NULL
        )
    """,
    "market_data_partitions": """
        CREATE TABLE IF NOT EXISTS market_data_partitions (
            partition_id TEXT PRIMARY KEY,
            listing_id TEXT NOT NULL REFERENCES listings(listing_id),
            timeframe TEXT NOT NULL,
            interval_start_utc TEXT NOT NULL,
            interval_end_utc TEXT NOT NULL,
            manifest_sha256 TEXT NOT NULL REFERENCES data_manifests(manifest_sha256),
            row_count INTEGER NOT NULL CHECK (row_count > 0),
            quality_status TEXT NOT NULL CHECK (quality_status IN
                ('VERIFIED','PARTIAL','STALE','UNAVAILABLE','INVALID','CONFLICTED')),
            recorded_at TEXT NOT NULL,
            UNIQUE(listing_id, timeframe, interval_start_utc, interval_end_utc, manifest_sha256)
        )
    """,
    "scanner_opportunities": """
        CREATE TABLE IF NOT EXISTS scanner_opportunities (
            opportunity_id TEXT PRIMARY KEY,
            scanner_id TEXT NOT NULL CHECK (scanner_id IN
                ('TREND','LONG','SHORT','GAP','FAKE','VOLUME','CANDLE','CLOUD','BANDS')),
            listing_id TEXT NOT NULL REFERENCES listings(listing_id),
            timeframe TEXT NOT NULL,
            window_close_time_utc TEXT NOT NULL,
            scanner_version TEXT NOT NULL,
            config_sha256 TEXT NOT NULL CHECK (length(config_sha256)=64),
            data_manifest_sha256 TEXT NOT NULL REFERENCES data_manifests(manifest_sha256),
            detector_decision TEXT NOT NULL CHECK (detector_decision IN
                ('DETECTED','NOT_DETECTED','NOT_RUN','INELIGIBLE')),
            event_id TEXT,
            eligibility_reason TEXT,
            recorded_at TEXT NOT NULL
        )
    """,
    "scanner_events": """
        CREATE TABLE IF NOT EXISTS scanner_events (
            event_id TEXT PRIMARY KEY,
            scanner_id TEXT NOT NULL CHECK (scanner_id IN
                ('TREND','LONG','SHORT','GAP','FAKE','VOLUME','CANDLE','CLOUD','BANDS')),
            listing_id TEXT NOT NULL REFERENCES listings(listing_id),
            opportunity_id TEXT REFERENCES scanner_opportunities(opportunity_id),
            timeframe TEXT NOT NULL,
            bar_close_time_utc TEXT NOT NULL,
            event_code TEXT NOT NULL,
            direction TEXT NOT NULL CHECK (direction IN ('LONG','SHORT','NEUTRAL')),
            scanner_version TEXT NOT NULL,
            config_sha256 TEXT NOT NULL CHECK (length(config_sha256)=64),
            data_manifest_sha256 TEXT NOT NULL REFERENCES data_manifests(manifest_sha256),
            reference_close REAL,
            payload_json TEXT NOT NULL,
            recorded_at TEXT NOT NULL
        )
    """,
    "reference_results": """
        CREATE TABLE IF NOT EXISTS reference_results (
            reference_result_id TEXT PRIMARY KEY,
            opportunity_id TEXT NOT NULL REFERENCES scanner_opportunities(opportunity_id),
            reference_protocol_id TEXT NOT NULL,
            reference_protocol_version TEXT NOT NULL,
            reference_manifest_sha256 TEXT NOT NULL REFERENCES data_manifests(manifest_sha256),
            reference_label TEXT NOT NULL CHECK (reference_label IN
                ('PRESENT','ABSENT','UNRESOLVED','UNAVAILABLE')),
            evidence_id TEXT,
            result_payload_json TEXT NOT NULL,
            evaluated_at TEXT NOT NULL
        )
    """,
    "scanner_adjudications": """
        CREATE TABLE IF NOT EXISTS scanner_adjudications (
            adjudication_id TEXT PRIMARY KEY,
            opportunity_id TEXT NOT NULL REFERENCES scanner_opportunities(opportunity_id),
            reference_result_id TEXT REFERENCES reference_results(reference_result_id),
            adjudication_status TEXT NOT NULL CHECK (adjudication_status IN
                ('PENDING','ADJUDICATED','DISPUTED','UNAVAILABLE')),
            reference_label TEXT NOT NULL CHECK (reference_label IN
                ('PRESENT','ABSENT','UNAVAILABLE')),
            reference_protocol_id TEXT,
            reference_protocol_version TEXT,
            reference_evidence_id TEXT,
            reference_manifest_sha256 TEXT REFERENCES data_manifests(manifest_sha256),
            adjudicated_at TEXT NOT NULL
        )
    """,
    "feature_catalogue": """
        CREATE TABLE IF NOT EXISTS feature_catalogue (
            feature_id TEXT NOT NULL,
            catalogue_version TEXT NOT NULL,
            feature_family TEXT NOT NULL,
            value_type TEXT NOT NULL CHECK (value_type IN ('NUMBER','STRING','BOOLEAN','JSON')),
            unit TEXT NOT NULL,
            formula_version TEXT NOT NULL,
            parameters_json TEXT NOT NULL,
            freshness_seconds INTEGER,
            source_timeframe_policy TEXT NOT NULL,
            valid_from TEXT NOT NULL,
            valid_to TEXT,
            recorded_at TEXT NOT NULL,
            PRIMARY KEY(feature_id, catalogue_version)
        )
    """,
    "context_snapshots": """
        CREATE TABLE IF NOT EXISTS context_snapshots (
            context_id TEXT PRIMARY KEY,
            scanner_id TEXT NOT NULL,
            event_id TEXT NOT NULL REFERENCES scanner_events(event_id),
            as_of_utc TEXT NOT NULL,
            context_version TEXT NOT NULL,
            feature_catalogue_version TEXT NOT NULL,
            features_json TEXT NOT NULL,
            data_manifest_sha256 TEXT NOT NULL REFERENCES data_manifests(manifest_sha256),
            recorded_at TEXT NOT NULL
        )
    """,
    "scanner_outcomes": """
        CREATE TABLE IF NOT EXISTS scanner_outcomes (
            outcome_id TEXT PRIMARY KEY,
            event_id TEXT NOT NULL REFERENCES scanner_events(event_id),
            validation_timeframe TEXT NOT NULL,
            evaluator_version TEXT NOT NULL,
            policy_sha256 TEXT NOT NULL CHECK (length(policy_sha256)=64),
            status TEXT NOT NULL CHECK (status IN
                ('CONFIRMED','CONTRADICTED','NEUTRAL','AMBIGUOUS','PENDING','UNAVAILABLE','NOT_EVALUABLE','ERROR')),
            horizon_start_utc TEXT,
            horizon_end_utc TEXT,
            evidence_manifest_sha256 TEXT REFERENCES data_manifests(manifest_sha256),
            payload_json TEXT NOT NULL,
            recorded_at TEXT NOT NULL
        )
    """,
    "scanner_stats": """
        CREATE TABLE IF NOT EXISTS scanner_stats (
            stats_id TEXT PRIMARY KEY,
            scanner_id TEXT NOT NULL,
            listing_id TEXT NOT NULL REFERENCES listings(listing_id),
            event_timeframe TEXT NOT NULL,
            validation_timeframe TEXT NOT NULL,
            event_code TEXT NOT NULL,
            scanner_version TEXT NOT NULL,
            policy_sha256 TEXT NOT NULL,
            sample_n INTEGER NOT NULL CHECK (sample_n >= 0),
            confirmed_n INTEGER NOT NULL CHECK (confirmed_n >= 0),
            contradicted_n INTEGER NOT NULL CHECK (contradicted_n >= 0),
            neutral_n INTEGER NOT NULL CHECK (neutral_n >= 0),
            ambiguous_n INTEGER NOT NULL CHECK (ambiguous_n >= 0),
            pending_n INTEGER NOT NULL CHECK (pending_n >= 0),
            unavailable_n INTEGER NOT NULL CHECK (unavailable_n >= 0),
            success_rate REAL,
            wilson_low REAL,
            wilson_high REAL,
            generated_at TEXT NOT NULL,
            source_manifest_sha256 TEXT NOT NULL REFERENCES data_manifests(manifest_sha256)
        )
    """,
    "acquisition_runs": """
        CREATE TABLE IF NOT EXISTS acquisition_runs (
            run_id TEXT PRIMARY KEY,
            scope_json TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN
                ('PLANNED','RUNNING','PAUSED','FAILED','STAGED','UPLOADING','VERIFYING','COMPLETED')),
            started_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            completed_at TEXT,
            error_code TEXT,
            checkpoint_json TEXT NOT NULL
        )
    """,
}

_INDEXES = (
    "CREATE INDEX IF NOT EXISTS idx_listings_instrument ON listings(instrument_id)",
    "CREATE INDEX IF NOT EXISTS idx_membership_index_validity ON index_memberships(index_instrument_id, valid_from, valid_to)",
    "CREATE INDEX IF NOT EXISTS idx_benchmark_underlying ON benchmark_assignments(underlying_instrument_id, benchmark_role)",
    "CREATE INDEX IF NOT EXISTS idx_partitions_listing_tf ON market_data_partitions(listing_id, timeframe, interval_start_utc)",
    "CREATE INDEX IF NOT EXISTS idx_events_scanner_tf_time ON scanner_events(scanner_id, timeframe, bar_close_time_utc)",
    "CREATE INDEX IF NOT EXISTS idx_opportunities_scanner_tf_time ON scanner_opportunities(scanner_id, timeframe, window_close_time_utc)",
    "CREATE INDEX IF NOT EXISTS idx_quarantine_reason ON identity_quarantine(reason_code, recorded_at)",
    "CREATE INDEX IF NOT EXISTS idx_alias_instrument_validity ON instrument_aliases(instrument_id, valid_from, valid_to)",
    "CREATE INDEX IF NOT EXISTS idx_context_event_asof ON context_snapshots(event_id, as_of_utc)",
    "CREATE INDEX IF NOT EXISTS idx_outcomes_event_tf ON scanner_outcomes(event_id, validation_timeframe)",
    "CREATE INDEX IF NOT EXISTS idx_stats_cohort ON scanner_stats(scanner_id, event_timeframe, validation_timeframe, event_code)",
)

_APPEND_ONLY_TABLES = tuple(name for name in _TABLES if name not in {"schema_meta", "acquisition_runs"})


def initialize_database(path: str | Path, *, installed_at: str) -> dict[str, object]:
    """Create the metadata schema; never deletes, rewrites or migrates user data."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(target))
    try:
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA busy_timeout=5000")
        with connection:
            for statement in _TABLES.values():
                connection.execute(statement)
            for statement in _INDEXES:
                connection.execute(statement)
            for table in _APPEND_ONLY_TABLES:
                connection.execute(
                    f"CREATE TRIGGER IF NOT EXISTS {table}_no_update "
                    f"BEFORE UPDATE ON {table} BEGIN SELECT RAISE(ABORT, 'append_only'); END"
                )
                connection.execute(
                    f"CREATE TRIGGER IF NOT EXISTS {table}_no_delete "
                    f"BEFORE DELETE ON {table} BEGIN SELECT RAISE(ABORT, 'append_only'); END"
                )
            connection.execute(
                "INSERT OR IGNORE INTO schema_meta(schema_version, installed_at, description) "
                "VALUES (?, ?, ?)",
                (SCHEMA_VERSION, installed_at, "SIMULazionario append-only evidence metadata schema"),
            )
            versions = [row[0] for row in connection.execute("SELECT schema_version FROM schema_meta")]
            if versions != [SCHEMA_VERSION]:
                raise RuntimeError(f"unsupported_schema_versions:{versions}")
        return {
            "database_path": str(target),
            "schema_version": SCHEMA_VERSION,
            "tables": tuple(_TABLES),
            "append_only_tables": _APPEND_ONLY_TABLES,
            "indexes": len(_INDEXES),
        }
    finally:
        connection.close()


def verify_database(path: str | Path) -> dict[str, object]:
    """Read-only structural verification; no repair or mutation is attempted."""
    uri = f"file:{Path(path).resolve()}?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    try:
        tables = {
            row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        }
        triggers = {
            row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )
        }
        expected_triggers = {
            f"{table}_{suffix}"
            for table in _APPEND_ONLY_TABLES
            for suffix in ("no_update", "no_delete")
        }
        versions = [row[0] for row in connection.execute("SELECT schema_version FROM schema_meta")]
        missing_tables = sorted(set(_TABLES) - tables)
        missing_triggers = sorted(expected_triggers - triggers)
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        return {
            "valid": not missing_tables and not missing_triggers and versions == [SCHEMA_VERSION] and integrity == "ok",
            "schema_version": versions,
            "missing_tables": missing_tables,
            "missing_triggers": missing_triggers,
            "integrity_check": integrity,
        }
    finally:
        connection.close()
