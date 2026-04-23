# =============================================================================
#  src/data_manager.py
#
#  This file handles everything to do with SAVING and LOADING data:
#    - User bookmarks (articles the user has saved)
#    - App settings  (refresh rate, email, keywords, etc.)
#
#  Data is stored in a single JSON file on the user's computer so that
#  bookmarks and settings survive even after the app is closed.
# =============================================================================

import os
import json
import hashlib   # used to create a unique ID for each article
from db import save_bookmark, delete_bookmark, get_bookmarks, load_settings, save_settings
# ── Where is the save file? ───────────────────────────────────────────────────
# os.path.expanduser("~") gives the user's home directory.
# e.g. on Windows: C:\Users\YourName\.daily_bugle_data.json
#      on Mac/Linux: /home/yourname/.daily_bugle_data.json
DATA_FILE = os.path.join(os.path.expanduser("~"), ".daily_bugle_data.json")
# We also need this list so DataManager knows the feed names for default settings.
# It is imported from rss.py – but to avoid a circular import we just define the
# default as an empty list and fill it lazily the first time it is needed.


class DataManager:
    """
    Manages saving and loading of bookmarks and user settings.

    Usage:
        dm = DataManager()          # automatically loads any saved data
        dm.bookmarks                # list of saved articles
        dm.settings                 # dict of user preferences
        dm.save()                   # writes everything back to disk
        dm.toggle_bookmark(article) # add or remove a bookmark
        dm.deduplicate(articles)    # removes duplicate articles from a list
    """

    def __init__(self, user_id=None):
        self.user_id = user_id
        # ── Default settings ──────────────────────────────────────────────
        # These are used the very first time the app runs (no save file yet).
        self.settings = {
            "auto_refresh":     True,   # should the app refresh automatically?
            "refresh_interval": 15,     # how often to refresh, in minutes
            "email_alerts":     False,  # send email when keyword is found?
            "email_from":       "",     # sender Gmail address
            "email_to":         "",     # recipient email address
            "email_pass":       "",     # Gmail app password (not account password)
            "alert_keywords":   [],     # e.g. ["cricket", "budget", "election"]
            "selected_feeds":   [],     # list of feed names the user has turned on
        }

        # ── Bookmarks list ────────────────────────────────────────────────
        # Each bookmark is just the article dict with bookmarked=True.
        self.bookmarks = []

        # Load any previously saved data right away.
        self.load()

    # -------------------------------------------------------------------------
    def save(self):
        if self.user_id:
            save_settings(self.user_id, self.settings)
        # JSON fallback for guest mode
        try:
            data = {"bookmarks": self.bookmarks, "settings": self.settings}
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as err:
            print(f"[DataManager] Could not save data: {err}")
    # -------------------------------------------------------------------------
    def load(self):
        if self.user_id:
            db_settings = load_settings(self.user_id)
            if db_settings:
                self.settings.update(db_settings)
            self.bookmarks = get_bookmarks(self.user_id)
        else:
            # JSON fallback for guest mode
            try:
                if os.path.exists(DATA_FILE):
                    with open(DATA_FILE, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    self.bookmarks = data.get("bookmarks", [])
                    self.settings.update(data.get("settings", {}))
            except Exception as err:
                print(f"[DataManager] Could not load data: {err}")

        # Always applied — DB users and guest users both need this fallback
        if not self.settings.get("selected_feeds"):
            from rss import RSS_FEEDS
            self.settings["selected_feeds"] = list(RSS_FEEDS.keys())

    # -------------------------------------------------------------------------
    def deduplicate(self, articles):
        """
        Remove duplicate articles from a list.

        Two articles are considered duplicates if they have the same 'id'.
        Also marks an article as bookmarked if the user has saved it before.

        Returns a new list with duplicates removed.
        """
        seen_ids = set()   # keeps track of which IDs we've already seen
        unique   = []

        for article in articles:
            # Every article has an 'id' field (an MD5 hash of its URL).
            article_id = article.get("id") or hashlib.md5(
                article.get("title", "").encode()
            ).hexdigest()

            if article_id in seen_ids:
                continue   # skip – we've already added this one

            seen_ids.add(article_id)

            # Check if this article is in the user's bookmarks.
            # If so, mark it so the ★ shows up in the UI.
            for bm in self.bookmarks:
                if bm.get("id") == article_id:
                    article["bookmarked"] = True
                    break

            unique.append(article)

        return unique

    # -------------------------------------------------------------------------
    def toggle_bookmark(self, article):
        article_id = article.get("id", "")
        already_saved = any(b.get("id") == article_id for b in self.bookmarks)

        if already_saved:
            self.bookmarks = [b for b in self.bookmarks if b.get("id") != article_id]
            article["bookmarked"] = False
            if self.user_id:
                delete_bookmark(self.user_id, article_id)
        else:
            self.bookmarks.append(dict(article, bookmarked=True))
            article["bookmarked"] = True
            if self.user_id:
                save_bookmark(self.user_id, article)

        self.save()
        return article["bookmarked"]
    
def _on_login_success(self, user_id):
    """Called after successful login — reload data for this user from DB."""
    self.data.user_id = user_id
    self.data.load()
    self.status_var.set(f"  ✓ Logged in (user #{user_id})")