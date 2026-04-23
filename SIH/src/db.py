import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "",
    "database": "daily_bugle"
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# ── USER QUERIES ──────────────────────────────────────────────────────────────

def create_user(username, email, password):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, password)
        )
        conn.commit()
        return True
    except Error as e:
        print(f"[db] create_user failed: {e}")
        return False
    finally:
        cursor.close(); conn.close()


def get_user(username, password):
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, username, email FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        return cursor.fetchone()
    except Error as e:
        print(f"[db] get_user failed: {e}")
        return None
    finally:
        cursor.close(); conn.close()


# ── BOOKMARK QUERIES ──────────────────────────────────────────────────────────

def save_bookmark(user_id, article):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT IGNORE INTO articles
               (id, title, summary, link, source, category, lang, pub_date)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (article.get("id"), article.get("title"), article.get("summary"),
             article.get("link"), article.get("source"), article.get("category"),
             article.get("lang"), article.get("pub_date"))
        )
        cursor.execute(
            "INSERT IGNORE INTO bookmarks (user_id, article_id) VALUES (%s, %s)",
            (user_id, article.get("id"))
        )
        conn.commit()
        return True
    except Error as e:
        print(f"[db] save_bookmark failed: {e}")
        return False
    finally:
        cursor.close(); conn.close()


def delete_bookmark(user_id, article_id):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM bookmarks WHERE user_id=%s AND article_id=%s",
            (user_id, article_id)
        )
        conn.commit()
    except Error as e:
        print(f"[db] delete_bookmark failed: {e}")
    finally:
        cursor.close(); conn.close()


def get_bookmarks(user_id):
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT a.* FROM articles a
               JOIN bookmarks b ON a.id = b.article_id
               WHERE b.user_id = %s
               ORDER BY b.saved_at DESC""",
            (user_id,)
        )
        rows = cursor.fetchall()
        for r in rows:
            r["bookmarked"] = True
        return rows
    except Error as e:
        print(f"[db] get_bookmarks failed: {e}")
        return []
    finally:
        cursor.close(); conn.close()


# ── SETTINGS QUERIES ──────────────────────────────────────────────────────────

def load_settings(user_id):
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM settings WHERE user_id = %s", (user_id,))
        row = cursor.fetchone()
        if row:
            row["alert_keywords"] = [k for k in row["alert_keywords"].split(",") if k]
            row["selected_feeds"] = [f for f in row["selected_feeds"].split(",") if f]
        return row
    except Error as e:
        print(f"[db] load_settings failed: {e}")
        return None
    finally:
        cursor.close(); conn.close()


def save_settings(user_id, settings):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO settings
               (user_id, auto_refresh, refresh_interval, email_alerts,
                email_to, alert_keywords, selected_feeds)
               VALUES (%s, %s, %s, %s, %s, %s, %s)
               ON DUPLICATE KEY UPDATE
               auto_refresh=%s, refresh_interval=%s, email_alerts=%s,
               email_to=%s, alert_keywords=%s, selected_feeds=%s""",
            (
                user_id,
                settings.get("auto_refresh", 1),
                settings.get("refresh_interval", 15),
                settings.get("email_alerts", 0),
                settings.get("email_to", ""),
                ",".join(settings.get("alert_keywords", [])),
                ",".join(settings.get("selected_feeds", [])),
                # repeat for ON DUPLICATE KEY UPDATE
                settings.get("auto_refresh", 1),
                settings.get("refresh_interval", 15),
                settings.get("email_alerts", 0),
                settings.get("email_to", ""),
                ",".join(settings.get("alert_keywords", [])),
                ",".join(settings.get("selected_feeds", [])),
            )
        )
        conn.commit()
    except Error as e:
        print(f"[db] save_settings failed: {e}")
    finally:
        cursor.close(); conn.close()