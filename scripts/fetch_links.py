"""Find each album on Apple Music (via the public iTunes Search API) and store the link.

Usage:  python3 scripts/fetch_links.py            # only albums without an "apple" link
        python3 scripts/fetch_links.py --all      # re-check everything
Prints each match with a similarity score so doubtful ones can be reviewed;
matches below the threshold are reported and left empty.
The API allows ~20 requests/minute, so this takes a few minutes.
"""
import difflib, json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "albums.js")
UA = {"User-Agent": "jazz-essentials-link-fetcher/1.0"}
FIELDS = ["n", "artist", "album", "label", "year", "img", "list", "rank", "wiki", "apple"]
THRESHOLD = 0.6


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\((?:remaster|deluxe|expanded|live|mono|stereo|bonus)[^)]*\)|\[[^\]]*\]", "", s)
    s = s.replace("&", "and")
    return re.sub(r"[^a-z0-9 ]", " ", re.sub(r"^the ", "", s)).split()


def sim(a, b):
    return difflib.SequenceMatcher(None, " ".join(norm(a)), " ".join(norm(b))).ratio()


def search(term):
    url = "https://itunes.apple.com/search?" + urllib.parse.urlencode(
        {"term": term, "entity": "album", "media": "music", "limit": 25, "country": "us"})
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)["results"]
        except urllib.error.HTTPError as e:
            if e.code not in (403, 429) or i == 4:
                raise
            time.sleep(30 * (i + 1))


def best(a):
    main_artist = re.split(r"/| & |,| and | Trio| Quartet| Quintet| Octet| Orchestra| \(", a["artist"])[0]
    results = search(f"{main_artist} {a['album']}")
    scored = []
    for r in results:
        s_album = sim(a["album"], r.get("collectionName", ""))
        s_artist = max(sim(main_artist, r.get("artistName", "")), sim(a["artist"], r.get("artistName", "")))
        scored.append((0.65 * s_album + 0.35 * s_artist, s_album, s_artist, r))
    scored.sort(key=lambda x: (-x[0], x[3].get("releaseDate", "")))
    return scored[0] if scored else None


def save(albums):
    src = open(DATA, encoding="utf-8").read()
    header = src[: src.index("window.ALBUMS")]
    rows = [json.dumps({k: a[k] for k in FIELDS if k in a}, ensure_ascii=False) for a in albums]
    open(DATA, "w", encoding="utf-8").write(header + "window.ALBUMS = [\n  " + ",\n  ".join(rows) + "\n];\n")


def main():
    src = open(DATA, encoding="utf-8").read()
    albums = json.loads(src[src.index("["): src.rindex("]") + 1])
    redo = "--all" in sys.argv
    missed = []
    for a in albums:
        if a.get("apple") and not redo:
            continue
        b = best(a)
        if b and b[0] >= THRESHOLD:
            score, sa, sr, r = b
            a["apple"] = r["collectionViewUrl"].split("?")[0]
            print(f"{score:.2f} {a['n']:>3} {a['artist']} – {a['album']}  =>  {r['artistName']} – {r['collectionName']}")
        else:
            missed.append(a["n"])
            got = f"{b[3]['artistName']} – {b[3]['collectionName']} ({b[0]:.2f})" if b else "nothing"
            print(f"MISS {a['n']:>3} {a['artist']} – {a['album']}  (best: {got})")
        save(albums)
        time.sleep(3.2)
    print(f"done; {len(missed)} without link: {missed}")


if __name__ == "__main__":
    main()
