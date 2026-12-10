"""Pinned Docker execution for E001 submissions on a disposable Linux runner."""

from dataclasses import dataclass
import json
import os
from pathlib import Path, PurePosixPath
import re
import selectors
import shutil
import subprocess
import sys
import tempfile
import time
import uuid


class EngineError(RuntimeError):
    """The runner could not establish or clean up isolation."""


@dataclass(frozen=True)
class SandboxLimits:
    wall_ms: int
    memory_mib: int
    cpu_millis: int
    pids: int
    scratch_mib: int
    output_bytes: int
    bundle_bytes: int

    def __post_init__(self):
        for name, value in vars(self).items():
            if type(value) is not int or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if self.memory_mib < 16 or self.pids < 2 or self.cpu_millis < 10:
            raise ValueError("sandbox memory, PID and CPU limits are below Docker minimums")


@dataclass(frozen=True)
class Execution:
    status: str
    stdout: bytes = b""
    reason: str | None = None


def validate_files(files, max_bytes):
    """Accept only a bounded map of safe relative regular text files."""
    if not isinstance(files, dict) or "main.py" not in files:
        raise ValueError("bundle requires main.py")
    if len(files) > 256:
        raise ValueError("bundle exceeds the file count limit")
    segment = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
    size = 0
    for name, contents in files.items():
        if (not isinstance(name, str) or len(name) > 200
                or not all(segment.fullmatch(part) for part in name.split("/"))):
            raise ValueError("bundle paths must be canonical relative file names")
        if any(str(parent) in files for parent in PurePosixPath(name).parents):
            raise ValueError("bundle contains a file used as a directory")
        if not isinstance(contents, str):
            raise ValueError("bundle files must be UTF-8 text")
        size += len(name) + len(contents.encode("utf-8"))
        if size > max_bytes:
            raise ValueError("bundle exceeds its byte limit")


def capture(process, deadline, output_bytes):
    """Drain both pipes against one byte cap and one monotonic deadline."""
    size = 0
    stdout = bytearray()
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ, True)
        selector.register(process.stderr, selectors.EVENT_READ, False)
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return Execution("timeout", reason="evaluation_wall_limit")
            ready = selector.select(remaining)
            for key, _ in ready:
                chunk = os.read(key.fd, min(65536, output_bytes - size + 1))
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                size += len(chunk)
                if size > output_bytes:
                    return Execution("fail", reason="evaluation_output_limit")
                if key.data:
                    stdout.extend(chunk)
    try:
        process.wait(timeout=max(0, deadline - time.monotonic()))
    except subprocess.TimeoutExpired:
        return Execution("timeout", reason="evaluation_wall_limit")
    return Execution("finished", bytes(stdout))


class DockerSandbox:
    def __init__(self, image, limits):
        docker = shutil.which("docker")
        if not docker or sys.platform != "linux":
            raise EngineError("Docker is required on the approved Linux runner")
        self.command = [docker, "--host", "unix:///var/run/docker.sock"]
        self.env = {"PATH": os.defpath, "HOME": "/nonexistent", "LANG": "C.UTF-8"}
        self.image = image
        self.limits = limits
        info = json.loads(self.control("info", "--format", "{{json .}}").stdout)
        flags = ("MemoryLimit", "SwapLimit", "CpuCfsQuota", "PidsLimit")
        if (info.get("OSType") != "linux" or not all(info.get(flag) for flag in flags)
                or "name=seccomp,profile=builtin" not in (info.get("SecurityOptions") or [])):
            raise EngineError("Docker must support resource limits and its built-in seccomp profile")
        config = json.loads(self.control("image", "inspect", "--format", "{{json .Config}}", image).stdout)
        if config.get("Volumes") or config.get("Healthcheck"):
            raise EngineError("the pinned runtime must have no volumes or healthcheck")

    def control(self, *args, timeout=10, missing_ok=False):
        try:
            result = subprocess.run(
                [*self.command, *args], capture_output=True, text=True,
                env=self.env, timeout=timeout, stdin=subprocess.DEVNULL,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise EngineError(f"Docker {args[0]} unavailable or timed out") from exc
        if result.returncode and not (missing_ok and "No such container" in result.stderr):
            raise EngineError(f"Docker {args[0]} failed on the isolated runner")
        return result

    def create_args(self, name, source):
        limits = self.limits
        memory = f"{limits.memory_mib}m"
        return [
            "create", "--name", name, "--label", "org.software-biology.e001=true",
            "--pull=never", "--interactive", "--init", "--network=none", "--ipc=none",
            "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges:true",
            "--user=65534:65534", "--workdir=/submission",
            "--env=HOME=/tmp", "--env=LANG=C.UTF-8",
            f"--memory={memory}", f"--memory-swap={memory}",
            f"--cpus={limits.cpu_millis / 1000:.3f}", f"--pids-limit={limits.pids}",
            "--ulimit=core=0:0", "--ulimit=nofile=128:128", "--log-driver=none",
            f"--tmpfs=/tmp:rw,noexec,nosuid,nodev,size={limits.scratch_mib}m,mode=1777",
            f"--mount=type=bind,source={source},target=/submission,readonly",
            "--entrypoint=/usr/local/bin/python", self.image,
            "-E", "-s", "-B", "/submission/main.py",
        ]

    def run(self, files, payload, deadline):
        validate_files(files, self.limits.bundle_bytes)
        name = f"e001-{uuid.uuid4().hex}"
        with tempfile.TemporaryDirectory(prefix="e001-candidate-") as directory:
            root = Path(directory)
            if "," in directory:
                raise EngineError("Docker staging path must not contain a comma")
            root.chmod(0o755)
            for relative, contents in files.items():
                path = root / relative
                path.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
                path.write_text(contents, encoding="utf-8")
                path.chmod(0o444)

            if time.monotonic() >= deadline:
                return Execution("timeout", reason="evaluation_wall_limit")
            try:
                self.control(*self.create_args(name, directory),
                             timeout=min(10, max(0.001, deadline - time.monotonic())))
                return self.attach(name, payload, deadline)
            finally:
                self.control("rm", "--force", name, missing_ok=True)

    def attach(self, name, payload, deadline):
        if time.monotonic() >= deadline:
            return Execution("timeout", reason="evaluation_wall_limit")
        with tempfile.TemporaryFile() as input_file:
            input_file.write(payload)
            input_file.seek(0)
            try:
                process = subprocess.Popen(
                    [*self.command, "start", "--attach", "--interactive", name],
                    stdin=input_file, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env,
                )
            except OSError as exc:
                raise EngineError("Docker could not launch its attach process") from exc
            with process:
                try:
                    execution = capture(process, deadline, self.limits.output_bytes)
                finally:
                    if process.poll() is None:
                        process.kill()
                if execution.status != "finished":
                    return execution
        if time.monotonic() >= deadline:
            return Execution("timeout", reason="evaluation_wall_limit")
        state = json.loads(self.control(
            "inspect", "--format", "{{json .State}}", name,
            timeout=min(10, max(0.001, deadline - time.monotonic())),
        ).stdout)
        if time.monotonic() >= deadline:
            return Execution("timeout", reason="evaluation_wall_limit")
        if state.get("Error") or state.get("Status") != "exited":
            raise EngineError("Docker did not complete the candidate invocation")
        if state.get("OOMKilled"):
            return Execution("fail", reason="evaluation_memory_limit")
        if state.get("ExitCode") != 0:
            return Execution("fail", reason="candidate_exit")
        if process.returncode != 0:
            raise EngineError("Docker failed to attach to the candidate process")
        return Execution("output", execution.stdout)
