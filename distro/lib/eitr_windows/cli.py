"""Command-line interface for eitr-windows."""
import argparse
import json
import sys

from eitr_i18n import tr
from .rdp import launch_install_terminal, open_desktop
from .resources import run_reinstall, run_resources
from .runtime import get_status, idle_check, start_vm, stop_vm
from .wizard import run_install_wizard, run_remove


def build_parser():
    parser = argparse.ArgumentParser(
        prog="eitr-windows",
        description=tr("Install, manage and launch Windows on Eitr."),
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("install", help=tr("Run the Windows setup wizard"))
    subcommands.add_parser("start", help=tr("Start the Windows container"))
    subcommands.add_parser("stop", help=tr("Stop the Windows container"))
    status_parser = subcommands.add_parser("status", help=tr("Show Windows installation and runtime status"))
    status_parser.add_argument("--json", action="store_true", dest="as_json", help=tr("Print status as JSON"))
    subcommands.add_parser("desktop", help=tr("Open the full Windows desktop (or set up Windows if not installed)"))
    subcommands.add_parser("resources", help=tr("Change the memory, CPU cores and disk Windows uses"))
    subcommands.add_parser("reinstall", help=tr("Remove Windows and set it up again (keeps ~/Windows)"))
    subcommands.add_parser("remove", help=tr("Remove Windows and its disk image (keeps ~/Windows)"))
    subcommands.add_parser("idle-check", help=tr("Stop Windows if idle with no RDP session for 15 minutes"))
    return parser


def format_status(info):
    labels = {
        "not_installed": tr("Not installed"),
        "installing": tr("Installing"),
        "stopped": tr("Stopped"),
        "starting": tr("Starting"),
        "running": tr("Running"),
        "error": tr("Error"),
    }
    state_label = labels.get(info["state"], info["state"])
    lines = [tr("Status: {state}", state=state_label)]
    if info.get("progress") is not None and info["state"] == "installing":
        lines.append(tr("Progress: {progress}%", progress=info["progress"]))
    if info.get("detail"):
        lines.append(tr("Detail: {detail}", detail=info["detail"]))
    if info.get("installed"):
        lines.append(
            tr(
                "Resources: {ram} GB RAM, {cores} CPU cores, {disk} GB disk",
                ram=info["ram_gb"],
                cores=info["cores"],
                disk=info["disk_gb"],
            )
        )
        lines.append(tr("Shared folder: {shared}", shared=info["shared_dir"]))
        lines.append(tr("Web viewer: {url}", url=info["web_url"]))
    else:
        lines.append(tr("Run 'eitr-windows install' or open Walker > Install > Windows VM to set it up."))
    return "\n".join(lines)


def main(argv=None):
    parser = build_parser()
    arguments = parser.parse_args(argv)
    try:
        if arguments.command == "install":
            return run_install_wizard()
        if arguments.command == "start":
            start_vm()
            print(tr("Windows started."))
            return 0
        if arguments.command == "stop":
            stop_vm()
            print(tr("Windows stopped."))
            return 0
        if arguments.command == "status":
            info = get_status()
            if arguments.as_json:
                print(json.dumps(info, ensure_ascii=False, indent=2))
            else:
                print(format_status(info))
            return 0
        if arguments.command == "desktop":
            outcome = open_desktop()
            if outcome == "not_installed":
                if sys.stdin.isatty() and sys.stdout.isatty():
                    return run_install_wizard()
                if launch_install_terminal():
                    return 0
                print(tr("Windows is not set up yet. Run 'eitr-windows install' in a terminal."), file=sys.stderr)
                return 1
            return 0
        if arguments.command == "resources":
            return run_resources()
        if arguments.command == "reinstall":
            return run_reinstall()
        if arguments.command == "remove":
            return run_remove()
        if arguments.command == "idle-check":
            idle_check()
            return 0
    except (OSError, ValueError, RuntimeError) as error:
        print(f"eitr-windows: {error}", file=sys.stderr)
        return 1
    return 0
