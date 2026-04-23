import tkinter as tk
from tkinter import messagebox, filedialog
import threading, datetime, webbrowser, sys, os, time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from assets.colours   import COLORS, FONTS
from src.rss          import RSS_FEEDS, fetch_feed
from src.data_manager import DataManager
from src.features     import export_pdf, check_alerts
import src.ui         as ui
from Login_Screen     import load_login
from src.settings_ui  import show_settings

# ── Date helper ───────────────────────────────────────────────────────────────
def _date(raw):
    if not raw: return ""
    for fmt in ("%a, %d %b %Y %H:%M:%S %z", "%a, %d %b %Y %H:%M:%S %Z",
                "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S"):
        try:
            dt = datetime.datetime.strptime(raw.strip(), fmt)
            now = datetime.datetime.now(tz=dt.tzinfo) if dt.tzinfo else datetime.datetime.now()
            d = (now - dt).days; s = (now - dt).seconds
            if d == 0: return f"{s//60}m ago" if s < 3600 else f"{s//3600}h ago"
            return "Yesterday" if d == 1 else f"{d}d ago" if d < 7 else dt.strftime("%d %b %Y")
        except ValueError: continue
    return raw[:20]

# ── Label factory ─────────────────────────────────────────────────────────────
def _lbl(parent, text, font_key, fg_key, **kw):
    return tk.Label(parent, text=text, font=FONTS[font_key],
                    fg=COLORS[fg_key], bg=COLORS["bg_primary"], **kw)


