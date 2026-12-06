# News Image — 6 December 2026

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![make.fun rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/a1649447855-ui/news-image-20261206/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![make.fun reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/a1649447855-ui/news-image-20261206/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

This repository is my entry for the make.fun bounty
[Today's News in One Image: sum up Sunday 6 December 2026 in a single page](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1).

## What the picture shows

`main.py` paints a one-page newspaper for Sunday 6 December 2026.
The lead story is the five oil tankers set ablaze in the Strait of
Hormuz; the cards carry the first US military execution in 65
years, the end of the Reko Diq mine attack in Pakistan, the
expressway tunnel fire in China, the Zaporizhzhia plant's return
to the grid and Australia's 40-degree heatwave, and a briefs strip
adds the AI encryption story, China's satellite missile test,
Bitcoin's slide and the FBI's AI cyberattack warning. Every story
was reported on 6 December 2026 and names its source on the page.

## How to run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `entry.png` into `out/`: a 1024x1024 PNG well under
1 MiB. The program uses only the Python standard library, touches
no network, and is deterministic, so two runs give the same file
byte for byte.

## License

MIT, see `LICENSE`.
