"""Sort data/albums.js chronologically and renumber covers to match.

Usage:  python3 scripts/sort_albums.py
Order: first year in "year" (e.g. "1925–1930" -> 1925), then artist, then album.
Rewrites each entry's "n" and renames covers/NNN_*.ext so the prefix matches.
Safe to re-run; run it after adding new entries (and fetching their covers).
"""
import json, os, re, uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "albums.js")
HEADER = (
    "// Album data, in chronological order (see scripts/sort_albums.py).\n"
    "// rank = position in Jazzwise's \"100 Jazz Albums That Shook the World\"; absent for added picks.\n"
    "// apple = Apple Music album link (scripts/fetch_links.py; reviewed by hand).\n"
    "// After adding entries: python3 scripts/fetch_covers.py && python3 scripts/sort_albums.py\n"
)
FIELDS = ["n", "artist", "album", "label", "year", "img", "list", "rank", "wiki", "apple"]


def load():
    src = open(DATA, encoding="utf-8").read()
    return json.loads(src[src.index("["): src.rindex("]") + 1])


def key(a):
    return (int(re.search(r"\d{4}", a["year"]).group()), a["artist"].casefold(), a["album"].casefold())


def main():
    albums = sorted(load(), key=key)
    # Two-phase rename so new names never collide with old ones.
    moves = []
    for n, a in enumerate(albums, 1):
        a["n"] = n
        old = a["img"]
        base = re.sub(r"^\d+_", "", os.path.basename(old))
        new = f"covers/{n:03d}_{base}"
        if new != old:
            tmp = f"covers/.tmp_{uuid.uuid4().hex}"
            os.rename(os.path.join(ROOT, old), os.path.join(ROOT, tmp))
            moves.append((tmp, new))
        a["img"] = new
    for tmp, new in moves:
        os.rename(os.path.join(ROOT, tmp), os.path.join(ROOT, new))
    rows = [json.dumps({k: a[k] for k in FIELDS if k in a}, ensure_ascii=False) for a in albums]
    with open(DATA, "w", encoding="utf-8") as f:
        f.write(HEADER + "window.ALBUMS = [\n  " + ",\n  ".join(rows) + "\n];\n")
    print(f"{len(albums)} albums sorted, {len(moves)} covers renamed")


if __name__ == "__main__":
    main()
