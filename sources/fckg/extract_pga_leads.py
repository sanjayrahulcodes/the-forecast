"""Extract source-specific PGA winner leads, not verified model features."""
import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = "https://github.com/SteveHedden/fckg/blob/main/data/instances/pga_nominations.ttl"

def extract_leads(text):
    leads = []
    for block in text.split("\n\n"):
        if "msh:Category_pga_Best_Theatrical_Motion_Picture" not in block or "msh:winner true" not in block:
            continue
        nomination = re.search(r"^(msh:Nomination_\S+)\s+a\s+msh:Nomination", block.strip())
        year = re.search(r'msh:yearFilm "(\d{4})"', block)
        label = re.search(r'rdfs:label "(.+)"\s*;', block)
        film = re.search(r'msh:hasFilm msh:(Film_\S+)\s*;', block)
        if not all((nomination, year, label, film)):
            raise ValueError("Unparsed winning nomination block")
        y = int(year.group(1))
        if 1996 <= y <= 2025:
            leads.append(dict(
                film_year=y, proposed_ceremony_year=y+1,
                nomination_uri=nomination.group(1), source_label=label.group(1),
                film_uri=film.group(1), source=SOURCE,
                status="secondary lead; year mapping, identity and result availability unverified"))
    if not leads or len({r["nomination_uri"] for r in leads}) != len(leads):
        raise ValueError("Empty or duplicate nomination URI")
    counts = Counter((r["film_year"], r["film_uri"]) for r in leads)
    for r in leads:
        r["same_film_year_records"] = counts[(r["film_year"], r["film_uri"])]
    return sorted(leads, key=lambda r: (r["film_year"], r["film_uri"], r["nomination_uri"]))

def main():
    leads = extract_leads((ROOT / "pga_nominations.ttl").read_text(encoding="utf-8"))
    with (ROOT / "pga_winner_leads.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(leads[0]))
        w.writeheader()
        w.writerows(leads)
    print("Secondary records:", len(leads), "duplicate-key records:", sum(r["same_film_year_records"] > 1 for r in leads))

if __name__ == "__main__":
    main()
