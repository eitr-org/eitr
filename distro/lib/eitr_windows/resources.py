"""Change the memory, cores and disk of an installed Windows, and reinstall it."""
from pathlib import Path

from eitr_i18n import mark, tr
from eitr_terminal import confirm
from eitr_wizard import Step, collect
from .config import (
    DISK_RESERVE_GB,
    compose_path,
    data_dir,
    disk_image,
    is_installed,
    load_config,
    pending_marker,
    render_compose,
    write_private,
    write_settings,
)
from .preflight import core_choices, free_disk_gb, host_cores, host_ram_gb, ram_choices
from .runtime import get_status, start_vm, stop_vm
from .wizard import run_install_wizard, run_remove

DISK_SIZES = (64, 96, 128, 192, 256, 384, 512)
RESOURCE_KEYS = ("ram_gb", "cores", "disk_gb")


def applied_disk_gb(settings, base=None):
    """The size of the disk image Windows has now. A saved but not yet started size is
    not counted as already taken from the free space."""
    try:
        return disk_image(base).stat().st_size // 1024 ** 3
    except OSError:
        return settings["disk_gb"]


def disk_choices(current, free_gb, applied=None):
    """The saved size and every larger one whose growth over the applied image fits:
    a disk only grows, because shrinking it would cut off part of Windows' partition."""
    applied = current if applied is None else applied
    room = free_gb - DISK_RESERVE_GB
    return [current] + [size for size in DISK_SIZES if size > current and size - applied <= room]


def _with_current(choices, current):
    return sorted(set(choices) | {current})


def resource_steps(settings, total_ram=None, total_cores=None, free_gb=None, applied_gb=None):
    total_ram = host_ram_gb() if total_ram is None else total_ram
    total_cores = host_cores() if total_cores is None else total_cores
    free_gb = free_disk_gb() if free_gb is None else free_gb
    applied_gb = applied_disk_gb(settings) if applied_gb is None else applied_gb
    max_ram = total_ram // 2
    max_cores = max(1, total_cores // 2)
    rams = _with_current(ram_choices(max_ram), settings["ram_gb"])
    cores = _with_current(core_choices(max_cores), settings["cores"])
    disks = disk_choices(settings["disk_gb"], free_gb, applied_gb)
    return [
        Step(
            key="ram_gb",
            label=mark("Memory (RAM)"),
            default=settings["ram_gb"],
            options=[(tr("{size} GB", size=size), size) for size in rams],
            question=tr("How much RAM should Windows use?"),
            description=tr(
                "Host has {total} GB RAM (capped at {maximum} GB so Linux stays responsive).",
                total=total_ram,
                maximum=max_ram,
            ),
        ),
        Step(
            key="cores",
            label=mark("CPU cores"),
            default=settings["cores"],
            options=[(tr("{count} cores", count=count), count) for count in cores],
            question=tr("How many CPU cores should Windows use?"),
            description=tr(
                "Host has {total} cores (capped at {maximum} cores, half of the machine).",
                total=total_cores,
                maximum=max_cores,
            ),
        ),
        Step(
            key="disk_gb",
            label=mark("Disk"),
            default=settings["disk_gb"],
            options=[(tr("{size} GB", size=size), size) for size in disks],
            question=tr("How large should the Windows disk be?"),
            description=tr(
                "The disk can only grow. Windows shows the added space as unallocated: extend drive C: in Disk Management afterwards. {free} GB free here.",
                free=free_gb,
            ),
        ),
    ]


def _heal_compose(settings, root):
    """A save interrupted after compose.yml but before config.json leaves compose ahead;
    bring it back to what config.json says."""
    expected = render_compose(settings)
    try:
        if compose_path(root).read_text(encoding="utf-8") == expected:
            return
    except OSError:
        pass
    write_private(compose_path(root), expected)


def run_resources(base=None, collector=collect, confirm_fn=confirm, status_fn=get_status,
                  start_fn=start_vm, stop_fn=stop_vm, steps_fn=resource_steps):
    root = Path(base) if base else data_dir()
    if not is_installed(root):
        print(tr("Windows is not installed."))
        return 1
    if status_fn(root)["state"] == "installing":
        print(tr("Windows is still installing. Change its resources after the installation finishes."))
        return 1
    settings = load_config(root)
    _heal_compose(settings, root)
    try:
        answers = collector(tr("Windows Resources"), steps_fn(settings))
    except KeyboardInterrupt:
        print(tr("Cancelled; nothing was changed."))
        return 130
    changes = {key: int(answers[key]) for key in RESOURCE_KEYS}
    # The review can take a while: Windows may have been removed, reinstalled or changed
    # from another window meanwhile, and a stale answer must not overwrite that.
    if not is_installed(root) or load_config(root) != settings:
        print(tr("Windows changed while you were choosing. Nothing was saved; open Change Resources again."))
        return 1
    if changes["disk_gb"] < settings["disk_gb"]:
        raise ValueError(tr("The Windows disk cannot shrink."))
    if all(settings[key] == value for key, value in changes.items()):
        print(tr("Nothing changed."))
        return 0
    state = status_fn(root)["state"]
    if state == "installing":
        print(tr("Windows is still installing. Change its resources after the installation finishes."))
        return 1
    grew = changes["disk_gb"] > settings["disk_gb"]
    write_settings(dict(settings, **changes), root)
    if state in ("running", "starting"):
        print(tr("Windows is running. It needs a restart to use the new resources; save your work in Windows first."))
        if confirm_fn(tr("Restart Windows now?")):
            stop_fn(root)
            start_fn(root)
            print(tr("Windows is restarting with the new resources."))
        else:
            write_private(pending_marker(root), "pending\n")
            print(tr("Saved. Windows uses the new resources the next time it starts."))
    else:
        print(tr("Saved. Windows uses the new resources the next time it starts."))
    if grew:
        print(tr("After Windows starts, open Disk Management and choose Extend Volume on drive C: to use the added space."))
    return 0


def run_reinstall(base=None, remove_fn=run_remove, install_fn=run_install_wizard):
    print(tr("Reinstalling removes the current Windows first, then starts a new setup."))
    status = remove_fn(base)
    if status != 0:
        return status
    return install_fn(base)
