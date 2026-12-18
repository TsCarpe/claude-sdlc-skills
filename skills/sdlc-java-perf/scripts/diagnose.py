#!/usr/bin/env python3
"""One bounded Arthas operation on a local macOS JVM. Standard library only."""

import argparse
import fcntl
import http.client
import json
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

HOST = "127.0.0.1"
SYMBOL = r"[A-Za-z_$][\w$]*"
CLASS = rf"{SYMBOL}(?:\.{SYMBOL})*"


def run(*args, optional=False, timeout=12):
    result = subprocess.run(
        args,
        capture_output=True,
        check=False,
        text=True,
        errors="replace",
        timeout=timeout,
    )
    if result.returncode and not (
        optional and result.returncode == 1 and not result.stderr
    ):
        raise RuntimeError(
            f"{Path(args[0]).name} failed: {result.stderr.strip()[:180]}"
        )
    return result.stdout


def files(*filters):
    data = {}
    for line in run(
        "/usr/sbin/lsof", "-nP", "-a", *filters, "-Fpn", optional=True
    ).splitlines():
        if line.startswith("p"):
            pid = int(line[1:])
        elif line.startswith("n"):
            data.setdefault(pid, []).append(line[1:])
    return data


def listening(pid):
    return set(files("-p", str(pid), "-iTCP", "-sTCP:LISTEN").get(pid, []))


def identities():
    result = {}
    for line in run("/bin/ps", "-axo", "uid=,pid=,lstart=,comm=").splitlines():
        parts = line.split(None, 7)
        if (
            len(parts) == 8
            and int(parts[0]) == os.getuid()
            and parts[7].endswith("/bin/java")
        ):
            result[int(parts[1])] = (" ".join(parts[2:7]), parts[7])
    return result


def discover():
    ids = identities()
    dirs = files("-c", "java", "-d", "cwd")
    sockets = files("-c", "java", "-iTCP", "-sTCP:LISTEN")
    rows = []
    for pid, (started, java) in ids.items():
        if pid not in dirs:
            continue
        args = run(
            "/bin/ps", "-ww", "-p", str(pid), "-o", "args=", optional=True
        ).split()
        if not args or any(
            x.startswith(("org.jetbrains.", "com.intellij.idea.")) for x in args
        ):
            continue
        main = next(
            (
                x
                for x in args
                if re.fullmatch(CLASS, x)
                and (
                    x.endswith(("Application", "Main", "Server", "Launcher", "App"))
                    or ("." not in x and x[0].isupper())
                )
            ),
            None,
        )
        release = Path(java).parents[1] / "release"
        info = (
            dict(
                re.findall(
                    r'^(JAVA_VERSION|OS_ARCH)="([^"]+)"',
                    release.read_text(),
                    re.MULTILINE,
                )
            )
            if release.exists()
            else {}
        )
        rows.append(
            {
                "service": Path(dirs[pid][0]).name,
                "pid": pid,
                "main": main,
                "java": java,
                "jdk": info.get("JAVA_VERSION"),
                "arch": info.get("OS_ARCH"),
                "started": started,
                "listeners": sorted(sockets.get(pid, [])),
            }
        )
    return rows


def choose(rows, name):
    matches = (
        [r for r in rows if str(r["pid"]) == name]
        if name.isdigit()
        else [r for r in rows if name in (r["service"], r["main"])]
    )
    if len(matches) != 1:
        raise ValueError(
            f"{name}: {len(matches)} matches. Run list and select a unique PID."
        )
    return matches[0]


def check(row):
    if identities().get(row["pid"]) != (row["started"], row["java"]):
        raise RuntimeError("Target JVM changed. Run list again.")


def arthas_home():
    home = (
        Path(os.getenv("ARTHAS_HOME", "~/Downloads/arthas-bin")).expanduser().resolve()
    )
    for name in (
        "arthas-core.jar",
        "arthas-agent.jar",
        "arthas-spy.jar",
        "arthas.properties",
    ):
        if not (home / name).is_file():
            raise ValueError(
                "Set ARTHAS_HOME to the extracted local Arthas 4.x directory."
            )
    for line in (home / "arthas.properties").read_text().splitlines():
        key, _, val = line.strip().partition("=")
        if (
            key.strip()
            in (
                "arthas.tunnelServer",
                "arthas.password",
                "arthas.statUrl",
                "arthas.commandLocations",
            )
            and val.strip()
        ):
            raise ValueError(
                "Use a clean local Arthas distribution without external endpoints or credentials."
            )
        if key.strip() == "arthas.config.overrideAll" and val.strip().lower() == "true":
            raise ValueError(
                "arthas.config.overrideAll would override temporary ports."
            )
    return home


@contextmanager
def defer_cancel():
    # Let attachment and cleanup finish even if the caller interrupts them.
    pending = []

    def mark(sig, frame):
        pending.append(sig)

    old = {
        s: signal.signal(s, mark)
        for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
    }
    try:
        yield
    finally:
        for sig, handler in old.items():
            signal.signal(sig, handler)
    if pending:
        raise KeyboardInterrupt


