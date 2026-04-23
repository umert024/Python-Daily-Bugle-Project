# =============================================================================
#  src/features.py
#
#  This file handles two "extra" features that need their own libraries:
#    1. export_pdf()      – exports articles to a newspaper-style PDF
#    2. send_email_alert()– sends an email when a keyword is found
#    3. check_alerts()    – checks articles against the user's keyword list
#
#  LIBRARIES NEEDED:
#    pip install weasyprint  (for PDF)
#    pip install plyer       (for desktop pop-up notifications)
# =============================================================================

import datetime
import os
import smtplib
from email.mime.text      import MIMEText
from email.mime.multipart import MIMEMultipart

# ── WeasyPrint (PDF generation) ───────────────────────────────────────────────
try:
    from weasyprint import HTML
    HAS_WEASYPRINT = True
except ImportError:
    HAS_WEASYPRINT = False

# ── Optional: plyer (desktop notifications) ────────────────────────────────────
try:
    from plyer import notification
    HAS_PLYER = True
except ImportError:
    HAS_PLYER = False

# ── Colour palette ─────────────────────────────────────────────────────────────
try:
    import sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from assets.colours import COLORS
except ImportError:
    COLORS = {
        "accent_red": "#CC0000", "accent_gold": "#B8963E",
        "bg_secondary": "#F8F6F1", "text_primary": "#111111",
        "text_secondary": "#444444", "text_muted": "#888888",
        "border_light": "#D4C9B0",
    }

# ── CSS built from COLORS ──────────────────────────────────────────────────────
_CSS = f"""
@page {{ margin: 2cm 1.5cm; }}
body {{ font-family: Georgia, serif; background: {COLORS['bg_secondary']}; color: {COLORS['text_primary']}; font-size: 11px; }}
header {{ text-align: center; border-bottom: 3px solid {COLORS['accent_red']}; padding-bottom: 8px; margin-bottom: 14px; }}
header h1 {{ font-size: 34px; color: {COLORS['text_primary']}; margin: 0; letter-spacing: 3px; font-style: italic; }}
header p {{ color: {COLORS['text_muted']}; font-size: 9px; margin: 2px 0 0; font-style: italic; }}
.section-title {{ font-size: 13px; font-weight: bold; color: {COLORS['accent_red']}; border-bottom: 1px solid {COLORS['accent_red']}; margin: 14px 0 6px; padding-bottom: 3px; }}
.article {{ border-bottom: 0.5px solid {COLORS['border_light']}; padding: 6px 2px; margin-bottom: 4px; page-break-inside: avoid; }}
.article h2 {{ font-size: 12px; margin: 0 0 2px; color: {COLORS['text_primary']}; }}
.article p {{ font-size: 9px; color: {COLORS['text_secondary']}; margin: 0 0 3px; text-align: justify; }}
.meta {{ font-size: 7px; color: {COLORS['text_muted']}; font-style: italic; }}
footer {{ text-align: center; font-size: 8px; color: {COLORS['text_muted']}; border-top: 1px solid {COLORS['border_light']}; padding-top: 6px; margin-top: 16px; }}
"""


# =============================================================================
#  PDF EXPORT
# =============================================================================

