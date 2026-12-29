#!/usr/bin/env python3
"""Poll a GitHub request branch and run a strict allowlist of local diagnostics."""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

VERSION = "1.2.0"
REQUEST_BRANCH = "ops/termux-agent-requests"
RESPONSE_BRANCH = "ops/termux-agent-responses"
REQUEST_ROOT = "requests/inbox"
RESPONSE_ROOT = "responses"
HEARTBEAT_PATH = "agent/heartbeat.json"
REPORT_ROOT = "reports"
MAX_REQUEST_BYTES = 16 * 1024
MAX_REPORT_BYTES = 16 * 1024 * 1024
MAX_LOG_BYTES = 256 * 1024
MAX_CLOCK_SKEW_SECONDS = 120
MAX_TTL_SECONDS = 15 * 60
POLL_MIN_SECONDS = 30
ACTIONS = {"STATUS", "M15_REPORT", "M15_PREFLIGHT", "LOGS", "M15_COVERAGE_212", "SCANNER_REPLAY_A2A", "M15_STORAGE_DISCOVERY"}
SECRET_PATTERNS = [
    (re.compile(r"(?i)([\"\']?(?:api[_-]?key|token|secret|password|authorization)[\"\']?\s*[:=]\s*[\"\']?)[^\s,;\"\']+"), r"\1[REDACTED]"),
    (re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/-]+=*"), "Bearer [REDACTED]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "[REDACTED_SECRET]"),
]

class AgentError(Exception):
    pass

def utcnow():
    return dt.datetime.now(dt.timezone.utc)

def iso(value):
    return value.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def parse_time(value):
    if not isinstance(value, str):
        raise AgentError("timestamp missing or invalid")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise AgentError("timestamp missing or invalid") from exc
    if parsed.tzinfo is None:
        raise AgentError("timestamp must include timezone")
    return parsed.astimezone(dt.timezone.utc)

def redact(text):
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text

