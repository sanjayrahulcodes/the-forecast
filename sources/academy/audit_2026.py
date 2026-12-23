"""Limited audit of 2026 nominees and Academy nomination features against a browser-saved ceremony page."""
from pathlib import Path
import html, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from nominee_model import build_data, FEATURES
ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "sources/academy/2026_browser.html").read_text(encoding="utf-8")
chunks = re.split(r'<div data-term-id="\d+" class="paragraph paragraph--type--award-category paragraph--view-mode--default">', source)
def values(chunk, field):
    return [html.unescape(re.sub(r"<[^>]+>", "", s)).strip() for s in re.findall(r'field--name-' + field + r'[^>]*>(.*?)</div>', chunk, re.S)]
records = defaultdict(Counter)
for chunk in chunks[1:]:
    categories = values(chunk, "field-award-category-oscars")
    if len(categories) != 1:
        raise ValueError(f"Unexpected categories: {categories}")
    for film in values(chunk, "field-award-film"):
        records[film][categories[0]] += 1
by_category = {values(c, "field-award-category-oscars")[0]: c for c in chunks[1:]}
if len(by_category) != 24:
    raise ValueError("Unexpected category count")
# In these two categories the page stores the song or country in the film field.
def same_honoree(category, a, b):
    return any(a in p and b in p for p in by_category[category].split("paragraph--type--award-honoree"))
if not same_honoree("Music (Original Song)", "I Lied To You", "from Sinners;"):
    raise ValueError("Song mapping missing")
if not same_honoree("International Feature Film", "Norway", "Sentimental Value"):
    raise ValueError("International film mapping missing")
records["Sinners"]["Music (Original Song)"] += 1
records["Sentimental Value"]["International Feature Film"] += 1
if not same_honoree("International Feature Film", "Brazil", "The Secret Agent"):
    raise ValueError("International film mapping missing")
records["The Secret Agent"]["International Feature Film"] += 1
picture = {f for f, c in records.items() if c["Best Picture"]}
bp = by_category["Best Picture"]
match = re.search(r'field--name-field-honoree-type winner">Winner</div>.*?field--name-field-award-film[^>]*>(.*?)</div>', bp, re.S)
if not match:
    raise ValueError("Winner missing")
official_winner = html.unescape(match.group(1)).strip()
def check(model):
    model = model[model.year == 2026]
    errors = []
    if set(model.Film) != picture or len(model) != len(picture):
        errors.append("Best Picture nominee set differs")
    for row in model.itertuples():
        c = records[row.Film]
        expected = [sum(c.values()), c["Directing"], c["Film Editing"], sum(v for k, v in c.items() if k.startswith("Writing")), sum(v for k, v in c.items() if k.startswith(("Actor", "Actress")))]
        actual = [getattr(row, k) for k in FEATURES]
        if expected != actual:
            errors.append(f"{row.Film}: official {expected}; model {actual}")
    if list(model.loc[model.winner == 1, "Film"]) != [official_winner]:
        errors.append("Winner differs")
    if errors:
        raise ValueError("; ".join(errors))
if __name__ == "__main__":
    check(build_data())
    print("PASS: 2026 nominee titles, winner and five model feature counts match the saved Academy page.")

