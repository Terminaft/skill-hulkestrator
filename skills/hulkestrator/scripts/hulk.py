#!/usr/bin/env python3
"""Helper for the hulkestrator skill: limits, latest models, token usage, pace, history.

Standard library only. Every subcommand prints one JSON object and never prints
account emails or tokens.
"""
import argparse
import glob
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone

LOW_LEFT = 30  # percent left below which a vendor is "low"
MIN_LEFT = 10  # percent left below which a vendor is unavailable


def orca_accounts(orca):
    exe = orca or shutil.which("orca")
    if not exe:
        raise SystemExit(json.dumps({"error": "orca executable not found"}))
    out = subprocess.run([exe, "account", "list", "--json"], capture_output=True, text=True)
    try:
        return json.loads(out.stdout)["result"]
    except (ValueError, KeyError):
        raise SystemExit(json.dumps({"error": "orca account list gave no JSON", "stderr": out.stderr[-300:]}))


def window(raw):
    if not raw or raw.get("usedPercent") is None:
        return None
    left = round(100 - float(raw["usedPercent"]), 1)
    win = {"left": left, "resets": raw.get("resetDescription")}
    if raw.get("resetsAt"):
        win["resets_in_min"] = max(0, round((raw["resetsAt"] / 1000 - time.time()) / 60))
    return win


def state_of(signed_in, cli, limits, windows):
    if not signed_in:
        return "unavailable", "not signed in"
    if not cli:
        return "unavailable", "CLI not on PATH"
    if limits is None:
        return "unknown", "no limit data"
    if limits.get("status") != "ok" or limits.get("error"):
        return "unavailable", str(limits.get("error") or limits.get("status"))
    lefts = [w["left"] for w in windows.values() if w]
    if any(left < MIN_LEFT for left in lefts):
        return "unavailable", "less than %d%% left" % MIN_LEFT
    if any(left < LOW_LEFT for left in lefts):
        return "low", "less than %d%% left" % LOW_LEFT
    return "ok", ""


def read_limits(orca):
    res = orca_accounts(orca)
    rl = res.get("rateLimits") or {}
    out = {}

    claude = res.get("claude") or {}
    cl = rl.get("claude")
    wins = {"5h": window((cl or {}).get("session")), "week": window((cl or {}).get("weekly"))}
    st, why = state_of(bool(claude.get("activeAccountId")), bool(shutil.which("claude")), cl, wins)
    out["claude"] = {"state": st, "reason": why, "windows": wins}

    fable_win = window((cl or {}).get("fableWeekly"))
    if st == "unavailable":
        fst, fwhy = st, why
    elif fable_win and fable_win["left"] < MIN_LEFT:
        fst, fwhy = "unavailable", "less than %d%% left" % MIN_LEFT
    elif fable_win and fable_win["left"] < LOW_LEFT:
        fst, fwhy = "low", "less than %d%% left" % LOW_LEFT
    else:
        fst, fwhy = st, why
    out["fable"] = {"state": fst, "reason": fwhy, "windows": {"week": fable_win}}

    codex = res.get("codex") or {}
    cx = rl.get("codex")
    signed = bool(codex.get("activeAccountId")) or bool((codex.get("systemDefault") or {}).get("hasAuth"))
    wins = {"5h": window((cx or {}).get("session")), "week": window((cx or {}).get("weekly"))}
    st, why = state_of(signed, bool(shutil.which("codex")), cx, wins)
    extra = (cx or {}).get("extraUsage") or {}
    out["codex"] = {"state": st, "reason": why, "windows": wins,
                    "paid_credits": bool(extra.get("enabled") and (extra.get("balance") or 0) > 0)}

    def part(name, wins, labels):
        bits = ["%s %s%%" % (labels[k], fmt(w["left"])) for k, w in wins.items() if w]
        return "%s: %s" % (name, ", ".join(bits)) if bits else "%s: no data" % name

    line = [part("Claude", out["claude"]["windows"], {"5h": "5h", "week": "week"})]
    if fable_win:
        line[0] += ", Fable %s%%" % fmt(fable_win["left"])
    line.append(part("Codex", out["codex"]["windows"], {"5h": "5h", "week": "week"}))
    out["left_line"] = "Left. " + ". ".join(line) + "."
    return out


def fmt(num):
    return ("%.1f" % num).rstrip("0").rstrip(".")


def cmd_limits(args):
    return read_limits(args.orca)