def attach(row, port):
    home = arthas_home()
    java = Path(row["java"])
    jdk = java.parents[1]
    core = home / "arthas-core.jar"
    cp = str(core)
    if (row["jdk"] or "").startswith("1.8"):
        tools = jdk / "lib/tools.jar"
        if not tools.exists():
            raise ValueError("The target requires a full JDK 8 with lib/tools.jar.")
        cp += os.pathsep + str(tools)
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS", "CLASSPATH")
    }
    env["JAVA_HOME"] = str(jdk)
    check(row)
    # 4.2.0 boot probes telnet even for --attach-only. Core supports HTTP-only.
    proc = subprocess.run(
        [
            java,
            "-cp",
            cp,
            "com.taobao.arthas.core.Arthas",
            "-pid",
            str(row["pid"]),
            "-core",
            core,
            "-agent",
            home / "arthas-agent.jar",
            "-target-ip",
            HOST,
            "-telnet-port",
            "-1",
            "-http-port",
            str(port),
        ],
        check=False,
        start_new_session=True,
        capture_output=True,
        env=env,
        text=True,
        errors="replace",
        timeout=25,
    )
    if proc.returncode:
        errors = re.findall(r"[\w.]+(?:Exception|Error)\b", proc.stdout + proc.stderr)
        raise RuntimeError(
            "Attach failed: "
            + ", ".join(errors[:3])
            + ". Check JDK and attach permission."
        )


def execute(port, command, seconds=5):
    conn = http.client.HTTPConnection(HOST, port, timeout=seconds + 4)
    try:
        payload = {"action": "exec", "command": command, "execTimeout": seconds * 1000}
        conn.request(
            "POST", "/api", json.dumps(payload), {"Content-Type": "application/json"}
        )
        response = conn.getresponse()
        raw = response.read(4194305)
        if response.status != 200 or len(raw) > 4194304:
            raise RuntimeError(
                f"HTTP {response.status}, response size {len(raw)}. Narrow the sample."
            )
        result = json.loads(raw)
    finally:
        conn.close()
    body = result.get("body", {})
    rows = body.get("results", [])
    expired = result.get("state") == "INTERRUPTED" and body.get("timeExpired") is True
    if result.get("state") != "SUCCEEDED" and not expired:
        raise RuntimeError(f"Arthas {command.split()[0]} failed: {result.get('state')}")
    for r in rows:
        if r.get("statusCode", 0) != 0 or r.get("success") is False:
            raise RuntimeError(
                f"Arthas {command.split()[0]} failed. Check the exact loaded class and method."
            )
    return rows, expired


def summarize(node):
    out = {
        k: node[k]
        for k in ("className", "methodName", "lineNumber", "times", "throwExp")
        if k in node
    }
    for key in ("cost", "totalCost", "minCost", "maxCost"):
        if key in node:
            out[key + "Ms"] = round(node[key] / 1e6, 4)
    children = node.get("children", [])
    if children:
        out["calls"] = [
            summarize(c)
            for c in sorted(children, key=lambda c: -c.get("totalCost", 0))[:25]
        ]
        if len(children) > 25:
            out["omitted"] = len(children) - 25
    return out


def readout(row, port, opt, report):
    versions, _ = execute(port, "version")
    report["arthas"] = next(
        (x["version"] for x in versions if x.get("type") == "version"), None
    )
    if not report["arthas"]:
        raise RuntimeError("Arthas version not confirmed.")
    cls = opt.class_name or (row["main"] if opt.action == "check" else None)
    if cls:
        found, _ = execute(port, "sc " + cls)
        if not any(cls in r.get("classNames", []) for r in found):
            raise ValueError(
                f"{cls} not loaded in this JVM. Check the service and concrete class."
            )
        report["loaded"] = cls
    if opt.action == "check":
        data, _ = execute(port, "memory")
        heap = next(
            r["memoryInfo"]["heap"][0] for r in data if r.get("type") == "memory"
        )
        report["heapMiB"] = {
            k: round(heap[k] / 1048576, 1) for k in ("used", "total", "max")
        }
        return
    if opt.action == "threads":
        command = "thread -b" if opt.blocked else f"thread -n {opt.count} -i 500"
    else:
        command = f"{opt.action} {cls} {opt.method}"
        if opt.action == "monitor":
            command += " -c 2"
        elif opt.min_ms:
            command += f' "#cost>{opt.min_ms}"'
        command += f" -n {opt.count}"
        print(
            f"Sampling PID {row['pid']}, {command}, up to {opt.seconds}s",
            file=sys.stderr,
            flush=True,
        )
    rows, expired = execute(port, command, opt.seconds)
    report["timedOut"] = expired
    report["samples"] = []
    for r in rows:
        typ = r.get("type")
        if typ == "enhancer":
            report["matched"] = {
                k: v
                for k, v in r.get("effect", {}).items()
                if k in ("classCount", "methodCount")
            }
        if typ == "trace":
            root = r["root"]
            report["samples"].append(
                dict(
                    at=root.get("timestamp"),
                    threadId=root.get("threadId"),
                    **summarize(root),
                )
            )
        elif typ == "monitor":
            for sample in r.get("monitorDataList", []):
                total = sample.get("total", 0)
                duration = sample.pop("cost", 0)
                sample.update(
                    totalCostMs=round(duration, 4),
                    averageMs=round(duration / total, 4) if total else None,
                )
                report["samples"].append(sample)
        elif typ in ("stack", "thread"):
            report["samples"].append(
                {k: v for k, v in r.items() if k not in ("jobId", "type")}
            )
    if not report["samples"]:
        report["notice"] = (
            "No samples. Check traffic, threshold, method match or thread state."
        )


