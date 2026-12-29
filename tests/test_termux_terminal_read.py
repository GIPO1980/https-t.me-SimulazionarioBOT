import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "frattab_monitor"))
import termux_agent as agent


def make_request(action="TERMINAL_READ", params=None):
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    return {
        "schema": 1,
        "request_id": "123e4567-e89b-12d3-a456-426614174000",
        "action": action,
        "created_at_utc": agent.iso(now),
        "expires_at_utc": agent.iso(now + dt.timedelta(minutes=5)),
        "nonce": "b" * 64,
        "params": params if params is not None else {"command_id": "workspace_status"},
    }


def test_terminal_read_requires_allowlisted_reader():
    request = make_request()
    parsed = agent.validate_request(json.dumps(request).encode(), request["request_id"] + ".json")
    assert parsed["params"]["command_id"] == "workspace_status"


def test_terminal_read_rejects_arbitrary_shell_or_path():
    request = make_request(params={"command_id": "shell:cat /etc/passwd"})
    with pytest.raises(agent.AgentError, match="not allowlisted"):
        agent.validate_request(json.dumps(request).encode(), request["request_id"] + ".json")


def test_terminal_read_rejects_extra_parameters():
    request = make_request(params={"command_id": "workspace_status", "path": "../../secret"})
    with pytest.raises(agent.AgentError, match="exactly one"):
        agent.validate_request(json.dumps(request).encode(), request["request_id"] + ".json")


def test_terminal_workspace_status_is_bounded_json(tmp_path):
    payload, content_type, filename = agent.handle_action(
        tmp_path, "TERMINAL_READ", {"command_id": "workspace_status"}
    )
    decoded = json.loads(payload.decode("utf-8"))
    assert decoded["command_id"] == "workspace_status"
    assert len(payload) <= agent.MAX_TERMINAL_READ_BYTES
    assert content_type == "application/json"
    assert filename == "terminal-read.json"
