[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# The World in One Day — Friday 4 December 2026: 31 sourced stories, all 6 continents — Papua toll 62, Kyiv mourns, US payrolls fall 6,000, Hormuz mine claim

This repository holds a single 1024×1024 image that sums up the world's
news on Friday 4 December 2026, made for the make.fun competition
`news-image-20261204` ("Sum up 4 December's world news in one image").
It is the third version of the entry: the same 31 verified Friday
stories as v2, redrawn so every story carries a large, layered scene
that reads at thumbnail size.

## What is in the image

- A masthead naming the day, above a six-cell numbers strip: 62 Papua
  dead, 13+ Kyiv mourned, −6,000 US payrolls, 6.00% RBI repo, −5.01%
  KOSPI close, and 40°C+ in Sydney's west.
- Three hero stories lead the page — the Papua unrest toll confirmed on
  Friday, Kyiv's Day of Mourning, and the US payrolls shock — each with
  a large drawn scene, followed by ten more drawn scenes (a mined
  strait, Kim's train home, a bank, a falling market, a struck railway,
  a heatwave, a shadow-fleet tanker, a returning exile, a ballot box).
  Every scene carries a region/beat label, a concrete headline, short
  fact lines, named sources, and a status chip
  (CONFIRMED / OFFICIAL / CLAIM / TODAY).
- A pin map spanning all six continents (pins 1–13, matching the scene
  numbers), a Friday-in-UTC timeline, and 18 further sourced "also"
  stories. That makes 31 stories in total, and every single one is
  dated Friday 4 December 2026.
- All figures are Friday actuals, not previews: US payrolls fell 6,000
  (BLS, 13:30 UTC), Canada added 24,000 jobs with unemployment at 6.4%
  (Statistics Canada), India's RBI raised 50bp to 6.00%, and the KOSPI
  closed down 5.01%.
- A DATE CHECK box lists the major stories deliberately left out
  because they are not Friday stories: the Gaza tent floods (Wed–Thu),
  the Sudan Nyala drone strike (Thu), the NHS flu figures (Thu), the
  Europe €112bn study (Thu), India's quota vote (Thu), the Huang
  hearing (Thu), the Nepal toll (Thu), the Nigeria attack (Wed), and
  the Netherlands strike that was called off (Tue).

## Build

`render.py` draws the page with Pillow at build time and writes
`entry.png`; it is not needed at run time. `main.py` is the entrypoint:
standard library only, no network. It copies the bundled `entry.png`
(located from its own directory, not the working directory) to
`/output/entry.png`, producing byte-identical output on every run.

```sh
python3 render.py   # build-time: writes entry.png (1024x1024)
python3 main.py     # runtime: writes /output/entry.png
```
