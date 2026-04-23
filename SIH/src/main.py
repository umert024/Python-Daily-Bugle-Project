# =============================================================================
#  src/main.py  ←  RUN THIS FILE TO START THE APP
#
#  This is the entry point — the first file Python runs.
#  Its only job is to:
#    1. Create the main tkinter window (root)
#    2. Apply window-level styling
#    3. Build the menu bar
#    4. Create the DailyBugleApp and hand it the window
#    5. Start the tkinter event loop (mainloop)
#
#  HOW TO RUN:
#      cd daily_bugle_project
#      python src/main.py
#
#  REQUIREMENTS:
#      pip install feedparser reportlab pillow requests plyer
# =============================================================================

import tkinter as tk
from tkinter import ttk
import sys
import os

# Make sure Python can find our sibling modules when running from any folder.
# sys.path is the list of folders Python searches when you do "import something".
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from assets.colours import COLORS, FONTS
from src.app        import DailyBugleApp
from src.rss        import CATEGORIES


# =============================================================================
#  MAIN FUNCTION
# =============================================================================

def main():
    # ── Create the main window ────────────────────────────────────────────────
    root = tk.Tk()
    root.title("Daily Bugle")

    # Try to improve font rendering on Windows (high-DPI screens)
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass   # not on Windows – that's fine

    # ── Apply ttk (themed widget) styles ─────────────────────────────────────
    '''style = ttk.Style()
    try:
        style.theme_use("clam")   # "clam" gives us the most control over colours
    except Exception:
        pass   # fall back to whatever the OS default is

    style.configure("TScrollbar",
                    background   = COLORS["border_light"],
                    troughcolor  = COLORS["bg_secondary"],
                    arrowcolor   = COLORS["text_secondary"])

    style.configure("TCombobox",
                    fieldbackground = COLORS["bg_dark"],
                    background      = COLORS["bg_dark"],
                    foreground      = COLORS["text_white"],
                    selectbackground= COLORS["accent_red"])'''

    # ── Create the main app object ────────────────────────────────────────────
    # This builds all the UI and starts loading news in the background.
    app = DailyBugleApp(root)

    # ── Build the menu bar ────────────────────────────────────────────────────
    _build_menubar(root, app)

    # ── Start the event loop ─────────────────────────────────────────────────
    # mainloop() blocks here until the window is closed.
    root.mainloop()
#code for menubar - modifid on 26/03
def _build_menubar(root, app):
    menubar = tk.Menu(
        root,
        bg=COLORS["bg_dark"],
        fg=COLORS["text_white"],
        activebackground=COLORS["nav_hover"],
        activeforeground=COLORS["text_white"],
    )

#
    file_menu = tk.Menu(menubar, tearoff=0,
                        bg=COLORS["bg_dark"], fg=COLORS["text_white"],
                        activebackground=COLORS["accent_red"])
    file_menu.add_command(label="⟳  Refresh News",  command=app._manual_refresh)
    file_menu.add_command(label="📰  Export PDF",    command=app._export_pdf)
    file_menu.add_separator()
    file_menu.add_command(label="Exit",              command=root.quit)
    menubar.add_cascade(label="File", menu=file_menu)

    # ── View menu (jump to a category) ────────────────────────────────────────
    view_menu = tk.Menu(menubar, tearoff=0,
                        bg=COLORS["bg_dark"], fg=COLORS["text_white"],
                        activebackground=COLORS["accent_red"])
    for cat in CATEGORIES[:8]:
        # We need `cat=cat` in the lambda default argument to capture the loop variable
        view_menu.add_command(
            label=cat.title(),
            command=lambda c=cat: app._filter_category(c),
        )
    menubar.add_cascade(label="View", menu=view_menu)

#games menu
    games_menu = tk.Menu(menubar, tearoff=0,
                         bg=COLORS["bg_dark"], fg=COLORS["text_white"],
                         activebackground=COLORS["accent_red"])
    '''games_menu.add_command(label="🔢  Sudoku",      command=app._play_sudoku)
    games_menu.add_command(label="🔤  Word Search", command=app._play_wordsearch)
    games_menu.add_command(label="🔗  Connections", command=app._play_connections)
    games_menu.add_command(label="✏️  Crossword",   command=app._play_crossword)'''
    menubar.add_cascade(label="Games", menu=games_menu)

#help menu
    help_menu = tk.Menu(menubar, tearoff=0,
                        bg=COLORS["bg_dark"], fg=COLORS["text_white"],
                        activebackground=COLORS["accent_red"])
    help_menu.add_command(label="About Daily Bugle", command=app.show_about)
    menubar.add_cascade(label="Help", menu=help_menu)

    root.config(menu=menubar)


if __name__ == "__main__":
    main()
