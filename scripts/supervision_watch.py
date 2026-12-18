#!/usr/bin/env python3
"""Supervision watcher: classify recent OpenCode sessions from the local db.

Read-only sqlite (uri mode=ro) on ~/.local/share/opencode/opencode.db.
Prints `EVENT <STATE> <id> <title>` lines with sanitised titles only;
part text/content is never printed. Missing db/tables -> exit 2.
Loop mode (default): poll, print only per-session state transitions.
--state-file PATH: persist {session_id: last_reported_state} as JSON so
dedup survives restarts; corrupt/unreadable file warns and starts empty.
--readback EXPECTED_JSON: compare lane evidence once and report field names.
"""
import argparse
import json
import os
import sqlite3
import sys
import time
from collections.abc import Mapping
from contextlib import closing
from pathlib import Path

DEFAULT_DB = Path.home() / ".local" / "share" / "opencode" / "opencode.db"
SESSION_COLS = ("id", "title", "time_created", "time_updated", "time_idle", "idle_outcome")
_OUTCOMES = {"failed": "FAILED", "succeeded": "FINISH", "interrupted": "INTERRUPTED"}
_PART_LIMIT = 20
_T3_FIELDS = {
    "provider": "providerInstanceId", "model": "model", "harness": "driverKind",
    "effort": "reasoningEffort", "permission": "runtimeMode", "paid_free": "paid_free",
    "lane": "lane",
}


def _field(row, key, idx):
    if isinstance(row, Mapping):
        return row.get(key)
    if isinstance(row, (tuple, list)):
        return row[idx] if idx < len(row) else None
    try:
        return row[key]
    except Exception:
        return getattr(row, key, None)


def _parts(latest_parts):
    """Yield (type, data_dict) most-recent-first. Parts may be parsed dicts,
    {'type':..,'data':json-or-dict} rows, (type, data) tuples, or JSON text."""
    if latest_parts is None:
        return
    if isinstance(latest_parts, (Mapping, str)):
        latest_parts = [latest_parts]
    for part in latest_parts:
        col_type, data = None, part
        if isinstance(part, (tuple, list)) and len(part) >= 2:
            col_type, data = part[0], part[1]
        elif isinstance(part, Mapping) and "data" in part:
            col_type, data = part.get("type"), part["data"]
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except ValueError:
                data = {}
        if not isinstance(data, Mapping):
            data = {}
        yield col_type or data.get("type"), data


def classify(session_row, latest_parts, now_ms=None, stall_after_sec=300):
    """Pure: one of PENDING-QUESTION, FAILED, FINISH, INTERRUPTED, STALL,
    RUNNING, IDLE-UNKNOWN. Pending (latest tool part only) beats outcomes
    and stall. latest_parts is most-recent-first."""
    if now_ms is None:
        now_ms = int(time.time() * 1000)
    for ptype, data in _parts(latest_parts):
        name = data.get("tool") or data.get("name")  # real db uses "name", spec fixtures "tool"
        if ptype != "tool" and not name:
            continue
        state = data.get("state") if isinstance(data.get("state"), Mapping) else {}
        if name == "question" and (state.get("status") or data.get("status")) in ("running", "pending"):
            return "PENDING-QUESTION"
        break
    outcome = _field(session_row, "idle_outcome", 5)
    if outcome in _OUTCOMES:
        return _OUTCOMES[outcome]
    if outcome is not None:
        return "IDLE-UNKNOWN"
    updated = _field(session_row, "time_updated", 3)
    if updated is None:
        return "IDLE-UNKNOWN"
    try:
        age_ms = now_ms - int(updated)
    except (TypeError, ValueError):
        return "IDLE-UNKNOWN"
    return "STALL" if age_ms > stall_after_sec * 1000 else "RUNNING"


def sanitize_title(title):
    clean = "".join(c if " " <= c != "\x7f" else " " for c in str(title or ""))
    return " ".join(clean.split()) or "-"


