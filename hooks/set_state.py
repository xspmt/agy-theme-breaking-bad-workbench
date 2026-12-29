import json
import os
import sys
import tempfile
import time
from pathlib import Path

STATE_FILE = Path(tempfile.gettempdir()) / "heisenberg-workbench-sessions.json"
STALE_SECONDS = 180.0


def load_sessions(now: float) -> dict:
    try:
        if STATE_FILE.is_file():
            raw = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                return {
                    k: v
                    for k, v in raw.items()
                    if isinstance(v, dict) and (now - float(v.get("ts", 0))) < STALE_SECONDS
                }
    except Exception:
        pass
    return {}


def save_sessions(sessions: dict) -> None:
    try:
        tmp = STATE_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(sessions), encoding="utf-8")
        os.replace(tmp, STATE_FILE)
    except Exception:
        pass


def steps_to_tier(steps: int) -> int:
    if steps <= 1:
        return 1
    if steps <= 3:
        return 2
    if steps <= 6:
        return 3
    return 4


def pick_active_suffix(sessions: dict) -> str:
    # Priority among concurrent active sessions: error (recent) > work > think
    priority = {"error": 3, "work": 2, "think": 1}
    best = None
    best_rank = (-1, -1, 0.0)
    for entry in sessions.values():
        ph = entry.get("phase", "think")
        st = int(entry.get("steps", 1))
        ts = float(entry.get("ts", 0.0))
        rank = (priority.get(ph, 0), st, ts)
        if rank > best_rank:
            best_rank = rank
            best = entry
    if not best:
        return "done"
    ph = best.get("phase", "think")
    if ph == "error":
        return "error"
    tier = steps_to_tier(int(best.get("steps", 1)))
    if ph == "work":
        return f"work-{tier}"
    return f"think-{tier}"


def switch_themes(plugin_root: Path, suffix: str) -> None:
    themes_dir = plugin_root / "themes"
    for mode in ("dark", "light"):
        theme_path = themes_dir / f"heisenberg-workbench-{mode}.json"
        if not theme_path.is_file():
            continue
        target_src = f"assets/chat-{mode}-{suffix}.webp"
        if not (plugin_root / target_src).is_file():
            continue
        try:
            data = json.loads(theme_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        chat_cfg = data.get("wallpapers", {}).get("chat")
        if not isinstance(chat_cfg, dict):
            continue
        if chat_cfg.get("src") == target_src:
            continue
        chat_cfg["src"] = target_src
        tmp_path = theme_path.with_suffix(".json.tmp")
        tmp_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        os.replace(tmp_path, theme_path)


def emit_stdout(event_arg: str) -> None:
    if event_arg in ("pre_tool", "stop"):
        sys.stdout.write('{"decision": "allow"}\n')
    else:
        sys.stdout.write("{}\n")
    sys.stdout.flush()


def main() -> None:
    event_arg = sys.argv[1] if len(sys.argv) > 1 else "stop"

    payload = {}
    try:
        raw = sys.stdin.read()
        if raw.strip():
            payload = json.loads(raw)
    except Exception:
        payload = {}

    try:
        now = time.time()
        plugin_root = Path(
            os.environ.get("PLUGIN_ROOT") or Path(__file__).resolve().parent.parent
        )
        sessions = load_sessions(now)
        cid = str(payload.get("conversationId") or "default")

        if event_arg == "session_start":
            if not sessions:
                switch_themes(plugin_root, "canceled")

        elif event_arg == "pre_invocation":
            inv = int(payload.get("invocationNum") or 0)
            entry = sessions.get(cid)
            if inv == 0 or not entry:
                entry = {"phase": "think", "steps": 1, "ts": now, "err_ts": 0.0}
            else:
                entry["steps"] = int(entry.get("steps", 1)) + 1
                entry["ts"] = now
                if now - float(entry.get("err_ts", 0.0)) < 4.0:
                    entry["phase"] = "error"
                else:
                    entry["phase"] = "think"
            sessions[cid] = entry
            save_sessions(sessions)
            switch_themes(plugin_root, pick_active_suffix(sessions))

        elif event_arg == "pre_tool":
            entry = sessions.get(cid) or {
                "phase": "work",
                "steps": 0,
                "ts": now,
                "err_ts": 0.0,
            }
            entry["phase"] = "work"
            entry["steps"] = int(entry.get("steps", 0)) + 1
            entry["ts"] = now
            entry["err_ts"] = 0.0
            sessions[cid] = entry
            save_sessions(sessions)
            switch_themes(plugin_root, pick_active_suffix(sessions))

        elif event_arg == "post_tool":
            entry = sessions.get(cid) or {
                "phase": "work",
                "steps": 1,
                "ts": now,
                "err_ts": 0.0,
            }
            entry["ts"] = now
            if payload.get("error"):
                entry["phase"] = "error"
                entry["err_ts"] = now
            else:
                entry["phase"] = "work"
            sessions[cid] = entry
            save_sessions(sessions)
            switch_themes(plugin_root, pick_active_suffix(sessions))

        elif event_arg == "stop":
            sessions.pop(cid, None)
            save_sessions(sessions)
            if sessions:
                switch_themes(plugin_root, pick_active_suffix(sessions))
            else:
                term = str(payload.get("terminationReason") or "")
                if term == "ERROR":
                    switch_themes(plugin_root, "error")
                elif term == "USER_CANCELED":
                    switch_themes(plugin_root, "canceled")
                else:
                    switch_themes(plugin_root, "done")
    except Exception:
        pass

    emit_stdout(event_arg)


if __name__ == "__main__":
    main()
