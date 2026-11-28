"""MAC Address Fetcher - main window (Tkinter)."""
from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

import config
import mac_utils
import web_launcher

BG = "#f4f6fb"
CARD = "#ffffff"
ACCENT = "#1f4fd8"
ACCENT_DARK = "#173aa3"
TEXT = "#1b2233"
MUTED = "#6b7385"


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(config.APP_NAME)
        self.configure(bg=BG)
        self.geometry("520x400")
        self.minsize(480, 380)
        self.mac: str | None = None
        self._build_style()
        self._build_ui()
        self._center()

    # ---------------------------------------------------------------- UI
    def _build_style(self) -> None:
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(
            "Primary.TButton",
            font=("Segoe UI", 11, "bold"),
            foreground="white",
            background=ACCENT,
            padding=(24, 10),
            borderwidth=0,
        )
        s.map(
            "Primary.TButton",
            background=[("active", ACCENT_DARK), ("disabled", "#9db0ea")],
        )
        s.configure(
            "Launch.TButton",
            font=("Segoe UI", 11, "bold"),
            foreground="white",
            background="#168a4a",
            padding=(24, 10),
            borderwidth=0,
        )
        s.map(
            "Launch.TButton",
            background=[("active", "#106b39"), ("disabled", "#8cc9a8")],
        )

    def _build_ui(self) -> None:
        tk.Label(
            self, text=config.company_name(), font=("Segoe UI", 9), fg=MUTED, bg=BG
        ).pack(side="bottom", pady=(0, 10))

        card = tk.Frame(self, bg=CARD, highlightbackground="#dde2ee", highlightthickness=1)
        card.pack(expand=True, fill="both", padx=28, pady=(28, 14))

        tk.Label(
            card, text="Fetch MAC Address", font=("Segoe UI", 20, "bold"), fg=TEXT, bg=CARD
        ).pack(pady=(30, 4))
        tk.Label(
            card,
            text="Reads the MAC address of the connected Wi-Fi router",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=CARD,
        ).pack(pady=(0, 22))

        self.fetch_btn = ttk.Button(
            card, text="Fetch MAC Address", style="Primary.TButton", command=self.on_fetch
        )
        self.fetch_btn.pack()

        self.result_var = tk.StringVar(value="")
        self.result_lbl = tk.Label(
            card, textvariable=self.result_var, font=("Consolas", 16, "bold"), fg=TEXT, bg=CARD
        )
        self.result_lbl.pack(pady=(22, 2))

        self.status_var = tk.StringVar(value="")
        self.status_lbl = tk.Label(
            card, textvariable=self.status_var, font=("Segoe UI", 9), fg=MUTED, bg=CARD,
            wraplength=400, justify="center",
        )
        self.status_lbl.pack()

        self.launch_btn = ttk.Button(
            card, text="Launch", style="Launch.TButton", command=self.on_launch
        )
        # Launch button is shown only after a MAC address has been fetched.

    def _center(self) -> None:
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 3
        self.geometry(f"+{x}+{y}")

    # ----------------------------------------------------------- actions
    def on_fetch(self) -> None:
        self.fetch_btn.state(["disabled"])
        self.launch_btn.pack_forget()
        self.result_var.set("")
        self.status_var.set("Fetching...")
        threading.Thread(target=self._fetch_worker, daemon=True).start()

    def _fetch_worker(self) -> None:
        try:
            res = mac_utils.fetch_router_mac()
            self.after(0, self._fetch_ok, res)
        except mac_utils.MacFetchError as exc:
            self.after(0, self._fetch_fail, str(exc))
        except Exception as exc:  # never crash the UI
            self.after(0, self._fetch_fail, f"Unexpected error: {exc}")

    def _fetch_ok(self, res: mac_utils.FetchResult) -> None:
        self.mac = res.mac
        self.result_var.set(res.mac)
        self.result_lbl.configure(fg=TEXT)
        self.status_var.set(
            "Router MAC address (Wi-Fi)" if res.source == "wifi" else "Router MAC address (network)"
        )
        self.fetch_btn.state(["!disabled"])
        self.launch_btn.pack(pady=(18, 0))

    def _fetch_fail(self, message: str) -> None:
        self.mac = None
        self.result_var.set("")
        self.status_var.set("")
        self.fetch_btn.state(["!disabled"])
        messagebox.showerror(config.APP_NAME, message)

    def on_launch(self) -> None:
        if not self.mac:
            return
        self.launch_btn.state(["disabled"])
        self.status_var.set("Opening 3dbharat.com ...")
        threading.Thread(target=self._launch_worker, args=(self.mac,), daemon=True).start()

    def _launch_worker(self, mac: str) -> None:
        method = web_launcher.launch_website(mac)
        self.after(0, self._launch_done, method)

    def _launch_done(self, method: str) -> None:
        self.launch_btn.state(["!disabled"])
        if method == "cookie":
            self.status_var.set(f"Website opened. Cookie '{config.COOKIE_NAME}' saved.")
        else:
            self.status_var.set(
                "Website opened in your default browser (MAC passed in the page URL)."
            )


def main() -> None:
    App().mainloop()


if __name__ == "__main__":
    main()
