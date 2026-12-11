# -*- coding: utf-8 -*-
import json, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N="राष्ट्रीय"; I="अंतरराष्ट्रीय"; EC="अर्थव्यवस्था व बैंकिंग"; AP="नियुक्ति"; AW="पुरस्कार"; DF="रक्षा"; ST="विज्ञान व तकनीक"; SP="खेल"; DAY="महत्वपूर्ण दिवस"; RP="रिपोर्ट व सूचकांक"; BK="पुस्तकें"; SN="राज्य"; OB="निधन"; EN="पर्यावरण"; SC="योजना व पहल"; HL="स्वास्थ्य"; ED="शिक्षा"
CATS=[N,I,EC,SC,AP,AW,DF,ST,SP,RP,EN,HL,ED,SN,BK,DAY,OB]
_items=[]
IMG={}
DETAIL={}
for f in glob.glob(os.path.join(ROOT,"data","ca","*.json")):
    x=json.load(open(f,encoding="utf-8"))
    if x.get("hidden"): continue
    slug=x.get("slug") or os.path.splitext(os.path.basename(f))[0]
    if str(x.get("detail") or "").strip():
        DETAIL[slug]=str(x["detail"]).strip()
    if str(x.get("image") or "").strip():
        IMG[slug]=(str(x["image"]).strip(), str(x.get("image_credit") or "").strip(), str(x.get("image_link") or "").strip())
    _items.append((float(x.get("priority") or 0), slug, str(x["date"])[:10], x["category"], x["title"], [str(p) for p in (x.get("points") or []) if str(p).strip()]))
_items.sort(key=lambda t:(t[2], t[0], t[1]), reverse=True)
CA=[(s,d,c,t,p) for _,s,d,c,t,p in _items]
QUIZ=[(q["q"],q["options"],q["answer"]) for q in json.load(open(os.path.join(ROOT,"data","quiz.json"),encoding="utf-8"))]
