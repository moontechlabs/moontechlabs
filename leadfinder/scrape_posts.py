"""Schritt 2: relevanteste oeffentliche Gruppen auswaehlen und deren Posts laden."""
import csv
import json
import os
import re

from apify import run_actor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")

STRONG = ["network marketing", "mlm", "direct selling", "work from home", "home business",
          "side hustle", "business opportunit", "online business"]
MEDIUM = ["entrepreneur", "business network", "small business", "marketing"]


def group_score(g):
    text = f"{g.get('name') or ''} {g.get('description') or ''}".lower()
    s = 3 * sum(k in text for k in STRONG) + sum(k in text for k in MEDIUM)
    if re.search(r"south africa|\bsa\b|johannesburg|joburg|pretoria|cape town|durban|gauteng|kzn", text):
        s += 2
    return s


def main():
    cfg = json.load(open(os.path.join(HERE, "config.json")))
    groups = json.load(open(os.path.join(OUT, "groups_raw.json")))
    ok = [g for g in groups if g.get("privacy") == "public"
          and (g.get("memberCount") or 0) >= cfg["group_min_members"]]
    for g in ok:
        g["relevance"] = group_score(g)
    ok.sort(key=lambda g: (g["relevance"], g.get("memberCount") or 0), reverse=True)

    with open(os.path.join(OUT, "groups.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["relevance", "members", "name", "url", "query"])
        for g in ok:
            w.writerow([g["relevance"], g.get("memberCount"), g.get("name"), g["url"], g.get("query")])

    top = ok[:cfg["posts_top_groups"]]
    print("Ausgewaehlte Gruppen:")
    for g in top:
        print(f"  [{g['relevance']}] {g.get('memberCount')} | {g.get('name')}")

    items = run_actor("apify/facebook-groups-scraper", {
        "startUrls": [{"url": g["url"]} for g in top],
        "resultsLimit": cfg["posts_per_group"],
        "viewOption": "CHRONOLOGICAL",
    }, max_charge_usd=cfg["budget_usd_per_step"])
    path = os.path.join(OUT, "posts_raw.json")
    old = json.load(open(path)) if os.path.exists(path) else []
    seen = {p.get("id") for p in old}
    new = [p for p in items if p.get("id") not in seen]
    json.dump(old + new, open(path, "w"), ensure_ascii=False)
    print(f"{len(items)} Posts geladen, {len(new)} neu, {len(old) + len(new)} gesamt -> output/posts_raw.json")


if __name__ == "__main__":
    main()
