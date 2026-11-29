"""Schritt 3: Autoren der Posts zu Leads zusammenfassen und bewerten."""
import csv
import json
import os
import re
from collections import defaultdict
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")

COMPANIES = ["herbalife", "forever living", "amway", "avon", "tupperware", "justine",
             "table charm", "kaya", "aim global", "longrich", "edmark", "bwom", "nutriplus",
             "isagenix", "younique", "it works global", "doterra", "young living", "arbonne", "monat",
             "kyani", "qnet", "farmasi", "embo", "kaltamal", "zurvita", "nhakanomics",
             "stickrock"]
LEADER = ["looking for leaders", "join my team", "build a team", "my team", "team leader",
          "downline", "upline", "compensation plan", "recruit", "partners wanted",
          "looking for serious", "duplicate", "mentor"]


def rx(words):
    return [(w, re.compile(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])")) for w in words]


def hits(patterns, text):
    return sorted({w for w, p in patterns if p.search(text)})


def profile_url(uid, group_id):
    if uid.isdigit():
        return f"https://www.facebook.com/profile.php?id={uid}"
    return ""


def main():
    cfg = json.load(open(os.path.join(HERE, "config.json")))
    loc_p = rx(sorted(set(cfg["location_keywords"])))
    mlm_p = rx(cfg["mlm_keywords"])
    comp_p = rx(COMPANIES)
    lead_p = rx(LEADER)
    posts = json.load(open(os.path.join(OUT, "posts_raw.json")))
    now = datetime.now(timezone.utc)

    people = defaultdict(lambda: {"posts": [], "groups": set()})
    for p in posts:
        u = p.get("user") or {}
        uid = u.get("id")
        if not uid:
            continue
        text = p.get("text") or ""
        if p.get("sharedPost"):
            text += "\n" + (p["sharedPost"].get("text") or "")
        person = people[uid]
        person["name"] = u.get("name")
        person["groups"].add(p.get("groupTitle"))
        person["posts"].append({
            "text": text, "url": p.get("url"), "time": p.get("time"),
            "eng": (p.get("likesCount") or 0) + 2 * (p.get("commentsCount") or 0),
        })

    rows = []
    for uid, d in people.items():
        alltext = " ".join(x["text"] for x in d["posts"]).lower()
        mlm = hits(mlm_p, alltext)
        comp = hits(comp_p, alltext)
        lead = hits(lead_p, alltext)
        loc = hits(loc_p, alltext)
        latest = max((x["time"] for x in d["posts"] if x["time"]), default=None)
        days = (now - datetime.fromisoformat(latest.replace("Z", "+00:00"))).days if latest else 999
        eng = sum(x["eng"] for x in d["posts"])

        signal = min(len(mlm), 6) * 2 + len(comp) * 4 + min(len(lead), 4) * 3
        activity = (min(len(loc), 3) * 2 + min(len(d["posts"]), 5) * 2
                    + (len(d["groups"]) - 1) * 3 + min(eng, 50) // 5
                    + (5 if days <= 14 else 3 if days <= 30 else 1 if days <= 90 else 0))
        # ohne Network-Marketing-Signal zaehlt Aktivitaet nur halb
        score = signal + (activity if signal else activity // 2)

        if comp or lead or {"network marketing", "networkmarketing", "mlm", "direct selling"} & set(mlm):
            typ = "Network-Marketer"
        elif mlm:
            typ = "Business-Opportunity / Home-Business"
        else:
            typ = "Sonstiges"

        best = max(d["posts"], key=lambda x: (len(hits(mlm_p, x["text"].lower())), x["eng"]))
        rows.append({
            "score": score,
            "typ": typ,
            "name": d["name"],
            "profil": profile_url(uid, None),
            "beispiel_post": best["url"],
            "posts": len(d["posts"]),
            "gruppen": " | ".join(sorted(g for g in d["groups"] if g)),
            "firmen": ", ".join(comp),
            "leader_signale": ", ".join(lead),
            "mlm_begriffe": ", ".join(mlm),
            "orte": ", ".join(loc),
            "letzter_post_tage": days,
            "engagement": eng,
            "auszug": re.sub(r"\s+", " ", best["text"])[:280],
        })

    rows.sort(key=lambda r: r["score"], reverse=True)
    path = os.path.join(OUT, "leads.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(rows)

    by = defaultdict(int)
    for r in rows:
        by[r["typ"]] += 1
    print(f"{len(rows)} Personen -> {path}")
    for k, v in by.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
