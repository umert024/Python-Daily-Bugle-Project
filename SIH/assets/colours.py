
# -----------------------------------------------------------------------------
#  COLOUR PALETTE  (WSJ-inspired newspaper look)
#  Each entry is a hex colour string like "#RRGGBB"
# -----------------------------------------------------------------------------
COLORS = {
    # ── Backgrounds ──────────────────────────────────────────────────────────
    "bg_primary":   "#FFFFFF",   # pure white  – main article area
    "bg_secondary": "#F8F6F1",   # warm cream  – like old newsprint
    "bg_dark":      "#1A1A1A",   # near-black  – top ticker bar & nav bar
    "sidebar_bg":   "#F0EBE1",   # light beige – left sidebar & right rail

    # ── Accent colours ───────────────────────────────────────────────────────
    "accent_red":  "#CC0000",    # bold red  – logo, active buttons, badges
    "accent_gold": "#B8963E",    # warm gold – secondary highlights, ticker text

    # ── Text colours ─────────────────────────────────────────────────────────
    "text_primary":   "#111111", # almost black – headlines
    "text_secondary": "#444444", # dark grey    – body text / summaries
    "text_muted":     "#888888", # medium grey  – dates, bylines
    "text_white":     "#FFFFFF", # white        – text on dark backgrounds

    # ── Borders & dividers ───────────────────────────────────────────────────
    "border_light": "#D4C9B0",   # warm tan  – thin separator lines
    "border_dark":  "#333333",   # dark grey – strong dividers

    # ── Misc UI ──────────────────────────────────────────────────────────────
    "highlight": "#FFF9E6",      # very light yellow – hover / selection
    "tag_bg":    "#E8E0D0",      # light tan – tag chips / plain buttons
    "nav_hover": "#2C2C2C",      # slightly lighter black – nav hover state

    # ── One colour per news category ─────────────────────────────────────────
    #    Used for the thin left stripe on each article card
    "category_colors": {
        "top news": "#CC0000",   # red
        "india":    "#FF6B35",   # orange-red
        "world":    "#2C5F8A",   # steel blue
        "business": "#2D6A4F",   # forest green
        "tech":     "#6B3FA0",   # purple
        "sports":   "#E07B00",   # amber
        "politics": "#8B0000",   # dark red
        "science":  "#0A6B8A",   # teal
        "health":   "#CC3366",   # pink-red
        "opinion":  "#5C4A1E",   # brown
    },
}

# -----------------------------------------------------------------------------
#  FONT SETTINGS
#  Each entry is a tuple: (font-family, size)  or  (font-family, size, style)
#  e.g. ("Georgia", 14, "bold")
# -----------------------------------------------------------------------------
FONTS = {
    # ── Big display text ─────────────────────────────────────────────────────
    "masthead":   ("Georgia", 36, "bold"),    # "DAILY BUGLE" title
    "section":    ("Georgia", 18, "bold"),    # section headings like "INDIA"

    # ── Article text ─────────────────────────────────────────────────────────
    "headline":   ("Georgia", 14, "bold"),    # article headline in card
    "subhead":    ("Georgia", 12, "bold"),    # slightly smaller headline
    "body":       ("Georgia", 11),            # article summary / body

    # ── Small UI text ────────────────────────────────────────────────────────
    "byline":     ("Helvetica", 9),           # author / source / date line
    "caption":    ("Helvetica", 9, "italic"), # tagline under masthead
    "nav":        ("Helvetica", 10, "bold"),  # nav bar button labels
    "tag":        ("Helvetica", 8, "bold"),   # small badge labels
    "ticker":     ("Courier", 9),             # breaking news ticker text
    "small":      ("Helvetica", 8),           # status bar, clock

    # ── Games text ───────────────────────────────────────────────────────────
    "game_title": ("Georgia", 16, "bold"),    # game section heading
    "game_body":  ("Courier", 13, "bold"),    # sudoku / word-search grid
    "game_label": ("Helvetica", 10),          # game instruction text
}
