"""Interactive setup wizard (via eitr_wizard) and double-confirmed removal flow."""
from pathlib import Path
import shutil
import subprocess
import sys
import textwrap

from eitr_i18n import mark, tr
from eitr_terminal import confirm, read_line_or_escape
from eitr_wizard import Step, collect
from .config import (
    DEFAULT_DISK_GB,
    DEFAULT_IDLE_MINUTES,
    EDITIONS,
    RDP_HOST,
    WEB_PORT,
    data_dir,
    generate_password,
    installing_marker,
    is_installed,
    load_config,
    shared_dir,
    show_launcher,
    sync_compose,
    write_installation,
    write_private,
)
from .regional import KEYBOARDS, LANGUAGES, default_keyboard, default_language, default_username, valid_username
from .rdp import forget_rdp_certificate, open_viewer_when_ready
from .shared_folder import existing_items, shared_folder_problem
from .preflight import core_choices, ram_choices, run_preflight
from .runtime import compose_command, container_state, disable_idle_timer, enable_idle_timer, notify

REMOVE_CONFIRMATION = "REMOVE WINDOWS"

FIRST_REMOVE_WARNINGS = (
    mark("Removing Windows permanently deletes the Windows container, its virtual hard disk and every app or file stored inside Windows."),
    mark("Kept: your shared Linux folder ({shared}) is never deleted."),
)

SECOND_REMOVE_WARNINGS = (
    mark("Second warning: this permanently removes ~/.local/share/eitr/windows and cannot be undone."),
    mark("Copy any files you need inside Windows into your shared folder ({shared}) before continuing."),
)


def _print_wrapped(paragraphs, **values):
    width = min(80, shutil.get_terminal_size().columns - 1)
    for paragraph in paragraphs:
        print("\n" + textwrap.fill(tr(paragraph, **values), width))
    print()


def _language_region(language_name):
    for name, region, _ in LANGUAGES:
        if name == language_name:
            return region
    return "en-US"


def build_steps(report, environment=None, hypr_state=None, vconsole=Path("/etc/vconsole.conf")):
    language_name, _ = default_language(environment)
    keyboard_code = default_keyboard(environment=environment, hypr_state=hypr_state, vconsole=vconsole)
    username = default_username()
    shared = shared_dir()
    items = existing_items(shared)
    shared_note = tr("Windows can open, change and delete everything in this folder; it appears as the Windows drive in File Explorer.")
    if items:
        shared_note = tr("Items already in this folder: {count}.", count=items) + "\n" + shared_note

    edition_options = [(tr(label), code) for code, label in EDITIONS]
    ram_options = [(tr("{size} GB", size=size), size) for size in ram_choices(report.max_ram_gb)]
    core_options = [(tr("{count} cores", count=count), count) for count in core_choices(report.max_cores)]
    language_options = [(label, name) for name, _, label in LANGUAGES]
    keyboard_options = [(f"{label} ({code})", code) for code, label in KEYBOARDS]

    ram_note = tr(
        "Host has {total} GB RAM (capped at {maximum} GB so Linux stays responsive).",
        total=report.host_ram_gb,
        maximum=report.max_ram_gb,
    )
    if report.warnings:
        ram_note = ram_note + "\n" + "\n".join(report.warnings)

    return [
        Step(
            key="edition",
            label=mark("Edition"),
            default="11",
            options=edition_options,
            question=tr("Which Windows edition do you want to install?"),
            description=tr(
                "Windows 11 Pro (not activated) runs without a time limit, with a watermark and locked personalization until you buy and enter a key.\n"
                "Using Windows requires a valid licence under Microsoft's terms; Eitr does not supply or bypass one."
            ),
        ),
        Step(
            key="ram_gb",
            label=mark("Memory (RAM)"),
            default=report.default_ram_gb,
            options=ram_options,
            question=tr("How much RAM should Windows use?"),
            description=ram_note,
        ),
        Step(
            key="cores",
            label=mark("CPU cores"),
            default=report.default_cores,
            options=core_options,
            question=tr("How many CPU cores should Windows use?"),
            description=tr(
                "Host has {total} cores (capped at {maximum} cores, half of the machine).",
                total=report.host_cores,
                maximum=report.max_cores,
            ),
        ),
        Step(
            key="language",
            label=mark("Language"),
            default=language_name,
            options=language_options,
            question=tr("Windows display language"),
            description=tr("Defaults to your Eitr system language."),
        ),
        Step(
            key="keyboard",
            label=mark("Keyboard"),
            default=keyboard_code,
            options=keyboard_options,
            question=tr("Windows keyboard layout"),
            description=tr("Defaults to your Eitr keyboard layout."),
        ),
        Step(
            key="shared_dir",
            label=mark("Shared folder"),
            default=str(shared),
            options=[(str(shared), str(shared))],
            question=tr("Folder shared with Windows"),
            description=shared_note,
        ),
        Step(
            key="username",
            label=mark("Username"),
            default=username,
            validator=valid_username,
            question=tr("Windows account username"),
            description=tr("1–20 letters, numbers, - or _. A strong local password is generated automatically and stored privately (0600)."),
        ),
    ]


