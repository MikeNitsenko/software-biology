"""Run the candidate under an isolated, unprivileged PID 1 deadline."""

import ctypes
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

TIMEOUT = 124
WATCHDOG_ERROR = 125
PR_SET_DUMPABLE = 4


def isolation_ready():
    if os.getpid() != 1 or os.getuid() != 65534 or os.getgid() != 65534:
        return False
    status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines())
    if status["Seccomp"].strip() != "2" or status["NoNewPrivs"].strip() != "1":
        return False
    if any(int(status[key].strip(), 16) for key in ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")):
        return False

    # Keep the same-UID candidate from tracing or writing to the supervisor.
    prctl = ctypes.CDLL(None).prctl
    prctl.argtypes = (ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong)
    prctl.restype = ctypes.c_int
    return prctl(PR_SET_DUMPABLE, 0, 0, 0, 0) == 0


def main():
    try:
        expires_ms, maximum_ms = map(int, sys.argv[1:])
        # The host deadline bounds late starts; the local clock bounds live execution.
        remaining = min(expires_ms - time.time_ns() // 1_000_000, maximum_ms) / 1000
        if remaining <= 0:
            return TIMEOUT
        deadline = time.monotonic() + remaining
        if not isolation_ready():
            return WATCHDOG_ERROR
        # Linux rejects signals to namespace PID 1 when it has no handler.
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        child = subprocess.Popen([sys.executable, "-E", "-s", "-B", "/submission/main.py"])
        return 0 if child.wait(timeout=max(0, deadline - time.monotonic())) == 0 else 1
    except subprocess.TimeoutExpired:
        return TIMEOUT
    except (AttributeError, KeyError, OSError, ValueError):
        return WATCHDOG_ERROR


if __name__ == "__main__":
    # Exiting namespace PID 1 terminates all remaining processes in the container.
    os._exit(main())
