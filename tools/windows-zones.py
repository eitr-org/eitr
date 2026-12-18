#!/usr/bin/env python3
"""Regenerate the offline IANA → Windows time zone map from Unicode CLDR."""
import hashlib
import json
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET

SOURCE = "https://raw.githubusercontent.com/unicode-org/cldr/release-48/common/"
OUTPUT = Path(__file__).resolve().parents[1] / "distro/lib/eitr_windows/windows-zones.json"


def fetch(path, checksum):
    with urllib.request.urlopen(SOURCE + path, timeout=30) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != checksum:
        raise ValueError(f"CLDR checksum mismatch for {path}")
    return ET.fromstring(data)


def main():
    windows = fetch("supplemental/windowsZones.xml",
                    "9cf3db6a31fb382fee21b70be6feba1e82766b0fcd06e6261fb7936a73e537ff")
    aliases = fetch("bcp47/timezone.xml",
                    "54ce7d9f1d385101e24356df7d48ae62cf2acc4421378da60a4007d2488c1aad")
    zones = {}
    for entry in windows.iter("mapZone"):
        for name in entry.attrib["type"].split():
            zones[name] = entry.attrib["other"]

    # CLDR keeps some older names in windowsZones (e.g. Asia/Calcutta for Asia/Kolkata).
    for entry in aliases.findall(".//key[@name='tz']/type[@alias]"):
        names = entry.attrib["alias"].split()
        if names[0] in zones:
            for name in names[1:]:
                zones.setdefault(name, zones[names[0]])

    OUTPUT.write_text(json.dumps(zones, sort_keys=True, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
