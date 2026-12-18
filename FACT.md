# Fact sheet (for the fact check; excluded from DataHub sync)

```sh
python3 - <<'PY'
import csv
d=list(csv.DictReader(open('data/small-boat-arrivals-daily.csv')))
a=list(csv.DictReader(open('data/small-boat-arrivals-annual.csv')))
print([(x['year'],x['migrants_arrived'],x['boats_arrived'],x['people_per_boat']) for x in a])
for y in ['2025','2026']: print(y, sum(int(x['migrants_arrived']) for x in d if x['date'][:4]==y and x['date'][5:]<='12-16'))
print('zero days 2026', sum(1 for x in d if x['date'][:4]=='2026' and x['migrants_arrived']=='0'), 'of', sum(1 for x in d if x['date'][:4]=='2026'))
print(max(d,key=lambda x:int(x['migrants_arrived'])), sum(int(x['migrants_arrived']) for x in d))
PY
```

Expected: 2020 13.2 per boat; 2022 1,110 boats, 45,755 people, 41.2; 2025 672 boats, 41,472 people, 61.7; 2026 to 16 Dec 25,636 people, 377 boats, 68.0. 2025 to 16 Dec 40,155 (2026 is 36% lower: "a third fewer"). 239 zero-arrival days of 350 in 2026. Busiest day 2022-09-03, 1,305 people, 27 boats. Total since 2018: 218,246.
