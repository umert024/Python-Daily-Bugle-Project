import tkinter as tk
from tkinter import ttk
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import Login_Screen
from assets.colours import COLORS, FONTS
from src.rss import RSS_FEEDS, CATEGORIES

def build_marquee(parent, text, speed=80):
    container = tk.Frame(parent, bg=COLORS["bg_dark"])
    container.pack(fill="x", expand=True)
    label = tk.Label(container, text="    " + text + "    ✦    ", font=("Segoe UI", 11, "bold"), bg=COLORS["bg_dark"], fg=COLORS["accent_gold"], anchor="w")
    label.pack(fill="x", padx=5)
    def animate():
        current = label.cget("text")
        label.config(text=current[1:] + current[0])
        container.after(speed, animate)
    animate()
    return label

def build_ui(app):
    build_ticker(app)
    build_masthead(app)
    build_navbar(app)
    build_main_layout(app)
    build_statusbar(app)

def build_ticker(app):
    bar = tk.Frame(app.root, bg=COLORS["bg_dark"], height=32)
    bar.pack(fill="x", side="top")
    bar.pack_propagate(False)
    left_frame = tk.Frame(bar, bg=COLORS["bg_dark"])
    left_frame.pack(side="left", padx=5)
    tk.Label(left_frame, text="  BREAKING  ", bg=COLORS["accent_red"], fg=COLORS["text_white"], font=("Segoe UI", 10, "bold")).pack(pady=3)
    
    right_frame = tk.Frame(bar, bg=COLORS["bg_dark"])
    right_frame.pack(side="right", padx=5)
    
    # Replaced make_button for Login
    tk.Button(right_frame, text="Login / Sign Up", command=app._show_login, 
              bg=COLORS["accent_red"], fg=COLORS["text_white"], font=FONTS["byline"], 
              relief="flat", cursor="hand2", padx=8, pady=3, 
              activebackground=COLORS["accent_gold"], activeforeground=COLORS["text_white"]).pack(side="right", padx=5)
    
    app.clock_var = tk.StringVar()
    tk.Label(right_frame, textvariable=app.clock_var, bg=COLORS["bg_dark"], fg=COLORS["text_muted"], font=("Segoe UI", 9)).pack(side="right", padx=5)
    
    center_frame = tk.Frame(bar, bg=COLORS["bg_dark"])
    center_frame.pack(fill="both", expand=True)
    app.ticker_var = build_marquee(center_frame, "Loading latest news...", speed=80)

def build_masthead(app):
    mast = tk.Frame(app.root, bg=COLORS["bg_primary"], pady=8, padx=20)
    mast.pack(fill="x")
    centre = tk.Frame(mast, bg=COLORS["bg_primary"])
    centre.pack(side="left", expand=True)
    title_row = tk.Frame(centre, bg=COLORS["bg_primary"])
    title_row.pack()
    tk.Label(title_row, text="𝄞", font=("Georgia", 28), fg=COLORS["accent_red"], bg=COLORS["bg_primary"]).pack(side="left", padx=4)
    tk.Label(title_row, text="DAILY  BUGLE", font=FONTS["masthead"], fg=COLORS["text_primary"], bg=COLORS["bg_primary"]).pack(side="left")
    tk.Label(title_row, text="𝄞", font=("Georgia", 28), fg=COLORS["accent_red"], bg=COLORS["bg_primary"]).pack(side="left", padx=4)
    tk.Label(centre, text="The Voice of the City  —  Est. 1947", font=FONTS["caption"], fg=COLORS["text_muted"], bg=COLORS["bg_primary"]).pack()
    
    right = tk.Frame(mast, bg=COLORS["bg_primary"])
    right.pack(side="right")
    search_border = tk.Frame(right, bg=COLORS["border_light"], padx=1, pady=1)
    search_border.pack(pady=4)
    search_inner = tk.Frame(search_border, bg=COLORS["bg_secondary"])
    search_inner.pack()
    tk.Label(search_inner, text="🔍", font=FONTS["body"], bg=COLORS["bg_secondary"]).pack(side="left", padx=4)
    app.search_var = tk.StringVar()
    app.search_var.trace("w", app._on_search_change)
    tk.Entry(search_inner, textvariable=app.search_var, width=22, font=FONTS["body"], bd=0, bg=COLORS["bg_secondary"], fg=COLORS["text_primary"]).pack(side="left", pady=4, padx=(0, 4))
    
    btn_row = tk.Frame(right, bg=COLORS["bg_primary"])
    btn_row.pack()
    
    # Replaced make_button calls
    tk.Button(btn_row, text="⟳ Refresh", command=app._manual_refresh, 
              bg=COLORS["accent_red"], fg=COLORS["text_white"], font=FONTS["byline"], 
              relief="flat", cursor="hand2", padx=8, pady=3, 
              activebackground=COLORS["accent_gold"], activeforeground=COLORS["text_white"]).pack(side="left", padx=2)
    
    tk.Button(btn_row, text="📰 Export PDF", command=app._export_pdf, 
              bg=COLORS["tag_bg"], fg=COLORS["text_primary"], font=FONTS["byline"], 
              relief="flat", cursor="hand2", padx=8, pady=3, 
              activebackground=COLORS["accent_gold"], activeforeground=COLORS["text_white"]).pack(side="left", padx=2)
    
    tk.Button(btn_row, text="★ Bookmarks", command=lambda: app._show_section("bookmarks"), 
              bg=COLORS["tag_bg"], fg=COLORS["text_primary"], font=FONTS["byline"], 
              relief="flat", cursor="hand2", padx=8, pady=3, 
              activebackground=COLORS["accent_gold"], activeforeground=COLORS["text_white"]).pack(side="left", padx=2)

