# -*- coding: utf-8 -*-
"""Loads website content from data/*.json (edited via the admin panel)."""
import json, glob, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
def _j(p): return json.load(open(os.path.join(DATA, p), encoding="utf-8"))

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
_now = datetime.datetime.now(IST).date()
MON = ["जनवरी","फरवरी","मार्च","अप्रैल","मई","जून","जुलाई","अगस्त","सितंबर","अक्टूबर","नवंबर","दिसंबर"]
UPDATED = _now.isoformat()
UPDATED_HI = f"{_now.day} {MON[_now.month-1]} {_now.year}"
SITE = "https://targetwithankit.com"
APP = "https://app.targetwithankit.com"

VACANCIES = []
for f in glob.glob(os.path.join(DATA, "vacancies", "*.json")):
    v = json.load(open(f, encoding="utf-8"))
    if v.get("hidden"): continue
    v["dates"] = [(x["label"], x["value"]) for x in v.get("dates", [])]
    v["details"] = [(x["label"], x["value"]) for x in v.get("details", [])]
    v["ours"] = [(x["title"], x["url"]) for x in v.get("ours", [])]
    v["source"] = (v.get("source_name", ""), v.get("source_url", ""))
    VACANCIES.append(v)
VACANCIES.sort(key=lambda v: (v.get("order", 99), v["slug"]))

_p = _j("pyq.json")
PYQ_UPTET = [(x["level"], x["dates"]) for x in _p["uptet_papers"]]
FREE_TESTS = [(x["id"], x["slug"], x["name"], "g" if x.get("teacher","").startswith("Gargi") else "a") for x in _p["free_tests"]]
OFFICIAL = [(x["name"], x["url"]) for x in _p["official"]]
COURSES = _j("courses.json")
TESTS = _j("tests.json")