def run_git(repo: Path, *args, check=True):
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    p = subprocess.run(["git", *args], cwd=repo, env=env, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and p.returncode:
        raise AgentError(f"git {' '.join(args[:3])} failed ({p.returncode})")
    return p

def safe_file(repo: Path, relative: str, max_bytes: int, allowed_root: str):
    candidate = repo / relative
    if candidate.is_symlink():
        raise AgentError("diagnostic file must not be a symlink")
    root = candidate.resolve()
    allowed = (repo / allowed_root).resolve()
    if allowed not in root.parents and root != allowed:
        raise AgentError("path outside diagnostics allowlist")
    if not root.is_file():
        raise AgentError("diagnostic file missing or not a regular file")
    size = root.stat().st_size
    if size > max_bytes:
        raise AgentError(f"diagnostic exceeds {max_bytes} byte limit")
    raw = root.read_bytes()
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise AgentError("diagnostic is not valid UTF-8") from exc
    return redact(text).encode("utf-8")

def latest_report(repo: Path):
    root = repo / "reports"
    if root.is_symlink() or not root.is_dir():
        raise AgentError("reports directory missing or unsafe")
    matches = [p for p in root.rglob("identity_m15_results.json") if p.is_file() and not p.is_symlink()]
    if not matches:
        raise AgentError("identity_m15_results.json not found under reports/")
    return max(matches, key=lambda p: p.stat().st_mtime)

def latest_log(repo: Path):
    root = repo / "logs"
    if root.is_symlink() or not root.is_dir():
        raise AgentError("logs directory missing or unsafe")
    matches = [p for p in root.rglob("*.log") if p.is_file() and not p.is_symlink()]
    if not matches:
        raise AgentError("no .log files found under logs/")
    return max(matches, key=lambda p: p.stat().st_mtime)


def _read_only_db(path: Path):
    """Open an existing SQLite evidence index strictly read-only."""
    if path.is_symlink() or not path.is_file():
        raise AgentError("configured M15 database missing or unsafe")
    uri = "file:" + path.as_posix() + "?mode=ro"
    return sqlite3.connect(uri, uri=True, timeout=5)

def _table_columns(db, table):
    return {row[1] for row in db.execute(f"PRAGMA table_info({table})").fetchall()}

def _within_repo(repo: Path, value: str):
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        candidate = repo / candidate
    resolved = candidate.resolve()
    root = repo.resolve()
    if root not in resolved.parents or candidate.is_symlink() or not resolved.is_file():
        raise AgentError("input file must be a regular non-symlink file inside the workspace")
    return resolved

def m15_coverage_212(repo: Path):
    """Read-only catalog and metadata coverage audit; never reads providers or writes data."""
    import csv
    catalog = repo / "data" / "canonical_listing_universe_212.csv"
    if catalog.is_symlink() or not catalog.is_file():
        raise AgentError("canonical 212 catalog missing or unsafe")
    if catalog.stat().st_size > 2 * 1024 * 1024:
        raise AgentError("canonical 212 catalog exceeds size limit")
    with catalog.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 212:
        return json.dumps({"state":"BLOCKED","reason":"canonical_catalog_count_mismatch",
                           "catalog_rows":len(rows),"expected":212}, ensure_ascii=False, indent=2).encode()
    def counts(field):
        result = {}
        for row in rows:
            key = (row.get(field) or "MISSING").strip() or "MISSING"
            result[key] = result.get(key, 0) + 1
        return dict(sorted(result.items()))
    payload = {
        "schema": 1, "action": "M15_COVERAGE_212", "checked_at_utc": iso(utcnow()),
        "state": "UNVERIFIED", "catalog": {
            "path": "data/canonical_listing_universe_212.csv", "rows": len(rows),
            "lots": counts("perimeter_lot"), "identity_status": counts("identity_status"),
            "source_mapping_status": counts("source_mapping_status"),
            "m15_status": counts("m15_status"),
        },
        "coverage_window_days": 30, "timeframe": "15m",
        "coverage_basis": "metadata only; raw OHLCV object read-back is not implied",
        "market_data_downloaded": False, "mega_accessed": False, "database_written": False,
    }
    db_value = os.environ.get("M15_DATABASE")
    if not db_value:
        payload["database"] = {"state":"UNVERIFIED","reason":"M15_DATABASE_not_configured"}
    else:
        db_path = _within_repo(repo, db_value)
        db = _read_only_db(db_path)
        try:
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            required = {"listings", "market_data_partitions", "data_manifests"}
            if not required.issubset(tables):
                payload["database"] = {"state":"BLOCKED","reason":"required_tables_missing",
                                       "tables_present":sorted(tables & required)}
            else:
                lc = _table_columns(db, "listings")
                pc = _table_columns(db, "market_data_partitions")
                mc = _table_columns(db, "data_manifests")
                needed = ({"listing_id","ticker","provider_symbol","quality_status"} <= lc
                          and {"listing_id","timeframe","interval_start_utc","interval_end_utc",
                               "manifest_sha256","row_count","quality_status"} <= pc
                          and {"manifest_sha256","object_path","verification_status","content_sha256"} <= mc)
                if not needed:
                    payload["database"] = {"state":"BLOCKED","reason":"schema_columns_unexpected"}
                else:
                    cutoff = (utcnow() - dt.timedelta(days=30)).isoformat()
                    query = """
                      SELECT l.listing_id,l.ticker,l.provider_symbol,
                             p.interval_start_utc,p.interval_end_utc,p.row_count,p.quality_status,
                             m.object_path,m.verification_status,m.content_sha256
                      FROM market_data_partitions p
                      JOIN listings l ON l.listing_id=p.listing_id
                      JOIN data_manifests m ON m.manifest_sha256=p.manifest_sha256
                      WHERE lower(p.timeframe) IN ('15m','15min','m15')
                        AND p.interval_end_utc >= ?
                      ORDER BY l.ticker,p.interval_start_utc
                    """
                    parts = db.execute(query, (cutoff,)).fetchall()
                    by_ticker = {}
                    for rec in parts:
                        key = str(rec[1]).upper()
                        by_ticker.setdefault(key, []).append(rec)
                    catalog_status = {}
                    for row in rows:
                        ticker = (row.get("ticker") or "").upper()
                        matches = by_ticker.get(ticker, [])
                        catalog_status[ticker] = {
                            "partition_count":len(matches),
                            "metadata_rows":sum(int(x[5]) for x in matches),
                            "verified_manifests":sum(1 for x in matches if x[8] == "VERIFIED"),
                            "unverified_manifests":sum(1 for x in matches if x[8] != "VERIFIED"),
                            "objects":sorted({str(x[7]) for x in matches}),
                        }
                    payload["database"] = {
                        "state":"METADATA_ONLY", "path":str(db_path.relative_to(repo)),
                        "partition_records":len(parts),
                        "catalog_tickers_with_partitions":sum(1 for v in catalog_status.values() if v["partition_count"]),
                        "catalog_tickers_without_partitions":sum(1 for v in catalog_status.values() if not v["partition_count"]),
                        "catalog_coverage":catalog_status,
                        "note":"Partition metadata is not proof that remote OHLCV bytes exist or pass hash read-back.",
                    }
                    payload["state"] = "PARTIAL"
        finally:
            db.close()
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")


def m15_storage_discovery(repo: Path):
    """Bounded read-only discovery of existing SQLite stores; never creates or modifies files."""
    home = Path.home()
    roots = [
        repo / "data", repo / "var", repo / "state", repo / "storage",
        repo / ".state", repo / "market_fabric",
        home / ".local" / "share" / "simulazionario",
        home / ".cache" / "simulazionario",
    ]
    # Include known SIMULazionario workspaces, but inspect only their conventional data roots.
    try:
        for child in home.glob("simulazionario*"):
            if child.is_dir() and not child.is_symlink():
                roots.extend(child / name for name in
                             ("data", "var", "state", "storage", ".state", "market_fabric"))
    except OSError:
        pass
    roots = [p for p in roots if p.is_dir() and not p.is_symlink()]
    seen_dirs, seen_files, candidates = set(), set(), []
    relevant = {"listings", "market_data_partitions", "data_manifests"}
    for root in roots:
        for current, dirs, files in os.walk(root, topdown=True, followlinks=False):
            current_path = Path(current)
            try:
                depth = len(current_path.relative_to(root).parts)
            except ValueError:
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs if d not in
                       {".git", "__pycache__", "node_modules", ".venv", "venv"}
                       and not (current_path / d).is_symlink()]
            if depth >= 4:
                dirs[:] = []
            key_dir = str(current_path.resolve())
            if key_dir in seen_dirs:
                dirs[:] = []
                continue
            seen_dirs.add(key_dir)
            for name in files:
                if not name.lower().endswith((".db", ".sqlite", ".sqlite3")):
                    continue
                path = current_path / name
                try:
                    if path.is_symlink() or not path.is_file():
                        continue
                    resolved = path.resolve()
                    key = str(resolved)
                    if key in seen_files:
                        continue
                    seen_files.add(key)
                    size = resolved.stat().st_size
                    uri = resolved.as_uri() + "?mode=ro"
                    db = sqlite3.connect(uri, uri=True, timeout=3)
                    try:
                        tables = {r[0] for r in db.execute(
                            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                        )}
                        cols_ok = False
                        if relevant.issubset(tables):
                            lc = _table_columns(db, "listings")
                            pc = _table_columns(db, "market_data_partitions")
                            mc = _table_columns(db, "data_manifests")
                            cols_ok = (
                                {"listing_id","ticker","provider_symbol","quality_status"} <= lc
                                and {"listing_id","timeframe","interval_start_utc","interval_end_utc",
                                     "manifest_sha256","row_count","quality_status"} <= pc
                                and {"manifest_sha256","object_path","verification_status","content_sha256"} <= mc
                            )
                        candidates.append({
                            "path": key, "bytes": size,
                            "market_fabric_tables_present": sorted(tables & relevant),
                            "market_fabric_schema_match": cols_ok,
                        })
                    finally:
                        db.close()
                except (OSError, sqlite3.Error, ValueError):
                    continue
    candidates.sort(key=lambda x: (not x["market_fabric_schema_match"], x["path"]))
    matches = sum(1 for x in candidates if x["market_fabric_schema_match"])
    payload = {
        "schema": 1, "action": "M15_STORAGE_DISCOVERY",
        "checked_at_utc": iso(utcnow()),
        "state": "COMPLETED" if matches == 1 else ("PARTIAL" if matches > 1 else "UNVERIFIED"),
        "search_scope": "workspace data roots and known SIMULazionario local state roots; max depth 4",
        "files_examined": len(seen_files), "sqlite_candidates": len(candidates),
        "market_fabric_schema_matches": matches, "candidates": candidates[:100],
        "read_only": True, "database_created": False, "database_modified": False,
        "mega_accessed": False, "market_data_downloaded": False,
    }
    if not candidates:
        payload["reason"] = "no_existing_sqlite_files_found_in_bounded_roots"
    elif matches == 0:
        payload["reason"] = "no_candidate_matches_market_fabric_v2_schema"
    elif matches > 1:
        payload["reason"] = "multiple_market_fabric_databases_require_disambiguation"
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")

