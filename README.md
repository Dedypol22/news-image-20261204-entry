[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# Friday 4 December 2026: 31 sourced stories, all 6 continents — Papua toll 62, Kyiv mourns, US payrolls fall 6,000, Hormuz mine claim

One 1024×1024 image summing up world news on Friday 4 December 2026 for the
make.fun competition `news-image-20261204` ("Sum up 4 December's world news
in one image").

## What is in the image

- Masthead naming the day, a numbers strip (62 Papua dead, 13+ Kyiv mourned, −6,000 US payrolls, 6.00% RBI repo, −5.01% KOSPI close, 40°C+ Sydney west).
- Three hero stories (Papua toll confirmed Friday, Kyiv Day of Mourning, US payrolls shock) plus 10 more drawn scenes, each with region/beat label, concrete headline, fact lines, named sources and a status chip (CONFIRMED / OFFICIAL / CLAIM / TODAY).
- A 6-continent pin map (pins 1–13), a Friday-in-UTC timeline, and 18 further sourced "also" stories — 31 in total, every one dated Friday 4 December 2026.
- All figures are Friday actuals, not previews: US payrolls −6,000 (BLS 13:30 UTC), Canada jobs +24,000 with unemployment 6.4% (Statistics Canada), RBI +50bp to 6.00%, KOSPI −5.01% close.
- An explicit DATE CHECK box listing major stories deliberately left out because they are not Friday stories (Gaza tent floods Wed–Thu, Sudan Nyala drone Thu, NHS flu figures Thu, Europe €112bn study Thu, India quota vote Thu, Huang hearing Thu, Nepal toll Thu, Nigeria attack Wed, Netherlands strike called off Tue).

## Build

`render.py` (Pillow, build-time only) draws the image and writes
`entry.png`. `main.py` is stdlib-only: it copies the bundled `entry.png`
(resolved from its own directory, not the cwd) to `/output/entry.png`,
byte-identical on every run, with no network access.

```sh
python3 render.py   # build-time: writes entry.png (1024x1024)
python3 main.py     # runtime: writes /output/entry.png
```
