# Essential Jazz Albums

A browsable cover wall of essential jazz albums, in chronological order (by recording year). Open `index.html` in a browser (works straight from disk, no server needed).

- **100 albums** from Jazzwise's *100 Jazz Albums That Shook the World* — their original rank is kept as `rank` and shown on hover ("Jazzwise #N").
- **22 supplementary essentials** missing from that list (hard bop, West Coast, swing era, spiritual jazz, fusion, contemporary).

Hover a cover for its details; click for a lightbox with a **Listen on Apple Music** link (← / → to navigate, Esc to close).

## Layout

```
index.html              the page
data/albums.js          album data (single source of truth), chronological
covers/NNN_Artist_-_Album.jpg|png   NNN = chronological position
scripts/fetch_covers.py download missing covers from Wikipedia infoboxes
scripts/sort_albums.py  sort chronologically and renumber covers to match
scripts/fetch_links.py  look up Apple Music links ("apple" field) via the iTunes Search API
scripts/make_collage.py build assets/collage_top20.jpg from Jazzwise #1-20 (needs Pillow)
assets/                 site icon (icon.svg + PNG fallbacks) and generated images
```

## Adding an album

1. Append an entry to `data/albums.js` (any `n`; it gets renumbered):
   ```js
   {"n": 0, "artist": "…", "album": "…", "label": "…", "year": "…",
    "img": "covers/000_Artist_-_Album.jpg", "list": "added", "wiki": "Wikipedia article title"}
   ```
2. `python3 scripts/fetch_covers.py` — downloads covers that don't exist yet. Check the result; if
   Wikipedia's image is low-res or not square, the Cover Art Archive (MusicBrainz) usually has a better scan.
3. `python3 scripts/sort_albums.py` — puts it in chronological place and renames cover files.
4. `python3 scripts/fetch_links.py` — adds the Apple Music link. **Review its output**: it matches by
   title similarity, so same-titled albums by other artists can slip through (fix those by hand).

Six albums have no Apple Music link because they aren't in its catalog: Django Reinhardt's *Rétrospective*,
Dizzy Gillespie's *Shaw 'Nuff*, *Lester Young/Buddy Rich Trio*, Brötzmann's *Machine Gun*,
John Surman's *Tales of the Algonquin* and Naked City's *Naked City*.

## Added essentials

| Year | Artist | Album | Label |
|---|---|---|---|
| 1938 | Benny Goodman | The Famous 1938 Carnegie Hall Jazz Concert | Columbia |
| 1953–1954 | Chet Baker | Chet Baker Sings | Pacific Jazz |
| 1955 | Erroll Garner | Concert by the Sea | Columbia |
| 1956 | Ella Fitzgerald & Louis Armstrong | Ella and Louis | Verve |
| 1957 | Art Pepper | Art Pepper Meets the Rhythm Section | Contemporary |
| 1957 | John Coltrane | Blue Train | Blue Note |
| 1958 | Sonny Clark | Cool Struttin’ | Blue Note |
| 1959 | Bill Evans Trio | Portrait in Jazz | Riverside |
| 1960 | Hank Mobley | Soul Station | Blue Note |
| 1960 | Max Roach | We Insist! Max Roach's Freedom Now Suite | Candid |
| 1962 | Dexter Gordon | Go | Blue Note |
| 1963 | Grant Green | Idle Moments | Blue Note |
| 1963 | Joe Henderson | Page One | Blue Note |
| 1963 | Lee Morgan | The Sidewinder | Blue Note |
| 1965 | Larry Young | Unity | Blue Note |
| 1966 | Miles Davis Quintet | Miles Smiles | Columbia |
| 1967 | McCoy Tyner | The Real McCoy | Blue Note |
| 1970 | Alice Coltrane | Journey in Satchidananda | Impulse! |
| 1970 | Freddie Hubbard | Red Clay | CTI |
| 1972 | Dave Holland Quartet | Conference of the Birds | ECM |
| 1975 | Jaco Pastorius | Jaco Pastorius | Epic |
| 2015 | Kamasi Washington | The Epic | Brainfeeder |

Cover art © the respective labels and artists.