def cmd_models(args):
    out = {"opus": "opus", "fable": "fable",
           "note": "opus and fable are Claude Code aliases for the latest model of the family"}
    exe = shutil.which("codex")
    catalog = []
    if exe:
        run = subprocess.run([exe, "debug", "models"], capture_output=True, text=True)
        try:
            data = json.loads(run.stdout)
            catalog = data.get("models", data) if isinstance(data, dict) else data
        except ValueError:
            catalog = []
    for family in ("sol", "astra", "terra"):
        best = None
        for model in catalog:
            slug = model.get("slug") or model.get("id") or ""
            if model.get("visibility") not in (None, "list"):
                continue
            match = re.fullmatch(r"gpt-(\d+(?:\.\d+)*)-%s" % family, slug)
            if not match:
                continue
            version = tuple(int(x) for x in match.group(1).split("."))
            if best is None or version > best[0]:
                best = (version, slug)
        out[family] = best[1] if best else None
    if not catalog:
        out["error"] = "codex model catalog unavailable; use the ids in SKILL.md"
    return out


def parse_time(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc).timestamp()


def codex_usage(worktree, since):
    home = os.environ.get("CODEX_HOME") or os.path.expanduser("~/.codex")
    needle = '"cwd":%s' % json.dumps(worktree)
    sessions = []
    for path in glob.glob(os.path.join(home, "sessions", "*", "*", "*", "rollout-*.jsonl")):
        if os.path.getmtime(path) < since:
            continue
        model, usage, first, last, mine = None, None, None, None, False
        with open(path, errors="ignore") as handle:
            for line in handle:
                if needle in line:
                    mine = True
                if '"turn_context"' in line or '"total_token_usage"' in line:
                    try:
                        row = json.loads(line)
                    except ValueError:
                        continue
                    stamp = row.get("timestamp")
                    first = first or stamp
                    last = stamp or last
                    payload = row.get("payload") or {}
                    if row.get("type") == "turn_context":
                        model = payload.get("model") or model
                    found = find_key(payload, "total_token_usage")
                    if found:
                        usage = found
        if mine and usage:
            sessions.append({
                "vendor": "codex", "model": model, "from": first, "to": last,
                "input": usage.get("input_tokens", 0), "cached_input": usage.get("cached_input_tokens", 0),
                "output": usage.get("output_tokens", 0), "total": usage.get("total_tokens", 0)})
    return sessions


