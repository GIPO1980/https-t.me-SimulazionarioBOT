# Termux remote diagnostic agent

This is an opt-in local poller. It checks a dedicated GitHub request branch and publishes responses to a separate response branch. It never runs a command received from GitHub.

## Fixed branches

- Agent code: `ops/termux-remote-agent-20261212`
- Requests: `ops/termux-agent-requests`
- Responses and heartbeat: `ops/termux-agent-responses`

The agent verifies that `origin` is exactly `GIPO1980/simulazionario-bot`. It fetches only the two fixed queue branches and pushes only to the fixed response branch, using the Git authentication already configured for the local repository. No PAT is copied into the script or command line.

## Allowlist

Every request has an exact schema and an empty `params` object. Unknown fields, expired requests, future timestamps, invalid IDs/nonces, duplicate IDs/nonces, oversized requests, and unknown actions are rejected. There is no shell, argv, path, Python expression, URL, or environment-variable input in the request format.

- `STATUS`: publishes a small status report and the existing `monitor/status.json` when present.
- `M15_REPORT`: reads only the newest `reports/**/identity_m15_results.json` (UTF-8, max 16 MiB).
- `LOGS`: reads only the newest `logs/**/*.log` (UTF-8, max 256 KiB).
- `M15_PREFLIGHT`: deliberately returns `BLOCKED`. It remains disabled until a separate read-only preflight entrypoint is reviewed. It never invokes `run_m15_full_termux.sh`, any downloader, or MEGA.

Reports are published on the response branch with SHA-256 and byte count. Known credential patterns are redacted; non-UTF-8 and oversized files are rejected. Redaction is a safeguard, not a guarantee that every possible secret format can be recognized; do not put credentials in diagnostic files.

## Replay and process safety

- SQLite ledger with unique request ID and nonce, stored at `~/.cache/simulazionario/remote-agent/state.sqlite3` (directory 0700, database 0600).
- A response already present on the response branch is a durable replay guard if local state is restored.
- A file lock prevents two local pollers from running concurrently.
- Requests are claimed before execution (at-most-once). If the process crashes after claiming but before publishing, that request is not automatically replayed; inspect the response branch and local log before creating a new request.
- Invalid or expired requests are ignored and never executed.
- Heartbeat is published at startup and every two minutes to `agent/heartbeat.json` on the response branch.

## Install and activate on Termux

From the existing local repository, fetch the agent file from its isolated branch and start it in the background. The repository's Git remote must already have working GitHub fetch and push authentication. The command does not checkout a branch, change the working tree, run an M15 preflight, download market data, upload to MEGA, or deploy anything.

```bash
cd "$HOME/simulazionario-top149" || exit 1
if [ -f "$HOME/.cache/simulazionario/remote-agent/termux-agent.pid" ] && kill -0 "$(cat "$HOME/.cache/simulazionario/remote-agent/termux-agent.pid")" 2>/dev/null; then
  echo "AGENTE GIÀ ATTIVO"; exit 0
fi
git fetch origin ops/termux-remote-agent-20261212 || exit 1
mkdir -p "$HOME/.local/share/simulazionario" "$HOME/.cache/simulazionario/remote-agent" || exit 1
git show "FETCH_HEAD:tools/frattab_monitor/termux_agent.py" > "$HOME/.local/share/simulazionario/termux_agent.py" || exit 1
chmod 700 "$HOME/.local/share/simulazionario/termux_agent.py"
python -m py_compile "$HOME/.local/share/simulazionario/termux_agent.py" || exit 1
termux-wake-lock
nohup python "$HOME/.local/share/simulazionario/termux_agent.py" --repo "$HOME/simulazionario-top149" --interval 45 >> "$HOME/.cache/simulazionario/remote-agent/agent.log" 2>&1 < /dev/null &
echo $! > "$HOME/.cache/simulazionario/remote-agent/termux-agent.pid"
sleep 2
PID="$(cat "$HOME/.cache/simulazionario/remote-agent/termux-agent.pid")"
if kill -0 "$PID" 2>/dev/null; then echo "AGENTE AVVIATO PID=$PID"; else echo "AVVIO FALLITO"; tail -n 40 "$HOME/.cache/simulazionario/remote-agent/agent.log"; exit 1; fi
```

## Request JSON schema

The assistant creates one immutable file named `requests/inbox/<request_id>.json` on the request branch. Example (timestamps and UUID/nonce must be freshly generated):

```json
{
  "schema": 1,
  "request_id": "123e4567-e89b-12d3-a456-426614174000",
  "action": "STATUS",
  "created_at_utc": "2026-12-12T10:00:00Z",
  "expires_at_utc": "2026-12-12T10:10:00Z",
  "nonce": "64-lowercase-hex-characters-generated-randomly",
  "params": {}
}
```

The request TTL may not exceed 15 minutes. A request file is never edited or reused. The assistant reads `responses/<request_id>.json`, its artifact (if any), and `agent/heartbeat.json` from the response branch. Artifact byte count and SHA-256 must match before the report is treated as received.

## Stop

```bash
PID="$(cat "$HOME/.cache/simulazionario/remote-agent/termux-agent.pid" 2>/dev/null)"
if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then kill -TERM "$PID"; fi
termux-wake-unlock
```

Stopping the agent does not delete the local state database, logs, requests, or published reports.

## Read-only Termux terminal diagnostics (v1.1.0)

The agent can now answer a bounded TERMINAL_READ request. It does not expose an interactive shell and cannot read the Android terminal emulator's historical scrollback. Instead, it runs one of four fixed read-only diagnostic readers inside the repository passed with --repo:

- workspace_status: working directory, Python version, Git branch/HEAD/status and top-level entries.
- tradingview_sdk: installed tradingview-sdk distribution version and tradingview_sdk import origin.
- workspace_tree: bounded file inventory for the catalog, evidence, preflight, tools, market fabric and tests directories.
- agent_log: last 160 lines of the agent's own log, if present.

The request schema accepts exactly params: {"command_id": "<allowlisted-id>"}. No command text, shell arguments, arbitrary paths, Python expressions, environment-variable names or URLs are accepted. Output is UTF-8 JSON, redacted, and capped at 256 KiB; the response branch records the artifact byte count and SHA-256.

Canonical consolidation is PR #79 on branch feature/mrc-shadow-scanner-outcomes-20261212. Install this version from that branch and start it with --repo "$HOME/simulazionario-m15-reset-20261212". The request and response queue branches remain the already configured ops/termux-agent-requests and ops/termux-agent-responses; do not create replacement queue branches. This changes only the agent's workspace target; it does not switch branches or modify the workspace. The old poller must be stopped before starting the new one, because the local lock intentionally permits only one active agent.
