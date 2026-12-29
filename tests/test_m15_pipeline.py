from __future__ import annotations

import json

import pytest

from m15_pipeline import (
    M15Pipeline, PipelineError, StageResult, STAGES, read_journal, stage_specs,
    _exclusive_run_lock,
)


FINGERPRINT = "a" * 64


def handlers(order, *, fail_at=None):
    result = {}
    for name in STAGES:
        def run(name=name):
            order.append(name)
            if name == fail_at:
                return StageResult("BLOCKED", {"gate": name}, "fixture_gate_failure")
            return StageResult("PASS", {"gate": name, "fixture": True})
        result[name] = run
    return result


def make_pipeline(tmp_path, order, *, fail_at=None, allow=False, run_id="run-001"):
    return M15Pipeline(
        journal_path=tmp_path / "pipeline.jsonl",
        stages=stage_specs(handlers(order, fail_at=fail_at)),
        run_id=run_id,
        catalog_fingerprint=FINGERPRINT,
        allow_market_acquisition=allow,
    )


def test_all_six_stages_run_in_canonical_order_when_approved(tmp_path):
    order = []
    result = make_pipeline(tmp_path, order, allow=True).run()
    assert result["status"] == "PASS"
    assert tuple(order) == STAGES
    assert len(read_journal(tmp_path / "pipeline.jsonl")) == 6


def test_acquisition_is_blocked_without_explicit_approval(tmp_path):
    order = []
    result = make_pipeline(tmp_path, order, allow=False).run()
    assert result["status"] == "BLOCKED"
    assert result["blocked_at"] == "M15_PROGRESSIVE_ACQUISITION"
    assert order == list(STAGES[:3])
    assert len(read_journal(tmp_path / "pipeline.jsonl")) == 3


def test_failed_upstream_gate_stops_before_next_stage(tmp_path):
    order = []
    result = make_pipeline(
        tmp_path, order, fail_at="IDENTITY_AND_M15_GATE", allow=True
    ).run()
    assert result["status"] == "BLOCKED"
    assert result["blocked_at"] == "IDENTITY_AND_M15_GATE"
    assert order == list(STAGES[:2])
    assert len(read_journal(tmp_path / "pipeline.jsonl")) == 2


def test_scanner_cycle_cannot_run_if_archive_verification_fails(tmp_path):
    order = []
    result = make_pipeline(
        tmp_path, order, fail_at="ARCHIVE_AND_MANIFEST_VERIFICATION", allow=True
    ).run()
    assert result["status"] == "BLOCKED"
    assert result["blocked_at"] == "ARCHIVE_AND_MANIFEST_VERIFICATION"
    assert "SCANNER_FIRST_CYCLE" not in order


def test_resume_skips_previously_passed_stages(tmp_path):
    order = []
    first = make_pipeline(tmp_path, order, allow=True, fail_at="MEGA_PREFLIGHT").run()
    assert first["blocked_at"] == "MEGA_PREFLIGHT"
    first_order = list(order)

    order.clear()
    second = make_pipeline(tmp_path, order, allow=True).run()
    assert second["status"] == "PASS"
    assert order == list(STAGES[2:])
    assert first_order == list(STAGES[:3])


def test_resume_rejects_changed_catalog_fingerprint(tmp_path):
    order = []
    make_pipeline(tmp_path, order, allow=True, fail_at="MEGA_PREFLIGHT").run()
    pipeline = M15Pipeline(
        journal_path=tmp_path / "pipeline.jsonl",
        stages=stage_specs(handlers([])),
        run_id="run-001",
        catalog_fingerprint="b" * 64,
        allow_market_acquisition=True,
    )
    with pytest.raises(PipelineError, match="catalog_fingerprint_changed"):
        pipeline.run()


def test_journal_tampering_is_detected(tmp_path):
    order = []
    make_pipeline(tmp_path, order, allow=True, fail_at="MEGA_PREFLIGHT").run()
    path = tmp_path / "pipeline.jsonl"
    rows = path.read_text().splitlines()
    item = json.loads(rows[0])
    item["status"] = "BLOCKED"
    rows[0] = json.dumps(item)
    path.write_text("\n".join(rows) + "\n")
    with pytest.raises(PipelineError, match="invalid_journal_hash"):
        read_journal(path)


def test_missing_stage_handler_fails_closed():
    with pytest.raises(PipelineError, match="stage_handlers_mismatch"):
        stage_specs({})