class DailyBugleApp:

    def __init__(self, root):
        self.root = root
        self.root.title("DAILY BUGLE")
        self.root.geometry("1300x860")
        self.root.configure(bg=COLORS["bg_primary"])
        self.data = DataManager()
        self.articles = self.filtered_articles = []
        self.current_category = "all"
        self.search_query = ""
        self.current_view = "home"
        self.selected_article = None
        self.is_loading = False
        ui.build_ui(self)
        self._load_news()
        self._start_clock()

    # ── Clock ─────────────────────────────────────────────────────────────────
    def _start_clock(self):
        self.clock_var.set(datetime.datetime.now().strftime("  %d %b %Y   %H:%M:%S  "))
        self.root.after(1000, self._start_clock)

    # ── Login ─────────────────────────────────────────────────────────────────
    def _show_login(self):
        for w in self.root.winfo_children(): w.destroy()
        load_login(self.root, show_main=self._on_login_success).pack(fill="both", expand=True)

    def _on_login_success(self, user_id):
        self.data.user_id = user_id
        if user_id: self.data.load()
        for w in self.root.winfo_children(): w.destroy()
        ui.build_ui(self)
        self._load_news()
        self._start_clock()

    # ── Navigation ────────────────────────────────────────────────────────────
    def _show_section(self, section):
        self.current_view = section
        for key, btn in self.nav_buttons.items():
            btn.config(bg=COLORS["accent_red"] if key == section else COLORS["bg_dark"],
                       fg=COLORS["text_white"] if key == section else "#CCCCCC")
        actions = {"home": lambda: self._filter_category("all"),
                   "bookmarks": self._show_bookmarks,
                   "settings": lambda: show_settings(self),
                   "games": self._show_games_placeholder}
        actions.get(section, lambda: self._filter_category(section))()

    # ── Category filter ───────────────────────────────────────────────────────
    def _filter_category(self, category):
        self.current_category = category
        for cat, btn in self.cat_buttons.items():
            btn.config(bg=COLORS["category_colors"].get(cat, COLORS["accent_red"]) if cat == category
                       else COLORS["sidebar_bg"],
                       fg=COLORS["text_white"] if cat == category else COLORS["text_secondary"])
        self._apply_filters()

    # ── Event handlers ────────────────────────────────────────────────────────
    def _on_search_change(self, *_):
        self.search_query = self.search_var.get().lower().strip()
        self._apply_filters()

    def _on_lang_filter(self, _=None): self._apply_filters()

    def _on_source_toggle(self):
        self.data.settings["selected_feeds"] = [n for n, v in self.source_vars.items() if v.get()]
        self.data.save()

    def _on_mousewheel(self, event):
        delta = -1 if event.num == 4 else (1 if event.num == 5 else int(-event.delta / 120))
        self.canvas.yview_scroll(delta, "units")

    # ── Filter + render pipeline ──────────────────────────────────────────────
    def _apply_filters(self):
        if self.current_view in ("games", "settings"): return
        result = list(self.articles)

        cat = self.current_category
        if cat and cat != "all":
            lang_map = {"hindi": ["hi"], "arabic/urdu": ["ar", "ur"]}
            if cat in lang_map:
                result = [a for a in result if a.get("lang") in lang_map[cat]]
            else:
                result = [a for a in result if a.get("category", "").lower() == cat]

        langs = {"Hindi": ["hi"], "Arabic/Urdu": ["ar", "ur"], "English": ["en"]}.get(self.lang_var.get())
        if langs: result = [a for a in result if a.get("lang") in langs]

        if self.search_query:
            q = self.search_query
            result = [a for a in result if any(q in a.get(f, "").lower() for f in ("title", "summary", "source"))]

        self.filtered_articles = result
        self._show_articles(result)

    # ── Screen helpers ────────────────────────────────────────────────────────
    def _clear_screen(self):
        for w in self.scroll_frame.winfo_children(): w.destroy()
        self.canvas.yview_moveto(0)

    def _show_articles(self, articles, heading=None):
        self._clear_screen()
        if heading:
            row = tk.Frame(self.scroll_frame, bg=COLORS["bg_primary"])
            row.pack(fill="x", padx=20, pady=(12, 0))
            tk.Frame(row, bg=COLORS["accent_red"], height=3).pack(fill="x")
            _lbl(row, heading, "section", "text_primary", anchor="w").pack(fill="x", pady=4)
        if not articles:
            _lbl(self.scroll_frame, "\n\n  " + ("⏳  Loading news…" if self.is_loading else "📭  No articles found."),
                 "subhead", "text_muted").pack(pady=40, anchor="w", padx=30)
            self.article_count_var.set("0 articles"); return
        self.article_count_var.set(f"{len(articles)} articles")
        if self.current_category == "all" and not self.search_query and self.current_view != "bookmarks":
            self._wsj_layout(articles)
        else:
            for a in articles: self._draw_card(a)

    # ── WSJ layout ────────────────────────────────────────────────────────────
    def _wsj_layout(self, articles):
        self._draw_lead(articles[0])
        if len(articles) > 1:
            row = tk.Frame(self.scroll_frame, bg=COLORS["bg_primary"])
            row.pack(fill="x", padx=16, pady=6)
            tk.Frame(row, bg=COLORS["border_light"], height=1).pack(fill="x", pady=(0, 8))
            col_row = tk.Frame(row, bg=COLORS["bg_primary"])
            col_row.pack(fill="x")
            cols = []
            for i in range(3):
                col = tk.Frame(col_row, bg=COLORS["bg_primary"])
                col.pack(side="left", fill="both", expand=True, padx=(0 if i == 0 else 6, 0))
                if i < 2: tk.Frame(col_row, bg=COLORS["border_light"], width=1).pack(side="left", fill="y", padx=3)
                cols.append(col)
            for i, a in enumerate(articles[1:10]): self._draw_col_card(cols[i % 3], a)
        if len(articles) > 10:
            _lbl(self.scroll_frame, "MORE NEWS", "tag", "text_muted", anchor="w").pack(fill="x", padx=20, pady=(8, 0))
            for a in articles[10:]: self._draw_card(a)

    # ── Shared clickable headline ─────────────────────────────────────────────
    def _headline(self, parent, text, font_key, wrap, article):
        hl = tk.Label(parent, text=text, font=FONTS[font_key], fg=COLORS["text_primary"],
                      bg=COLORS["bg_primary"], wraplength=wrap, justify="left", anchor="w", cursor="hand2")
        hl.pack(fill="x")
        hl.bind("<Button-1>", lambda _: self._open_article(article))
        hl.bind("<Enter>",    lambda _: hl.config(fg=COLORS["accent_red"]))
        hl.bind("<Leave>",    lambda _: hl.config(fg=COLORS["text_primary"]))

    # ── Card renderers ────────────────────────────────────────────────────────
    def _draw_lead(self, a):
        colour = COLORS["category_colors"].get(a.get("category", ""), COLORS["accent_red"])
        f = tk.Frame(self.scroll_frame, bg=COLORS["bg_primary"])
        f.pack(fill="x", padx=16, pady=(10, 4))
        tk.Label(f, text=f"  {a.get('category','NEWS').upper()}  ", font=FONTS["tag"],
                 bg=colour, fg=COLORS["text_white"]).pack(anchor="w", pady=(0, 4))
        self._headline(f, a.get("title", ""), "subhead", 700, a)
        if a.get("summary"):
            _lbl(f, a["summary"][:300] + "…", "body", "text_secondary",
                 wraplength=700, justify="left", anchor="w").pack(fill="x", pady=4)
        _lbl(f, f"{a.get('source','?')}  •  {_date(a.get('pub_date',''))}", "byline", "text_muted", anchor="w").pack(fill="x")
        tk.Frame(self.scroll_frame, bg=COLORS["border_light"], height=1).pack(fill="x", padx=16, pady=4)

    def _draw_col_card(self, parent, a):
        colour = COLORS["category_colors"].get(a.get("category", ""), COLORS["accent_red"])
        f = tk.Frame(parent, bg=COLORS["bg_primary"], pady=6)
        f.pack(fill="x")
        tk.Label(f, text=a.get("source", "")[:18].upper(), font=FONTS["tag"],
                 fg=colour, bg=COLORS["bg_primary"]).pack(anchor="w")
        self._headline(f, a.get("title", ""), "headline", 175, a)
        _lbl(f, _date(a.get("pub_date", "")), "byline", "text_muted", anchor="w").pack(fill="x")
        tk.Frame(parent, bg=COLORS["border_light"], height=1).pack(fill="x", pady=4)

    def _draw_card(self, a):
        colour = COLORS["category_colors"].get(a.get("category", ""), COLORS["accent_red"])
        f = tk.Frame(self.scroll_frame, bg=COLORS["bg_primary"])
        f.pack(fill="x", padx=16, pady=2)
        inner = tk.Frame(f, bg=COLORS["bg_primary"])
        inner.pack(fill="x", padx=4, pady=4)
        tk.Frame(inner, bg=colour, width=3).pack(side="left", fill="y", padx=(0, 8))
        c = tk.Frame(inner, bg=COLORS["bg_primary"])
        c.pack(side="left", fill="both", expand=True)
        top = tk.Frame(c, bg=COLORS["bg_primary"])
        top.pack(fill="x")
        tk.Label(top, text=a.get("source", "")[:20].upper(), font=FONTS["tag"],
                 fg=colour, bg=COLORS["bg_primary"]).pack(side="left")
        if a.get("bookmarked"):
            tk.Label(top, text="★", font=FONTS["body"], fg=COLORS["accent_gold"],
                     bg=COLORS["bg_primary"]).pack(side="right")
        self._headline(c, a.get("title", ""), "subhead", 590, a)
        if a.get("summary"):
            _lbl(c, a["summary"][:180] + "…", "body", "text_secondary",
                 wraplength=590, justify="left", anchor="w").pack(fill="x")
        _lbl(c, _date(a.get("pub_date", "")), "byline", "text_muted", anchor="w").pack(fill="x")
        tk.Frame(self.scroll_frame, bg=COLORS["border_light"], height=1).pack(fill="x", padx=20)

    # ── Article detail panel ──────────────────────────────────────────────────
    def _open_article(self, article):
        self.selected_article = article
        t = self.detail_text
        t.config(state="normal")
        t.delete("1.0", "end")
        for tag, font, fg in [("src","tag","accent_red"), ("hl","subhead","text_primary"),
                               ("dt","byline","text_muted"), ("body","body","text_secondary")]:
            t.tag_config(tag, font=FONTS[font], foreground=COLORS[fg])
        if article.get("bookmarked"):
            t.tag_config("bm", font=FONTS["tag"], foreground=COLORS["accent_gold"])
            t.insert("end", "★ BOOKMARKED\n", "bm")
        t.insert("end", article.get("source", "").upper() + "\n", "src")
        t.insert("end", article.get("title", "No Title") + "\n\n", "hl")
        t.insert("end", _date(article.get("pub_date", "")) + "\n\n", "dt")
        t.insert("end", article.get("summary", "No summary.") + "\n\n", "body")
        t.insert("end", "🔗 Click Open URL to read more.", "dt")
        t.config(state="disabled")

    def _bookmark_selected(self):
        if not self.selected_article:
            messagebox.showinfo("Bookmark", "Click an article first."); return
        saved = self.data.toggle_bookmark(self.selected_article)
        self.status_var.set("  ★ Bookmarked!" if saved else "  Bookmark removed.")
        self._open_article(self.selected_article)

    def _open_url_selected(self):
        if self.selected_article:
            url = self.selected_article.get("link", "")
            if url: webbrowser.open(url)

    def _show_bookmarks(self):
        self._show_articles(self.data.bookmarks, heading="★  BOOKMARKED ARTICLES")

    # ── Games placeholder ─────────────────────────────────────────────────────
    def _show_games_placeholder(self):
        self._clear_screen()
        f = tk.Frame(self.scroll_frame, bg=COLORS["bg_primary"], padx=30, pady=30)
        f.pack(fill="both", expand=True)
        tk.Frame(f, bg=COLORS["accent_red"], height=3).pack(fill="x")
        _lbl(f, "🎮  GAME ROOM", "section", "text_primary").pack(anchor="w", pady=(6, 2))
        _lbl(f, "Games are coming soon — each game will be in its own file inside games/",
             "byline", "text_muted").pack(anchor="w", pady=(0, 20))
        for g in ["🔢  Sudoku", "🔤  Word Search", "🔗  Connections", "✏️  Crossword"]:
            _lbl(f, g, "subhead", "text_secondary").pack(anchor="w", pady=4)

    # ── News fetching ─────────────────────────────────────────────────────────
    def _load_news(self):
        self.is_loading = True
        self.loading_var.set("  ⏳ Loading…")
        self._show_articles([])
        threading.Thread(target=self._fetch, daemon=True).start()

    def _manual_refresh(self):
        if not self.is_loading: self._load_news()

    def _fetch(self):
        enabled = [n for n in (self.data.settings.get("selected_feeds") or RSS_FEEDS) if n in RSS_FEEDS] \
                  or list(RSS_FEEDS.keys())
        buckets = {}
        for i, name in enumerate(enabled):
            self.root.after(0, lambda n=name, idx=i:
                self.loading_var.set(f"  ⏳ {n[:20]}… ({idx+1}/{len(enabled)})"))
            fetched = fetch_feed(RSS_FEEDS[name]["url"], name, RSS_FEEDS[name])
            if fetched: buckets[name] = fetched

        # Round-robin interleave: BBC[0], TOI[0], Reuters[0], BBC[1], TOI[1]...
        all_articles, lists = [], list(buckets.values())
        for i in range(max((len(b) for b in lists), default=0)):
            for b in lists:
                if i < len(b): all_articles.append(b[i])

        self.root.after(0, lambda: self._done_loading(self.data.deduplicate(all_articles)))
        time.sleep(1)

    def _done_loading(self, articles):
        self.articles, self.is_loading = articles, False
        self.loading_var.set("")
        self.status_var.set(f"  ✓ {len(articles)} articles  —  {datetime.datetime.now().strftime('%H:%M')}")
        self.article_count_var.set(f"{len(articles)} articles")
        try:
            self.ticker_var.config(text="   " + "  ◆  ".join(
                a.get("title", "")[:55] for a in articles[:6]) + "   ✦   ")
        except Exception: pass
        check_alerts(articles, self.data.settings)
        self._apply_filters()

    # ── PDF export ────────────────────────────────────────────────────────────
    def _export_pdf(self):
        articles = self.filtered_articles or self.articles
        if not articles:
            messagebox.showinfo("Nothing to export", "No articles loaded yet."); return
        path = filedialog.asksaveasfilename(defaultextension=".pdf",
                   filetypes=[("PDF files", "*.pdf")],
                   initialfile=f"DailyBugle_{datetime.date.today()}.pdf")
        if not path: return
        self.status_var.set("  Generating PDF…")
        def run():
            ok = export_pdf(articles, path)
            if ok:
                self.root.after(0, lambda: self.status_var.set(f"  ✓ Saved: {os.path.basename(path)}"))
                self.root.after(0, lambda: messagebox.showinfo("Done", f"PDF saved!\n{path}"))
            else:
                self.root.after(0, lambda: messagebox.showerror("Error", "PDF failed. Run:  pip install reportlab"))
        threading.Thread(target=run, daemon=True).start()

    # ── About popup ───────────────────────────────────────────────────────────
    def show_about(self):
        win = tk.Toplevel(self.root)
        win.title("About"); win.geometry("360x260"); win.resizable(False, False)
        win.configure(bg=COLORS["bg_primary"])
        tk.Frame(win, bg=COLORS["accent_red"], height=4).pack(fill="x")
        _lbl(win, "DAILY BUGLE", "masthead", "text_primary").pack(pady=12)
        _lbl(win, "RSS News Reader  •  v2.0\nBookmarks  •  PDF Export  •  Games\n"
             "English  •  Hindi  •  Arabic  •  Urdu", "body", "text_secondary",
             justify="center").pack(pady=8)
        ui.make_button(win, "Close", win.destroy, accent=True).pack(pady=12)