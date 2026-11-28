"""Application configuration (config.ini next to the .exe, with safe defaults)."""
from __future__ import annotations

import configparser
import os
import sys

APP_NAME = "MAC Address Fetcher"
DEFAULT_COMPANY = "Micro Integrated Semiconductor Systems Pvt. Ltd."
REG_KEY = r"SOFTWARE\Micro Integrated Semiconductor Systems\MAC Address Fetcher"

_DEFAULTS = {
    "site_url": "https://www.3dbharat.com",
    "cookie_name": "mac_address",
    "cookie_days": "365",
}


def app_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def _load() -> configparser.ConfigParser:
    cp = configparser.ConfigParser()
    cp.read_dict({"app": _DEFAULTS})
    for candidate in (
        os.path.join(app_dir(), "config.ini"),
        os.path.join(os.path.dirname(app_dir()), "config.ini"),
    ):
        if os.path.isfile(candidate):
            cp.read(candidate, encoding="utf-8")
            break
    return cp


_cfg = _load()

SITE_URL: str = _cfg.get("app", "site_url").rstrip("/")
COOKIE_NAME: str = _cfg.get("app", "cookie_name")
COOKIE_DAYS: int = _cfg.getint("app", "cookie_days")


def company_name() -> str:
    """Company name written by the installer / .reg file, else the default."""
    if sys.platform == "win32":
        try:
            import winreg

            for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
                try:
                    with winreg.OpenKey(
                        winreg.HKEY_LOCAL_MACHINE, REG_KEY, 0, winreg.KEY_READ | view
                    ) as key:
                        value, _ = winreg.QueryValueEx(key, "Company")
                        if value:
                            return str(value)
                except OSError:
                    continue
        except ImportError:
            pass
    return DEFAULT_COMPANY
