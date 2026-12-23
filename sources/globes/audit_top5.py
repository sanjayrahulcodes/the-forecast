from pathlib import Path
from bs4 import BeautifulSoup
from collections import defaultdict
import csv
source = Path("sources/globes/2027_nominations.html")
soup = BeautifulSoup(source.read_text(encoding="utf-8"), "html.parser")
wanted = {"la bola negra", "the invite", "wild horse nine", "the debut", "the odyssey"}
rows = []
for award in soup.select(".c-nominations__award"):
    heading = award.select_one(".c-nominations-category__heading")
    if not heading:
        continue
    for nominee in award.select(".c-nomination-category-nominee"):
        for film in nominee.select("a[href*='/film/']"):
            name = film.get_text(" ", strip=True)
            if name.casefold() in wanted:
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
    assert len(categories) == int(expected["total"]), (name, "total")
    for key in features:
        assert counts[key] == int(expected[key]), (name, key, counts[key], expected[key])
print("PASS: top-five totals and category features match forecast_2027.csv")
