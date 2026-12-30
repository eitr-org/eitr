"""Publish Hyprland's usable monitor rectangle for X11 RemoteApp clients."""
import ctypes as ct
import json
import logging
import os
import subprocess

_warned = False


def monitor_area(monitors):
    if not isinstance(monitors, list):
        raise ValueError("expected a monitor list")
    outputs = [output for output in monitors if isinstance(output, dict)]
    if not outputs:
        raise ValueError("no monitors reported")
    monitor = next((output for output in outputs if output.get("focused")), outputs[0])
    scale = float(monitor.get("scale") or 1)
    if scale <= 0:
        raise ValueError("invalid monitor scale")
    reserved = monitor.get("reserved") or []
    if not isinstance(reserved, list):
        raise ValueError("invalid monitor reservations")
    left, top, right, bottom = (int(value or 0) for value in (reserved + [0] * 4)[:4])
    width = round(int(monitor.get("width") or 0) / scale) - left - right
    height = round(int(monitor.get("height") or 0) / scale) - top - bottom
    if min(width, height) <= 0 or min(left, top, right, bottom) < 0:
        raise ValueError("invalid monitor work area")
    return int(monitor.get("x") or 0) + left, int(monitor.get("y") or 0) + top, width, height


def _publish(area):
    x11 = ct.CDLL("libX11.so.6")
    display_type, xid = ct.c_void_p, ct.c_ulong
    x11.XOpenDisplay.argtypes = [ct.c_char_p]
    x11.XOpenDisplay.restype = display_type
    x11.XDefaultRootWindow.argtypes = [display_type]
    x11.XDefaultRootWindow.restype = xid
    x11.XInternAtom.argtypes = [display_type, ct.c_char_p, ct.c_int]
    x11.XInternAtom.restype = xid
    x11.XChangeProperty.argtypes = [
        display_type, xid, xid, xid, ct.c_int, ct.c_int, ct.POINTER(ct.c_long), ct.c_int,
    ]
    x11.XCloseDisplay.argtypes = [display_type]
    display = x11.XOpenDisplay(None)
    if not display:
        raise OSError("cannot open X display")
    try:
        root = x11.XDefaultRootWindow(display)
        atom = x11.XInternAtom(display, b"_NET_WORKAREA", 0)
        if not atom or not root:
            raise OSError("cannot resolve X root or work-area atom")
        # Xlib takes native longs for format 32. XA_CARDINAL = 6, PropModeReplace = 0.
        if not x11.XChangeProperty(display, root, atom, 6, 32, 0, (ct.c_long * 4)(*area), 4):
            raise OSError("cannot set _NET_WORKAREA")
    finally:
        x11.XCloseDisplay(display)


def sync():
    global _warned
    try:
        if not os.environ.get("DISPLAY"):
            raise OSError("DISPLAY is unset")
        result = subprocess.run(["hyprctl", "monitors", "-j"], timeout=2, check=True,
                                capture_output=True, text=True)
        _publish(monitor_area(json.loads(result.stdout)))
    except (OSError, subprocess.SubprocessError, AttributeError, TypeError, ValueError, OverflowError) as error:
        if not _warned:
            logging.getLogger(__name__).warning("Cannot publish RemoteApp work area: %s", error)
            _warned = True
