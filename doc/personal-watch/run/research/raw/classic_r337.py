#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""classic_r337.py — B 轨 r337 三证核验：Sparks of AGI / Hyena / Griffin"""
import json, os, re, sys, time, urllib.parse, urllib.request, urllib.error

UA = "research-watch/1.0 (mailto:foamliu@yeah.net)"
ARXIV = "http://export.arxiv.org/api/query?%s"
OPENALEX = "https://api.openalex.org/works/https://doi.org/"


def get(url, timeout=40, tries=4, proxy=True):
    last = None
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({})) if not proxy else urllib.request.build_opener()
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with opener.open(req, timeout=timeout) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = e
            if e.code not in (429, 500, 502, 503, 504):
                raise
            time.sleep(15 * (i + 1))
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(8 * (i + 1))
    raise last


def arxiv(ids):
    url = ARXIV % urllib.parse.urlencode({"id_list": ",".join(ids), "max_results": len(ids)})
    st, body = get(url)
    out = {}
    for entry in re.findall(r"<entry>(.*?)</entry>", body, re.S):
        def one(tag):
            m = re.search(r"<%s[^>]*>(.*?)</%s>" % (tag, tag), entry, re.S)
            return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
        aid = re.search(r"<id>https?://arxiv.org/abs/([^<]+)</id>", entry)
        out[aid.group(1) if aid else "?"] = {
            "title": one("title"), "published": one("published"), "updated": one("updated"),
            "authors": re.findall(r"<name>([^<]+)</name>", entry)[:8],
            "summary": one("summary"), "comment": one("arxiv:comment"),
            "primary": (re.search(r'<arxiv:primary_category[^>]*term="([^"]+)"', entry) or [None, ""])[1],
        }
    return {"status": st, "entries": out, "bytes": len(body),
            "content_type": "application/atom+xml" if "<feed" in body[:400] else "?"}


def openalex(doi):
    st, body = get(OPENALEX + doi, proxy=False)
    d = json.loads(body)
    inv = d.get("abstract_inverted_index") or {}
    words = []
    for w, poss in inv.items():
        for p in poss:
            words.append((p, w))
    abstract = " ".join(w for _, w in sorted(words))
    return {"status": st, "title": d.get("title"), "year": d.get("publication_year"),
            "cited_by_count": d.get("cited_by_count"), "type": d.get("type"),
            "doi": d.get("doi"),
            "venue": ((d.get("primary_location") or {}).get("source") or {}).get("display_name"),
            "abstract": abstract[:400],
            "authors": [a["author"]["display_name"] for a in d.get("authorships", [])][:8]}


def main():
    ids = ["2303.12712", "2302.10866", "2402.19427"]
    res = {"queried_at": time.strftime("%Y-%m-%d %H:%M:%S"), "items": {}}
    ax = arxiv(ids)
    res["arxiv"] = ax
    for aid in ids:
        time.sleep(3.2)
        try:
            oa = openalex("10.48550/arxiv." + aid)
        except Exception as e:  # noqa: BLE001
            oa = {"error": repr(e)}
        res["items"][aid] = {"openalex": oa}
    json.dump(res, sys.stdout, ensure_ascii=False, indent=1)
    with open("research/raw/classic_r337.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
