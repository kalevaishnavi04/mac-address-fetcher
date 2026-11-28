# MAC Address Fetcher

A simple Windows desktop app built with **Python**. It reads the **MAC address of the Wi-Fi router** your PC is connected to, shows it on screen, and on one click opens **www.3dbharat.com** with that MAC address saved in a **browser cookie**.

| | |
|---|---|
| **Company** | Micro Integrated Semiconductor Systems Pvt. Ltd. |
| **Website opened** | https://www.3dbharat.com |
| **Cookie name** | `mac_address` |
| **Platform** | Windows 10 / 11 |
| **Language** | Python 3.10+ (tested on 3.11) |
| **Author** | Vaishnavi Kale |

---

## 1. How it works

```
Open app  ->  Fetch MAC Address  ->  MAC shown  ->  Launch  ->  3dbharat.com opens  ->  MAC is in the cookie
```

1. The first screen shows the title **"Fetch MAC Address"** and a button in the center.
2. Click **Fetch MAC Address**. The router MAC address appears below the button, for example `A4:2B:B0:C3:D1:E7`.
3. A **Launch** button appears. Click it.
4. The website opens, and the cookie `mac_address=A4:2B:B0:C3:D1:E7` is set for `3dbharat.com`.
5. The website can read that cookie.

The app shows a short status line under the MAC address, so you always know what happened.

### What is the "router MAC address"?
Every router has a unique hardware ID called a MAC address. For Wi-Fi it is called the **BSSID**. This app reads that ID. It does **not** read or show the IP address.

---

## 2. Quick start (run from source)

You need **Python 3.10+** and **Microsoft Edge or Google Chrome**.

```bat
cd MACAddressFetcher
python -m pip install -r requirements.txt
python src\app.py
```

Then click **Fetch MAC Address** and **Launch**.

---

## 3. Install with the installer

1. Run `installer_output\MACAddressFetcher_Setup.exe`.
2. Accept the license, then click **Next** and **Install**.
3. Click **Finish**. The app starts (or use the Start Menu / desktop shortcut).
4. Click **Fetch MAC Address**, then **Launch**.

To uninstall: Windows **Settings -> Apps -> MAC Address Fetcher -> Uninstall**.

**Windows security note:** the `.exe` files are not code-signed. Windows SmartScreen may show "Unknown publisher" (click **More info -> Run anyway**). On PCs with Smart App Control or a Device Guard policy, unsigned programs can be blocked. In that case, run the app from source (section 2).

---

## 4. Build the `.exe` and installer yourself

