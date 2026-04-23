import hashlib, re, urllib.request, xml.etree.ElementTree as ET
from html.parser import HTMLParser
try: import feedparser; HAS_FEEDPARSER = True
except ImportError: HAS_FEEDPARSER = False

RSS_FEEDS = {
    "Google News (IN)": {"url": "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en", "category": "top news", "lang": "en"},
    "Times of India": {"url": "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms", "category": "india", "lang": "en"},
    "Indian Express": {"url": "https://indianexpress.com/feed/", "category": "india", "lang": "en"},
    "The Hindu": {"url": "https://www.thehindu.com/rssfeeds/default.rss", "category": "india", "lang": "en"},
    "Business Standard": {"url": "https://www.business-standard.com/rss/home_page_top_stories.rss", "category": "business", "lang": "en"},
    "The Tribune": {"url": "https://www.tribuneindia.com/rss.xml", "category": "india", "lang": "en"},
    "NY Times": {"url": "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml", "category": "world", "lang": "en"},
    "BBC World": {"url": "https://feeds.bbci.co.uk/news/rss.xml", "category": "world", "lang": "en"},
    "Reuters": {"url": "https://feeds.reuters.com/reuters/topNews", "category": "world", "lang": "en"},
    "Al Jazeera English": {"url": "https://www.aljazeera.com/xml/rss/all.xml", "category": "world", "lang": "en"},
    "Dainik Bhaskar (Hindi)": {"url": "https://www.bhaskar.com/rss-feed/1061/", "category": "india", "lang": "hi"},
    "Aaj Tak (Hindi)": {"url": "https://feeds.feedburner.com/ndtvkhabar", "category": "india", "lang": "hi"},
    "Al Arabiya (Arabic)": {"url": "https://www.alarabiya.net/ar/rss.xml", "category": "world", "lang": "ar"},
    "BBC Urdu": {"url": "https://www.bbc.com/urdu/index.xml", "category": "world", "lang": "ur"},
}
CATEGORIES = ["all", "top news", "india", "world", "business", "tech", "sports", "politics", "science", "health", "opinion", "hindi", "arabic/urdu"]

class _HTMLStripper(HTMLParser):
    def __init__(self): super().__init__(); self.reset(); self._parts = []
    def handle_data(self, d): self._parts.append(d)
    def get_text(self): return " ".join(self._parts)

def strip_html(html):
    s = _HTMLStripper()
    try: s.feed(str(html)); return re.sub(r'\s+', ' ', s.get_text()).strip()
    except: return re.sub(r'<[^>]+>', '', str(html)).strip()

def _make_article(t, l, s, d, src, info):
    return {"title": strip_html(t) or "No Title", "link": l, "summary": strip_html(s)[:400], "pub_date": d, "source": src, "category": info.get("category", "top news"), "lang": info.get("lang", "en"), "id": hashlib.md5(l.encode()).hexdigest(), "bookmarked": False, "read": False}

def _parse_rss_stdlib(xb, src, info):
    arts, ns = [], {"atom": "http://www.w3.org/2005/Atom"}
    try:
        root = ET.fromstring(xb); ch = root.find("channel")
        if ch is not None:
            for i in ch.findall("item")[:30]: arts.append(_make_article(i.findtext("title") or "", i.findtext("link") or "", i.findtext("description") or "", i.findtext("pubDate") or "", src, info))
        else:
            for e in root.findall("atom:entry", ns)[:30]:
                lk = e.find("atom:link", ns); href = lk.get("href", "") if lk is not None else ""
                arts.append(_make_article(e.findtext("atom:title", namespaces=ns) or "", href, (e.findtext("atom:summary", namespaces=ns) or e.findtext("atom:content", namespaces=ns) or ""), (e.findtext("atom:published", namespaces=ns) or e.findtext("atom:updated", namespaces=ns) or ""), src, info))
    except Exception as e: print(f"Parse error: {e}")
    return arts

def fetch_feed(url, name, info, timeout=10):
    if HAS_FEEDPARSER:
        try:
            f = feedparser.parse(url, request_headers={"User-Agent": "DailyBugle/2.0"}, referrer="https://google.com")
            return [_make_article(getattr(e, "title", ""), getattr(e, "link", ""), getattr(e, "summary", ""), (getattr(e, "published", None) or getattr(e, "updated", None) or ""), name, info) for e in f.entries[:30]]
        except: return []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "DailyBugle/2.0", "Accept": "application/rss+xml, application/xml, */*"})
        with urllib.request.urlopen(req, timeout=timeout) as r: return _parse_rss_stdlib(r.read(), name, info)
    except: return []