def build_navbar(app):
    nav = tk.Frame(app.root, bg=COLORS["bg_dark"])
    nav.pack(fill="x")
    btn_area = tk.Frame(nav, bg=COLORS["bg_dark"])
    btn_area.pack(side="left", padx=10)
    sections = {"HOME":"home", "INDIA":"india", "WORLD":"world", "BUSINESS":"business", "TECH":"tech", "SPORTS":"sports", "OPINION":"opinion", "GAMES":"games", "BOOKMARKS":"bookmarks", "SETTINGS":"settings"}
    app.nav_buttons = {}
    for label, sec in sections.items():
        btn = tk.Button(btn_area, text=label, font=FONTS["nav"], bg=COLORS["bg_dark"], fg="#CCCCCC", relief="flat", cursor="hand2", padx=12, pady=7, activebackground=COLORS["nav_hover"], activeforeground=COLORS["text_white"], command=lambda s=sec: app._show_section(s))
        btn.pack(side="left")
        app.nav_buttons[sec] = btn
    tk.Label(nav, text="Language:", bg=COLORS["bg_dark"], fg="#888888", font=FONTS["small"]).pack(side="right")
    app.lang_var = tk.StringVar(value="All Languages")
    lang_dropdown = ttk.Combobox(nav, textvariable=app.lang_var, width=16, values=["All Languages", "English", "Hindi", "Arabic/Urdu"], state="readonly", font=FONTS["small"])
    lang_dropdown.pack(side="right", padx=10, pady=5)
    lang_dropdown.bind("<<ComboboxSelected>>", app._on_lang_filter)

def build_main_layout(app):
    container = tk.Frame(app.root, bg=COLORS["bg_secondary"])
    container.pack(fill="both", expand=True)
    app.sidebar = tk.Frame(container, bg=COLORS["sidebar_bg"], width=190, padx=10, pady=10)
    app.sidebar.pack(side="left", fill="y")
    app.sidebar.pack_propagate(False)
    _build_sidebar(app)
    tk.Frame(container, bg=COLORS["border_light"], width=1).pack(side="left", fill="y")
    centre = tk.Frame(container, bg=COLORS["bg_primary"])
    centre.pack(side="left", fill="both", expand=True)
    app.canvas = tk.Canvas(centre, bg=COLORS["bg_primary"], highlightthickness=0)
    scrollbar = ttk.Scrollbar(centre, orient="vertical", command=app.canvas.yview)
    app.scroll_frame = tk.Frame(app.canvas, bg=COLORS["bg_primary"])
    app.scroll_frame.bind("<Configure>", lambda e: app.canvas.configure(scrollregion=app.canvas.bbox("all")))
    app.canvas_window = app.canvas.create_window((0, 0), window=app.scroll_frame, anchor="nw")
    app.canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    app.canvas.pack(side="left", fill="both", expand=True)
    app.canvas.bind("<Configure>", lambda e: app.canvas.itemconfig(app.canvas_window, width=e.width))
    app.canvas.bind_all("<MouseWheel>", app._on_mousewheel)
    app.canvas.bind_all("<Button-4>", app._on_mousewheel)
    app.canvas.bind_all("<Button-5>", app._on_mousewheel)
    tk.Frame(container, bg=COLORS["border_light"], width=1).pack(side="left", fill="y")
    app.right_rail = tk.Frame(container, bg=COLORS["sidebar_bg"], width=220, padx=10, pady=10)
    app.right_rail.pack(side="left", fill="y")
    app.right_rail.pack_propagate(False)
    _build_detail_panel(app)

