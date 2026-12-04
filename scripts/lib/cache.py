"""Tiny file cache: ~/.cache/europe-cooking/<sha1(url)>.json (override with EUROPE_COOKING_CACHE)."""
import hashlib
import json
import os
import time

DIR = os.environ.get("EUROPE_COOKING_CACHE",
                     os.path.join(os.path.expanduser("~"), ".cache", "europe-cooking"))
ENABLED = True
DAY = 86400


def _path(url):
    return os.path.join(DIR, hashlib.sha1(url.encode()).hexdigest() + ".json")


def get(url, ttl):
    if not ENABLED:
        return None
    try:
        with open(_path(url), encoding="utf-8") as f:
            rec = json.load(f)
        if time.time() - rec["t"] < ttl:
            return rec["d"]
    except (OSError, ValueError, KeyError):
        pass
    return None


def put(url, data):
    if not ENABLED:
        return
    try:
        os.makedirs(DIR, exist_ok=True)
        with open(_path(url), "w", encoding="utf-8") as f:
            json.dump({"t": time.time(), "d": data}, f, ensure_ascii=False)
    except OSError:
        pass
