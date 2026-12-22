#!/usr/bin/env python3
"""Build data/*.csv from the Bureau of Transportation Statistics' "Airline On-Time Performance: Delay Causes" download.

One zip holds one CSV: a row per month, airline and airport since June 2003. It is about 75 MB, so it is
rolled up here to the country, the airline and the airport. Set RAW_ZIP to build from a saved copy.
Standard library only.
"""
import collections
import csv
import datetime
import io
import os
import pathlib
import time
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
UA = "DataHub (+https://datahub.io)"
HEADER = ("year,month,carrier,carrier_name,airport,airport_name,arr_flights,arr_del15,carrier_ct,weather_ct,nas_ct,"
          "security_ct,late_aircraft_ct,arr_cancelled,arr_diverted,arr_delay,carrier_delay,weather_delay,nas_delay,"
          "security_delay,late_aircraft_delay").split(",")
# source column -> our column; everything is a sum
COUNTS = {"arr_flights": "flights", "arr_del15": "late", "arr_cancelled": "cancelled", "arr_diverted": "diverted"}
CAUSES = {"carrier_ct": "late_airline", "late_aircraft_ct": "late_previous_flight", "nas_ct": "late_air_traffic",
          "weather_ct": "late_extreme_weather", "security_ct": "late_security"}
SUMS = {**COUNTS, **CAUSES, "arr_delay": "delay_minutes"}
FIRST = (2003, 6)


def period(year, month):
    """TranStats writes year*12+month with each digit as a letter: D=0, E=1 ... M=9 (FHDHF = 24042 = June 2003)."""
    return "".join("DEFGHIJKLM"[int(c)] for c in str(year * 12 + month))


def fetch():
    if os.environ.get("RAW_ZIP"):
        return pathlib.Path(os.environ["RAW_ZIP"]).read_bytes()
    today = datetime.date.today()   # an end month with no data yet is accepted and returns everything available
    url = ("https://www.transtats.bts.gov/OT_Delay/ot_delaycause1_DL.aspx?8n4=9ur4r%20Brn4z106u%20or69rr0%20"
           f"{period(*FIRST)}%20NaQ%20{period(today.year, today.month)}")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=600) as r:
                data = r.read()
            assert data[:2] == b"PK", f"not a zip: {data[:80]!r}"
            return data
        except OSError:
            if attempt == 2:
                raise
            time.sleep(30)


def num(x, places=2):
    x = round(x + 0.0, places)
    return str(int(x)) if x == int(x) else str(x)


def pct(a, b):
    return f"{100 * a / b:.2f}"


