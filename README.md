[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Dedypol22/news-image-20261204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204)

# The World in One Day — Friday 4 December 2026

One image summing up Friday 4 December 2026: **27 stories, every one
dated Friday**, across all 6 continents.

- Three heroes: Papua toll 62, Kyiv mourns 13+, US payrolls −6,000 (BLS actual).
- Twelve scene cards: Hormuz mine claim (labelled CLAIM, unverified), Kim
  returns, RBI 6.00%, KOSPI −5.01%, Woolworths case, Italy strike, Sydney
  heatwave 40°+, Paris shadow-fleet talks, González returns, Gambia pre-vote,
  Canada jobs +24,000 / 6.4%, Bitcoin $51,835.
- Twelve Friday briefs: Bolton sentencing, Chess Game 9, Falcon 9 CHORUS,
  TSMC Phase 5, Duterte trial Day 49, Dosimetry case, Mercosur, Macau AI
  expo, Fortescue water dispute, Ghana bank warning, F1 FP1, FIBA U15 semis.
- Coverage tally on the page: ASIA 8 · EUROPE 4 · N. AMERICA 5 ·
  S. AMERICA 3 · AFRICA 2 · OCEANIA 4 · WORLDWIDE 1 = 27.
- A DATE CHECK strip lists stories left out because they were not Friday
  (Gaza floods Wed–Thu, Sudan/NHS/Europe/India/Huang/Nepal Thu, Nigeria Wed,
  Netherlands strike called off Tue).

## How it runs

`render.py` (Pillow, build-time only) draws `entry.png` (1024×1024).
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
