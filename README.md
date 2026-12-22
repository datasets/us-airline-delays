More than one US flight in five now lands late. In the year to October 2026, 22% of domestic flights arrived at least 15 minutes behind schedule, the worst 12 months since 2008. This dataset counts late, cancelled and diverted flights, and the causes of delay, for each airline and airport every month since June 2003.

## What stands out

- **Half of the flights into San Francisco landed late in June 2026**, the worst month at any US airport with 2,000 or more arrivals since the records began. One of its runways was closed for repaving from the end of March to early October, and the FAA [stopped side-by-side landings](https://wtop.com/national/2026/03/faa-reduces-sfo-arrivals-setting-up-delays-amid-runway-work-and-safety-concerns/).
- **Salt Lake City is the most punctual big airport.** 16% of its flights were late in the year to October 2026, against 34% at San Francisco and 30% at San Diego.
- **Delta was the most punctual big airline brand and JetBlue the least**, among those flying all year: 19% of Delta's flights were late and 27% of JetBlue's. American and Southwest were both at 25%.
- **The most common cause is the flight before.** 38% of late flights were late because the plane arrived late from its last trip. The airline itself accounted for 31%, air traffic and airport congestion for 27%, and extreme weather for 4%.

## Data

- `data/national-monthly.csv`: all reporting airlines together, by month, with the late and cancelled shares over the past 12 months.
- `data/airline-monthly.csv`: each airline by month.
- `data/airport-monthly.csv`: each arrival airport by month.
- `data/airline-latest-year.csv` and `data/airport-latest-year.csv`: totals for the latest 12 months, for ranking.
- `data/airport-names.csv`: airport codes, names, cities and states.

A flight is late if it arrives 15 minutes or more after its scheduled time. Percentages are shares of all scheduled flights, including cancelled ones, and are our calculation.

## Caveats

- **These are not all US flights.** Only domestic flights by larger airlines count. Until 2017 an airline had to report if it earned at least 1% of domestic passenger revenue; from January 2018 the bar fell to 0.5% and regional partners were added. The number reporting jumped from 12 to 28, so the rise in flights in 2018 is not growth. The late share holds up: six big airlines that report throughout were also at their worst since 2008.
- **Regional flights are counted under the airline that flies them.** A United Express flight run by SkyWest is in SkyWest's figures, not United's.
- **Spirit's figures stop in May 2026** and Hawaiian's in December 2025, so their latest-year totals cover only part of the year.

## Source and licence

US Bureau of Transportation Statistics, [Airline On-Time Statistics and Delay Causes](https://www.transtats.bts.gov/OT_Delay/OT_DelayCause1.asp), retrieved 22 December 2026. As work of the US federal government it is [in the public domain in the US](https://www.usa.gov/government-copyright).

## Upkeep

Updated monthly. A job rebuilds the files with `python3 scripts/build.py`, checks them and publishes any change. The figures above are from data to October 2026.