def scanner_replay_a2a(repo: Path):
    """Point-in-time replay of the pure candle engine on an already-local M15 CSV."""
    import pandas as pd
    configured = os.environ.get("A2A_M15_REPLAY_CSV")
    candidates = [configured] if configured else [
        "data/m15/A2A.MI.csv", "var/m15/A2A.MI.csv", "reports/A2A.MI_M15.csv"
    ]
    source = None
    for value in candidates:
        if not value:
            continue
        try:
            source = _within_repo(repo, value)
            break
        except AgentError:
            continue
    base = {
        "schema":1, "action":"SCANNER_REPLAY_A2A", "checked_at_utc":iso(utcnow()),
        "symbol":"A2A.MI", "timeframe":"15m", "state":"BLOCKED",
        "market_data_downloaded":False, "ledger_written":False, "mega_accessed":False,
        "lookahead_policy":"each decision uses only rows available at that bar close",
    }
    if source is None:
        base["reason"] = "no_existing_local_A2A_M15_CSV_in_approved_paths"
        base["required_columns"] = ["timestamp","Open","High","Low","Close","Volume"]
        return json.dumps(base, ensure_ascii=False, indent=2).encode("utf-8")
    if source.stat().st_size > 64 * 1024 * 1024:
        raise AgentError("A2A replay input exceeds 64 MiB")
    frame = pd.read_csv(source)
    time_col = next((c for c in ("timestamp","datetime","time","Date") if c in frame.columns), None)
    if time_col is None:
        raise AgentError("A2A M15 CSV requires timestamp/datetime/time/Date column")
    frame[time_col] = pd.to_datetime(frame[time_col], utc=True, errors="raise")
    frame = frame.set_index(time_col).sort_index()
    if frame.index.has_duplicates:
        raise AgentError("A2A M15 CSV contains duplicate timestamps")
    required = {"Open","High","Low","Close","Volume"}
    if not required.issubset(frame.columns):
        raise AgentError("A2A M15 CSV missing OHLCV columns")
    if len(frame) < 30:
        raise AgentError("A2A M15 CSV has fewer than 30 bars")
    import candle_engine
    events = []
    errors = {}
    for end in range(30, len(frame) + 1):
        window = frame.iloc[:end]
        as_of = window.index[-1] + pd.Timedelta(minutes=15)
        try:
            result = candle_engine.detect_candles(window, timeframe="15min", as_of=as_of)
            for event in result.get("events", []):
                events.append({"bar_close_time":event.get("bar_close_time"),
                               "event_code":event.get("event_code"),
                               "direction":event.get("direction")})
        except Exception as exc:
            key = type(exc).__name__ + ":" + str(exc)
            errors[key] = errors.get(key, 0) + 1
    base.update({
        "state":"PARTIAL", "source_file":str(source.relative_to(repo)),
        "bars":len(frame), "first_bar_open_utc":frame.index[0].isoformat(),
        "last_bar_open_utc":frame.index[-1].isoformat(),
        "replayed_windows":max(0,len(frame)-29), "candle_engine_events":len(events),
        "events_by_code":{k:sum(1 for e in events if e["event_code"]==k)
                          for k in sorted({e["event_code"] for e in events})},
        "engine_errors":errors, "events":events[-500:],
        "scope_limit":"CANDLE engine only; remaining scanner engines are not yet replayed",
        "source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
    })
    return json.dumps(base, ensure_ascii=False, indent=2).encode("utf-8")

