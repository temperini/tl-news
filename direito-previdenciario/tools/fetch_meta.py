#!/usr/bin/env python3
"""Lê uma URL de notícia e imprime JSON com título, descrição, imagem (og:image), data de publicação e fonte.
Uso: python3 tools/fetch_meta.py URL [URL ...]"""
import sys, re, json, html, urllib.request, urllib.parse

def meta(doc, *names):
    for n in names:
        for pat in (r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]*content=["\']([^"\']*)["\']' % re.escape(n),
                    r'<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:property|name)=["\']%s["\']' % re.escape(n)):
            m = re.search(pat, doc, re.I)
            if m and m.group(1).strip():
                return html.unescape(m.group(1).strip())
    return ""

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; TLNewsBot/1.0)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        raw = r.read(1_500_000)
        charset = r.headers.get_content_charset() or "utf-8"
        final = r.geturl()
    doc = raw.decode(charset, "replace")
    title = meta(doc, "og:title", "twitter:title") or (re.search(r"<title[^>]*>(.*?)</title>", doc, re.S | re.I) or [None, ""])[1].strip()
    img = meta(doc, "og:image", "twitter:image")
    if img:
        img = urllib.parse.urljoin(final, img)
    date = meta(doc, "article:published_time", "og:article:published_time", "datePublished", "date", "DC.date.issued")
    if not date:
        m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', doc)
        date = m.group(1) if m else ""
    return {"url": final, "title": html.unescape(title), "description": meta(doc, "og:description", "description"),
            "image": img, "published": date, "source_host": urllib.parse.urlparse(final).netloc}

if __name__ == "__main__":
    out = []
    for u in sys.argv[1:]:
        try: out.append(fetch(u))
        except Exception as e: out.append({"url": u, "error": str(e)})
    print(json.dumps(out, ensure_ascii=False, indent=2))
