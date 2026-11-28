# The World in One Day — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/weili0719/news-image-20261127-round18/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/weili0719/news-image-20261127-round18/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One day's world news, drawn as a single newspaper front page: 40 stories
from Friday 27 November 2026, 9 regions, 21 fields. Thirteen stories are
pictured as large scenes; 27 more are listed; a dotted world map pins the
pictured stories; a DATE CHECK box names what was left out (Thursday and
Wednesday events) and what had not happened yet.

## How it is made

`compose.py` draws the page with Pillow on the build machine — every
picture is flat vector shapes drawn in code, every number is computed
from the story data (region pills, story/region/field counts). It renders
byte-identical on repeat runs. `main.py` is the graded entry point: a
stdlib-only stub that copies the pre-rendered `entry.jpg` to
`/output/entry.png` and verifies the copy with SHA-256. No fonts, no
network, no third-party modules at grading time.

## Reproduce

```sh
python3 compose.py        # writes entry.jpg (1024x1024, <= 1 MiB)
python3 -P -s main.py     # writes /output/entry.png, exit 0
```

Verified: two renders of `entry.jpg` are byte-identical
(377,831 bytes, sha256
`2a5475530bce945e1ec8b5cd010642257a4a7584a245c4b1d2396b3457352b67`); the
graded stub copies those exact bytes to `/output/entry.png`.

## Why this round

Round 17 pictured four Thursday events as Friday news. This round
replaces five of the thirteen scenes with stories verified as Friday
27 November events or first reported that Friday: the Supreme Court of
Canada upholding Bill 21 (Ottawa), the DWP cyber incident (London), the
Black Sea ceasefire offer (Kyiv), the Bogor mine search ending
(Indonesia), and Black Friday online sales of $9.7bn (New York). The
DATE CHECK box now lists the Thursday and Wednesday items that were
left out, so the page says plainly what it is not claiming.

## Sources

US Central Command · Xinhua · Reuters · AP · Al Jazeera · AFP ·
Electoral Commission (NZ) · Supreme Court of Canada · GOV.UK · INSEE ·
Bundestag · Basarnas · Adobe · ISU · Japan Times. Figures checked
Friday 27 November 2026.
