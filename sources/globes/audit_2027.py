from pathlib import Path
from bs4 import BeautifulSoup
from collections import defaultdict
import csv
import re
source = Path("sources/globes/2027_nominations.html")
soup = BeautifulSoup(source.read_text(encoding="utf-8"), "html.parser")
wanted = {r["film"].casefold() for r in csv.DictReader(Path("forecast_2027.csv").open(encoding="utf-8-sig", newline=""))}
rows = []
for award in soup.select(".c-nominations__award"):
    heading = award.select_one(".c-nominations-category__heading")
    if not heading:
        continue
    for nominee in award.select(".c-nomination-category-nominee"):
        for film in nominee.select("a[href*='/film/']"):
            name = re.sub(r" \(2026 film\)$", "", film.get_text(" ", strip=True), flags=re.I)
            if True:
                rows.append((name, heading.get_text(" ", strip=True), film.get("href")))
for row in rows:
    print(" | ".join(row))
print("COUNTS", {name: sum(r[0].casefold() == name for r in rows) for name in sorted(wanted)})
def feature(category):
    c = category.casefold()
    if "supporting role" in c: return "support"
    if c.startswith("best performance"): return "lead"
    if c.startswith("best director"): return "director"
    if c.startswith("best screenplay"): return "screenplay"
    if c.startswith("best original score"): return "score"
    if c.startswith("best original song"): return "song"
    if c.startswith("cinematic and box office"): return "boxoffice"
    if c.startswith("best motion picture") and "non-english" in c: return "foreign"
    if c.startswith("best motion picture") and "animated" in c: return "animated"
    if c.startswith("best motion picture") and "drama" in c: return "drama"
    if c.startswith("best motion picture") and "musical or comedy" in c: return "comedy"
    raise ValueError("Unmapped category: " + category)
forecast = {r["film"].casefold(): r for r in csv.DictReader(Path("forecast_2027.csv").open(encoding="utf-8-sig", newline=""))}
features = ("drama", "comedy", "director", "screenplay", "lead", "support", "score", "song", "animated", "foreign", "boxoffice")
for name in sorted(wanted):
    counts = defaultdict(int)
    categories = [r[1] for r in rows if r[0].casefold() == name]
    for category in categories: counts[feature(category)] += 1
    expected = forecast[name]
    if len(categories) != int(expected["total"]): print("MISMATCH", name, "total", len(categories), expected["total"])
    for key in features:
        if counts[key] != int(expected[key]): print("MISMATCH", name, key, counts[key], expected[key])
print("END: exact-title diagnostic only")




print('OFFICIAL_EXTRA', sorted({r[0].casefold() for r in rows} - wanted))

raw_forecast = list(csv.DictReader(Path("forecast_2027.csv").open(encoding="utf-8-sig", newline="")))
assert len(raw_forecast) == len(wanted) > 0, "Empty forecast or duplicate titles"
official = {r[0].casefold() for r in rows}
assert official == wanted, f"Titles missing={wanted-official}, extra={official-wanted}"
for name in sorted(wanted):
    cats = [r[1] for r in rows if r[0].casefold() == name]
    counts = defaultdict(int)
    for cat in cats: counts[feature(cat)] += 1
    assert len(cats) == int(forecast[name]["total"]), (name, "total")
    for key in features: assert counts[key] == int(forecast[name][key]), (name, key)
print(f"PASS: {len(wanted)} titles and category counts; identity and unlinked entries not verified")
