#!/usr/bin/env python3
"""Competitor research helper: what is getting views on YouTube right now?

Uses the official YouTube Data API v3 when a key is configured for www.googleapis.com
(the environment's network secret injects it as the X-Goog-Api-Key header), and falls back
to reading YouTube's public search-results page otherwise.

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
# search-page filter codes: sort by views + upload date
SP = {("views", "today"): "CAMSAggC", ("views", "week"): "CAMSAggD", ("views", "month"): "CAMSAggE",
      ("views", "year"): "CAMSAggF", ("views", "any"): "CAM%3D",
      ("relevance", "today"): "EgIIAg%3D%3D", ("relevance", "week"): "EgIIAw%3D%3D",
      ("relevance", "month"): "EgIIBA%3D%3D", ("relevance", "year"): "EgIIBQ%3D%3D", ("relevance", "any"): ""}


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


# ------------------------------------------------------------------ search page fallback
def _views(text):
    if not text:
        return None
    t = text.replace(",", "")
    m = re.search(r"([\d.]+)\s*(万|億)?", t)
    if not m:
        return None
    v = float(m.group(1))
    return int(v * {"万": 1e4, "億": 1e8}.get(m.group(2), 1))


def _age_days(text):
    """'3 日前' / '2 週間前' / '1 か月前' / '1 年前' -> days (None if unknown)."""
    m = re.search(r"(\d+)\s*(秒|分|時間|日|週間|か月|ヶ月|年)", text or "")
    if not m:
        return None
    k = {"秒": 0, "分": 0, "時間": 0, "日": 1, "週間": 7, "か月": 30, "ヶ月": 30, "年": 365}[m.group(2)]
    return int(m.group(1)) * k


def page_search(q, period, sort, n):
    # YouTube's own filters return very few items for page scrapes, so merge the filtered and the
    # plain result pages and filter by upload age ourselves.
    res, seen = [], set()
    for sp in (SP.get((sort, period), ""), ""):
        for r in _page_once(q, sp):
            if r["url"] not in seen:
                seen.add(r["url"])
                res.append(r)
    limit = {"today": 1, "week": 7, "month": 31, "year": 366}.get(period)
    if limit:
        res = [r for r in res if _age_days(r["published"]) is None or _age_days(r["published"]) <= limit]
    return sorted(res, key=lambda r: -(r["views"] or 0))[:n]


def _page_once(q, sp):
    url = "https://www.youtube.com/results?" + urllib.parse.urlencode(dict(search_query=q, hl="ja", gl="JP"))
    if sp:
        url += "&sp=" + sp
    html = get(url)
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html)
    if not m:
        return []
    data = json.loads(m.group(1))
    found = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("videoRenderer", "shortsLockupViewModel"):
                    found.append((k, v))
                walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(data)
    out = []
    for k, v in found:
        if k == "videoRenderer":
            length = v.get("lengthText", {}).get("simpleText", "")
            parts = [int(p) for p in length.split(":") if p.isdigit()]
            secs = sum(p * 60 ** i for i, p in enumerate(reversed(parts))) if parts else None
            out.append(dict(title="".join(r["text"] for r in v["title"]["runs"]),
                            channel=v.get("ownerText", {}).get("runs", [{}])[0].get("text", ""),
                            views=_views(v.get("viewCountText", {}).get("simpleText")),
                            published=v.get("publishedTimeText", {}).get("simpleText", ""),
                            seconds=secs, short=bool(secs and secs <= 180),
                            url=f"https://www.youtube.com/watch?v={v['videoId']}"))
        else:  # Shorts shelf item
            title = v.get("overlayMetadata", {}).get("primaryText", {}).get("content", "")
            views = v.get("overlayMetadata", {}).get("secondaryText", {}).get("content", "")
            vid = v.get("onTap", {}).get("innertubeCommand", {}).get("reelWatchEndpoint", {}).get("videoId", "")
            out.append(dict(title=title, channel="", views=_views(views), published="", seconds=None, short=True,
                            url=f"https://www.youtube.com/shorts/{vid}"))
    return out


def search(q, period="week", sort="views", n=20):
    try:
        res = api_search(q, period, sort, n)
        return res, "api"
    except Exception as e:  # no key configured (403) or quota exceeded -> public page
        print(f"  (API unavailable: {e}; using the public search page)", file=sys.stderr)
        return page_search(q, period, sort, n), "page"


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
