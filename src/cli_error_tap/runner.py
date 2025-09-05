import os, sys, shlex, time, json, signal, subprocess, argparse, shutil
from typing import List
from .config import Settings
from .normalizer import normalize_stream_text
from .redaction import redact
from .registry import get_extractors


def synthesize_cmd_not_found(cmd, settings, cwd) -> int:
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    # Use platform-specific domain + phrasing
    is_windows = os.name == "nt"
    domain = "windows_cli" if is_windows else "linux_cli"
    if is_windows:
        root = f"'{cmd[0]}' is not recognized as an internal or external command, operable program or batch file."
    else:
        root = f"{cmd[0]}: command not found"

    event = {
        "ts": now_iso,
        "command": " ".join(shlex.quote(c) for c in cmd),
        "cwd": cwd,
        "exit_code": 127,  # conventional for command-not-found
        "domain": domain,
        "confidence": 0.99,
        "root_line": root,
        "message": root,
        "error_type": "command_not_found",
        "supporting": [],
        "duration_sec": 0.0,
    }

    jsonl_path = os.path.expanduser(settings.jsonl_path) if settings.jsonl_path else ""
    if jsonl_path:
        os.makedirs(os.path.dirname(jsonl_path), exist_ok=True)
        with open(jsonl_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")

    if settings.print_summary:
        sys.stderr.write(
            f"\n[cli-error-tap] Root cause ({domain} | conf=0.99):\n> {root}\n"
        )
        sys.stderr.flush()

    return 127


def build_event(cmd: List[str], cwd: str, exit_code: int, started_at: float, stdout_text: str, stderr_text: str, settings: Settings) -> tuple[dict, bool]:
    stdout_norm = normalize_stream_text(stdout_text)
    stderr_norm = normalize_stream_text(stderr_text)

    best = (None, 0.0)
    details = {}
    domain = "generic"
    for ex in get_extractors():
        score = ex.detect(stderr_norm, stdout_norm)
        if score > best[1]:
            best = (ex, score)
    ex = best[0]
    if ex:
        domain = getattr(ex, "domain", "generic")
        details = ex.extract(stderr_norm, stdout_norm) or {}
    confidence = round(best[1], 3)

    if settings.mode == "strict":
        emit = (exit_code != 0) and (confidence >= 0.8) and bool(details.get("root_line") or details.get("message"))
    else:  # balanced
        emit = (exit_code != 0) or (confidence >= 0.9)

    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    duration = time.time() - started_at

    root_line = details.get("root_line") or details.get("message") or ""
    message = details.get("message") or root_line

    event = {
        "ts": now_iso,
        "command": " ".join(shlex.quote(c) for c in cmd),
        "cwd": cwd,
        "exit_code": exit_code,
        "domain": domain,
        "confidence": confidence,
        "root_line": redact(root_line, settings.redact_paths),
        "message": redact(message, settings.redact_paths),
        "error_type": details.get("error_type"),
        "supporting": [redact(str(x), settings.redact_paths) for x in (details.get("supporting") or [])],
        "duration_sec": round(duration, 3),
    }

    if exit_code != 0:
        tail = "\n".join(stderr_norm.splitlines()[-120:])
        event["stderr_tail"] = redact(tail, settings.redact_paths)

    return event, emit


def run_and_capture(cmd: List[str], settings: Settings) -> int:
    started_at = time.time()
    cwd = os.getcwd()

    # PRE-FLIGHT: if command not resolvable, synthesize structured event
    exe = cmd[0]
    # If path is absolute/relative and not a file, or PATH lookup fails:
    if (os.path.sep not in exe and shutil.which(exe) is None) or (
        os.path.sep in exe and not os.path.exists(exe)
    ):
        return synthesize_cmd_not_found(cmd, settings, cwd)

    jsonl_path = os.path.expanduser(settings.jsonl_path) if settings.jsonl_path else ""
    if jsonl_path:
        os.makedirs(os.path.dirname(jsonl_path), exist_ok=True)

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True,
        )
    except FileNotFoundError:
        # Extra safety: if race or exotic resolution path, synthesize event
        return synthesize_cmd_not_found(cmd, settings, cwd)

    stdout_buf = []
    stderr_buf = []

    for line in proc.stdout:
        stdout_buf.append(line)
        if settings.passthrough:
            try:
                sys.stdout.write(line)
                sys.stdout.flush()
            except Exception:
                pass

    for line in proc.stderr:
        stderr_buf.append(line)
        if settings.passthrough:
            try:
                sys.stderr.write(line)
                sys.stderr.flush()
            except Exception:
                pass

    try:
        exit_code = proc.wait()
    except KeyboardInterrupt:
        try:
            proc.send_signal(signal.SIGINT)
        except Exception:
            pass
        exit_code = proc.wait()

    stdout_text = "".join(stdout_buf)
    stderr_text = "".join(stderr_buf)

    event, emit = build_event(cmd, cwd, exit_code, started_at, stdout_text, stderr_text, settings)

    if emit and jsonl_path:
        with open(jsonl_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")

    if settings.print_summary and emit:
        sys.stderr.write(f"\n[cli-error-tap] Root cause ({event['domain']} | conf={event['confidence']}):\n> {event['root_line'] or event['message']}\n")
        sys.stderr.flush()

    return exit_code


def parse_args(argv: List[str]) -> tuple[Settings, List[str]]:
    if "--" in argv:
        idx = argv.index("--")
        opts, cmd = argv[1:idx], argv[idx + 1 :]
    else:
        opts, cmd = argv[1:], []

    p = argparse.ArgumentParser(
        description="Run a command and extract root-cause on failure."
    )
    p.add_argument(
        "--mode",
        choices=["strict", "balanced"],
        default="strict",
        help="strict: confident non-zero exits; balanced: also emit confident errors even with exit code 0.",
    )
    p.add_argument(
        "--jsonl",
        default="output/events.jsonl",
        help="Path to JSONL output file (empty to disable).",
    )
    p.add_argument(
        "--no-summary", action="store_true", help="Suppress root-cause summary banner."
    )
    p.add_argument(
        "--redact-paths", action="store_true", help="Redact absolute paths in messages."
    )
    p.add_argument(
        "--no-passthrough",
        action="store_true",  # NEW
        help="Do not echo child stdout/stderr; only print root-cause summary.",
    )
    args = p.parse_args(opts)

    settings = Settings(
        mode=args.mode,
        jsonl_path=args.jsonl,
        redact_paths=args.redact_paths,
        print_summary=(not args.no_summary),
        passthrough=(not args.no_passthrough),  # NEW
    ).expand()
    return settings, cmd


def main():
    settings, cmd = parse_args(sys.argv)
    if not cmd:
        sys.stderr.write("Usage: cli-error-tap [--options] -- <command> [args...]\n")
        sys.stderr.write("Example: cli-error-tap -- pip install not-a-real-pkg\n")
        sys.exit(2)
    code = run_and_capture(cmd, settings)
    sys.exit(code)
