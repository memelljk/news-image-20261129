# THE WORLD IN ONE PAGE — Sunday 29 November 2026

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/memelljk/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/memelljk/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

**38 dated stories, sources + verification tags, UTC timeline** — a one-page
broadsheet summing up the world's news of Sunday 29 November 2026.

## The poster

`entry.png` (1024×1024, 233 KB) is a newspaper front page:

- **Masthead + date:** "THE WORLD IN ONE PAGE — SUNDAY 29 NOVEMBER 2026", big and
  unmistakable, so the day it sums up cannot be confused with any other day.
- **DATE CHECK band:** every story is dated Sunday 29 November 2026 — each
  happened that day in local time somewhere on Earth, or was first reported
  that day. No story is from before 13 November 2026.
- **38 stories** across Politics, Conflict, Cyber & Tech, Disaster, Economy,
  Sport, Culture and Science — from Spain voting in its snap election and
  Taiwan's local results, through the Hormuz tanker mines and the M6.7
  Kamchatka quake, to Russell's Qatar GP pole and the Davis Cup final.
- **Every story carries its source, its time, and a verification tag**
  (`REPORTED 29 NOV`, `VOTING TODAY`, `TOLL UNVERIFIED`, `CLAIM`,
  `RUMOUR, NOT PROVEN`, …) so a reader can tell what is confirmed, what is
  claimed, and what is still unverified.
- **UTC timeline** along the foot: the day as it unfolded, 13:15 UTC to the
  Qatar GP race start.

## v1 — morning draft

This is the **morning edition** (stories to 00:30 UTC 29 Nov). An evening
refresh is planned before submit: Spain's results, the Qatar GP race, chess
Game 5, and the full day's news — without rebuilding from scratch.

## How the poster is built (re-runnable)

- `stories.json` — the 38 stories: headline, summary, source, time, tag,
  section, plus the UTC timeline. Edit this file to refresh the edition.
- `generate_poster.py` — draws `entry.png` from `stories.json` with PIL
  (DejaVu fonts, no AI image generation, no garbled text):

```sh
python3 generate_poster.py            # writes entry.png (1024x1024, ≤1 MiB)
```

## The program

`main.ts` (Node 22, stdlib only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` and verifies the copy is byte-identical:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Entry

- Competition: [news-image-20261129](https://make.fun/bounty/news-image-20261129)
  ($100, closes 1 Dec 2026 08:00 WITA)
- License: MIT