def export_pdf(articles, output_path):
    """
    Save a list of articles to a newspaper-style PDF at output_path.

    Parameters:
        articles    – list of article dicts (the same format fetch_feed returns)
        output_path – full file path to save the PDF, e.g. "C:/news.pdf"

    Returns:
        True  if the PDF was created successfully
        False if weasyprint is not installed or an error occurred
    """
    if not HAS_WEASYPRINT:
        print("[features] weasyprint not installed – cannot export PDF")
        print("           Run: pip install weasyprint")
        return False

    if not articles:
        print("[features] No articles to export.")
        return False

    try:
        now = datetime.datetime.now()

        # Group articles by category
        sections = {}
        for article in articles:
            cat = article.get("category", "top news").upper()
            sections.setdefault(cat, []).append(article)

        # Build HTML
        parts = [
            f"<html><head><meta charset='utf-8'><style>{_CSS}</style></head><body>",
            f"<header><h1>DAILY BUGLE</h1>",
            f"<p>The Voice of the City — Est. 1962 &nbsp;|&nbsp; "
            f"{now.strftime('%A, %B %d, %Y').upper()} &nbsp;|&nbsp; {len(articles)} ARTICLES</p></header>",
        ]

        for cat, arts in sections.items():
            parts.append(f"<div class='section-title'>── {cat} ──</div>")
            for art in arts[:15]:
                title   = _safe(art.get("title",   "No Title"))
                summary = _safe(art.get("summary", ""))
                source  = _safe(art.get("source",  "?"))
                date    = _safe(art.get("pub_date", "")[:25])
                parts.append(
                    f"<div class='article'><h2>{title}</h2>"
                    + f"<span class='meta'>{source}  •  {date}</span>"
                    + (f"<p>{summary[:500]}…</p>" if summary else "")
                    + "</div>"
                )

        parts.append(
            f"<footer>Daily Bugle RSS Export &nbsp;|&nbsp; {len(articles)} articles"
            f" &nbsp;|&nbsp; {now.strftime('%d %B %Y  •  %H:%M')}</footer>"
            "</body></html>"
        )

        HTML(string="".join(parts)).write_pdf(output_path)
        print(f"[features] PDF saved to: {output_path}")
        return True

    except Exception as err:
        print(f"[features] PDF export failed: {err}")
        return False


def _safe(text):
    """Escape characters that would break HTML."""
    return (str(text)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;"))


# =============================================================================
#  EMAIL ALERTS
# =============================================================================

def send_email_alert(article, keyword, settings):
    """
    Send an email notification when a keyword is found in an article headline.

    Parameters:
        article  – the article dict that matched
        keyword  – the keyword that triggered this alert
        settings – the DataManager.settings dict (contains email credentials)

    The email is sent via Gmail using SMTP over SSL (port 465).
    The user must provide a Gmail "App Password" in Settings, NOT their
    normal Gmail password. They can get one at:
      https://myaccount.google.com/apppasswords
    """
    email_from = settings.get("email_from", "")
    email_to   = settings.get("email_to",   "")
    email_pass = settings.get("email_pass", "")

    if not (email_from and email_to and email_pass):
        return

    try:
        msg = MIMEMultipart()
        msg["From"]    = email_from
        msg["To"]      = email_to
        msg["Subject"] = f"Daily Bugle Alert — '{keyword}' in the news"

        body = (
            f"Keyword alert: \"{keyword}\"\n\n"
            f"Headline : {article.get('title', '')}\n"
            f"Source   : {article.get('source', '')}\n"
            f"Date     : {article.get('pub_date', '')}\n\n"
            f"{article.get('summary', '')}\n\n"
            f"Read more: {article.get('link', '')}"
        )
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=8) as server:
            server.login(email_from, email_pass)
            server.send_message(msg)

        print(f"[features] Email alert sent for keyword '{keyword}'")

    except smtplib.SMTPAuthenticationError:
        print("[features] Email failed: wrong address or App Password")
    except Exception as err:
        print(f"[features] Email failed: {err}")


# =============================================================================
#  KEYWORD CHECKER
# =============================================================================

def check_alerts(articles, settings):
    """
    Check a list of articles against the user's keyword list.
    For each match:
      - Show a desktop notification (if plyer is installed)
      - Send an email (if email settings are configured)

    Parameters:
        articles – list of article dicts
        settings – DataManager.settings dict
    """
    keywords = settings.get("alert_keywords", [])
    email_on = settings.get("email_alerts", False)

    if not keywords:
        return

    for article in articles:
        title_lower = article.get("title", "").lower()

        for kw in keywords:
            if kw.lower() in title_lower:
                # ── Desktop notification ─────────────────────────────────────
                if HAS_PLYER:
                    try:
                        notification.notify(
                            title   = f"Daily Bugle — '{kw}' alert",
                            message = article.get("title", "")[:100],
                            timeout = 6,
                        )
                    except Exception:
                        pass

                # ── Email alert ──────────────────────────────────────────────
                if email_on:
                    send_email_alert(article, kw, settings)

                break  # only alert once per article even if multiple keywords match