# Lead-Finder Facebook (Südafrika / Network Marketing)

Findet Network-Marketer, die auf Facebook aktiv sind, über öffentliche Gruppen.

1. `find_groups.py`: sucht öffentliche Gruppen zu den Suchbegriffen in `config.json` (Apify: `datahamster/facebook-groups-search`)
2. `scrape_posts.py`: bewertet die Gruppen nach Relevanz und lädt die neuesten Posts der Top-Gruppen (Apify: `apify/facebook-groups-scraper`)
3. `score_leads.py`: fasst die Posts pro Autor zusammen und bewertet die Autoren nach Signalen (MLM-Firmen, Begriffe wie „join my team“, Ort, Aktivität). Ergebnis: `output/leads.csv`

Alles auf einmal:

```bash
python3 run_all.py
```

Den Token liest das Skript aus `APIFY_TOKEN`. In der Cloud-Session fügt der Proxy ihn automatisch ein.
Stellschrauben in `config.json`: Suchbegriffe, Anzahl Gruppen und Posts sowie das Kostenlimit pro Schritt (`budget_usd_per_step`).

`output/` ist per `.gitignore` von Git ausgeschlossen, weil dort personenbezogene Daten liegen.
