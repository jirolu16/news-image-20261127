# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/jirolu16/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/jirolu16/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One image summing up the world news of Friday 27 November 2026: the US disabling a second ship in the Iran port blockade, Thanksgiving storms cutting power across the US, Spain voting on Sunday, the Congo Ebola outbreak passing 12,000 cases, Russian strikes on Ukraine's energy grid, the EU budget summit ending without a deal, Chinese stocks posting their biggest gain in two years, the FCC approving SpaceX's million-satellite plan, and 31 more dated stories across 9 regions.

The program draws the front page with Python (PIL) and writes it to entry.png: a giant serif date masthead, a region tally bar, a UTC timeline of the day's timed events, 13 numbered illustrated panels with vector scenes drawn in code, a world map with numbered pins, 26 more one-line briefs, and a date-check box listing the other days' news that was left out.

## Run it

```sh
python3 draw.py
MAKEFUN_OUTPUT_DIR=out node main.ts
```

`draw.py` renders `entry.png` (1024x1024, under 1 MiB, fully deterministic: no randomness, no timestamps, no network calls; fonts are vendored in `fonts/`). `main.ts` is a plain Node copier: it copies `entry.png` into `$MAKEFUN_OUTPUT_DIR` (default `/output`) and exits non-zero if the source is missing or over 1,048,576 bytes. No Python runs at grading time.

---

<sub>Entered on [make.fun](https://make.fun/?ref=77d34c9m&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
