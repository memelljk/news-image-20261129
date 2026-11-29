# THE WORLD IN ONE DAY — Sunday 29 November 2026

A one-image broadsheet summing up the world's news of **Sunday
29 November 2026**, for the make.fun competition
[`news-image-20261129`](https://make.fun/bounty/news-image-20261129).

## The poster

- Masthead with the date in giant type, sub-headline of the three big
  stories, and a stats strip: **35 stories · 10 countries · 3 heroes ·
  10 panels · 22 in index · 38.7M Spanish voters**.
- **3 heroes**, each with its own flat-vector illustration, a
  CONFIRMED / REPORTED tag, a named source and a 2–3 sentence dek:
  Spain votes; Netanyahu offers his rival the premiership; Delhi
  redraws the map.
- **10 illustrated panels**, each with its own scene, headline, dek
  and named source.
- **22-story numbered index**, a **world map with 10 numbered pins**,
  a **UTC timeline** of the day as reported, and a printed
  **DATE CHECK** box naming 15 items left out because they happened on
  another day.
- Every story carries a verification tag (CONFIRMED = officially
  confirmed, REPORTED = reported by a named source) and a named source.

## Date rule

A story counts for 29 November if it happened on 29 November in its
local time zone, or was first reported in the 29 November news cycle
(morning editions / overnight wires dated 29 November). Anything whose
event and first report are both dated 28 November or earlier is
excluded and named in the poster's DATE CHECK box — see NOTES.md for
the full audit.

## How it is built

`main.py` (Python 3.13, standard library only) imports
`draw_poster.py`, which renders the poster from a hand-written 5×7
bitmap font and flat vector scenes and encodes a deterministic PNG
(fixed compression, no timestamps). Two runs write byte-identical
files.

Run locally:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

The image is 1024×1024 and under 1 MiB.

## License

MIT — see LICENSE.