def test_stage_handler_exception_is_recorded_and_blocks(tmp_path):
    order = []
    mapped = handlers(order)
    def explode():
        order.append(STAGES[0])
        raise RuntimeError("no source artifact")
    mapped[STAGES[0]] = explode
    pipeline = M15Pipeline(
        journal_path=tmp_path / "pipeline.jsonl",
        stages=stage_specs(mapped),
        run_id="run-001",
        catalog_fingerprint=FINGERPRINT,
        allow_market_acquisition=True,
    )
    result = pipeline.run()
    assert result["status"] == "BLOCKED"
    assert result["blocked_at"] == STAGES[0]
    row = read_journal(tmp_path / "pipeline.jsonl")[0]
    assert row["status"] == "BLOCKED"
    assert row["evidence"]["exception_type"] == "RuntimeError"


def test_invalid_stage_result_cannot_pass(tmp_path):
    order = []
    mapped = handlers(order)
    mapped[STAGES[0]] = lambda: {"status": "PASS"}
    pipeline = M15Pipeline(
        journal_path=tmp_path / "pipeline.jsonl",
        stages=stage_specs(mapped),
        run_id="run-001",
        catalog_fingerprint=FINGERPRINT,
        allow_market_acquisition=True,
    )
    result = pipeline.run()
    assert result["status"] == "BLOCKED"
    assert result["blocked_at"] == STAGES[0]



def test_second_runner_is_rejected_while_lock_is_held(tmp_path):
    order = []
    pipeline = make_pipeline(tmp_path, order, allow=True)
    with _exclusive_run_lock(tmp_path / "pipeline.jsonl"):
        with pytest.raises(PipelineError, match="another_pipeline_runner_is_active"):
            pipeline.run()
    assert order == []


def test_resume_restores_staging_and_verified_manifest_handoffs(tmp_path, monkeypatch):
    monkeypatch.delenv("M15_STAGED_RUN_DIRECTORY", raising=False)
    monkeypatch.delenv("M15_SCANNER_INPUT_MANIFEST", raising=False)
    order = []
    scanner_calls = {"count": 0}
    mapped = {}
    for name in STAGES:
        def run(name=name):
            order.append(name)
            if name == "M15_PROGRESSIVE_ACQUISITION":
                return StageResult("PASS", {"staging": {"run_directory": "/tmp/m15-staged-run"}})
            if name == "ARCHIVE_AND_MANIFEST_VERIFICATION":
                return StageResult("PASS", {"publication": {"manifest_path": "/tmp/remote-verified.json"}})
            if name == "SCANNER_FIRST_CYCLE":
                scanner_calls["count"] += 1
                if scanner_calls["count"] == 1:
                    return StageResult("BLOCKED", {"reason": "restart_fixture"}, "restart_fixture")
                assert __import__("os").environ["M15_STAGED_RUN_DIRECTORY"] == "/tmp/m15-staged-run"
                assert __import__("os").environ["M15_SCANNER_INPUT_MANIFEST"] == "/tmp/remote-verified.json"
            return StageResult("PASS", {"gate": name})
        mapped[name] = run
    pipeline = M15Pipeline(
        journal_path=tmp_path / "resume-handoffs.jsonl",
        stages=stage_specs(mapped),
        run_id="resume-handoffs",
        catalog_fingerprint=FINGERPRINT,
        allow_market_acquisition=True,
    )
    first = pipeline.run()
    assert first["blocked_at"] == "SCANNER_FIRST_CYCLE"
    order.clear()
    second = pipeline.run()
    assert second["status"] == "PASS"
    assert order == ["SCANNER_FIRST_CYCLE"]


def test_resume_rejects_changed_identity_report_after_identity_gate(tmp_path, monkeypatch):
    import hashlib
    report = tmp_path / "identity.json"
    database = tmp_path / "fabric.sqlite"
    report.write_text('{"version":1}')
    database.write_bytes(b"database")
    monkeypatch.setenv("M15_IDENTITY_REPORT", str(report))
    monkeypatch.setenv("M15_DATABASE", str(database))
    expected = hashlib.sha256(report.read_bytes()).hexdigest()
    order = []
    mapped = {}
    for name in STAGES:
        def run(name=name):
            order.append(name)
            if name == "IDENTITY_AND_M15_GATE":
                return StageResult("PASS", {"identity_and_coverage": {"identity_report_sha256": expected}})
            if name == "MEGA_PREFLIGHT":
                return StageResult("BLOCKED", {"gate": name}, "fixture_gate_failure")
            return StageResult("PASS", {"gate": name})
        mapped[name] = run
    pipeline = M15Pipeline(
        journal_path=tmp_path / "identity-resume.jsonl",
        stages=stage_specs(mapped), run_id="identity-resume",
        catalog_fingerprint=FINGERPRINT, allow_market_acquisition=True)
    assert pipeline.run()["blocked_at"] == "MEGA_PREFLIGHT"
    report.write_text('{"version":2}')
    with pytest.raises(PipelineError, match="identity_report_changed_after_identity_gate"):
        pipeline.run()