def wait_port(pid, address, present, seconds):
    until = time.monotonic() + seconds
    while True:
        if (address in listening(pid)) == present:
            return True
        if time.monotonic() >= until:
            return False
        time.sleep(0.2)


def diagnose(row, opt, report):
    pid = row["pid"]
    report.update(row, action=opt.action)
    lock = Path(tempfile.gettempdir()) / f"sdlc-java-perf-{os.getuid()}-{pid}.lock"
    with os.fdopen(
        os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600), "r+"
    ) as fd:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("Another diagnosis owns this JVM. Wait for cleanup.")
        with socket.socket() as sock:
            sock.bind((HOST, 0))
            port = sock.getsockname()[1]
        address = f"{HOST}:{port}"
        before = listening(pid)
        if address in before:
            raise RuntimeError("Port collision. Retry.")
        report["temporaryHTTP"] = address
        try:
            with defer_cancel():
                attach(row, port)
                ready = wait_port(pid, address, True, 4)
            if not ready:
                raise RuntimeError(
                    "No new private endpoint. Check for an existing Arthas session or port override. Existing endpoints left untouched."
                )
            check(row)
            readout(row, port, opt, report)
        finally:
            with defer_cancel():
                check(row)
                if address in listening(pid):
                    try:
                        execute(port, "stop", 3)
                    except (
                        OSError,
                        http.client.HTTPException,
                        ValueError,
                        RuntimeError,
                    ):
                        pass  # stop can close its own HTTP connection before the reply
                    if not wait_port(pid, address, False, 7):
                        raise RuntimeError(
                            f"Cleanup incomplete. Verify PID {pid} listener {address}."
                        )
                check(row)
                after = listening(pid)
                report["portClosed"] = address not in after
                report["originalListenersPresent"] = before <= after
                if after != before:
                    report["listenersAfter"] = sorted(after)
                if address in after or not before <= after:
                    raise RuntimeError("Listener check failed. Inspect listenersAfter.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "action", choices=["list", "check", "threads", "trace", "monitor", "stack"]
    )
    p.add_argument(
        "target", nargs="?", help="exact working-directory name, main class, or PID"
    )
    p.add_argument("class_name", nargs="?")
    p.add_argument("method", nargs="?")
    p.add_argument("--count", type=int, default=1, choices=range(1, 6))
    p.add_argument("--seconds", type=int, default=15)
    p.add_argument("--min-ms", type=int, default=0)
    p.add_argument("--blocked", action="store_true")
    opt = p.parse_args()
    if not 2 <= opt.seconds <= 60 or not 0 <= opt.min_ms <= 60000:
        p.error("seconds must be 2..60, min-ms 0..60000")
    if opt.action in ("trace", "monitor", "stack"):
        if not re.fullmatch(CLASS, opt.class_name or "") or not re.fullmatch(
            SYMBOL, opt.method or ""
        ):
            p.error(
                "specify one exact class and one method, without wildcards or expressions"
            )
        if opt.class_name.startswith(
            ("java.", "sun.", "jdk.", "javax.", "com.taobao.arthas.")
        ):
            p.error("choose an application method")
    elif opt.method or (
        opt.class_name
        and (opt.action != "check" or not re.fullmatch(CLASS, opt.class_name))
    ):
        p.error("unexpected method or invalid class")
    if (opt.action == "list") == bool(opt.target):
        p.error("only list takes no target")
    if (opt.min_ms and opt.action not in ("trace", "stack")) or (
        opt.blocked and opt.action != "threads"
    ):
        p.error("min-ms applies to trace/stack, blocked to threads")
    rows = discover()
    if opt.action == "list":
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    report = {}
    try:
        diagnose(choose(rows, opt.target), opt, report)
    except (
        OSError,
        RuntimeError,
        ValueError,
        LookupError,
        StopIteration,
        http.client.HTTPException,
        subprocess.TimeoutExpired,
        KeyboardInterrupt,
    ) as exc:
        report["error"] = str(exc) or type(exc).__name__
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int("error" in report)


if __name__ == "__main__":

    def cancel(*_):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, cancel)
    signal.signal(signal.SIGHUP, cancel)
    try:
        sys.exit(main())
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc))
