# The Sunday World — Sunday 6 December 2026

[![make.fun bounty](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/muhammadaldy198/sunday-6-december-2026-world/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/muhammadaldy198/sunday-6-december-2026-world/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A newspaper front page in one 1024×1024 image: an early edition of
*The Sunday World* for Sunday 6 December 2026, filed for the 15:35 UTC
close. Twelve numbered stories — a lead on Guinea-Bissau's called-off
Sunday vote, Formula 1 and South China Sea reports in the right rail,
then Nigeria, Fujairah, Lebanon, the World Bank, India, Mercedes,
encryption, swimming records and a Sunday agenda — plus an
"in numbers" strip.

Because the edition is filed before most Sunday news happens, a
**DATE CHECK** strip on the page states the rule plainly: Sunday
fixtures are dated 6 Dec, overnight reports keep their 5 Dec source
dates, and nothing is backdated. Every card carries its source and
explicit date (Reuters, Reuters/FIA, Diplomat Courier,
EventCompletion/Khelnow/Diplomat Courier). All illustrations are
duotone editorial diagrams drawn in code for this page — not
photographs.

## How to run

Requires Python 3 and Pillow; everything else is the standard library.
No network access is used and the output is deterministic.

```bash
python3 main.py
```

This writes `/output/entry.png` (1024×1024 PNG). Set
`MAKEFUN_OUTPUT_DIR` to write `entry.png` somewhere else:

```bash
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

`generate.py` is an equivalent alternate entrypoint.

## License

MIT — see [LICENSE](LICENSE).
