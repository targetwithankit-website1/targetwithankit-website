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
# newest first: the latest official event (notification / admit card / answer key / result date) that has already happened
import re as _re
_HM = {'जनवरी':1,'फरवरी':2,'फ़रवरी':2,'मार्च':3,'अप्रैल':4,'मई':5,'जून':6,'जुलाई':7,'अगस्त':8,'सितंबर':9,'सितम्बर':9,'अक्टूबर':10,'नवंबर':11,'नवम्बर':11,'दिसंबर':12,'दिसम्बर':12}
_DRE = _re.compile(r'(\d{1,2})\s+(' + '|'.join(_HM) + r')\s+(\d{4})')
def _latest(v):
    seen = []
    for _, val in v["dates"]:
        for d, m, y in _DRE.findall(str(val)):
            try: seen.append(datetime.date(int(y), _HM[m], int(d)))
            except ValueError: pass
    if v.get("updated"):
        try: seen.append(datetime.date.fromisoformat(str(v["updated"])[:10]))
        except ValueError: pass
    past = [d for d in seen if d <= _now]
    return max(past) if past else None
for v in VACANCIES:
    v["_latest"] = _latest(v)
    v["_new"] = bool(v["_latest"] and (_now - v["_latest"]).days <= 3)
def cats_of(v):
    """A notice can appear in more than one category: its own, any in "also", and UP teaching/police notices also under UP Govt Jobs."""
    c = [v.get("cat", "")] + list(v.get("also") or [])
    if v.get("cat") in ("teaching", "police") and _re.search(r"उत्तर प्रदेश|इलाहाबाद", v.get("org", "")): c.append("up")
    return set(c)
VACANCIES.sort(key=lambda v: (-(v["_latest"].toordinal() if v["_latest"] else 0), v.get("order", 99), v["slug"]))

_p = _j("pyq.json")
PYQ_UPTET = [(x["level"], x["dates"]) for x in _p["uptet_papers"]]
FREE_TESTS = [(x["id"], x["slug"], x["name"], "g" if x.get("teacher","").startswith("Gargi") else "a") for x in _p["free_tests"]]
OFFICIAL = [(x["name"], x["url"]) for x in _p["official"]]
COURSES = _j("courses.json")
TESTS = _j("tests.json")
