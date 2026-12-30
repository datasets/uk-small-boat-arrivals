The boats crossing the English Channel to the UK are far more crowded than they were: about 68 people per boat in 2026, against 13 in 2020. Arrivals in 2026 were 25,600 to 16 December, down from 40,200 by the same date in 2025. Daily counts of people and boats detected arriving in small boats since 1 January 2018, weekly totals with French preventions, and yearly sums, from the Home Office.

Updated weekly from the Home Office's Friday release (see Upkeep).

## What stands out

- **Fewer boats, more people in each.** About 1,100 boats arrived in 2022 carrying 46,000 people, 41 per boat. In 2025, 670 boats carried 41,000 people, 62 per boat.
- **2026 is well down on 2025.** By 16 December, 25,600 people had arrived, more than a third fewer than the 40,200 by the same date in 2025. No arrivals were recorded on 239 of the 350 days.
- **The busiest day** was 3 September 2022, when 1,305 people arrived in 27 boats. Since 2018, 218,000 people have arrived this way.

## Stories from this data

- [What stops the small boats?](https://datahub.io/blog/what-stops-small-boats): On most days of the year, nobody reaches Britain across the Channel in a small boat. The weather decides which days they come. It has much less say over how many come in a year.

## Data

### data/small-boat-arrivals-daily.csv

One row per day from 1 January 2018 (3,272 rows to 16 December 2026), copied from the Home Office sheet SB_01.

- `date`
- `migrants_arrived`: people detected arriving in the UK in small boats, or detected in the Channel and brought to the UK.
- `boats_arrived`: small boats detected arriving.
- `boats_uncontrolled_landings`: of those boats, the ones that landed without being intercepted. Recorded from 2023 and very rare: 3 boats so far.
- `note`: `revised` where the Home Office marks a figure as revised.

### data/small-boat-arrivals-weekly.csv

One row per week, dated by its last day (a Sunday), from sheet SB_02: the same arrival counts plus the French authorities' estimates of `migrants_prevented` (people stopped from leaving France or returned to it) and `events_prevented` (including finds of boats and equipment and arrests of smugglers), from May 2024.

### data/small-boat-arrivals-annual.csv

Calendar-year sums of the daily file, with `people_per_boat` (people divided by boats). The current year is marked `complete_year` = false and runs to `last_date`.

## Caveats

- **Provisional.** These are the Home Office's operational figures, which can be revised, including downwards. Final figures are in the quarterly Immigration system statistics ("How many people come to the UK by illegal entry routes?").
- **Detected arrivals only.** People who arrive undetected, or hidden on lorries and ferries, are not counted.

## Source and licence

Source: Home Office, "Migrants detected crossing the English Channel in small boats – time series", https://www.gov.uk/government/publications/migrants-detected-crossing-the-english-channel-in-small-boats, retrieved 18 December 2026 (release of 18 December 2026, data to 16 December). `archive/` holds the spreadsheet as downloaded, the publication page and `sources.json` (URLs, sizes, sha256).

Licence: Open Government Licence v3.0, as stated on the publication page ("All content is available under the Open Government Licence v3.0, except where otherwise stated"). Contains public sector information licensed under the Open Government Licence v3.0. © Crown copyright 2026, Home Office.

## Upkeep

Living: a GitHub Actions workflow (`.github/workflows/update.yml`) runs every Saturday, finds the week's spreadsheet through the GOV.UK Content API (its URL changes each week), downloads it and rebuilds `data/`. When the data changed and passes the data gate it is committed to main, and an issue asks an agent to update the figures quoted here. The build stops if the sheet headers change, a day is missing or repeated, or the weekly sheet disagrees with the daily one. To refresh by hand, run `python3 scripts/fetch.py` and `python3 scripts/build.py`.
