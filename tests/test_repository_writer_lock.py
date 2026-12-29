from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github/workflows"
LOCK = "simulazionario-main-writer"


def test_every_workflow_that_pushes_main_uses_one_non_cancelling_lock():
    writers = []
    for path in WORKFLOWS.glob("*.yml"):
        text = path.read_text(encoding="utf-8")
        if "contents: write" not in text or "git push" not in text:
            continue
        writers.append(path.name)
        assert f"group: {LOCK}" in text, f"{path.name} has an independent writer lock"
        assert "cancel-in-progress: false" in text, f"{path.name} may cancel an active data write"
    assert writers, "expected to discover repository writer workflows"
    assert "equity-year-zero.yml" in writers
    year_zero = (WORKFLOWS / "equity-year-zero.yml").read_text(encoding="utf-8")
    trigger_block = year_zero.split("permissions:", 1)[0]
    assert "workflow_dispatch:" in trigger_block, "YEAR_ZERO must remain manually controllable"
    assert "Automatic capture paused" in trigger_block, "automatic capture must remain paused"
    assert "ref: main" in year_zero, "YEAR_ZERO must always check out the canonical main branch"
    assert "github.ref != 'refs/heads/main'" in year_zero, "YEAR_ZERO must reject manual runs from feature branches"
    assert "equity-price-collector.yml" in writers
    assert "daily-market-archive.yml" in writers
    assert "fake-move-scan.yml" in writers
    assert "top-registry-outcomes.yml" in writers
