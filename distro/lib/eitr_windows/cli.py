"""Command-line interface for eitr-windows."""
import argparse
import json
import sys

from eitr_i18n import tr
from .apps import enable_remoteapp
from .config import RDP_HOST, WEB_PORT, installing_marker, is_installed
from .launchers import apps_summary, load_apps, set_app_enabled
from .rdp import launch_install_terminal, open_desktop, open_viewer
from .remoteapp import open_remoteapp, refresh_apps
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
    desktop_parser = subcommands.add_parser(
        "desktop",
        help=tr("Open the full Windows desktop (or set up Windows if not installed)"),
    )
    desktop_parser.add_argument(
        "--close-apps",
        action="store_true",
        help=tr("Close open Windows app windows before opening the full desktop"),
    )
    subcommands.add_parser("watch", help=tr("Show the Windows screen in the browser, such as to follow the installation"))
    app_parser = subcommands.add_parser("app", help=tr("Launch one Windows app as its own window"))
    app_parser.add_argument("app_id", help=tr("App identifier from 'eitr-windows apps list'"))
    app_parser.add_argument("files", nargs="*", help=tr("Optional Linux files inside the shared folder"))
    app_parser.add_argument(
        "--close-desktop",
        action="store_true",
        help=tr("Close an open Windows desktop session before launching the app"),
    )
    apps_parser = subcommands.add_parser("apps", help=tr("Enable, discover and manage Windows apps"))
    apps_sub = apps_parser.add_subparsers(dest="apps_command", required=True)
    enable_parser = apps_sub.add_parser("enable", help=tr("Enable Windows apps (RemoteApp) on an existing install"))
    enable_parser.add_argument(
        "--mark-enabled",
        action="store_true",
        help=tr("Record RemoteApp as enabled after applying the registry keys manually"),
    )
    enable_parser.add_argument(
        "--open",
        action="store_true",
        dest="open_desktop",
        help=tr("Open the Windows desktop after placing the setup script in the shared folder"),
    )
    refresh_parser = apps_sub.add_parser("refresh", help=tr("Scan Windows for installed apps and icons"))
    refresh_parser.add_argument("--json", action="store_true", dest="as_json", help=tr("Print discovered apps as JSON"))
    refresh_parser.add_argument(
        "--close-desktop",
        action="store_true",
        help=tr("Close an open Windows desktop session before scanning"),
    )
    list_parser = apps_sub.add_parser("list", help=tr("List detected Windows apps"))
    list_parser.add_argument("--json", action="store_true", dest="as_json", help=tr("Print apps as JSON"))
    show_parser = apps_sub.add_parser("show", help=tr("Show a Windows app in the launcher"))
    show_parser.add_argument("app_id", help=tr("App identifier"))
    hide_parser = apps_sub.add_parser("hide", help=tr("Hide a Windows app from the launcher"))
    hide_parser.add_argument("app_id", help=tr("App identifier"))
    summary_parser = apps_sub.add_parser("summary", help=tr("Show combined Windows and apps status"))
    summary_parser.add_argument("--json", action="store_true", dest="as_json", help=tr("Print summary as JSON"))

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
        if info["state"] == "installing":
            lines.append(tr("Web viewer: {url}", url=info["web_url"]))
        apps_state = tr("Enabled") if info.get("remoteapp_enabled") else tr("Not enabled")
        lines.append(tr("Windows apps: {state}", state=apps_state))
    else:
        lines.append(tr("Run 'eitr-windows install' or open Walker > Install > Windows VM to set it up."))
    return "\n".join(lines)


def _handle_apps(arguments):
    action = arguments.apps_command
    if action == "enable":
        opener = (lambda root: open_desktop(root)) if arguments.open_desktop else None
        result = enable_remoteapp(mark_enabled=arguments.mark_enabled, open_desktop_fn=opener)
        if result["status"] in ("already_enabled", "enabled"):
            print(tr("Windows apps (RemoteApp) are enabled."))
        else:
            print(tr("Placed '{script}' in your shared Windows folder.", script=result["script"]))
            print(
                tr(
                    "Open File Explorer > This PC > Windows on <computer name>, double-click 'Enable Windows Apps.cmd', "
                    "and accept the Administrator prompt."
                )
            )
        return 0
    if action == "refresh":
        apps = refresh_apps(close_desktop=arguments.close_desktop)
        if arguments.as_json:
            print(json.dumps(apps, ensure_ascii=False, indent=2))
        else:
            print(tr("Found {count} Windows apps.", count=len(apps)))
        return 0
    if action == "list":
        apps = load_apps()
        if arguments.as_json:
            print(json.dumps(apps, ensure_ascii=False, indent=2))
        elif not apps:
            print(tr("No Windows apps found yet. Run 'eitr-windows apps refresh' while Windows is running."))
        else:
            for entry in apps:
                marker = "*" if entry.get("enabled") else " "
                print(f"[{marker}] {entry['id']}: {entry['name']} ({entry['exe']})")
        return 0
    if action == "show":
        entry = set_app_enabled(arguments.app_id, True)
        print(tr("Shown '{name}' in the launcher.", name=entry["name"]))
        return 0
    if action == "hide":
        entry = set_app_enabled(arguments.app_id, False)
        print(tr("Hidden '{name}' from the launcher.", name=entry["name"]))
        return 0
    if action == "summary":
        summary = apps_summary()
        if arguments.as_json:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        else:
            print(format_status(summary))
        return 0
    return 1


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
            outcome = open_desktop(close_apps=arguments.close_apps)
            if outcome == "not_installed":
                if sys.stdin.isatty() and sys.stdout.isatty():
                    return run_install_wizard()
                if launch_install_terminal():
                    return 0
                print(tr("Windows is not set up yet. Run 'eitr-windows install' in a terminal."), file=sys.stderr)
                return 1
            return 0
        if arguments.command == "watch":
            if not is_installed():
                print(tr("Windows is not set up yet. Run 'eitr-windows install' in a terminal."), file=sys.stderr)
                return 1
            if not installing_marker().exists():
                print(tr("Windows has finished installing; its screen is shown in the browser only during installation. Open Windows from the apps menu."), file=sys.stderr)
                return 1
            open_viewer(f"http://{RDP_HOST}:{WEB_PORT}")
            return 0
        if arguments.command == "app":
            open_remoteapp(arguments.app_id, files=arguments.files, close_desktop=arguments.close_desktop)
            return 0
        if arguments.command == "apps":
            return _handle_apps(arguments)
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