def _build_sidebar(app):
    tk.Label(app.sidebar, text="SECTIONS", font=FONTS["tag"], bg=COLORS["sidebar_bg"], fg=COLORS["text_muted"], anchor="w").pack(fill="x", pady=(0, 6))
    ttk.Separator(app.sidebar, orient="horizontal").pack(fill="x", pady=2)
    categories = [("🌐 All News","all"),("🇮🇳 India","india"),("🌍 World","world"),("💼 Business","business"),("💻 Tech","tech"),("⚽ Sports","sports"),("🏛️ Politics","politics"),("🔬 Science","science"),("❤️ Health","health"),("✍️ Opinion","opinion"),("🕉️ Hindi","hindi"),("🌙 Arabic/Urdu","arabic/urdu")]
    app.cat_buttons = {}
    for label, cat in categories:
        btn = tk.Button(app.sidebar, text=label, anchor="w", font=FONTS["byline"], relief="flat", bg=COLORS["sidebar_bg"], fg=COLORS["text_secondary"], cursor="hand2", padx=4, pady=3, activebackground=COLORS["highlight"], command=lambda c=cat: app._filter_category(c))
        btn.pack(fill="x", pady=1)
        app.cat_buttons[cat] = btn
    ttk.Separator(app.sidebar, orient="horizontal").pack(fill="x", pady=8)
    tk.Label(app.sidebar, text="SOURCES", font=FONTS["tag"], bg=COLORS["sidebar_bg"], fg=COLORS["text_muted"], anchor="w").pack(fill="x", pady=(0, 4))
    selected = app.data.settings.get("selected_feeds", list(RSS_FEEDS.keys()))
    app.source_vars = {}
    for feed_name in RSS_FEEDS:
        var = tk.BooleanVar(value=(feed_name in selected))
        cb = tk.Checkbutton(app.sidebar, text=feed_name[:22], variable=var, font=FONTS["small"], bg=COLORS["sidebar_bg"], fg=COLORS["text_secondary"], anchor="w", selectcolor=COLORS["sidebar_bg"], activebackground=COLORS["sidebar_bg"], command=app._on_source_toggle)
        cb.pack(anchor="w")
        app.source_vars[feed_name] = var

def _build_detail_panel(app):
    tk.Label(app.right_rail, text="ARTICLE DETAIL", font=FONTS["tag"], bg=COLORS["sidebar_bg"], fg=COLORS["text_muted"], anchor="w").pack(fill="x", pady=(0, 4))
    ttk.Separator(app.right_rail, orient="horizontal").pack(fill="x")
    detail_area = tk.Frame(app.right_rail, bg=COLORS["sidebar_bg"])
    detail_area.pack(fill="both", expand=True, pady=6)
    app.detail_text = tk.Text(detail_area, wrap="word", bd=0, relief="flat", font=FONTS["body"], bg=COLORS["sidebar_bg"], fg=COLORS["text_primary"], state="disabled", cursor="arrow", padx=4, pady=4)
    detail_scroll = ttk.Scrollbar(detail_area, command=app.detail_text.yview)
    app.detail_text.configure(yscrollcommand=detail_scroll.set)
    detail_scroll.pack(side="right", fill="y")
    app.detail_text.pack(fill="both", expand=True)
    
    action_row = tk.Frame(app.right_rail, bg=COLORS["sidebar_bg"])
    action_row.pack(fill="x", pady=4)
    
    # Replaced Bookmark button
    tk.Button(action_row, text="🔖 Bookmark", command=app._bookmark_selected, 
              bg=COLORS["accent_red"], fg=COLORS["text_white"], font=FONTS["byline"], 
              relief="flat", cursor="hand2", padx=8, pady=3, 
              activebackground=COLORS["accent_gold"], activeforeground=COLORS["text_white"]).pack(side="left", padx=2)
    
    # Replaced Open URL button
    tk.Button(action_row, text="🌐 Open URL", command=app._open_url_selected, 
              bg=COLORS["tag_bg"], fg=COLORS["text_primary"], font=FONTS["byline"], 
              relief="flat", cursor="hand2", padx=8, pady=3, 
              activebackground=COLORS["accent_gold"], activeforeground=COLORS["text_white"]).pack(side="left", padx=2)

def build_statusbar(app):
    bar = tk.Frame(app.root, bg=COLORS["bg_dark"], height=22)
    bar.pack(fill="x", side="bottom")
    bar.pack_propagate(False)
    app.status_var = tk.StringVar(value="  Peter Parker is  SPIDRMAN!")
    tk.Label(bar, textvariable=app.status_var, bg=COLORS["bg_dark"], fg="#888888", font=FONTS["small"]).pack(side="left", padx=8)
    app.loading_var = tk.StringVar(value="")
    tk.Label(bar, textvariable=app.loading_var, bg=COLORS["bg_dark"], fg=COLORS["accent_gold"], font=FONTS["small"]).pack(side="right", padx=4)
    app.article_count_var = tk.StringVar(value="0 articles")
    tk.Label(bar, textvariable=app.article_count_var, bg=COLORS["bg_dark"], fg=COLORS["accent_gold"], font=FONTS["small"]).pack(side="right", padx=8)