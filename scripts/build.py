"""Build data/*.csv from archive/time-series.ods (Home Office small boats time series).
    python3 scripts/build.py        (standard library only)

  data/small-boat-arrivals-daily.csv   sheet SB_01, one row per day, values unchanged
  data/small-boat-arrivals-weekly.csv  sheet SB_02, one row per week (arrivals and French preventions)
  data/small-boat-arrivals-annual.csv  calendar-year sums of SB_01, plus people per boat
"-" in the sheet (not collected: uncontrolled landings before 2023, French preventions before May 2024)
becomes an empty cell. The build stops if the headers change, a date is missing or repeated,
a count is not a whole number >= 0, or the weekly sums of the daily sheet disagree with SB_02.
"""
import collections, csv, datetime, pathlib, zipfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
O = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
TX = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"


def fail(msg):
    raise SystemExit(f"build: {msg}")


def read_sheets(path):
    root = ET.fromstring(zipfile.ZipFile(path).read("content.xml"))
    out = {}
    for table in root.iter(T + "table"):
        rows = []
        for r in table.iter(T + "table-row"):
            cells = []
            for c in r:
                if c.tag not in (T + "table-cell", T + "covered-table-cell"):
                    continue
                v = c.get(O + "date-value") or c.get(O + "value")
                if v is None:
                    v = "\n".join("".join(p.itertext()) for p in c.findall(TX + "p"))
                cells += [v] * min(int(c.get(T + "number-columns-repeated", "1")), 20)
            while cells and cells[-1] == "":
                cells.pop()
            if cells:  # repeated rows only ever repeat blank padding here
                if int(r.get(T + "number-rows-repeated", "1")) > 1:
                    fail(f"repeated non-empty row in {table.get(T + 'name')}: {cells}")
                rows.append(cells)
        out[table.get(T + "name")] = rows
    return out


def count(v, where):
    if v == "-":
        return ""
    if not v.isdigit():
        fail(f"bad count {v!r} at {where}")
    return int(v)


sheets = read_sheets(ROOT / "archive" / "time-series.ods")
daily_h = ["Date", "Migrants arrived", "Boats arrived", "Boats arrived - involved in uncontrolled landings", "Notes"]
weekly_h = ["Week ending", "Migrants arrived", "Boats arrived", "Boats arrived - involved in uncontrolled landings", "Migrants prevented", "Events prevented", "Notes"]
if sheets["SB_01"][0] != daily_h:
    fail(f"SB_01 header changed: {sheets['SB_01'][0]}")
if sheets["SB_02"][0] != weekly_h:
    fail(f"SB_02 header changed: {sheets['SB_02'][0]}")


def note(r, i):
    n = r[i].strip() if len(r) > i else ""
    if n not in ("", "Revised"):
        fail(f"unexpected note {n!r}")
    return "revised" if n else ""


daily = []
for r in sheets["SB_01"][1:]:
    d = r[0][:10]
    daily.append({"date": d, "migrants_arrived": count(r[1], d), "boats_arrived": count(r[2], d),
                  "boats_uncontrolled_landings": count(r[3], d), "note": note(r, 4)})
dates = [datetime.date.fromisoformat(x["date"]) for x in daily]
if dates[0] != datetime.date(2018, 1, 1) or any((b - a).days != 1 for a, b in zip(dates, dates[1:])):
    fail("daily dates are not one row per day from 2018-01-01")

weekly = []
for r in sheets["SB_02"][1:]:
    d = r[0][:10]
    weekly.append({"week_ending": d, "migrants_arrived": count(r[1], d), "boats_arrived": count(r[2], d),
                   "boats_uncontrolled_landings": count(r[3], d), "migrants_prevented": count(r[4], d),
                   "events_prevented": count(r[5], d), "note": note(r, 6)})

# Cross-check: each complete week of SB_02 equals the sum of its seven days in SB_01.
by_day = {x["date"]: x for x in daily}
for w in weekly:
    end = datetime.date.fromisoformat(w["week_ending"])
    days = [(end - datetime.timedelta(i)).isoformat() for i in range(7)]
    if all(d in by_day for d in days):
        for k in ("migrants_arrived", "boats_arrived"):
            s = sum(by_day[d][k] for d in days)
            if s != w[k]:
                fail(f"week ending {w['week_ending']}: {k} {w[k]} in SB_02 but {s} in SB_01")

annual = collections.OrderedDict()
for x in daily:
    a = annual.setdefault(x["date"][:4], {"year": x["date"][:4], "migrants_arrived": 0, "boats_arrived": 0, "days": 0, "last_date": ""})
    a["migrants_arrived"] += x["migrants_arrived"]
    a["boats_arrived"] += x["boats_arrived"]
    a["days"] += 1
    a["last_date"] = x["date"]
for a in annual.values():
    a["people_per_boat"] = round(a["migrants_arrived"] / a["boats_arrived"], 1) if a["boats_arrived"] else ""
    a["complete_year"] = "true" if a["last_date"].endswith("12-31") else "false"
    del a["days"]


def write(name, rows, fields):
    with open(ROOT / "data" / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"data/{name}: {len(rows)} rows")


write("small-boat-arrivals-daily.csv", daily, list(daily[0]))
write("small-boat-arrivals-weekly.csv", weekly, list(weekly[0]))
write("small-boat-arrivals-annual.csv", list(annual.values()), ["year", "migrants_arrived", "boats_arrived", "people_per_boat", "complete_year", "last_date"])
