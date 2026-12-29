import ast
from pathlib import Path


def test_webhook_disables_fastapi_native_telemetry_and_exporter_autoconfiguration():
    source = Path("webhook_app.py").read_text(encoding="utf-8")
    tree = ast.parse(source)

    app_call = next(
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "api" for target in node.targets)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "FastAPI"
    )
    telemetry = next(
        keyword.value for keyword in app_call.keywords if keyword.arg == "telemetry"
    )
    assert isinstance(telemetry, ast.Dict)
    settings = {
        key.value: value.value
        for key, value in zip(telemetry.keys, telemetry.values)
        if isinstance(key, ast.Constant) and isinstance(value, ast.Constant)
    }

    assert settings == {
        "tracing": False,
        "metrics": False,
        "logs": False,
        "operation_spans": False,
        "auto_configure": False,
    }


def test_webhook_retains_local_application_error_diagnostics():
    source = Path("webhook_app.py").read_text(encoding="utf-8")

    assert "logging.basicConfig(level=logging.INFO)" in source
    assert "logging.exception(\"Telegram update failed:" in source
    assert "logging.info(\"Telegram update completed:" in source
