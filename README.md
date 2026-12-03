[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/taozhupipi/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/taozhupipi/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# Thursday 3 December 2026 — The World in One Day

One image summing up the world's news of Thursday 3 December 2026, built for the [make.fun news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203) ($100 USDC, top 50 entries win).

## The eight stories

1. **Kim Jong Un in Beijing for first state visit in 15 years** — North Korea's leader meets Xi Jinping in Beijing; the two pledge closer ties. (Reuters)
2. **M7.5 quake strikes off Alaska's Aleutians** — A magnitude 7.5 earthquake rattles the Aleutian Islands and a tsunami warning is issued. (AP)
3. **Hundreds feared dead as migrant boat capsizes** — At least 224 migrants die after a boat capsizes off Mauritania's coast. (Reuters)
4. **Lok Sabha passes Delimitation Bill** — India's lower house votes 363 in favour; parliament grows to 850 seats with a 33% women's quota. (PTI)
5. **House votes to force release of Epstein files** — The U.S. House approves a bill compelling the release of more Epstein files. (AP)
6. **UN: Israel committed war crimes in Lebanon** — A UN report finds Israel committed war crimes in Lebanon. (UN)
7. **Two MSF staff killed in Gaza clinic strike** — An Israeli strike on a Gaza clinic kills two Médecins Sans Frontières staff. (MSF)
8. **25 killed as Russian strikes hit Kyiv** — Germany's embassy is damaged; Rubio warns the war risks spreading beyond Ukraine. (Reuters)

Also: M6.8 quake rattles southern Mexico · India–New Zealand Test ends in a draw · Brent crude tops $96 · Oxford Word of the Year: 'slopaganda'.

## How it is made

`draw.py` (PIL, run locally) draws `entry.png` — an ink-teal broadsheet with a lead story banner on top, the remaining stories below, and a footer strip of further headlines. `main.ts` is deliberately minimal: the scoring machine is a bare Node 22 image with no Python and no network, so it only copies the pre-rendered `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (with a ≤1 MiB size guard and a copy check). It never removes the output directory.

Run locally:

```sh
python3 draw.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```