def find_key(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for value in obj.values():
            found = find_key(value, key)
            if found:
                return found
    return None


def claude_homes(orca):
    homes = []
    if os.environ.get("CLAUDE_CONFIG_DIR"):
        homes.append(os.environ["CLAUDE_CONFIG_DIR"])
    try:
        claude = orca_accounts(orca).get("claude") or {}
        for account in claude.get("accounts") or []:
            if account.get("home"):
                homes.append(account["home"])
    except SystemExit:
        pass
    homes.append(os.path.expanduser("~/.claude"))
    seen = []
    for home in homes:
        real = os.path.realpath(home)
        if real not in seen:
            seen.append(real)
    return seen


def claude_usage(worktree, since, orca):
    slug = re.sub(r"[^A-Za-z0-9]", "-", worktree)
    sessions, files = [], set()
    for home in claude_homes(orca):
        for path in glob.glob(os.path.join(home, "projects", slug, "*.jsonl")):
            real = os.path.realpath(path)
            if real in files or os.path.getmtime(path) < since:
                continue
            files.add(real)
            seen, model, first, last = {}, None, None, None
            with open(path, errors="ignore") as handle:
                for line in handle:
                    if '"usage"' not in line:
                        continue
                    try:
                        row = json.loads(line)
                    except ValueError:
                        continue
                    message = row.get("message") or {}
                    usage = message.get("usage")
                    if not usage or row.get("type") != "assistant":
                        continue
                    stamp = row.get("timestamp")
                    if stamp and parse_time(stamp) < since:
                        continue
                    first = first or stamp
                    last = stamp or last
                    model = message.get("model") or model
                    seen[message.get("id") or row.get("uuid")] = usage
            if not seen:
                continue
            total = {"input": 0, "cached_input": 0, "cache_write": 0, "output": 0}
            for usage in seen.values():
                total["input"] += usage.get("input_tokens", 0)
                total["cached_input"] += usage.get("cache_read_input_tokens", 0)
                total["cache_write"] += usage.get("cache_creation_input_tokens", 0)
                total["output"] += usage.get("output_tokens", 0)
            total["total"] = sum(total.values())
            sessions.append(dict({"vendor": "claude", "model": model, "from": first, "to": last}, **total))
    return sessions


def cmd_usage(args):
    worktree = os.path.realpath(args.worktree)
    since = parse_time(args.since) if args.since else 0
    sessions = codex_usage(worktree, since) + claude_usage(worktree, since, args.orca)
    sessions.sort(key=lambda item: item.get("from") or "")
    totals = {}
    for item in sessions:
        totals[item["vendor"]] = totals.get(item["vendor"], 0) + item["total"]
    return {"worktree": worktree, "sessions": sessions, "total_tokens": totals,
            "note": "sessions are every agent chat that ran in this worktree since the given time"}


def cmd_pace(args):
    limits = read_limits(args.orca)
    win = limits["claude"]["windows"].get("5h")
    if not win:
        return {"economy": False, "reason": "no 5-hour window data"}
    left_now = win["left"]
    elapsed = max(1.0, (time.time() - parse_time(args.start_at)) / 60)
    spent = args.start_left - left_now
    if spent < 0:
        return {"economy": False, "left_now": left_now, "window_reset": True,
                "reason": "the 5-hour window reset; measure from now"}
    rate = spent / elapsed
    horizon = min(args.minutes_left, win.get("resets_in_min", args.minutes_left))
    projected = round(left_now - rate * horizon, 1)
    return {"economy": projected < MIN_LEFT, "left_now": left_now, "projected_left": projected,
            "percent_per_hour": round(rate * 60, 1), "horizon_min": horizon,
            "resets_in_min": win.get("resets_in_min"), "resets": win.get("resets")}


def cmd_record(args):
    row = json.loads(args.json)
    row.setdefault("at", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    os.makedirs(os.path.dirname(os.path.abspath(args.file)), exist_ok=True)
    with open(args.file, "a") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return {"recorded": True, "file": args.file}


def cmd_history(args):
    rows = []
    if os.path.exists(args.file):
        with open(args.file) as handle:
            for line in handle:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    continue
    groups = {}
    for row in rows:
        if args.complexity and band(row.get("complexity")) != band(args.complexity):
            continue
        key = (row.get("role"), row.get("model"), row.get("effort"))
        groups.setdefault(key, []).append(row)
    out = []
    for (role, model, effort), items in sorted(groups.items(), key=lambda pair: str(pair[0])):
        entry = {"role": role, "model": model, "effort": effort, "runs": len(items)}
        for field in ("minutes", "tokens", "claude_5h", "claude_week", "codex_week"):
            values = [item[field] for item in items if isinstance(item.get(field), (int, float))]
            if values:
                entry[field] = round(statistics.median(values), 1)
        out.append(entry)
    return {"complexity_band": band(args.complexity), "stages": out,
            "note": "medians over runs in the same complexity band; limit fields are percent of the window spent"}


def band(complexity):
    if not isinstance(complexity, (int, float)):
        return None
    for top, name in ((3, "1-3"), (6, "4-6"), (8, "7-8"), (10, "9-10")):
        if complexity <= top:
            return name
    return "9-10"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--orca", help="path to the orca executable")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("limits", help="sign-in state and percent left per vendor")
    sub.add_parser("models", help="latest model id per family")
    use = sub.add_parser("usage", help="tokens spent by agent sessions in a worktree")
    use.add_argument("--worktree", required=True)
    use.add_argument("--since", help="ISO time; ignore sessions and turns before it")
    pace = sub.add_parser("pace", help="will the Claude 5-hour window last")
    pace.add_argument("--start-left", type=float, required=True, help="percent left when the run started")
    pace.add_argument("--start-at", required=True, help="ISO time the run started")
    pace.add_argument("--minutes-left", type=float, required=True, help="estimated minutes until the run ends")
    rec = sub.add_parser("record", help="append one stage record to the history file")
    rec.add_argument("--file", required=True)
    rec.add_argument("--json", required=True)
    hist = sub.add_parser("history", help="median time, tokens and limit cost per stage")
    hist.add_argument("--file", required=True)
    hist.add_argument("--complexity", type=int, choices=range(1, 11), metavar="1-10")
    args = parser.parse_args()
    result = {"limits": cmd_limits, "models": cmd_models, "usage": cmd_usage, "pace": cmd_pace,
              "record": cmd_record, "history": cmd_history}[args.cmd](args)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
