[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# Friday 4 December 2026: 29 sourced stories, all 6 continents — Papua 62 killed, Kyiv mourns 13, Bitcoin $51,835, US jobs due, Italy strike

One 1024×1024 image summing up world news on Friday 4 December 2026 for the
make.fun competition `news-image-20261204` ("Sum up 4 December's world news
in one image").

## What is in the image

- Masthead naming the day, a numbers strip (62+ Papua dead, 13 Kyiv mourned,
  22,500 Gaza tents flooded, Bitcoin $51,835, ~90k US jobs due, 39°C Sydney).
- One dominant lead scene (Papua riots, at least 62 killed, Reuters) plus
  13 more drawn scenes, each with continent/region label, concrete
  name/number headline, 1–2 fact lines, named source and a status chip
  (CONFIRMED / OFFICIAL / REPORTED / CLAIM / DUE).
- A 6-continent pin map, a Friday-in-UTC timeline, and 15 further sourced
  "also" stories (29 total).
- An explicit DATE CHECK box enforcing a strict 4 December rule: only
  stories occurring, confirmed or due on 4 Dec 2026 are shown; borderline
  items state their true dates (Kyiv deaths 2–3 Dec with mourning on 4 Dec,
  India vote 3 Dec, Nvidia hearing 3 Dec with fallout on 4 Dec), and 3 Dec
  stories such as the Rubio NATO remarks are excluded.

## Build

`render.py` (Pillow, build-time only) draws the image and writes
`entry.png`. `main.py` is stdlib-only: it copies the bundled `entry.png`
(resolved from its own directory, not the cwd) to `/output/entry.png`,
byte-identical on every run, with no network access.

```sh
python3 render.py   # build-time: writes entry.png (1024x1024)
python3 main.py     # runtime: writes /output/entry.png
```