def handle_action(repo: Path, action: str):
    now = iso(utcnow())
    if action == "STATUS":
        branch = run_git(repo, "branch", "--show-current").stdout.strip()
        head = run_git(repo, "rev-parse", "HEAD").stdout.strip()
        status = run_git(repo, "status", "--porcelain", check=False)
        monitor = repo / "monitor" / "status.json"
        monitor_status = None
        if monitor.is_file() and not monitor.is_symlink() and monitor.stat().st_size <= 256 * 1024:
            try:
                monitor_status = json.loads(monitor.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                monitor_status = {"state": "unreadable"}
        elif monitor.exists():
            monitor_status = {"state": "unavailable_or_too_large"}
        payload = {"agent_version": VERSION, "checked_at_utc": now,
                   "git_branch": branch, "git_head": head,
                   "working_tree_clean": not bool(status.stdout.strip()),
                   "monitor_status": monitor_status}
        return redact(json.dumps(payload, ensure_ascii=False, indent=2)).encode("utf-8"), "application/json", "status.json"
    if action == "M15_REPORT":
        path = latest_report(repo)
        rel = path.relative_to(repo).as_posix()
        return safe_file(repo, rel, MAX_REPORT_BYTES, "reports"), "application/json", "identity_m15_results.json"
    if action == "LOGS":
        path = latest_log(repo)
        rel = path.relative_to(repo).as_posix()
        data = safe_file(repo, rel, MAX_LOG_BYTES, "logs")
        return data, "text/plain; charset=utf-8", "latest.log"
    if action == "M15_COVERAGE_212":
        return m15_coverage_212(repo), "application/json", "m15-coverage-212.json"
    if action == "SCANNER_REPLAY_A2A":
        return scanner_replay_a2a(repo), "application/json", "scanner-replay-a2a.json"
    if action == "M15_STORAGE_DISCOVERY":
        return m15_storage_discovery(repo), "application/json", "m15-storage-discovery.json"
    if action == "M15_PREFLIGHT":
        # Deliberately disabled: the existing full runner can proceed into the downloader.
        payload = {"state": "BLOCKED", "action": action,
                   "reason": "Read-only preflight entrypoint is not yet approved. The agent will not call run_m15_full_termux.sh or any downloader."}
        return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"), "application/json", "preflight-blocked.json"
    raise AgentError("action not allowlisted")

def validate_request(raw: bytes, filename: str, now=None):
    if len(raw) > MAX_REQUEST_BYTES:
        raise AgentError("request too large")
    try:
        obj = json.loads(raw.decode("utf-8", errors="strict"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AgentError("request must be valid UTF-8 JSON") from exc
    if not isinstance(obj, dict) or type(obj.get("schema")) is not int or obj.get("schema") != 1:
        raise AgentError("unsupported request schema")
    rid = obj.get("request_id")
    try:
        parsed_id = uuid.UUID(str(rid))
    except (ValueError, TypeError, AttributeError) as exc:
        raise AgentError("invalid request_id") from exc
    if str(parsed_id) != rid or filename != f"{rid}.json":
        raise AgentError("request filename/id mismatch")
    action = obj.get("action")
    if not isinstance(action, str) or action not in ACTIONS:
        raise AgentError("action not allowlisted")
    if set(obj) - {"schema", "request_id", "action", "created_at_utc", "expires_at_utc", "nonce", "params"}:
        raise AgentError("request contains unsupported fields")
    if obj.get("params") not in ({}, None):
        raise AgentError("request parameters are not supported")
    nonce = obj.get("nonce")
    if not isinstance(nonce, str) or not re.fullmatch(r"[a-f0-9]{64}", nonce):
        raise AgentError("invalid nonce")
    created = parse_time(obj.get("created_at_utc"))
    expires = parse_time(obj.get("expires_at_utc"))
    now = now or utcnow()
    if created > now + dt.timedelta(seconds=MAX_CLOCK_SKEW_SECONDS):
        raise AgentError("request timestamp is in the future")
    if expires <= now:
        raise AgentError("request expired")
    if expires <= created or (expires - created).total_seconds() > MAX_TTL_SECONDS:
        raise AgentError("request TTL invalid")
    if created < now - dt.timedelta(seconds=MAX_TTL_SECONDS + MAX_CLOCK_SKEW_SECONDS):
        raise AgentError("request too old")
    return obj

def validate_origin(origin: str):
    normalized = origin.strip()
    allowed = re.compile(r"^(?:https://github\.com/|http://github\.com/|ssh://git@github\.com/|git@github\.com:|git://github\.com/)GIPO1980/simulazionario-bot(?:\.git)?/?$", re.IGNORECASE)
    if not allowed.fullmatch(normalized):
        raise AgentError("origin must be GIPO1980/simulazionario-bot on GitHub")

def claim_request(db, request):
    nonce_hash = hashlib.sha256(request["nonce"].encode()).hexdigest()
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT INTO requests(request_id, nonce_hash, state, seen_at_utc) VALUES(?,?,?,?)",
                   (request["request_id"], nonce_hash, "PROCESSING", iso(utcnow())))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        db.rollback()
        return False

def init_state(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(path.parent, 0o700)
    except OSError:
        pass
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("CREATE TABLE IF NOT EXISTS requests (request_id TEXT PRIMARY KEY, nonce_hash TEXT UNIQUE NOT NULL, state TEXT NOT NULL, seen_at_utc TEXT NOT NULL)")
    db.commit()
    os.chmod(path, 0o600)
    return db

def fetch_branch(repo: Path, branch: str):
    ref = f"+refs/heads/{branch}:refs/remotes/origin/{branch}"
    run_git(repo, "fetch", "--no-tags", "origin", ref)
    return f"refs/remotes/origin/{branch}"

def list_requests(repo: Path, ref: str):
    result = run_git(repo, "ls-tree", "-r", "--name-only", ref, "--", REQUEST_ROOT)
    return [line for line in result.stdout.splitlines()
            if re.fullmatch(rf"{re.escape(REQUEST_ROOT)}/[0-9a-f-]{{36}}\.json", line)]

def read_request(repo: Path, ref: str, path: str):
    p = run_git(repo, "show", f"{ref}:{path}")
    raw = p.stdout.encode("utf-8")
    if len(raw) > MAX_REQUEST_BYTES:
        raise AgentError("request too large")
    return raw

def artifact_metadata(path: str, artifact: bytes, content_type: str):
    return {"path": path, "bytes": len(artifact), "sha256": hashlib.sha256(artifact).hexdigest(), "content_type": content_type}

def publish_result(repo: Path, request: dict, state: str, detail: str,
                   artifact: bytes | None = None, content_type="application/json", filename="report.bin"):
    response_branch_ref = fetch_branch(repo, RESPONSE_BRANCH)
    temp = Path(tempfile.mkdtemp(prefix="termux-agent-response-"))
    shutil.rmtree(temp)
    run_git(repo, "worktree", "add", "--detach", str(temp), response_branch_ref)
    try:
        run_git(temp, "config", "user.name", "SIMULazionario Termux Agent")
        run_git(temp, "config", "user.email", "termux-agent@users.noreply.github.com")
        rid = request["request_id"]
        artifact_info = None
        if artifact is not None:
            report_dir = temp / REPORT_ROOT / rid
            report_dir.mkdir(parents=True, exist_ok=False)
            (report_dir / filename).write_bytes(artifact)
            artifact_info = artifact_metadata(f"{REPORT_ROOT}/{rid}/{filename}", artifact, content_type)
        payload = {"schema": 1, "request_id": rid, "action": request["action"],
                   "state": state, "completed_at_utc": iso(utcnow()),
                   "detail": detail, "artifact": artifact_info}
        response_path = temp / RESPONSE_ROOT / f"{rid}.json"
        response_path.parent.mkdir(parents=True, exist_ok=True)
        response_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        run_git(temp, "add", "--", str(response_path.relative_to(temp)))
        if artifact_info:
            run_git(temp, "add", "--", artifact_info["path"])
        run_git(temp, "commit", "-m", f"termux-agent: {request['action']} {state} {rid[:8]}")
        run_git(temp, "push", "origin", f"HEAD:refs/heads/{RESPONSE_BRANCH}")
        return payload
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(temp)], cwd=repo,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.rmtree(temp, ignore_errors=True)

def publish_heartbeat(repo: Path, interval_seconds: int):
    response_branch_ref = fetch_branch(repo, RESPONSE_BRANCH)
    temp = Path(tempfile.mkdtemp(prefix="termux-agent-heartbeat-"))
    shutil.rmtree(temp)
    run_git(repo, "worktree", "add", "--detach", str(temp), response_branch_ref)
    try:
        run_git(temp, "config", "user.name", "SIMULazionario Termux Agent")
        run_git(temp, "config", "user.email", "termux-agent@users.noreply.github.com")
        payload = {"schema": 1, "agent_version": VERSION, "state": "RUNNING",
                   "updated_at_utc": iso(utcnow()), "poll_interval_seconds": interval_seconds}
        target = temp / HEARTBEAT_PATH
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        run_git(temp, "add", "--", HEARTBEAT_PATH)
        run_git(temp, "commit", "-m", "termux-agent: heartbeat")
        run_git(temp, "push", "origin", f"HEAD:refs/heads/{RESPONSE_BRANCH}")
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(temp)], cwd=repo,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.rmtree(temp, ignore_errors=True)

def process_one(repo, db, ref, path):
    filename = path.rsplit("/", 1)[-1]
    try:
        request = validate_request(read_request(repo, ref, path), filename)
    except Exception as exc:
        print(f"IGNORED {filename}: {exc}", flush=True)
        return
    response_ref = f"refs/remotes/origin/{RESPONSE_BRANCH}"
    exists = run_git(repo, "cat-file", "-e", f"{response_ref}:{RESPONSE_ROOT}/{request['request_id']}.json", check=False)
    if exists.returncode == 0:
        return
    if not claim_request(db, request):
        return
    try:
        artifact, content_type, filename = handle_action(repo, request["action"])
        state = "COMPLETED"
        if request["action"] == "M15_PREFLIGHT":
            state = "BLOCKED"
        elif content_type == "application/json":
            try:
                result_state = json.loads(artifact.decode("utf-8")).get("state")
                if result_state in {"BLOCKED", "PARTIAL", "UNVERIFIED", "ERROR"}:
                    state = result_state
            except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
                state = "FAILED"
        detail = ("Allowlisted action completed." if state == "COMPLETED"
                  else f"Diagnostic result: {state}.")
    except Exception as exc:
        artifact = json.dumps({"state": "FAILED", "error": str(exc)}, ensure_ascii=False, indent=2).encode("utf-8")
        content_type, filename, state, detail = "application/json", "error.json", "FAILED", "Diagnostic handler failed."
    try:
        publish_result(repo, request, state, detail, artifact, content_type, filename)
        db.execute("UPDATE requests SET state=? WHERE request_id=?", (state, request["request_id"]))
        db.commit()
        print(f"{request['action']} {state} {request['request_id']}", flush=True)
    except Exception as exc:
        db.execute("UPDATE requests SET state='PUBLISH_FAILED' WHERE request_id=?", (request["request_id"],))
        db.commit()
        print(f"PUBLISH_FAILED {request['request_id']}: {exc}", file=sys.stderr, flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--interval", type=int, default=45)
    parser.add_argument("--state", default="~/.cache/simulazionario/remote-agent/state.sqlite3")
    parser.add_argument("--once", action="store_true", help="poll once and exit; intended for tests")
    args = parser.parse_args()
    if args.interval < POLL_MIN_SECONDS:
        parser.error(f"--interval must be at least {POLL_MIN_SECONDS} seconds")
    repo = Path(args.repo).expanduser().resolve()
    if not (repo / ".git").exists():
        parser.error(f"not a Git repository: {repo}")
    origin = run_git(repo, "remote", "get-url", "origin").stdout.strip().lower()
    try:
        validate_origin(origin)
    except AgentError as exc:
        parser.error(str(exc))
    for branch in (REQUEST_BRANCH, RESPONSE_BRANCH):
        fetch_branch(repo, branch)
    state_path = Path(args.state).expanduser()
    lock_path = state_path.with_suffix(state_path.suffix + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+") as lock:
        os.chmod(lock_path, 0o600)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error("another Termux agent instance is already running")
        db = init_state(state_path)
        try:
            last_heartbeat = 0.0
            while True:
                ref = fetch_branch(repo, REQUEST_BRANCH)
                for path in list_requests(repo, ref):
                    process_one(repo, db, ref, path)
                if time.monotonic() - last_heartbeat >= 120:
                    publish_heartbeat(repo, args.interval)
                    last_heartbeat = time.monotonic()
                if args.once:
                    break
                time.sleep(args.interval)
        finally:
            db.close()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Termux agent stopped by user.", file=sys.stderr)
        sys.exit(130)
    except Exception as exc:
        print(f"TERMUX_AGENT_FATAL: {exc}", file=sys.stderr)
        sys.exit(2)
