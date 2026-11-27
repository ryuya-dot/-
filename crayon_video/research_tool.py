#!/usr/bin/env python3
"""Competitor research helper: what is getting views on YouTube right now?

Uses ONLY the official YouTube Data API v3 (free; needs an API key configured for
www.googleapis.com, which the environment's network secret injects as the X-Goog-Api-Key
header). Scraping YouTube or TikTok pages is against their Terms of Service and is not done.

usage:
  python research_tool.py "お金の歴史" "お金 雑学 shorts" --period week --sort views
  python research_tool.py "バブル 解説" --period month --json out.json
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ja,en;q=0.8", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


# ------------------------------------------------------------------ official API
def api_search(q, period, sort, n):
    after = {"today": 1, "week": 7, "month": 30, "year": 365}.get(period)
    params = dict(part="snippet", q=q, type="video", maxResults=min(n, 50), regionCode="JP",
                  relevanceLanguage="ja", order="viewCount" if sort == "views" else "relevance")
    if after:
        params["publishedAfter"] = (datetime.now(timezone.utc) - timedelta(days=after)).strftime("%Y-%m-%dT%H:%M:%SZ")
    s = json.loads(get("https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode(params)))
    ids = [it["id"]["videoId"] for it in s.get("items", [])]
    if not ids:
        return []
    v = json.loads(get("https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode(
        dict(part="snippet,statistics,contentDetails", id=",".join(ids)))))
    out = []
    for it in v.get("items", []):
        st, sn = it.get("statistics", {}), it["snippet"]
        dur = it["contentDetails"]["duration"]
        secs = sum(int(x or 0) * m for x, m in zip(re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", dur).groups(),
                                                    (3600, 60, 1)))
        out.append(dict(title=sn["title"], channel=sn["channelTitle"], views=int(st.get("viewCount", 0)),
                        likes=int(st.get("likeCount", 0)), comments=int(st.get("commentCount", 0)),
                        published=sn["publishedAt"][:10], seconds=secs, short=secs <= 180,
                        url=f"https://www.youtube.com/watch?v={it['id']}"))
    return out


def search(q, period="week", sort="views", n=20):
    """Official API only. YouTube's Terms forbid scraping its pages, so there is no fallback."""
    try:
        return api_search(q, period, sort, n), "api"
    except Exception as e:  # no key configured (403) or daily quota used up
        print(f"  (YouTube Data API unavailable: {e}. Register a free API key, or research with web search "
              f"instead. Do not scrape YouTube pages: it is against YouTube's Terms of Service.)", file=sys.stderr)
        return [], "none"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--period", default="week", choices=["today", "week", "month", "year", "any"])
    ap.add_argument("--sort", default="views", choices=["views", "relevance"])
    ap.add_argument("-n", type=int, default=15)
    ap.add_argument("--json", help="also save all results to this file")
    a = ap.parse_args()
    allres = {}
    for q in a.queries:
        res, src = search(q, a.period, a.sort, a.n)
        allres[q] = res
        print(f"\n## {q}  (period={a.period}, source={src}, {len(res)} results)")
        for r in sorted(res, key=lambda r: -(r["views"] or 0)):
            kind = "Short" if r["short"] else (f"{r['seconds'] // 60}分" if r["seconds"] else "?")
            extra = f" 👍{r['likes']:,} 💬{r['comments']:,}" if "likes" in r else ""
            v = f"{r['views']:,}" if r["views"] is not None else "?"
            print(f"- {v}回 {extra} [{kind}] {r['title']} / {r['channel']} / {r['published']}\n  {r['url']}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(allres, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