def apply_install(answers, base=None, runner=subprocess.run, notifier=notify):
    root = Path(base) if base else data_dir()
    problem = shared_folder_problem(answers.get("shared_dir", shared_dir()))
    if problem:
        raise RuntimeError(problem)
    password = generate_password()
    settings = {
        "edition": answers["edition"],
        "ram_gb": int(answers["ram_gb"]),
        "cores": int(answers["cores"]),
        "disk_gb": int(answers.get("disk_gb", DEFAULT_DISK_GB)),
        "username": answers["username"].strip(),
        "language": answers["language"],
        "region": _language_region(answers["language"]),
        "keyboard": answers["keyboard"],
        "shared_dir": str(answers.get("shared_dir", shared_dir())),
        "idle_minutes": DEFAULT_IDLE_MINUTES,
    }
    saved = write_installation(settings, password, root)
    forget_rdp_certificate()
    write_private(installing_marker(root), "installing\n")
    sync_compose(root)

    result = runner(compose_command(["up", "-d"], root), capture_output=True, text=True, timeout=300)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(tr("Could not start the Windows installation container: {detail}", detail=detail))

    enable_idle_timer(runner=runner)
    show_launcher(True)
    notifier(
        tr("Windows installation started"),
        tr("Downloading and installing in the background (20–40 minutes). To watch it, open Windows from the apps menu or Settings > Windows VM."),
    )
    return saved


def run_install_wizard(
    base=None,
    collector=collect,
    preflight_fn=run_preflight,
    runner=subprocess.run,
    notifier=notify,
    viewer_fn=open_viewer_when_ready,
):
    root = Path(base) if base else data_dir()
    if is_installed(root):
        print(tr("Windows is already set up in {path}. Open it with 'eitr-windows desktop' or remove it first with 'eitr-windows remove'.", path=str(root)))
        return 0

    report = preflight_fn(target=root)
    if not report.ok:
        print(tr("Windows cannot be set up on this computer yet:"), file=sys.stderr)
        for error in report.errors:
            print("  • " + error, file=sys.stderr)
        if not report.docker.ok and report.docker.guidance:
            print(file=sys.stderr)
            for line in report.docker.guidance:
                print(line, file=sys.stderr)
        return 1

    steps = build_steps(report)
    try:
        answers = collector(tr("Windows Setup"), steps)
    except KeyboardInterrupt:
        print(tr("Cancelled; nothing was changed."))
        return 130

    saved = apply_install(answers, base=root, runner=runner, notifier=notifier)
    web_url = f"http://{RDP_HOST}:{WEB_PORT}"
    print(tr("Windows installation started in the background."))
    print(tr("This downloads Windows from Microsoft (several GB) and takes 20–40 minutes."))
    print(tr("Shared folder: {shared} (File Explorer > This PC > Windows on <computer name>).", shared=saved["shared_dir"]))
    print(tr("Opening the installation in your browser. To watch it later, open Windows from the apps menu or Settings > Windows VM."))
    viewer_fn(web_url)
    return 0


def run_remove(base=None, runner=subprocess.run, confirm_fn=confirm, prompt_fn=read_line_or_escape):
    root = Path(base) if base else data_dir()
    if not root.exists() and not is_installed(root):
        print(tr("Windows is not installed."))
        return 0

    settings = load_config(root) if is_installed(root) else None
    shared = settings["shared_dir"] if settings else str(shared_dir())

    _print_wrapped(FIRST_REMOVE_WARNINGS, shared=shared)
    if not confirm_fn(tr("Continue?")):
        print(tr("Cancelled; nothing was changed."))
        return 130

    _print_wrapped(SECOND_REMOVE_WARNINGS, shared=shared)
    typed = prompt_fn(
        tr("Type {confirmation} to remove Windows (anything else cancels): ", confirmation=REMOVE_CONFIRMATION)
    )
    if typed != REMOVE_CONFIRMATION:
        print(tr("Cancelled; nothing was changed."))
        return 130

    if is_installed(root):
        result = runner(compose_command(["down", "--remove-orphans"], root), capture_output=True, text=True, timeout=150)
        # Deleting the disk while the container still exists would leave it running on
        # files that are gone; keep everything unless Docker confirms the container is gone.
        if result.returncode != 0 and container_state(runner=runner)[0] != "absent":
            detail = (result.stderr or result.stdout or "").strip()
            print(tr("Windows was not removed because its container could not be stopped: {detail}", detail=detail), file=sys.stderr)
            return 1
    disable_idle_timer(runner=runner)
    show_launcher(False)
    from .launchers import remove_all_app_launchers
    remove_all_app_launchers()
    if root.exists():
        shutil.rmtree(root)
    forget_rdp_certificate()
    print(tr("Windows was removed. Your shared folder ({shared}) was kept.", shared=shared))
    return 0