def _open(db_path):
    conn = sqlite3.connect(f"{Path(db_path).as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    missing = {"session_v2", "session_part"} - tables
    if missing:
        conn.close()
        raise ValueError(f"missing table(s): {', '.join(sorted(missing))}")
    return conn


def _readback_object(path, label):
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise ValueError(f"cannot read {label} JSON") from None
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object")
    return value


def _observed(value):
    return isinstance(value, str) and bool(value.strip()) and value.strip().upper() != "UNKNOWN"


def _db_readback(conn, session_id):
    if not conn.execute("SELECT id FROM session_v2 WHERE id=?", (session_id,)).fetchone():
        return None
    lane = {}
    if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='session_message'").fetchone():
        rows = conn.execute(
            "SELECT data FROM session_message WHERE session_id=? ORDER BY time_created DESC, rowid DESC",
            (session_id,),
        )
        for _, data in _parts(row["data"] for row in rows):
            if data.get("role") == "assistant":
                lane.update(provider=data.get("providerID"), model=data.get("modelID"),
                            effort=data.get("variant"))
                break
    return lane


def _skill_evidence(conn, session_id):
    rows = conn.execute("SELECT data FROM session_part WHERE session_id=? AND type='tool'", (session_id,))
    for _, data in _parts(row["data"] for row in rows):
        state = data.get("state")
        if (data.get("tool") or data.get("name")) == "skill" and isinstance(state, Mapping):
            if state.get("status") == "completed":
                return "PRESENT"
    return "ABSENT"


def _lane_readback(args):
    try:
        expected = _readback_object(args.readback, "expected lane")
        for field in _T3_FIELDS:
            if not _observed(expected.get(field)):
                raise ValueError(f"expected lane requires {field}")
        if expected["paid_free"] not in ("paid", "free"):
            raise ValueError("expected paid_free must be paid or free")

        observed = []
        session_id = args.sessions[0] if args.sessions else None
        if args.t3_evidence:
            evidence = _readback_object(args.t3_evidence, "observer evidence")
            if evidence.get("threadId") != args.thread:
                raise ValueError("observer evidence thread does not match --thread")
            observed.append({field: evidence.get(key) for field, key in _T3_FIELDS.items()})
            session_id = evidence.get("session_id")

        mapped = _observed(session_id)
        skills = "UNKNOWN"
        if mapped and args.db:
            with closing(_open(Path(args.db).expanduser().resolve())) as conn:
                db_lane = _db_readback(conn, session_id)
                mapped = db_lane is not None
                if mapped:
                    skills = _skill_evidence(conn, session_id)
                    if not args.thread:
                        db_lane["harness"] = "opencode"
                    observed.append(db_lane)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except sqlite3.Error:
        print("error: cannot read OpenCode lane evidence", file=sys.stderr)
        return 2

    unknown = [] if mapped else ["mapping"]
    mismatches = []
    for field in _T3_FIELDS:
        values = [source.get(field) for source in observed if _observed(source.get(field))]
        if field == "paid_free":
            values = [value for value in values if value in ("paid", "free")]
        if any(value != expected[field] for value in values):
            mismatches.append(field)
        elif not values:
            unknown.append(field)

    verdict = "MISMATCH" if mismatches else "UNKNOWN" if unknown else "MATCH"
    print(f"LANE_READBACK {verdict}")
    print(f"SKILL_EVIDENCE {skills}")
    if unknown:
        print(f"WARN LANE_UNKNOWN fields={','.join(unknown)}", file=sys.stderr)
    if mismatches:
        severity = "DEFECT" if args.enforce else "WARN"
        print(f"{severity} LANE_MISMATCH fields={','.join(mismatches)}", file=sys.stderr)
        return int(args.enforce)
    return 0


def _part_order(conn):
    cols = [r[1] for r in conn.execute("PRAGMA table_info(session_part)")]
    return "time_created DESC, rowid DESC" if "time_created" in cols else "rowid DESC"


def snapshot(conn, limit=20, session_ids=None, stall_after_sec=300, now_ms=None):
    if now_ms is None:
        now_ms = int(time.time() * 1000)
    sql = f"SELECT {', '.join(SESSION_COLS)} FROM session_v2"
    params = []
    if session_ids:
        sql += f" WHERE id IN ({', '.join('?' * len(session_ids))})"
        params += list(session_ids)
    sql += " ORDER BY time_updated DESC LIMIT ?"
    params.append(limit)
    order = _part_order(conn)
    out = []
    for row in conn.execute(sql, params).fetchall():
        sid = _field(row, "id", 0)
        parts = [(r[0], r[1]) for r in conn.execute(
            f"SELECT type, data FROM session_part WHERE session_id=? ORDER BY {order} LIMIT ?",
            (sid, _PART_LIMIT))]
        out.append((classify(row, parts, now_ms, stall_after_sec), sid, _field(row, "title", 1)))
    return out


def _load_state(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        print(f"warning: cannot read state file {path}: {e}; starting empty", file=sys.stderr)
        return {}
    if not isinstance(data, dict):
        print(f"warning: state file {path} is not a JSON object; starting empty", file=sys.stderr)
        return {}
    return {sid: state for sid, state in data.items() if isinstance(sid, str) and isinstance(state, str)}


def _save_state(path, state):
    tmp = path.with_name(f"{path.name}.tmp")
    try:
        tmp.write_text(json.dumps(state, sort_keys=True), encoding="utf-8")
        os.replace(tmp, path)
    except OSError as e:
        print(f"warning: cannot save state file {path}: {e}", file=sys.stderr)
        try:
            tmp.unlink()
        except OSError:
            pass


def main(argv=None):
    ap = argparse.ArgumentParser(description="Supervision watcher over the OpenCode session db (read-only).")
    ap.add_argument("--db", help="path to opencode.db")
    ap.add_argument("--once", action="store_true", help="print one snapshot and exit")
    ap.add_argument("--limit", type=int, default=20, help="most recent N sessions (default 20)")
    ap.add_argument("--session", action="append", default=[], dest="sessions", metavar="ID",
                    help="filter to session id (repeatable)")
    ap.add_argument("--interval", type=float, default=15, help="loop poll seconds (default 15)")
    ap.add_argument("--stall-after-sec", "--stall-after", type=float, default=300,
                    dest="stall_after_sec", help="idle-outcome-None age over which a session is STALL (default 300)")
    ap.add_argument("--state-file", default=None, metavar="PATH",
                    help="persist last reported state per session to PATH (JSON); emit only on change vs persisted state")
    ap.add_argument("--readback", metavar="EXPECTED_JSON", help="compare lane evidence once")
    ap.add_argument("--thread", metavar="ID", help="T3 thread to verify during lane readback")
    ap.add_argument("--t3-evidence", metavar="JSON", help="observer-supplied T3 lane evidence")
    ap.add_argument("--enforce", action="store_true", help="fail lane readback on observed mismatches")
    args = ap.parse_args(argv)
    if args.readback:
        if args.state_file:
            ap.error("--readback cannot be combined with --state-file")
        if args.thread or args.t3_evidence:
            if not (args.thread and args.t3_evidence) or args.sessions:
                ap.error("T3 readback requires --thread and --t3-evidence; mapping comes from the evidence")
        elif len(args.sessions) != 1 or not args.db:
            ap.error("OpenCode readback requires one --session and an explicit --db")
        return _lane_readback(args)
    if args.thread or args.t3_evidence or args.enforce:
        ap.error("lane evidence options require --readback")
    if args.limit < 1:
        ap.error("--limit must be >= 1")
    if args.interval < 0:
        ap.error("--interval must be >= 0")

    state_path = Path(args.state_file).expanduser() if args.state_file else None
    if state_path is not None:
        if not state_path.parent.is_dir():
            print(f"error: state file parent directory does not exist: {state_path.parent}", file=sys.stderr)
            return 2
        if state_path.is_dir():
            print(f"error: state file is a directory: {state_path}", file=sys.stderr)
            return 2
    last = _load_state(state_path) if state_path is not None else {}

    db = Path(args.db or DEFAULT_DB).expanduser()
    if not db.is_file():
        print(f"error: database not found: {db}", file=sys.stderr)
        return 2
    try:
        conn = _open(db)
    except (sqlite3.Error, ValueError) as e:
        print(f"error: cannot open database {db}: {e}", file=sys.stderr)
        return 2
    try:
        if args.once:
            for state, sid, title in snapshot(conn, args.limit, args.sessions or None, args.stall_after_sec):
                if state_path is not None and last.get(sid) == state:
                    continue
                print(f"EVENT {state} {sid} {sanitize_title(title)}", flush=True)
                if state_path is not None:
                    last[sid] = state
            if state_path is not None:
                _save_state(state_path, last)
            return 0
        while True:
            changed = False
            for state, sid, title in snapshot(conn, args.limit, args.sessions or None, args.stall_after_sec):
                if last.get(sid) != state:
                    print(f"EVENT {state} {sid} {sanitize_title(title)}", flush=True)
                    last[sid] = state
                    changed = True
            if state_path is not None and changed:
                _save_state(state_path, last)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        if state_path is not None:
            _save_state(state_path, last)
        return 0
    except sqlite3.Error as e:
        print(f"error: database query failed: {e}", file=sys.stderr)
        return 2
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
