#!/usr/bin/env python3
"""List Arch Linux news posted since this system's last full upgrade.

Arch announces upgrades that need a manual step on its news feed. Exit codes:
0 for no news, 10 when news was printed and 11 when the feed is unavailable.
"""
import eitr_bootstrap
from eitr_i18n import tr
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from http.client import HTTPException
from pathlib import Path
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ElementTree

FEED = "https://archlinux.org/feeds/news/"
PACMAN_LOG = Path("/var/log/pacman.log")
LOG_ENTRY = re.compile(r"^\[([^\]]+)\] \[(PACMAN|ALPM)\] (.*)$")
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")
LIMIT = 5
MAX_BYTES = 512 * 1024


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, url):
        return None


def open_http(request, *, timeout):
    return urllib.request.build_opener(NoRedirect()).open(request, timeout=timeout)


def clean(text):
    return CONTROL.sub("", text).strip()


def safe_link(link):
    cleaned = clean(link)
    if not cleaned.startswith("https://") or any(character.isspace() for character in cleaned):
        return ""
    try:
        parsed = urllib.parse.urlsplit(cleaned)
    except ValueError:
        return ""
    return cleaned if parsed.scheme == "https" and parsed.hostname else ""


def last_upgrade(log=PACMAN_LOG):
    """Return the last completed full-upgrade transaction in pacman's log."""
    completed = None
    full_upgrade = False
    try:
        with log.open(errors="replace") as stream:
            for line in stream:
                match = LOG_ENTRY.match(line)
                if not match:
                    continue
                timestamp, component, message = match.groups()
                if component == "PACMAN":
                    if message.startswith("Running "):
                        full_upgrade = False
                    elif message == "starting full system upgrade":
                        full_upgrade = True
                elif full_upgrade and message == "transaction completed":
                    full_upgrade = False
                    try:
                        completed = datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%S%z")
                    except ValueError:
                        pass
    except OSError:
        pass
    return completed


def news_since(feed_xml, since):
    """(date, title, link) of feed items published after ``since``, newest first."""
    items = []
    for item in ElementTree.fromstring(feed_xml).iter("item"):
        try:
            published = parsedate_to_datetime(item.findtext("pubDate", ""))
        except (TypeError, ValueError):
            continue
        if published.tzinfo is None:
            published = published.replace(tzinfo=timezone.utc)
        if published > since:
            items.append((published, clean(item.findtext("title", "")), safe_link(item.findtext("link", ""))))
    return sorted(items, reverse=True)


def fetch(url=FEED, timeout=8, opener=None):
    request = urllib.request.Request(url, headers={"User-Agent": "Eitr System Update"})
    with (opener or open_http)(request, timeout=timeout) as response:
        payload = response.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise ValueError("Arch news feed exceeds size limit")
    return payload


def main():
    since = last_upgrade() or datetime.min.replace(tzinfo=timezone.utc)
    try:
        news = news_since(fetch(), since)
    except (OSError, HTTPException, ElementTree.ParseError, ValueError):
        print(tr("Could not check Arch Linux news."), file=sys.stderr)
        return 11
    if not news:
        return 0
    print(tr('Arch posted news since your last update:'))
    for published, title, link in news[:LIMIT]:
        title, link = clean(title), safe_link(link)
        print(f"  • {title} ({link})" if link else f"  • {title}")
    return 10


if __name__ == "__main__":
    sys.exit(main())
