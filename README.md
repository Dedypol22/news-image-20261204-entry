[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204)

# The World in One Day — Friday 4 December 2026

One image summing up Friday 4 December 2026: **24 dated stories**,
across all 6 continents, with actual results where Friday delivered
them, a numbered map and a date check.

- Three heroes: Papua toll 62 (police, Friday), Kyiv mourns 13+,
  US payrolls fall 6,000 with Nasdaq −2.03% (BLS actual).
- Ten scene cards (13 drawn scenes in all): Hormuz mine claim
  (labelled CLAIM, unverified), Kim returns, RBI hikes to 6.00%,
  KOSPI −5.01%, Sydney heatwave 41.7°C, Italy 24h strike, Paris
  shadow-fleet talks, González returns, Gambia pre-vote, Bolton
  jailed 6 months.
- Eleven briefs: Canada jobs +24,000 / 6.4%, Bitcoin $51,835, Chess
  G9 drawn, South Africa ODI win by 123 runs, F1 FP1 Verstappen
  1:26.381, Woolworths case, FIBA U15 semis, Mercosur, Eurozone
  retail +0.1%, Hanukkah sundown, NROL-132 slip.
- A numbered map (pins 1–13 match the story numbers), a Friday-in-UTC
  timeline, and a coverage tally on the page: ASIA 6 · EUROPE 5 ·
  N. AMERICA 4 · S. AMERICA 2 · AFRICA 2 · OCEANIA 3 · WORLDWIDE 2 = 24.
- A DATE CHECK strip lists stories left out because they were not Friday
  (Gaza floods Wed–Thu, Sudan/NHS/Europe/India/Huang/Nepal Thu, Nigeria Wed,
  Netherlands strike called off Tue).

## How it runs

`render_v6.py` (Pillow, build-time only) draws `entry.png` (1024×1024).
`main.py` is standard-library only: it copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`), exactly
the copy route the kit starter uses. Two runs write identical bytes.

## Verification

- Bare venv without Pillow (`import PIL` fails) runs `main.py` from a
  neutral working directory; two runs are byte-identical and match the
  repository `entry.png`.
- Thumbnail at 300 px checked: title, numbers strip and hero headlines
  stay legible.

Built for the make.fun bounty
[news-image-20261204](https://make.fun/bounty/news-image-20261204).
