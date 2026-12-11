"""Pinned Linux containers for E001 submissions."""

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

from watchdog import EXECUTION_TIMEOUT, READY, STARTUP_TIMEOUT, TIMEOUT, WATCHDOG_ERROR


class EngineError(RuntimeError):
    """The runner could not establish or clean up isolation."""

    reason = "runner_interruption"


class StartupTimeout(EngineError):
    """The trusted watchdog did not become ready within the startup budget."""

    reason = "runner_startup_timeout"


@dataclass(frozen=True)
class SandboxLimits:
    wall_ms: int
    memory_mib: int
    cpu_millis: int
    pids: int
    scratch_mib: int
    output_bytes: int
    bundle_bytes: int
    startup_ms: int | None = None
    execution_ms: int | None = None

    def __post_init__(self):
        if (self.startup_ms is None) != (self.execution_ms is None):
            raise ValueError("startup_ms and execution_ms must be set together")
        for name, value in vars(self).items():
            if value is None and name in ("startup_ms", "execution_ms"):
                continue
            if type(value) is not int or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if self.startup_ms is not None and self.startup_ms + self.execution_ms > self.wall_ms:
            raise ValueError("startup_ms and execution_ms must fit within wall_ms")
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


def expired(waiting_for_start):
    if waiting_for_start:
        raise StartupTimeout("container watchdog missed its startup deadline")
    return Execution("timeout", reason="evaluation_wall_limit")


def capture(process, deadline, output_bytes, *, startup_deadline=None):
    """Drain both pipes, consuming the watchdog prefix before candidate output."""
    size = 0
    stdout = bytearray()
    prefix = bytearray() if startup_deadline is not None else None
    active_deadline = startup_deadline if prefix is not None else deadline
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ, True)
        selector.register(process.stderr, selectors.EVENT_READ, False)
        while selector.get_map():
            remaining = active_deadline - time.monotonic()
            if remaining <= 0:
                return expired(prefix is not None)
            ready = selector.select(remaining)
            for key, _ in ready:
                prefix_bytes = len(READY) - len(prefix) if key.data and prefix is not None else 0
                chunk = os.read(key.fd, min(65536, output_bytes - size + 1 + prefix_bytes))
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                if prefix_bytes:
                    prefix.extend(chunk[:prefix_bytes])
                    if not READY.startswith(prefix):
                        raise EngineError("invalid container watchdog prefix")
                    if prefix == READY:
                        prefix = None
                        active_deadline = deadline
                    chunk = chunk[prefix_bytes:]
                size += len(chunk)
                if size > output_bytes:
                    if prefix is not None:
                        raise EngineError("runner output exceeded the limit before startup")
                    return Execution("fail", reason="evaluation_output_limit")
                if key.data:
                    stdout.extend(chunk)
    try:
        process.wait(timeout=max(0, active_deadline - time.monotonic()))
    except subprocess.TimeoutExpired:
        return expired(prefix is not None)
    return Execution("finished" if prefix is None else "unready", bytes(stdout))


