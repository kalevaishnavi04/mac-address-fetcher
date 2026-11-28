"""Open www.3dbharat.com and hand the MAC address over in a cookie.

A cookie belongs to the website's domain, so a desktop program cannot write it
into an ordinary browser by itself. This module starts Microsoft Edge (Google
Chrome as backup) with its built-in remote-debugging port, connects to it over
a local WebSocket (Chrome DevTools Protocol), sets the cookie for the
3dbharat.com domain and then navigates to the site, so the very first request
already carries the cookie.

No driver download and no internet access other than the website itself is
needed. The browser runs with its own persistent profile folder, so the cookie
survives restarts, and it stays open after this app is closed.

If anything fails (no Edge/Chrome, blocked port, ...), the site is opened in the
default browser with the MAC in the URL (?mac_address=...) so the website can
still pick it up and set the cookie itself.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import webbrowser
from typing import Optional
from urllib.parse import quote, urlparse
from urllib.request import urlopen

import config

PROFILE_DIR = os.path.join(
    os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
    "MISS",
    "MACAddressFetcher",
    "browser_profile",
)
_PORT_FILE = os.path.join(PROFILE_DIR, "debug_port.txt")

# DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP: browser survives when the app exits
_DETACHED = 0x00000008 | 0x00000200 if sys.platform == "win32" else 0


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def cookie_domain(site_url: str) -> str:
    """'https://www.3dbharat.com' -> '.3dbharat.com' (valid for www and apex)."""
    host = urlparse(site_url).hostname or ""
    if "." in host and any(c.isalpha() for c in host):
        return "." + (host[4:] if host.startswith("www.") else host)
    return host  # localhost / IP address: host-only cookie


def find_browser() -> Optional[str]:
    override = os.environ.get("MACFETCHER_BROWSER")
    if override and os.path.isfile(override):
        return override
    for name in ("msedge", "chrome", "google-chrome"):
        found = shutil.which(name)
        if found:
            return found
    bases = [os.environ.get(k) for k in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData")]
    for base in filter(None, bases):
        for rel in (
            ("Microsoft", "Edge", "Application", "msedge.exe"),
            ("Google", "Chrome", "Application", "chrome.exe"),
        ):
            path = os.path.join(base, *rel)
            if os.path.isfile(path):
                return path
    return None


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _page_ws_url(port: int, timeout: float) -> Optional[str]:
    """Wait until the browser answers on `port`; return a page's WebSocket URL."""
    end = time.time() + timeout
    while True:
        try:
            with urlopen(f"http://127.0.0.1:{port}/json", timeout=2) as resp:
                for target in json.load(resp):
                    if target.get("type") == "page" and target.get("webSocketDebuggerUrl"):
                        return target["webSocketDebuggerUrl"]
        except Exception:
            pass
        if time.time() >= end:
            return None
        time.sleep(0.4)


def _cdp(ws, msg_id: int, method: str, params: dict) -> dict:
    ws.send(json.dumps({"id": msg_id, "method": method, "params": params}))
    while True:
        msg = json.loads(ws.recv())
        if msg.get("id") == msg_id:
            if "error" in msg:
                raise RuntimeError(f"{method}: {msg['error']}")
            return msg.get("result", {})


def _read_saved_port() -> Optional[int]:
    try:
        with open(_PORT_FILE, encoding="utf-8") as fh:
            return int(fh.read().strip())
    except (OSError, ValueError):
        return None


# --------------------------------------------------------------------------
# main entry points
# --------------------------------------------------------------------------
def _launch_with_cookie(mac: str) -> None:
    import websocket  # websocket-client

    os.makedirs(PROFILE_DIR, exist_ok=True)

    # Re-use our browser window if it is still open from an earlier Launch click.
    ws_url = None
    saved = _read_saved_port()
    if saved:
        ws_url = _page_ws_url(saved, timeout=1.5)

    if not ws_url:
        exe = find_browser()
        if not exe:
            raise RuntimeError("Microsoft Edge or Google Chrome was not found.")
        port = _free_port()
        args = [
            exe,
            f"--remote-debugging-port={port}",
            "--remote-allow-origins=*",
            f"--user-data-dir={PROFILE_DIR}",
            "--no-first-run",
            "--no-default-browser-check",
            "--start-maximized",
        ]
        args += os.environ.get("MACFETCHER_BROWSER_ARGS", "").split()
        args.append("about:blank")
        subprocess.Popen(
            args,
            creationflags=_DETACHED,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
        )
        ws_url = _page_ws_url(port, timeout=25)
        if not ws_url:
            raise RuntimeError("Browser did not start in time.")
        with open(_PORT_FILE, "w", encoding="utf-8") as fh:
            fh.write(str(port))

    ws = websocket.create_connection(ws_url, timeout=15, suppress_origin=True)
    try:
        _cdp(ws, 1, "Network.enable", {})
        res = _cdp(
            ws,
            2,
            "Network.setCookie",
            {
                "name": config.COOKIE_NAME,
                "value": mac,
                "domain": cookie_domain(config.SITE_URL),
                "path": "/",
                "expires": time.time() + config.COOKIE_DAYS * 86400,
                "sameSite": "Lax",
            },
        )
        if not res.get("success", True):
            raise RuntimeError("Browser refused to store the cookie.")
        _cdp(ws, 3, "Page.navigate", {"url": config.SITE_URL})
    finally:
        ws.close()


def launch_website(mac: str) -> str:
    """Open the website with the MAC address attached. Returns the method used."""
    try:
        _launch_with_cookie(mac)
        return "cookie"
    except Exception:
        webbrowser.open(f"{config.SITE_URL}/?{config.COOKIE_NAME}={quote(mac)}")
        return "url-fallback"
