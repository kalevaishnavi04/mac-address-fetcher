# MAC Address Fetcher

**Company:** Micro Integrated Semiconductor Systems Pvt. Ltd.
**Website launched:** https://www.3dbharat.com
**Platform:** Windows 10 / 11 (Python 3.10+ for source)

Flow: **Open app → Fetch MAC Address → MAC shown → Launch → 3dbharat.com opens → MAC is in the `mac_address` cookie.**

## What it does

1. First screen shows **"Fetch MAC Address"** with a centered button.
2. Click it → the MAC address of the connected Wi-Fi router is shown below the button.
   - Wi-Fi: the router/access point **BSSID** from `netsh wlan show interfaces`.
   - Wired LAN fallback: the default gateway's MAC from the ARP table.
   - **No IP address is ever displayed or sent** (the IP is used internally only for the wired ARP lookup).
3. A **Launch** button appears. Click it → `www.3dbharat.com` opens and the cookie `mac_address=AA:BB:CC:DD:EE:FF` is set for the site.

## Install (end user)

1. Run `MACAddressFetcher_Setup.exe`, accept the license, finish the wizard (admin rights needed).
2. The app launches after install, or use the Start Menu / desktop shortcut.
3. Click **Fetch MAC Address**, then **Launch**.

Uninstall from Windows Settings → Apps. The installer writes registry values under
`HKLM\SOFTWARE\Micro Integrated Semiconductor Systems\MAC Address Fetcher`
(the same values are in `registry/MACAddressFetcher.reg`, which you can import manually if needed).

## Build from source

Needs Python 3.10+ and [Inno Setup 6](https://jrsoftware.org/isdl.php).

```bat
build.bat
```

Outputs `dist\MACAddressFetcher.exe` and `installer_output\MACAddressFetcher_Setup.exe`.

Run without building: `pip install -r requirements.txt` then `python src\app.py`.
Run tests: `python -m unittest discover -s tests -v`.

No Windows PC? Push this folder to GitHub — `.github/workflows/build.yml` builds the installer on a Windows runner (Actions tab → artifact).

## How the cookie works

A cookie belongs to the website's domain, so a desktop app cannot write it into a normal browser directly. On **Launch** the app starts Microsoft Edge (Chrome as backup) with its built-in remote-debugging port, connects to it locally (Chrome DevTools Protocol via `websocket-client`), sets the cookie `mac_address` for `.3dbharat.com`, and then opens the website, so the first request already carries the cookie. No driver download is needed. The browser uses its own persistent profile (`%LOCALAPPDATA%\MISS\MACAddressFetcher\browser_profile`), so the cookie survives restarts, and it stays open after the app is closed.

If this fails (e.g. no Edge/Chrome), the site opens in the default browser with `?mac_address=<MAC>` in the URL so the website can set the cookie itself. The app's status line tells which method was used.

### Reading it on the website

```js
const mac = document.cookie.split('; ').find(c => c.startsWith('mac_address='))?.split('=')[1];
```

Server side: read the `mac_address` cookie from the `Cookie` request header.

## Configuration

`config.ini` (next to the exe): `site_url`, `cookie_name`, `cookie_days`.

## Project layout

```
src/            app.py (UI), mac_utils.py (MAC logic), web_launcher.py (cookie + browser), config.py
tests/          unit tests for MAC parsing
installer/      setup.iss (Inno Setup)
registry/       MACAddressFetcher.reg
assets/         make_icon.py -> app.ico
build.bat       one-click build
LICENSE.txt     license (company name included)
config.ini, requirements.txt
```

## Troubleshooting

- *"Could not detect the router MAC address"* – connect to Wi-Fi/LAN first. Wi-Fi location services must be on for `netsh wlan` to return details on some Windows 11 builds (Settings → Privacy → Location).
- Status shows "MAC passed in the page URL" – the cookie method failed; check that Microsoft Edge or Google Chrome is installed and run `python -m pip install websocket-client`. The URL fallback is used automatically.
"# mac-address-fetcher" 
