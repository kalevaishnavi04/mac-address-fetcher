"""MAC address discovery for the Wi-Fi router / network the PC is connected to.

Strategy (Windows):
  1. Wi-Fi  : read the BSSID (= MAC address of the connected access point /
              router) from `netsh wlan show interfaces`.
  2. Wired  : if no Wi-Fi is connected, resolve the default gateway's MAC
              from the ARP table.

The IP address is only used internally for the ARP fallback. It is never
returned to the UI and never displayed.
"""
from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass
from typing import Optional

CREATE_NO_WINDOW = 0x08000000  # hide console flashes when frozen with --windowed

_MAC_RE = re.compile(
    r"(?<![0-9A-Fa-f])([0-9A-Fa-f]{2}(?:[:-][0-9A-Fa-f]{2}){5})(?![0-9A-Fa-f])"
)
_BSSID_LINE_RE = re.compile(r"^\s*(?:AP\s+)?BSSID\s*:\s*(.+?)\s*$", re.IGNORECASE)
_IPV4_RE = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}$")


class MacFetchError(Exception):
    """Raised when no router MAC address can be determined."""


@dataclass(frozen=True)
class FetchResult:
    mac: str      # e.g. "AA:BB:CC:DD:EE:FF"
    source: str   # "wifi" or "gateway"


# --------------------------------------------------------------------------
# Pure helpers (unit-tested, no OS access)
# --------------------------------------------------------------------------
def normalize_mac(raw: str) -> Optional[str]:
    """Return 'AA:BB:CC:DD:EE:FF' or None when `raw` is not a usable MAC."""
    digits = re.sub(r"[^0-9A-Fa-f]", "", raw or "")
    if len(digits) != 12:
        return None
    digits = digits.upper()
    if digits in ("000000000000", "FFFFFFFFFFFF"):
        return None
    return ":".join(digits[i : i + 2] for i in range(0, 12, 2))


def parse_wlan_bssid(netsh_output: str) -> Optional[str]:
    """Extract the connected access point's BSSID from `netsh wlan show interfaces`.

    A disconnected adapter prints no BSSID line, so the first valid one found
    belongs to the active connection. 'AP BSSID' (newer Windows 11 builds) is
    supported as well.
    """
    for line in (netsh_output or "").splitlines():
        m = _BSSID_LINE_RE.match(line)
        if not m:
            continue
        found = _MAC_RE.search(m.group(1))
        if found:
            mac = normalize_mac(found.group(1))
            if mac:
                return mac
    return None


def parse_default_gateway(route_print_output: str) -> Optional[str]:
    """Pick the lowest-metric default gateway from `route print -4 0.0.0.0`."""
    best: Optional[tuple[int, str]] = None
    for line in (route_print_output or "").splitlines():
        parts = line.split()
        # Network Destination, Netmask, Gateway, Interface, Metric
        if len(parts) >= 5 and parts[0] == "0.0.0.0" and parts[1] == "0.0.0.0":
            gw = parts[2]
            if not _IPV4_RE.match(gw):  # skips "On-link"
                continue
            try:
                metric = int(parts[4])
            except ValueError:
                metric = 9999
            if best is None or metric < best[0]:
                best = (metric, gw)
    return best[1] if best else None


def parse_arp_mac(arp_output: str, ip: str) -> Optional[str]:
    """Find the MAC listed for `ip` in `arp -a` output."""
    for line in (arp_output or "").splitlines():
        parts = line.split()
        if parts and parts[0] == ip:
            found = _MAC_RE.search(line)
            if found:
                return normalize_mac(found.group(1))
    return None


# --------------------------------------------------------------------------
# OS access
# --------------------------------------------------------------------------
def _run(cmd: list[str], timeout: int = 15) -> str:
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout,
            creationflags=flags,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return proc.stdout or ""


def _wifi_router_mac() -> Optional[str]:
    return parse_wlan_bssid(_run(["netsh", "wlan", "show", "interfaces"]))


def _gateway_mac() -> Optional[str]:
    gw = parse_default_gateway(_run(["route", "print", "-4", "0.0.0.0"]))
    if not gw:
        return None
    mac = parse_arp_mac(_run(["arp", "-a"]), gw)
    if mac:
        return mac
    _run(["ping", "-n", "1", "-w", "1000", gw], timeout=5)  # populate ARP cache
    return parse_arp_mac(_run(["arp", "-a"]), gw)


def fetch_router_mac() -> FetchResult:
    """Return the MAC address of the router/network the PC is connected to."""
    if sys.platform != "win32":
        raise MacFetchError("This application supports Windows only.")

    mac = _wifi_router_mac()
    if mac:
        return FetchResult(mac, "wifi")

    mac = _gateway_mac()
    if mac:
        return FetchResult(mac, "gateway")

    raise MacFetchError(
        "Could not detect the router MAC address.\n"
        "Please connect to a Wi-Fi network (or LAN) and try again."
    )
