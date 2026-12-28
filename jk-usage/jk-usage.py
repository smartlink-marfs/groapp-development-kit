#!/usr/bin/env python3
"""jk-usage ledger helper, schema groapp.jk-usage.v2. Runner-neutral.

One ledger file per task:  <home>/<app>/<epic>/sessions_<task>.json
Home: $JK_USAGE_HOME, default ~/.jk-work

The coding agent makes the JK MCP calls (start_session, stop_session,
edit_session). This script only keeps the local ledger and computes ai_usage.

Commands:
  open-timer   --app A --epic E --task T --workspace W --jk-session S --service X --device D [--list-id L]
  bind-runner  --task T --jk-session S --runner R --runner-session RS --usage-json J
  snapshot     --task T --runner-session RS --usage-json J
  close-timer  --task T --jk-session S          prints payload for stop_session / edit_session
  record-sent  --task T --jk-session S --action stop_session|edit_session [--reported-via mcp]
  show         --task T [--app A --epic E]
  total        --task T [--app A --epic E]
  list

usage-json: JSON array, one object per model. Counters are cumulative as read
from the runner (snapshot), not increments:
  [{"model": "agnes-3.0-flash", "input": 2620999, "output": 9283, "cache_read": 0, "cache_write": 0}]
cache_read / cache_write are optional (default 0).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "groapp.jk-usage.v2"
FIELDS = ("input", "output", "cache_read", "cache_write")
MCP_KEYS = {
    "input": "input_tokens",
    "output": "output_tokens",
    "cache_read": "cache_read_tokens",
    "cache_write": "cache_write_tokens",
}


class UsageError(Exception):
    pass


def home() -> Path:
    env = os.environ.get("JK_USAGE_HOME")
    return Path(env).expanduser() if env else Path.home() / ".jk-work"


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def task_file(app: str, epic: str, task: str) -> Path:
    return home() / app / epic / f"sessions_{task}.json"


def locate(task: str, app: str | None, epic: str | None) -> Path:
    if (app is None) != (epic is None):
        raise UsageError("pass both --app and --epic, or neither")
    if app and epic:
        return task_file(app, epic, task)
    matches = sorted(home().glob(f"*/*/sessions_{task}.json"))
    if len(matches) != 1:
        raise UsageError(f"task {task}: {len(matches)} ledger files found; pass --app and --epic")
    return matches[0]


def load(path: Path) -> dict:
    if not path.exists():
        raise UsageError(f"no ledger at {path}; run open-timer first")
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def find_timer(data: dict, jk_session: str) -> dict:
    for timer in data["jk_sessions"]:
        if timer["jk_session_id"] == jk_session:
            return timer
    raise UsageError(f"timer {jk_session} is not in this ledger")


def parse_usage(raw: str) -> list[dict]:
    try:
        items = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise UsageError(f"usage-json is not valid JSON: {exc}") from exc
    if not isinstance(items, list) or not items:
        raise UsageError("usage-json must be a non-empty array")
    rows, seen = [], set()
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("model"), str) or not item["model"].strip():
            raise UsageError("each usage item needs a non-empty model")
        model = item["model"].strip()
        if model in seen:
            raise UsageError(f"duplicate model in usage-json: {model}")
        seen.add(model)
        row = {"model": model}
        for field in FIELDS:
            value = item.get(field, 0)
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise UsageError(f"{field} must be an integer >= 0 (model {model})")
            row[field] = value
        rows.append(row)
    return rows


def diff(snapshot: list[dict], baseline: list[dict]) -> list[dict]:
    base = {r["model"]: r for r in baseline}
    snap = {r["model"]: r for r in snapshot}
    missing = sorted(set(base) - set(snap))
    if missing:
        raise UsageError(f"snapshot is missing models seen at baseline: {missing}")
    rows = []
    for model, cur in snap.items():
        prev = base.get(model, {f: 0 for f in FIELDS})
        row = {"model": model}
        for field in FIELDS:
            value = cur[field] - prev[field]
            if value < 0:
                raise UsageError(
                    f"counter went backwards for {model}.{field} ({prev[field]} -> {cur[field]}); "
                    "check the runner session binding"
                )
            row[field] = value
        rows.append(row)
    return rows


def add_rows(lists: list[list[dict]]) -> list[dict]:
    acc: dict[str, dict] = {}
    for rows in lists:
        for r in rows:
            cell = acc.setdefault(r["model"], {"model": r["model"], **{f: 0 for f in FIELDS}})
            for f in FIELDS:
                cell[f] += r[f]
    return list(acc.values())


def to_mcp(rows: list[dict]) -> list[dict]:
    return [{"model": r["model"], **{MCP_KEYS[f]: r[f] for f in FIELDS}} for r in rows]


def from_mcp(items: list[dict]) -> list[dict]:
    return [{"model": i["model"], **{f: int(i.get(MCP_KEYS[f], 0)) for f in FIELDS}} for i in items]


def cmd_open_timer(a):
    path = task_file(a.app, a.epic, a.task)
    if path.exists():
        data = load(path)
        if data["workspace_id"] != a.workspace:
            raise UsageError("workspace differs from the existing ledger for this task")
    else:
        data = {
            "schema": SCHEMA,
            "app": a.app,
            "epic": a.epic,
            "task_id": a.task,
            "workspace_id": a.workspace,
            "list_id": a.list_id,
            "jk_sessions": [],
        }
    timers = data["jk_sessions"]
    if any(t["jk_session_id"] == a.jk_session for t in timers):
        raise UsageError(f"timer {a.jk_session} already recorded")
    open_here = [t for t in timers if t["status"] == "open" and t["device"] == a.device]
    if open_here:
        raise UsageError(
            f"device {a.device} already has open timer {open_here[0]['jk_session_id']} on this task; "
            "stop it before opening another"
        )
    timers.append({
        "jk_session_id": a.jk_session,
        "service": a.service,
        "device": a.device,
        "status": "open",
        "started_at": now(),
        "ended_at": None,
        "runner_sessions": [],
        "partial": False,
        "ai_usage": [],
        "sent_to_jk": [],
    })
    save(path, data)
    print(f"opened timer {a.jk_session} ({a.service}/{a.device}) for task {a.task} -> {path}")
    return 0


def cmd_bind_runner(a):
    path = locate(a.task, a.app, a.epic)
    data = load(path)
    timer = find_timer(data, a.jk_session)
    if timer["status"] != "open":
        raise UsageError("timer is closed; bind-runner works only on an open timer")
    previous = []  # earlier bindings of the same runner session, in ledger order
    for t in data["jk_sessions"]:
        for r in t["runner_sessions"]:
            if r["runner_session_id"] != a.runner_session:
                continue
            if t is timer:
                raise UsageError("runner session already bound to this timer")
            if t["status"] == "open":
                raise UsageError(f"runner session already bound to open timer {t['jk_session_id']}")
            previous.append(r)
    if previous:
        # Continuation of a runner session already measured by another timer:
        # the baseline must be its last snapshot, otherwise its tokens are counted twice.
        last = previous[-1]
        if last["snapshot_end"] is None:
            raise UsageError("runner session was bound but never snapshotted; snapshot it before reuse")
        baseline = last["snapshot_end"]
    else:
        baseline = parse_usage(a.usage_json)
    timer["runner_sessions"].append({
        "runner": a.runner,
        "runner_session_id": a.runner_session,
        "bound_at": now(),
        "baseline": baseline,
        "continues_from": previous[-1]["bound_at"] if previous else None,
        "snapshot_end": None,
        "snapshot_at": None,
        "delta": None,
    })
    save(path, data)
    print(f"bound runner session {a.runner_session} to timer {a.jk_session}")
    return 0


def cmd_snapshot(a):
    path = locate(a.task, a.app, a.epic)
    data = load(path)
    hits = [(t, r) for t in data["jk_sessions"] for r in t["runner_sessions"]
            if r["runner_session_id"] == a.runner_session]
    if not hits:
        raise UsageError("runner session is not bound; run bind-runner first")
    open_hits = [h for h in hits if h[0]["status"] == "open"]
    timer, entry = open_hits[0] if open_hits else hits[-1]
    snap = parse_usage(a.usage_json)
    entry["delta"] = diff(snap, entry["baseline"])
    entry["snapshot_end"] = snap
    entry["snapshot_at"] = now()
    save(path, data)
    if timer["status"] == "closed":
        print(f"warning: timer {timer['jk_session_id']} is already closed; "
              "run close-timer, then record-sent --action edit_session", file=sys.stderr)
    print(f"snapshot recorded for runner session {a.runner_session}")
    return 0


def cmd_close_timer(a):
    path = locate(a.task, a.app, a.epic)
    data = load(path)
    timer = find_timer(data, a.jk_session)
    if timer["status"] == "open":
        timer["status"] = "closed"
        timer["ended_at"] = now()
    partial = not timer["runner_sessions"]
    lists = []
    for r in timer["runner_sessions"]:
        if r["delta"] is None:
            partial = True
        else:
            lists.append(r["delta"])
    timer["ai_usage"] = to_mcp(add_rows(lists))
    timer["partial"] = partial
    save(path, data)
    payload = {
        "action": "edit_session" if timer["sent_to_jk"] else "stop_session",
        "workspace_id": data["workspace_id"],
        "session_id": timer["jk_session_id"],
        "ai_usage": timer["ai_usage"],
        "partial": partial,
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    if partial:
        print("warning: timer is partial (a runner session has no snapshot, or none is bound)", file=sys.stderr)
    return 0


def cmd_record_sent(a):
    path = locate(a.task, a.app, a.epic)
    data = load(path)
    timer = find_timer(data, a.jk_session)
    if a.action == "stop_session" and timer["sent_to_jk"]:
        raise UsageError("timer already sent; use --action edit_session")
    timer["sent_to_jk"].append({
        "at": now(),
        "action": a.action,
        "reported_via": a.reported_via,
        "ai_usage": timer["ai_usage"],
        "partial": timer["partial"],
    })
    save(path, data)
    print(f"recorded {a.action} for timer {a.jk_session}")
    return 0


def cmd_show(a):
    print(json.dumps(load(locate(a.task, a.app, a.epic)), indent=2, ensure_ascii=False))
    return 0


def cmd_total(a):
    data = load(locate(a.task, a.app, a.epic))
    closed = [t for t in data["jk_sessions"] if t["status"] == "closed"]
    open_n = len(data["jk_sessions"]) - len(closed)
    rows = add_rows([from_mcp(t["ai_usage"]) for t in closed])
    partial = any(t["partial"] for t in closed)
    for r in rows:
        print(f"{r['model']}: input={r['input']} output={r['output']} "
              f"cache_read={r['cache_read']} cache_write={r['cache_write']}")
    print(f"timers closed={len(closed)} open={open_n} partial={'yes' if partial else 'no'}")
    return 0


def cmd_list(_a):
    paths = sorted(home().glob("*/*/sessions_*.json"))
    if not paths:
        print(f"no ledgers under {home()}")
    for p in paths:
        data = load(p)
        timers = data["jk_sessions"]
        open_n = sum(1 for t in timers if t["status"] == "open")
        print(f"{data['app']}/{data['epic']}/{data['task_id']}  timers={len(timers)} open={open_n}  {p}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    def locate_args(sp):
        sp.add_argument("--task", required=True)
        sp.add_argument("--app")
        sp.add_argument("--epic")

    sp = sub.add_parser("open-timer")
    sp.add_argument("--app", required=True)
    sp.add_argument("--epic", required=True)
    sp.add_argument("--task", required=True)
    sp.add_argument("--workspace", required=True)
    sp.add_argument("--jk-session", required=True)
    sp.add_argument("--service", required=True)
    sp.add_argument("--device", required=True)
    sp.add_argument("--list-id")
    sp.set_defaults(func=cmd_open_timer)

    sp = sub.add_parser("bind-runner")
    locate_args(sp)
    sp.add_argument("--jk-session", required=True)
    sp.add_argument("--runner", required=True)
    sp.add_argument("--runner-session", required=True)
    sp.add_argument("--usage-json", required=True)
    sp.set_defaults(func=cmd_bind_runner)

    sp = sub.add_parser("snapshot")
    locate_args(sp)
    sp.add_argument("--runner-session", required=True)
    sp.add_argument("--usage-json", required=True)
    sp.set_defaults(func=cmd_snapshot)

    sp = sub.add_parser("close-timer")
    locate_args(sp)
    sp.add_argument("--jk-session", required=True)
    sp.set_defaults(func=cmd_close_timer)

    sp = sub.add_parser("record-sent")
    locate_args(sp)
    sp.add_argument("--jk-session", required=True)
    sp.add_argument("--action", required=True, choices=["stop_session", "edit_session"])
    sp.add_argument("--reported-via", default="mcp")
    sp.set_defaults(func=cmd_record_sent)

    sp = sub.add_parser("show")
    locate_args(sp)
    sp.set_defaults(func=cmd_show)

    sp = sub.add_parser("total")
    locate_args(sp)
    sp.set_defaults(func=cmd_total)

    sp = sub.add_parser("list")
    sp.set_defaults(func=cmd_list)
    return p


def main() -> int:
    args = build_parser().parse_args()
    try:
        return args.func(args)
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
