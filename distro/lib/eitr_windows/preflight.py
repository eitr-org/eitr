"""Host preflight checks: KVM virtualization, free disk, RAM, CPU cores and Docker access."""
from dataclasses import dataclass, field
import getpass
import grp
import os
from pathlib import Path
import shutil
import subprocess

from eitr_i18n import tr
from .config import (
    DEFAULT_CORES,
    DEFAULT_DISK_GB,
    DEFAULT_RAM_GB,
    DISK_RESERVE_GB,
    MIN_RAM_GB,
    WARN_HOST_RAM_GB,
    data_dir,
    shared_dir,
)
from .shared_folder import shared_folder_problem


@dataclass
class DockerStatus:
    ok: bool
    mode: str
    reason: str = ""
    guidance: list = field(default_factory=list)


@dataclass
class PreflightReport:
    ok: bool
    errors: list
    warnings: list
    host_ram_gb: int
    host_cores: int
    free_disk_gb: int
    max_ram_gb: int
    max_cores: int
    default_ram_gb: int
    default_cores: int
    docker: DockerStatus


def host_ram_gb(meminfo=Path("/proc/meminfo")):
    try:
        for line in Path(meminfo).read_text(encoding="utf-8").splitlines():
            if line.startswith("MemTotal:"):
                kib = int(line.split()[1])
                return max(1, kib // (1024 * 1024))
    except (OSError, ValueError, IndexError):
        pass
    return 0


def host_cores():
    return max(1, os.cpu_count() or 1)


def free_disk_gb(target=None):
    path = Path(target) if target else data_dir()
    probe = path
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    usage = shutil.disk_usage(probe)
    return int(usage.free // (1024 ** 3))


def check_kvm(device=Path("/dev/kvm")):
    if not os.path.exists(device):
        return False, tr(
            "Hardware virtualization is not available (/dev/kvm is missing). "
            "Enable Intel VT-x or AMD-V (SVM) in your computer's BIOS/UEFI firmware and reboot."
        )
    if not os.access(device, os.R_OK | os.W_OK):
        return False, tr(
            "Cannot open /dev/kvm with your user account. "
            "Add your user to the kvm group (sudo usermod -aG kvm {user}) and log out and back in.",
            user=_current_user(),
        )
    return True, ""


def _current_user():
    try:
        return getpass.getuser()
    except (OSError, KeyError):
        return "USER"


def _user_in_group(name):
    try:
        group = grp.getgrnam(name)
    except KeyError:
        return False
    return group.gr_gid in os.getgroups() or _current_user() in group.gr_mem


def _docker_service_active(runner=subprocess.run):
    try:
        result = runner(
            ["systemctl", "is-active", "--quiet", "docker.service"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _is_rootless_socket():
    host = os.environ.get("DOCKER_HOST", "")
    if host:
        return "run/user" in host or "rootless" in host
    runtime = os.environ.get("XDG_RUNTIME_DIR", "")
    return bool(runtime and Path(runtime, "docker.sock").exists())


def check_docker(runner=subprocess.run, which=shutil.which):
    if not which("docker"):
        return DockerStatus(
            ok=False,
            mode="missing",
            reason=tr("Docker is not installed."),
            guidance=[tr("Install docker and docker-compose with pacman, then re-run this setup.")],
        )
    try:
        info = runner(["docker", "info"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as error:
        return DockerStatus(
            ok=False,
            mode="error",
            reason=tr("Could not reach Docker: {error}", error=str(error)),
            guidance=_docker_guidance(),
        )
    if info.returncode != 0:
        detail = (info.stderr or info.stdout or "").strip()
        lowered = detail.lower()
        if "permission denied" in lowered and not _user_in_group("docker"):
            reason = tr(
                "Docker is running, but your account cannot access its socket yet. "
                "Eitr does not add users to the docker group automatically because docker group access is root-equivalent."
            )
            mode = "no_permission"
        elif not _docker_service_active(runner=runner) and not _is_rootless_socket():
            reason = tr(
                "Docker is installed, but the Docker service is not running. "
                "Eitr leaves docker.service disabled by default until you choose rootless Docker or enable the system service."
            )
            mode = "inactive"
        else:
            reason = tr("Docker is not reachable: {detail}", detail=detail or tr("unknown error"))
            mode = "unreachable"
        return DockerStatus(ok=False, mode=mode, reason=reason, guidance=_docker_guidance())
    try:
        compose = runner(["docker", "compose", "version"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as error:
        return DockerStatus(
            ok=False,
            mode="no_compose",
            reason=tr("Docker Compose plugin is not available: {error}", error=str(error)),
            guidance=[tr("Install docker-compose (pacman -S docker-compose) and try again.")],
        )
    if compose.returncode != 0:
        return DockerStatus(
            ok=False,
            mode="no_compose",
            reason=tr("Docker Compose plugin is not available."),
            guidance=[tr("Install docker-compose (pacman -S docker-compose) and try again.")],
        )
    mode = "rootless" if _is_rootless_socket() else "system"
    return DockerStatus(ok=True, mode=mode)


def _docker_guidance():
    user = _current_user()
    return [
        tr("Option 1 (system Docker — note: docker group membership is root-equivalent):"),
        "  sudo systemctl enable --now docker.service",
        f"  sudo usermod -aG docker {user}",
        "  " + tr("Then log out and log back in before running Windows setup again."),
        tr("Option 2 (rootless Docker — no root-equivalent group):"),
        "  dockerd-rootless-setuptool.sh install",
    ]


def ram_choices(max_ram):
    candidates = [value for value in (2, 4, 6, 8, 12, 16, 24, 32) if value <= max_ram]
    if not candidates and max_ram >= MIN_RAM_GB:
        candidates = [max_ram]
    elif max_ram >= MIN_RAM_GB and max_ram not in candidates and max_ram < 32:
        candidates.append(max_ram)
        candidates.sort()
    return candidates


def core_choices(max_core_count):
    candidates = [value for value in (1, 2, 4, 6, 8, 12, 16) if value <= max_core_count]
    if max_core_count not in candidates and max_core_count >= 1:
        candidates.append(max_core_count)
        candidates.sort()
    return candidates or [1]


def run_preflight(
    disk_gb=DEFAULT_DISK_GB,
    target=None,
    kvm_device=Path("/dev/kvm"),
    meminfo=Path("/proc/meminfo"),
    runner=subprocess.run,
    which=shutil.which,
    shared=None,
):
    errors = []
    warnings = []

    shared_problem = shared_folder_problem(shared or shared_dir())
    if shared_problem:
        errors.append(shared_problem)

    kvm_ok, kvm_message = check_kvm(kvm_device)
    if not kvm_ok:
        errors.append(kvm_message)

    available_gb = free_disk_gb(target)
    required_gb = disk_gb + DISK_RESERVE_GB
    if available_gb < required_gb:
        errors.append(
            tr(
                "Not enough free disk space: {available} GB available, need at least {required} GB ({disk} GB for Windows plus a {reserve} GB reserve).",
                available=available_gb,
                required=required_gb,
                disk=disk_gb,
                reserve=DISK_RESERVE_GB,
            )
        )

    total_ram = host_ram_gb(meminfo)
    max_ram = total_ram // 2
    if max_ram < MIN_RAM_GB:
        errors.append(
            tr(
                "Not enough system memory: {total} GB detected. Windows needs at least {minimum} GB without exceeding half of this computer's RAM.",
                total=total_ram,
                minimum=MIN_RAM_GB,
            )
        )
    elif total_ram < WARN_HOST_RAM_GB:
        warnings.append(
            tr(
                "This computer has {total} GB of RAM (under 16 GB). Running Windows alongside your Linux desktop may feel tight; close heavy apps while Windows is running.",
                total=total_ram,
            )
        )

    total_cores = host_cores()
    max_cores = max(1, total_cores // 2)
    default_ram = min(DEFAULT_RAM_GB, max_ram) if max_ram >= MIN_RAM_GB else MIN_RAM_GB
    if default_ram not in ram_choices(max_ram) and ram_choices(max_ram):
        default_ram = ram_choices(max_ram)[-1]
    default_cores = min(DEFAULT_CORES, max_cores)

    docker = check_docker(runner=runner, which=which)
    if not docker.ok:
        errors.append(docker.reason)

    return PreflightReport(
        ok=not errors,
        errors=errors,
        warnings=warnings,
        host_ram_gb=total_ram,
        host_cores=total_cores,
        free_disk_gb=available_gb,
        max_ram_gb=max_ram,
        max_cores=max_cores,
        default_ram_gb=default_ram,
        default_cores=default_cores,
        docker=docker,
    )
