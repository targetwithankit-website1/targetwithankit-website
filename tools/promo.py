# -*- coding: utf-8 -*-
"""Smart batch pop-up: shows the Appx batch/test that matches what the student is reading or searching."""
import json, re
RULES = [  # (regex on course/test name, keywords that trigger it)
 (r"MP TET", ["mp tet","mptet","वर्ग 3","मध्य प्रदेश","madhya pradesh","esb"]),
 (r"SUPER ?TET", ["super tet","supertet","सुपर टेट","सहायक अध्यापक","12,405","upessc"]),
 (r"UP TET|UPTET", ["uptet","up tet","यूपीटेट","टीईटी","tet","शिक्षक पात्रता","ctet","शिक्षक भर्ती"]),
 (r"TGT|LT Grade|DSSSB", ["tgt","lt grade","dsssb","प्रवक्ता","pgt","upessc"]),
 (r"UPSI|दरोगा|SI ", ["upsi","up si","दरोगा","sub inspector","सब-इंस्पेक्टर","sub-inspector","पुलिस"]),
 (r"Police|कांस्टेबल", ["police","पुलिस","constable","कांस्टेबल","uppbpb","upprpb"]),
 (r"UPSSSC|PCS", ["upsssc","lower pcs","लोअर pcs","vdo","vpo","lekhpal","लेखपाल","pet","इंटर स्तर","uppsc","ro/aro","ro aro"]),
 (r"सैनिक|Sainik|RANKERS", ["sainik","सैनिक","aissee","rankers","mission school"]),
 (r"ANM|फार्मासिस्ट|Pharmacist", ["anm","pharmacist","फार्मासिस्ट","नर्स"]),
]
def build_js(APP, courses, tests):
    items = []
    for c in courses:
        if c.get("hidden"): continue
        cat = c.get("category","")
        items.append({"t":"batch","name":c["name"],"price":c.get("price"),"url":f'{APP}/courses/{int(c["id"])}-{c["slug"]}',
                      "img":"gargi-maam.webp" if cat=="शिक्षक भर्ती" else "ankit-sir.webp","new":bool(c.get("new"))})
    for t in tests:
        if t.get("hidden"): continue
        items.append({"t":"test","name":t["name"],"price":t.get("price"),"url":f'{APP}/test-series/{int(t["id"])}-{t["slug"]}',
                      "img":"gargi-maam.webp" if t.get("teacher","").startswith("Gargi") else "ankit-sir.webp","new":False})
    for it in items:
        kw=set()
        for rx,keys in RULES:
            if re.search(rx, it["name"], re.I): kw.update(keys)
        it["k"]=sorted(kw)
    data=json.dumps(items, ensure_ascii=False)
    return r"""/* Target with Ankit — smart batch pop-up */
(function(){
var I=""" + data + r""";
var KEY='twaPopX';
function store(){try{return window.sessionStorage}catch(e){return null}}
function closedRecently(){var s=store();if(!s)return false;try{var t=+s.getItem(KEY)||0;return Date.now()-t<20*60*1000}catch(e){return false}}
function mark(){var s=store();if(!s)return;try{s.setItem(KEY,String(Date.now()))}catch(e){}}
function score(text){text=(' '+text+' ').toLowerCase();return I.map(function(it){var sc=0;it.k.forEach(function(k){if(text.indexOf(k.toLowerCase())>-1)sc+=k.length>3?2:1});if(it.t==='batch')sc+=0.5;return{it:it,sc:sc}}).filter(function(x){return x.sc>0.5}).sort(function(a,b){return b.sc-a.sc}).map(function(x){return x.it})}
function base(){var s=document.querySelector('script[src*="promo.js"]');return s?s.getAttribute('src').replace(/promo\.js.*$/,''):'assets/'}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
var box=null,shownFor='';
function show(list,why){if(!list.length)return;list=list.slice(0,2);var sig=list.map(function(x){return x.url}).join('|');if(sig===shownFor)return;shownFor=sig;
 if(!box){box=document.createElement('div');box.className='twap';box.setAttribute('role','dialog');box.setAttribute('aria-label','आपके लिए बैच');document.body.appendChild(box)}
 var b=base();
 box.innerHTML='<button class="twax" type="button" aria-label="बंद करें">×</button><div class="twah">'+esc(why)+'</div>'+list.map(function(it){return '<a class="twai" href="'+esc(it.url)+'"><span class="twaim"><img src="'+b+esc(it.img)+'" alt="" loading="lazy"></span><span class="twat"><small>'+(it.t==='batch'?'बैच':'टेस्ट सीरीज़')+(it.new?' · नया':'')+'</small><b>'+esc(it.name)+'</b><em>'+(it.price?'₹'+Number(it.price).toLocaleString('en-IN'):'')+' <span>अभी जुड़ें →</span></em></span></a>'}).join('');
 box.classList.add('on');box.querySelector('.twax').onclick=function(){box.classList.remove('on');mark()};}
function pageText(){var h=document.querySelector('h1');return document.title+' '+(h?h.textContent:'')+' '+(document.querySelector('meta[name=description]')||{}).content}
document.addEventListener('DOMContentLoaded',function(){
 var css=document.createElement('style');css.textContent='.twap{position:fixed;left:16px;bottom:16px;z-index:45;width:min(380px,calc(100vw - 100px));background:#fff;border-radius:18px;box-shadow:0 24px 50px -16px rgba(19,49,92,.55);border:2px solid #D7193A;padding:12px 12px 10px;transform:translateY(130%);opacity:0;transition:transform .45s cubic-bezier(.2,1.2,.4,1),opacity .3s;font-family:Mukta,system-ui,sans-serif}.twap.on{transform:none;opacity:1}.twax{position:absolute;right:6px;top:4px;width:34px;height:34px;border:0;background:none;font-size:24px;color:#5b6680;cursor:pointer}.twah{font-weight:800;color:#D7193A;font-size:14px;margin:0 30px 6px 4px}.twai{display:flex;gap:10px;align-items:center;text-decoration:none;color:#13315C;background:#FFF3EA;border-radius:12px;padding:6px 10px 6px 6px;margin-top:6px}.twai:nth-of-type(2){background:#EAF5FF}.twaim{flex:none;width:52px;height:52px;border-radius:50%;overflow:hidden;background:#fff;display:flex;align-items:flex-end;justify-content:center}.twaim img{width:100%;height:auto;margin-bottom:-3px}.twat{display:flex;flex-direction:column;min-width:0}.twat small{font-size:12px;color:#5b6680;font-weight:700}.twat b{font-size:15px;line-height:1.25}.twat em{font-style:normal;font-weight:800;color:#D7193A;font-size:15px}.twat em span{color:#13315C;font-size:13px;margin-left:6px}@media(max-width:600px){.twap{left:8px;bottom:8px;width:calc(100vw - 84px)}}@media (prefers-reduced-motion:reduce){.twap{transition:none}}';document.head.appendChild(css);
 if(!closedRecently()){var m=score(pageText());if(!m.length&&!/index\.html$|\/$/.test(location.pathname))m=I.filter(function(x){return x.t==='batch'&&x.new});
  if(m.length){var fired=false;var go=function(){if(fired)return;fired=true;show(m,'आपकी तैयारी के लिए — Target with Ankit')};setTimeout(go,7000);window.addEventListener('scroll',function(){if(window.scrollY>window.innerHeight*0.6)go()},{passive:true})}}
 var tmr;document.addEventListener('input',function(e){var el=e.target;if(!el||!el.matches||!el.matches('input[type=search],input.srch'))return;clearTimeout(tmr);tmr=setTimeout(function(){var q=el.value.trim();if(q.length<2)return;var m=score(q);if(m.length)show(m,'“'+q+'” की तैयारी के लिए हमारे बैच')},500)});
});
})();
"""
