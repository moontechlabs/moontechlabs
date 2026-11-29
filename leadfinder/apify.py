"""Minimal Apify API client (requests only).

Auth: if APIFY_TOKEN is set it is sent as a Bearer header. In the cloud
session the proxy injects the token automatically, so it can stay unset.
"""
import os
import time

import requests

API = "https://api.apify.com/v2"


def _headers():
    token = os.environ.get("APIFY_TOKEN")
    return {"Authorization": f"Bearer {token}"} if token else {}


def run_actor(actor_id, run_input, max_charge_usd=None, poll_secs=10):
    """Start an actor, wait for it to finish, return the dataset items."""
    actor = actor_id.replace("/", "~")
    params = {}
    if max_charge_usd is not None:
        params["maxTotalChargeUsd"] = max_charge_usd
    r = requests.post(f"{API}/acts/{actor}/runs", json=run_input,
                      params=params, headers=_headers(), timeout=60)
    r.raise_for_status()
    run = r.json()["data"]
    print(f"[apify] {actor_id} run {run['id']} gestartet")

    while run["status"] in ("READY", "RUNNING"):
        time.sleep(poll_secs)
        r = requests.get(f"{API}/actor-runs/{run['id']}", headers=_headers(), timeout=60)
        r.raise_for_status()
        run = r.json()["data"]
    usd = (run.get("usageTotalUsd") or 0)
    print(f"[apify] {actor_id} -> {run['status']} (Kosten ca. ${usd:.3f})")
    if run["status"] != "SUCCEEDED":
        print(f"[apify] Warnung: Run endete mit {run['status']}, nutze Teilergebnisse")

    r = requests.get(f"{API}/datasets/{run['defaultDatasetId']}/items",
                     params={"clean": "true", "format": "json"},
                     headers=_headers(), timeout=120)
    r.raise_for_status()
    return r.json()