def write(name, header, rows):
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def main():
    assert period(*FIRST) == "FHDHF" and period(2026, 10) == "FHGFF"
    z = zipfile.ZipFile(io.BytesIO(fetch()))
    names = [n for n in z.namelist() if n.lower().endswith(".csv")]
    assert len(names) == 1, z.namelist()
    national = collections.defaultdict(lambda: [0.0] * len(SUMS))
    airline = collections.defaultdict(lambda: [0.0] * len(SUMS))
    airport = collections.defaultdict(lambda: [0.0] * len(SUMS))
    airline_name, airport_name, seen = {}, {}, set()
    with z.open(names[0]) as f:
        rd = csv.DictReader(io.TextIOWrapper(f, "utf-8-sig"))
        assert rd.fieldnames == HEADER, rd.fieldnames
        for r in rd:
            ym = (int(r["year"]), int(r["month"]))
            key = (ym, r["carrier"], r["airport"])
            assert key not in seen, key
            seen.add(key)
            if r["airport_name"]:
                old = airport_name.get(r["airport"])
                if old is None or ym >= old[0]:
                    airport_name[r["airport"]] = (ym, r["airport_name"])
            # Since 2018 BTS adds "Network" to five names, but the rows still cover only the flights the airline runs itself
            name = r["carrier_name"].removesuffix(" Network")
            assert airline_name.setdefault((ym, r["carrier"]), name) == name, key
            if not r["arr_flights"]:   # a listed airline and airport with no flights that month
                continue
            v = [float(r[c] or 0) for c in SUMS]
            assert v[1] + v[2] + v[3] <= v[0], key
            for table, k in ((national, ym), (airline, (ym, r["carrier"])), (airport, (ym, r["airport"]))):
                t = table[k]
                for i, x in enumerate(v):
                    t[i] += x
    assert len(seen) >= 430000, len(seen)
    months = sorted(national)
    assert months[0] == FIRST, months[0]
    last = months[-1]
    assert len(months) == (last[0] * 12 + last[1]) - (FIRST[0] * 12 + FIRST[1]) + 1, "a month is missing"
    for t in (national, airline, airport):
        for k, v in t.items():
            assert min(v) >= 0, (k, v)
            assert abs(sum(v[4:9]) - v[1]) <= 12 or abs(sum(v[4:9]) - v[1]) <= 0.001 * v[1], (k, v)

    iso = lambda ym: f"{ym[0]}-{ym[1]:02}-01"
    measures = [*COUNTS.values(), "late_percent", "cancelled_percent", *CAUSES.values(), "delay_minutes"]
    cells = lambda v: [*map(num, v[:4]), pct(v[1], v[0]), pct(v[2], v[0]), *map(num, v[4:])]

    rows = []
    for i, ym in enumerate(months):
        year = [national[m] for m in months[i - 11:i + 1]] if i >= 11 else None
        rolling = [pct(sum(v[1] for v in year), sum(v[0] for v in year)),
                   pct(sum(v[2] for v in year), sum(v[0] for v in year))] if year else ["", ""]
        rows.append([iso(ym), sum(1 for k in airline if k[0] == ym), *cells(national[ym]), *rolling])
    write("national-monthly", ["month", "airlines", *measures, "late_percent_12_months", "cancelled_percent_12_months"], rows)
    write("airline-monthly", ["month", "airline_code", "airline", *measures],
          [[iso(k[0]), k[1], airline_name[k], *cells(v)] for k, v in sorted(airline.items())])
    write("airport-monthly", ["month", "airport_code", *measures],
          [[iso(k[0]), k[1], *cells(v)] for k, v in sorted(airport.items())])

    place = {}
    for code, (_, full) in airport_name.items():
        where, name = full.split(": ", 1)
        city, state = where.rsplit(", ", 1)
        place[code] = [name, city, state]
    span = collections.defaultdict(list)
    for ym, code in sorted(airport):
        span[code].append(ym)
    assert set(span) <= set(place), set(span) - set(place)
    write("airport-names", ["airport_code", "airport", "city", "state", "first_month", "last_month"],
          [[c, *place[c], iso(span[c][0]), iso(span[c][-1])] for c in sorted(span)])

    recent = months[-12:]
    tail = ["first_month", "last_month", "flights", "late", "cancelled", "diverted", "late_percent", "cancelled_percent"]
    for table, name, head, label in (
            (airline, "airline-latest-year", ["airline_code", "airline"], lambda c: [max((k[0], n) for k, n in airline_name.items() if k[1] == c)[1]]),
            (airport, "airport-latest-year", ["airport_code", "airport", "city", "state"], lambda c: place[c])):
        total, active = collections.defaultdict(lambda: [0.0] * 4), collections.defaultdict(list)
        for (ym, code), v in sorted(table.items()):
            if ym in recent:
                active[code].append(ym)
                total[code] = [a + b for a, b in zip(total[code], v)]
        write(name, [*head, *tail],
              [[c, *label(c), iso(active[c][0]), iso(active[c][-1]), *map(num, v), pct(v[1], v[0]), pct(v[2], v[0])]
               for c, v in sorted(total.items(), key=lambda kv: (-kv[1][0], kv[0]))])
    print(f"{iso(months[0])} to {iso(last)}")


if __name__ == "__main__":
    main()