class DockerSandbox:
    SOURCE_VOLUME_LABEL = "org.software-biology.e001-source=true"

    def __init__(self, image, limits, *, desktop=False):
        docker = shutil.which("docker")
        if not docker:
            raise EngineError("Docker is required on the approved runner")
        if desktop:
            socket = Path.home() / ".docker" / "run" / "docker.sock"
            if sys.platform != "darwin" or not socket.is_socket():
                raise EngineError("Docker Desktop mode needs the local macOS Docker Desktop socket")
        else:
            if sys.platform != "linux":
                raise EngineError("use a Linux runner or explicitly select macOS Docker Desktop")
            socket = Path("/var/run/docker.sock")
        self.command = [docker, "--host", f"unix://{socket}"]
        self.env = {"PATH": os.defpath, "HOME": "/nonexistent", "LANG": "C.UTF-8"}
        self.image = image
        self.limits = limits
        self.desktop = desktop
        self.watchdog = Path(__file__).with_name("watchdog.py").read_text(encoding="utf-8")
        info = json.loads(self.control("info", "--format", "{{json .}}").stdout)
        flags = ("MemoryLimit", "SwapLimit", "CpuCfsQuota", "PidsLimit")
        security = info.get("SecurityOptions") or []
        seccomp = (any(option.startswith("name=seccomp,") for option in security) if desktop
                   else "name=seccomp,profile=builtin" in security)
        if info.get("OSType") != "linux" or not all(info.get(flag) for flag in flags) or not seccomp:
            raise EngineError("Docker must provide Linux, seccomp and resource limits")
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
        missing = missing_ok and any(
            message in result.stderr.lower() for message in ("no such container", "no such volume")
        )
        if result.returncode and not missing:
            raise EngineError(f"Docker {args[0]} failed on the isolated runner")
        return result

    def setup_control(self, deadline, *args):
        self.control(*args, timeout=min(10, max(0.001, deadline - time.monotonic())))

    def stage_volume(self, volume, root, deadline):
        """Copy candidate files into a fresh Docker-owned volume without starting its loader."""
        loader = f"{volume}-loader"
        self.setup_control(deadline, "volume", "create", "--label", self.SOURCE_VOLUME_LABEL, volume)
        try:
            self.setup_control(
                deadline, "create", "--name", loader, "--label", "org.software-biology.e001=true",
                "--pull=never", "--network=none", "--ipc=none", "--read-only", "--cap-drop=ALL",
                "--security-opt=no-new-privileges:true", "--user=65534:65534",
                f"--mount=type=volume,source={volume},target=/submission,volume-nocopy",
                "--entrypoint=/usr/local/bin/python", self.image,
                "-I", "-B", "-c", "raise SystemExit(125)",
            )
            self.setup_control(deadline, "cp", f"{root}/.", f"{loader}:/submission")
        finally:
            self.control("rm", "--force", loader, missing_ok=True)

    def create_args(self, name, source, deadline, *, startup_deadline=None, source_is_volume=False):
        limits = self.limits
        memory = f"{limits.memory_mib}m"
        now = time.monotonic()
        wall_now_ms = time.time_ns() // 1_000_000
        remaining_ms = max(0, int((deadline - now) * 1000))
        timing = [str(wall_now_ms + remaining_ms), str(remaining_ms)]
        if startup_deadline is not None:
            starts_by_ms = wall_now_ms + max(0, int((startup_deadline - now) * 1000))
            timing.extend((str(starts_by_ms), str(limits.execution_ms)))
        mount = (f"type=volume,source={source},target=/submission,readonly,volume-nocopy"
                 if source_is_volume else f"type=bind,source={source},target=/submission,readonly")
        return [
            "create", "--name", name, "--label", "org.software-biology.e001=true",
            "--pull=never", "--interactive", "--init=false", "--network=none", "--ipc=none",
            "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges:true",
            "--security-opt=seccomp=builtin",
            "--user=65534:65534", "--workdir=/submission",
            "--env=HOME=/tmp", "--env=LANG=C.UTF-8",
            f"--memory={memory}", f"--memory-swap={memory}",
            f"--cpus={limits.cpu_millis / 1000:.3f}", f"--pids-limit={limits.pids}",
            "--ulimit=core=0:0", "--ulimit=nofile=128:128", "--log-driver=none",
            f"--tmpfs=/tmp:rw,noexec,nosuid,nodev,size={limits.scratch_mib}m,mode=1777",
            f"--mount={mount}",
            "--entrypoint=/usr/local/bin/python", self.image,
            "-I", "-S", "-B", "-c", self.watchdog, *timing,
        ]

    def run(self, files, payload, deadline):
        startup_deadline = None
        if self.limits.startup_ms is not None:
            startup_deadline = min(deadline, time.monotonic() + self.limits.startup_ms / 1000)
        create_deadline = startup_deadline if startup_deadline is not None else deadline
        validate_files(files, self.limits.bundle_bytes)
        name = f"e001-{uuid.uuid4().hex}"
        with tempfile.TemporaryDirectory(prefix="e001-candidate-") as directory:
            root = Path(directory).resolve()
            if not self.desktop and "," in str(root):
                raise EngineError("Docker staging path must not contain a comma")
            root.chmod(0o755)
            for relative, contents in files.items():
                path = root / relative
                path.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
                path.write_text(contents, encoding="utf-8")
                path.chmod(0o444)
            for folder in root.rglob("*"):
                if folder.is_dir():
                    folder.chmod(0o755)

            if time.monotonic() >= create_deadline:
                return expired(startup_deadline is not None)
            source = f"{name}-source" if self.desktop else root
            try:
                try:
                    if self.desktop:
                        self.stage_volume(source, root, create_deadline)
                    self.setup_control(create_deadline, *self.create_args(
                        name, source, deadline, startup_deadline=startup_deadline, source_is_volume=self.desktop,
                    ))
                except EngineError as exc:
                    if startup_deadline is not None and time.monotonic() >= startup_deadline:
                        raise StartupTimeout("container preparation missed its startup deadline") from exc
                    raise
                return self.attach(name, payload, deadline, startup_deadline=startup_deadline)
            finally:
                try:
                    self.control("rm", "--force", name, missing_ok=True)
                finally:
                    if self.desktop:
                        self.control("volume", "rm", source, missing_ok=True)

    def attach(self, name, payload, deadline, *, startup_deadline=None):
        if time.monotonic() >= (startup_deadline if startup_deadline is not None else deadline):
            return expired(startup_deadline is not None)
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
                    execution = capture(process, deadline, self.limits.output_bytes,
                                        startup_deadline=startup_deadline)
                finally:
                    if process.poll() is None:
                        process.kill()
                if execution.status not in ("finished", "unready"):
                    return execution
        unready = execution.status == "unready"
        if time.monotonic() >= deadline:
            return expired(unready)
        state = json.loads(self.control(
            "inspect", "--format", "{{json .State}}", name,
            timeout=min(10, max(0.001, deadline - time.monotonic())),
        ).stdout)
        if time.monotonic() >= deadline:
            return expired(unready)
        if state.get("Error") or state.get("Status") != "exited":
            raise EngineError("Docker did not complete the candidate invocation")
        exit_code = state.get("ExitCode")
        if exit_code == STARTUP_TIMEOUT or (unready and exit_code == TIMEOUT):
            return expired(True)
        if unready or exit_code == WATCHDOG_ERROR:
            raise EngineError("container watchdog could not verify isolation or start the candidate")
        if state.get("OOMKilled"):
            return Execution("fail", reason="evaluation_memory_limit")
        if exit_code == TIMEOUT:
            return Execution("timeout", reason="evaluation_wall_limit")
        if exit_code == EXECUTION_TIMEOUT:
            return Execution("timeout", reason="candidate_execution_limit")
        if exit_code != 0:
            return Execution("fail", reason="candidate_exit")
        if process.returncode != 0:
            raise EngineError("Docker failed to attach to the candidate process")
        return Execution("output", execution.stdout)
