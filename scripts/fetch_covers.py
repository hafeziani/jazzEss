"""Download missing album covers from the album's English Wikipedia infobox.

Usage:  python3 scripts/fetch_covers.py
Reads data/albums.js; for every entry with a "wiki" title whose cover file
does not exist yet, fetches the infobox image and saves it to the "img" path.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://en.wikipedia.org/w/api.php"
UA = {"User-Agent": "jazz-essentials-cover-fetcher/1.0"}


def load_albums():
    src = open(os.path.join(ROOT, "data", "albums.js"), encoding="utf-8").read()
    return json.loads(src[src.index("["): src.rindex("]") + 1])


def get(url, tries=6):
    """GET with exponential backoff on HTTP 429 (Wikimedia rate limiting)."""
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 0) or 5 * 2 ** i)


def api(**params):
    params.update(format="json", formatversion=2)
    return json.loads(get(API + "?" + urllib.parse.urlencode(params)))


def cover_file(title):
    page = api(action="query", prop="revisions", rvprop="content", rvslots="main",
               titles=title, redirects=1)["query"]["pages"][0]
    if "revisions" not in page:
        raise ValueError("page not found")
    text = page["revisions"][0]["slots"]["main"]["content"]
    # Guard against redirects/disambiguation landing on a non-album page.
    if not re.search(r"\{\{\s*Infobox album", text, re.I):
        raise ValueError(f"'{page['title']}' is not an album article")
    m = re.search(r"\|\s*cover\s*=\s*(?:\[\[)?(?:File:|Image:)?([^|\]\n]+\.(?:jpe?g|png|gif|webp))",
                  text, re.I)
    return m and m.group(1).strip()


def file_url(name):
    page = api(action="query", prop="imageinfo", iiprop="url", iiurlwidth=600,
               titles="File:" + name)["query"]["pages"][0]
    info = page["imageinfo"][0]
    return info.get("thumburl") or info["url"]


def main():
    failed = []
    for a in load_albums():
        dest = os.path.join(ROOT, a["img"])
        if os.path.exists(dest) or not a.get("wiki"):
            continue
        try:
            name = cover_file(a["wiki"])
            if not name:
                raise ValueError("no cover in infobox")
            url = file_url(name)
            ext = os.path.splitext(urllib.parse.urlsplit(url).path)[1].lower().replace(".jpeg", ".jpg")
            if not dest.lower().endswith(ext):
                print(f"  note: {a['img']} is actually {ext}", file=sys.stderr)
            data = get(url)
            open(dest, "wb").write(data)
            print(f"ok   {a['n']:>3} {a['img']}")
        except Exception as e:
            failed.append(a["n"])
            print(f"FAIL {a['n']:>3} {a['wiki']}: {e}", file=sys.stderr)
        time.sleep(3)
    if failed:
        sys.exit(f"{len(failed)} failed: {failed}")


if __name__ == "__main__":
    main()
