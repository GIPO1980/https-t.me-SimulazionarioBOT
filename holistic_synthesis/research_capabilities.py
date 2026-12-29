"""Optional research capability map.

This is an architectural registry, not a package installer or runtime loader.
It records the small capabilities SIMULazionario intends to reuse while keeping
specialist frameworks out of the mandatory core dependency set.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ResearchCapability:
    capability_id: str
    upstream_project: str
    adopted_pattern: str
    target_role: str
    adoption_state: str
    package_required: bool = False
    gate: str = ""

    def __post_init__(self):
        if not all((self.capability_id.strip(), self.upstream_project.strip(),
                    self.adopted_pattern.strip(), self.target_role.strip())):
            raise ValueError("research_capability_fields_required")
        if self.adoption_state not in {
            "CORE_TARGET", "OPTIONAL_ADAPTER", "PATTERN_ONLY",
            "DEFERRED", "LICENSE_REVIEW_REQUIRED",
        }:
            raise ValueError("research_capability_state_invalid")
        if self.package_required:
            raise ValueError("specialist_packages_must_not_be_core_dependencies")

    def to_dict(self):
        return asdict(self)


RESEARCH_CAPABILITIES = (
    ResearchCapability("analytics.duckdb", "DuckDB",
        "Embedded analytical SQL over approved existing references",
        "ANALYTICS_ENGINE", "CORE_TARGET",
        gate="Read-only inputs; no canonical dataset duplication"),
    ResearchCapability("analytics.datafusion", "Apache DataFusion",
        "Arrow-native query planning and columnar scans",
        "ALTERNATE_QUERY_ENGINE", "OPTIONAL_ADAPTER",
        gate="Benchmark against DuckDB before adoption"),
    ResearchCapability("research.qlib", "Microsoft Qlib",
        "Factor research, chronological experiment and evaluation patterns",
        "QUANT_RESEARCH", "PATTERN_ONLY",
        gate="No new universe or unreviewed model promotion"),
    ResearchCapability("research.vectorized", "vectorbt",
        "Vectorized portfolio and return diagnostics",
        "QUANT_DIAGNOSTICS", "LICENSE_REVIEW_REQUIRED",
        gate="Resolve Commons Clause/commercial deployment implications"),
    ResearchCapability("simulation.event_driven", "NautilusTrader",
        "Event ordering, market-data and order-book simulation semantics",
        "SIMULATION_LAB", "DEFERRED",
        gate="Separate isolated lab; no broker or live execution"),
    ResearchCapability("simulation.backtest_patterns", "QF-Lib",
        "Event-driven backtest decomposition and instrument abstractions",
        "BACKTEST_LAB", "PATTERN_ONLY",
        gate="Do not assume vendor data connectors are free"),
    ResearchCapability("research.rl", "FinRL",
        "Isolated reinforcement-learning experiment protocol",
        "RL_RESEARCH_LAB", "DEFERRED",
        gate="No production signal authority or automatic promotion"),
    ResearchCapability("research.explainability", "InterpretML",
        "Inspectable explanation and feature-attribution artifacts",
        "MODEL_EXPLANATION", "OPTIONAL_ADAPTER",
        gate="Explanation is not causal proof"),
    ResearchCapability("compute.numba", "Numba",
        "Profile-guided acceleration of proven numeric hot loops",
        "NUMERIC_ACCELERATION", "OPTIONAL_ADAPTER",
        gate="Require reproducible benchmark and numerical-equivalence checks"),
    ResearchCapability("compute.distributed", "Dask and Ray",
        "Distributed task execution patterns",
        "DISTRIBUTED_COMPUTE", "DEFERRED",
        gate="Sequential bounded execution remains default until profiling proves need"),
    ResearchCapability("ui.control_room", "Streamlit / Dash",
        "Read-only operator control-room presentation",
        "OPERATOR_UI", "OPTIONAL_ADAPTER",
        gate="API and ledger remain authoritative"),
)


def validate_research_capabilities(rows=RESEARCH_CAPABILITIES) -> dict:
    items = list(rows)
    ids = [item.capability_id for item in items]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_research_capability")
    if not any(item.capability_id == "analytics.duckdb" and
               item.adoption_state == "CORE_TARGET" for item in items):
        raise ValueError("duckdb_core_target_required")
    if any(item.package_required for item in items):
        raise ValueError("specialist_package_must_remain_optional")
    return {
        "status": "CAPABILITY_CATALOG_VALID",
        "capabilities": len(items),
        "core_targets": sum(x.adoption_state == "CORE_TARGET" for x in items),
        "deferred": sum(x.adoption_state == "DEFERRED" for x in items),
        "license_review": sum(x.adoption_state == "LICENSE_REVIEW_REQUIRED" for x in items),
        "runtime_imports_performed": False,
    }
