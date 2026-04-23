import tkinter as tk
from tkinter import messagebox
from assets.colours import COLORS, FONTS
import ui

def show_settings(app):
    app._clear_screen(); s = app.data.settings
    f = tk.Frame(app.scroll_frame, bg=COLORS["bg_primary"], padx=30, pady=20); f.pack(fill="both", expand=True)
    tk.Frame(f, bg=COLORS["accent_red"], height=3).pack(fill="x")
    tk.Label(f, text="⚙  SETTINGS", font=FONTS["section"], bg=COLORS["bg_primary"], anchor="w").pack(fill="x", pady=(6, 2))
    tk.Frame(f, bg=COLORS["border_light"], height=1).pack(fill="x", pady=4)

    # -- Auto-Refresh --
    rf = tk.LabelFrame(f, text="Auto-Refresh", font=FONTS["nav"], bg=COLORS["bg_primary"], padx=10, pady=8); rf.pack(fill="x", pady=8)
    ar_v = tk.BooleanVar(value=s.get("auto_refresh", True))
    tk.Checkbutton(rf, text="Enable auto-refresh", variable=ar_v, font=FONTS["body"], bg=COLORS["bg_primary"], command=lambda: app._save_setting("auto_refresh", ar_v.get())).pack(anchor="w")
    ri_r = tk.Frame(rf, bg=COLORS["bg_primary"]); ri_r.pack(fill="x", pady=4)
    tk.Label(ri_r, text="Refresh interval (min):", font=FONTS["body"], bg=COLORS["bg_primary"]).pack(side="left")
    ri_v = tk.IntVar(value=s.get("refresh_interval", 15))
    tk.Spinbox(ri_r, from_=1, to=60, textvariable=ri_v, width=5, command=lambda: app._save_setting("refresh_interval", ri_v.get())).pack(side="left", padx=8)

    # -- Email Alerts --
    ef = tk.LabelFrame(f, text="Email Alerts", font=FONTS["nav"], bg=COLORS["bg_primary"], padx=10, pady=8); ef.pack(fill="x", pady=8)
    ea_v = tk.BooleanVar(value=s.get("email_alerts", False))
    tk.Checkbutton(ef, text="Enable email alerts", variable=ea_v, font=FONTS["body"], bg=COLORS["bg_primary"], command=lambda: app._save_setting("email_alerts", ea_v.get())).pack(anchor="w")
    app._email_vars = {}
    for l, k in [("Gmail:", "email_from"), ("App Pass:", "email_pass"), ("To:", "email_to")]:
        r = tk.Frame(ef, bg=COLORS["bg_primary"]); r.pack(fill="x", pady=3)
        tk.Label(r, text=l, font=FONTS["body"], bg=COLORS["bg_primary"], width=12, anchor="w").pack(side="left")
        v = tk.StringVar(value=s.get(k, "")); app._email_vars[k] = v
        tk.Entry(r, textvariable=v, width=35, show="*" if "pass" in k else None, bg=COLORS["bg_secondary"]).pack(side="left")

    # -- Keywords --
    kf = tk.LabelFrame(f, text="Keyword Alerts", font=FONTS["nav"], bg=COLORS["bg_primary"], padx=10, pady=8); kf.pack(fill="x", pady=8)
    kw_v = tk.StringVar(value=", ".join(s.get("alert_keywords", [])))
    tk.Entry(kf, textvariable=kw_v, font=FONTS["body"], bg=COLORS["bg_secondary"]).pack(fill="x", pady=4)

    def _save():
        for k in ["email_from", "email_pass", "email_to"]: app._save_setting(k, app._email_vars[k].get())
        app._save_setting("refresh_interval", ri_v.get())
        app._save_setting("alert_keywords", [k.strip() for k in kw_v.get().split(",") if k.strip()])
        messagebox.showinfo("Saved", "Settings updated!")

    ui.make_button(f, "💾  Save Settings", _save, accent=True).pack(pady=12)