Needs Python 3.10+ and [Inno Setup](https://jrsoftware.org/isdl.php) (version 6 or newer).

```bat
cd MACAddressFetcher
build.bat
```

`build.bat` does 4 things:

| Step | What happens |
|---|---|
| 1 | Installs the Python packages from `requirements.txt` |
| 2 | Creates the app icon (`assets\app.ico`) |
| 3 | Builds `dist\MACAddressFetcher.exe` with PyInstaller |
| 4 | Builds `installer_output\MACAddressFetcher_Setup.exe` with Inno Setup |

No Windows PC with Inno Setup? Push the project to GitHub. The workflow in `.github/workflows/build.yml` builds the installer on a Windows machine (Actions tab -> download the artifact).

---

## 5. How the MAC address is found

| Case | Method |
|---|---|
| Connected to Wi-Fi | Reads the **BSSID** from `netsh wlan show interfaces` |
| Wired LAN (no Wi-Fi) | Finds the default gateway, then reads its MAC from the ARP table (`arp -a`) |

Details:
- The IP address is used **only inside the code** for the wired lookup. It is never shown or saved.
- Invalid values (`00:00:00:00:00:00`, `FF:FF:FF:FF:FF:FF`) are ignored.
- The MAC is always shown in the same format: `AA:BB:CC:DD:EE:FF`.

---

## 6. How the cookie is saved

A cookie belongs to the website's domain, so a desktop app cannot write it into a normal browser directly. This app does it like this:

1. Starts **Microsoft Edge** (or **Chrome**) with its built-in debugging port.
2. Connects to it locally (Chrome DevTools Protocol, using the `websocket-client` package).
3. Sets the cookie `mac_address` for the domain `.3dbharat.com`.
4. Opens `https://www.3dbharat.com`, so the very first request already carries the cookie.

Good to know:
- No driver download and no extra internet access are needed.
- The browser uses its own profile folder: `%LOCALAPPDATA%\MISS\MACAddressFetcher\browser_profile`. The cookie stays after a restart.
- The browser stays open after you close the app.
- The cookie lasts 365 days (change it in `config.ini`).

**Fallback:** if Edge/Chrome cannot be started, the site opens in your default browser with `?mac_address=<MAC>` in the URL, so the website can set the cookie itself. The status line in the app tells you which method was used.

### Reading the cookie on the website

JavaScript:

```js
const mac = document.cookie
  .split('; ')
  .find(c => c.startsWith('mac_address='))
  ?.split('=')[1];
console.log(mac); // A4:2B:B0:C3:D1:E7
```

Server side: read the `mac_address` value from the `Cookie` request header.

---

## 7. Installed files and registry

The installer puts these files in `C:\Program Files\MAC Address Fetcher`:

| File | Purpose |
|---|---|
| `MACAddressFetcher.exe` | The application |
| `config.ini` | Settings (website, cookie name, cookie days) |
| `LICENSE.txt` | License with the company name |
| `README.md` | This file |
| `MACAddressFetcher.reg` | Registry entries (also applied automatically by the installer) |

The registry key is:

```
HKEY_LOCAL_MACHINE\SOFTWARE\Micro Integrated Semiconductor Systems\MAC Address Fetcher
```

It stores `Company`, `ProductName`, `Version`, `InstallPath`, `ConfigFile`, `LicenseFile`, `Website` and `CookieName`. The app reads `Company` from there and shows it at the bottom of the window.

To restore the entries by hand: double-click `registry\MACAddressFetcher.reg` (administrator rights needed).

---

## 8. Configuration

Edit `config.ini` (next to the `.exe`):

```ini
[app]
site_url    = https://www.3dbharat.com
cookie_name = mac_address
cookie_days = 365
```

---

## 9. Project structure

```
MACAddressFetcher/
├── src/
│   ├── app.py            Window and buttons (Tkinter)
│   ├── mac_utils.py      Finds the router MAC address
│   ├── web_launcher.py   Opens the website and sets the cookie
│   └── config.py         Reads config.ini and the registry
├── tests/
│   └── test_mac_utils.py Unit tests for the MAC logic
├── installer/
│   └── setup.iss         Inno Setup script (installer)
├── registry/
│   └── MACAddressFetcher.reg
├── assets/
│   └── make_icon.py      Creates app.ico
├── .github/workflows/
│   └── build.yml         Builds the installer on GitHub
├── build.bat             One-click build
├── config.ini            Settings
├── requirements.txt      Python packages
├── LICENSE.txt           License (company name included)
└── README.md
```

Run the tests:

```bat
python -m unittest discover -s tests -v
```

---

## 10. Troubleshooting

| Problem | What to do |
|---|---|
| "Could not detect the router MAC address" | Connect to Wi-Fi or LAN and try again. On some Windows 11 PCs, turn on Location (Settings -> Privacy & security -> Location) so `netsh wlan` can show Wi-Fi details. |
| Status says "MAC passed in the page URL" | The cookie method failed. Check that Edge or Chrome is installed, then run `python -m pip install websocket-client`. |
| `python` is not recognized | Use `py src\app.py`, or install Python and tick "Add Python to PATH". |
| `build.bat`: Inno Setup not found | Install Inno Setup from https://jrsoftware.org/isdl.php and run `build.bat` again. |
| Installer "blocked by Device Guard / Smart App Control" | The `.exe` is unsigned. Run from source (section 2) or use a PC without that policy. |

---

## 11. License

See `LICENSE.txt`. Copyright (c) 2026 Micro Integrated Semiconductor Systems Pvt. Ltd.