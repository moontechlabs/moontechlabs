"""Schritt 1: oeffentliche Facebook-Gruppen zu den Suchbegriffen finden."""
import csv
import json
import os

from apify import run_actor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")


def main():
    cfg = json.load(open(os.path.join(HERE, "config.json")))
    os.makedirs(OUT, exist_ok=True)
    items = run_actor("datahamster/facebook-groups-search", {
        "queries": cfg["group_search_queries"],
        "resultsPerQuery": cfg["group_results_per_query"],
        "fetchDetails": True,
        "maxItems": cfg["group_max_items"],
    }, max_charge_usd=cfg["budget_usd_per_step"])
    json.dump(items, open(os.path.join(OUT, "groups_raw.json"), "w"), indent=2, ensure_ascii=False)
    print(f"{len(items)} Gruppen gefunden -> output/groups_raw.json")


if __name__ == "__main__":
    main()
