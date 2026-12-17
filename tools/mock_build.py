# Date/shift-wise previous-year papers as online mock tests (Hindi + English)
# data/mock/*.json -> mock/<slug>.html  +  <exam-index>.html (e.g. ssc-gd-previous-year-paper.html)
import json, os, glob

EXAMS = {
    "SSC GD": {"index": "ssc-gd-previous-year-paper.html",
               "title": "SSC GD Previous Year Paper — तिथि व पाली-वार ऑनलाइन मॉक टेस्ट (हिंदी + English)",
               "h1": "SSC GD Previous Year Paper — तिथि व पाली-वार मॉक टेस्ट",
               "desc": "SSC GD कांस्टेबल परीक्षा के असली पिछले प्रश्न-पत्र, तिथि और पाली के अनुसार ऑनलाइन मॉक टेस्ट के रूप में — 80 प्रश्न, 60 मिनट, +2/−0.25 अंकन, हिंदी व English दोनों भाषाओं में, हर प्रश्न का हल व व्याख्या के साथ। बिल्कुल फ्री।",
               "lead": "SSC GD कांस्टेबल परीक्षा में पूछे गए असली प्रश्न — हर पाली का पूरा पेपर असली परीक्षा जैसे टाइमर और अंकन के साथ हल करें। टेस्ट जमा करते ही स्कोर, सही उत्तर और हर प्रश्न की आसान व्याख्या हिंदी व English में।"},
}

def load(root):
    out = []
    for f in sorted(glob.glob(os.path.join(root, "data", "mock", "*.json"))):
        m = json.load(open(f, encoding="utf-8"))
        if not m.get("hidden"): out.append(m)
    out.sort(key=lambda m: (m["exam"], -m["year"], m["date"], m["shift"]))
    return out

MCSS = """<style>
.mk-info{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}.mk-info span{background:#fff;border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-weight:700;font-size:14px}
.mk-start{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px 20px;margin:18px 0}
.mk-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:8px 0}.mk-row b{min-width:150px}
.mk-seg{display:inline-flex;border:2px solid var(--navy);border-radius:999px;overflow:hidden}.mk-seg button{border:0;background:#fff;color:var(--navy);padding:7px 16px;font:700 15px "Mukta",sans-serif;cursor:pointer}.mk-seg button[aria-pressed=true]{background:var(--navy);color:#fff}
.mk-go{background:#12a150;color:#fff;border:0;border-radius:999px;padding:12px 28px;font:800 17px "Mukta",sans-serif;cursor:pointer;margin-top:8px}.mk-go:hover{background:#0b7a3b}
.mk-btn{background:#fff;color:var(--navy);border:2px solid var(--navy);border-radius:999px;padding:7px 16px;font:700 14.5px "Mukta",sans-serif;cursor:pointer}.mk-btn.pri{background:var(--navy);color:#fff}.mk-btn.rev{border-color:#7a3fb5;color:#7a3fb5}.mk-btn.sub{background:var(--red);border-color:var(--red);color:#fff}
#mk-test[hidden],#mk-res[hidden]{display:none}#mk-test,#mk-res{scroll-margin-top:80px}body.mk-on .twap,body.mk-on .cab{display:none!important}@media(max-width:820px){.mk-bar{top:66px}}
.mk-bar{position:sticky;top:72px;z-index:5;background:var(--navy);color:#fff;border-radius:12px;padding:8px 14px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin:14px 0}
.mk-bar .t{font:600 24px "Teko",sans-serif;letter-spacing:.5px}.mk-bar .mk-seg{border-color:#fff}.mk-bar .mk-seg button{padding:4px 12px;font-size:14px}
.mk-tabs{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.mk-tabs button{border:1px solid var(--line);background:#fff;border-radius:8px;padding:5px 10px;font:700 13.5px "Mukta",sans-serif;cursor:pointer}.mk-tabs button[aria-pressed=true]{background:var(--gold);border-color:var(--gold)}
.mk-grid{display:grid;grid-template-columns:1fr 260px;gap:16px}@media(max-width:820px){.mk-grid{grid-template-columns:1fr}}
.mk-q{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px 18px}.mk-qn{font-weight:800;color:var(--mute);font-size:14px;margin-bottom:6px}
.mk-qt{font-size:18px;line-height:1.6;white-space:pre-line;margin:0 0 10px}.mk-q img{max-width:100%;height:auto;display:block;margin:8px 0}
.mk-pass{background:var(--cream);border-radius:12px;padding:10px 14px;font-size:15px;line-height:1.6;margin-bottom:10px}
.mk-opts{list-style:none;padding:0;margin:10px 0;display:grid;gap:8px}.mk-opts button{width:100%;text-align:left;background:#fff;border:2px solid var(--line);border-radius:12px;padding:10px 14px;font:600 16.5px "Mukta",sans-serif;cursor:pointer;display:flex;gap:10px;align-items:center}
.mk-opts button:hover{border-color:var(--navy)}.mk-opts button[aria-pressed=true]{border-color:var(--navy);background:#eaf2ff}.mk-opts i{font-style:normal;font-weight:800;color:var(--navy);min-width:22px}.mk-opts img{margin:0;max-height:140px}
.mk-nav{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.mk-pal{background:#fff;border:1px solid var(--line);border-radius:16px;padding:12px}.mk-pal h3{margin:0 0 8px;font-size:15px}.mk-pal .g{display:grid;grid-template-columns:repeat(8,1fr);gap:5px}
.mk-pal .g button{aspect-ratio:1;border:1px solid var(--line);background:#f4f4f4;border-radius:8px;font:700 12.5px "Mukta",sans-serif;cursor:pointer;padding:0}
.mk-pal .g .an{background:#12a150;color:#fff;border-color:#12a150}.mk-pal .g .rv{background:#7a3fb5;color:#fff;border-color:#7a3fb5}.mk-pal .g .vs{background:#fde2e2;border-color:#e88}.mk-pal .g .cur{outline:3px solid var(--gold)}
.mk-leg{font-size:12.5px;color:var(--mute);margin-top:8px;line-height:1.7}.mk-leg s{display:inline-block;width:11px;height:11px;border-radius:3px;text-decoration:none;vertical-align:middle;margin:0 3px 0 8px}
.mk-score{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:14px 0}.mk-score div{background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px;text-align:center}.mk-score b{display:block;font:600 34px "Teko",sans-serif;color:var(--navy)}
.mk-sol{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:10px 0}.mk-sol.ok{border-left:6px solid #12a150}.mk-sol.no{border-left:6px solid var(--red)}.mk-sol.sk{border-left:6px solid #999}
.mk-sol ol{margin:6px 0;padding-left:24px}.mk-sol li.c{color:#0b7a3b;font-weight:800}.mk-sol li.w{color:var(--red);text-decoration:line-through}.mk-sol li img{max-height:110px;vertical-align:middle}
.mk-exp{background:#f3fbf6;border-radius:10px;padding:8px 12px;margin-top:6px;font-size:15.5px;line-height:1.6}
.mk-list details{background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px 16px;margin:10px 0}.mk-list summary{font-weight:800;cursor:pointer}.mk-list ol{padding-left:22px}.mk-list li{margin:10px 0;white-space:pre-line}.mk-list ul{list-style:upper-alpha;padding-left:22px;white-space:normal}
.mkt th{width:auto}.mkt td,.mkt th{text-align:center}.mkt td:first-child{text-align:left}
.mk-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;margin:12px 0 20px}.mk-cards a{display:block;background:#fff;border:1px solid var(--line);border-left:6px solid var(--gold);border-radius:14px;padding:12px 16px;text-decoration:none;color:var(--ink,#111)}.mk-cards a:hover{border-color:var(--navy)}.mk-cards b{display:block;color:var(--navy);font-size:17px}.mk-cards span{font-size:14px;color:var(--mute)}
</style>"""

ENGINE = r"""<script>
(()=>{
const D=JSON.parse(document.getElementById('mkdata').textContent),P=document.body.dataset.p||'';
let L='hi',part='D-HI',Q=[],ans=[],rev=[],vis=[],cur=0,left=D.minutes*60,tm=null,done=false;
const $=s=>document.querySelector(s),T={hi:{q:'प्रश्न',of:'में से',next:'सेव करें और आगे',prev:'पीछे',mark:'रिव्यू के लिए चिह्नित करें',clr:'उत्तर हटाएँ',sub:'टेस्ट जमा करें',left:'बचा समय',ok:'सही',no:'गलत',sk:'छोड़े',sc:'आपका स्कोर',acc:'सटीकता',exp:'व्याख्या',your:'आपका उत्तर',none:'उत्तर नहीं दिया',conf:'क्या आप टेस्ट जमा करना चाहते हैं?',pal:'प्रश्न सूची',again:'फिर से हल करें',sec:'खंड',all:'सभी',wrongOnly:'केवल गलत/छोड़े',pass:'गद्यांश'},
en:{q:'Question',of:'of',next:'Save & Next',prev:'Previous',mark:'Mark for review',clr:'Clear',sub:'Submit test',left:'Time left',ok:'Correct',no:'Wrong',sk:'Skipped',sc:'Your score',acc:'Accuracy',exp:'Explanation',your:'Your answer',none:'Not answered',conf:'Submit the test?',pal:'Question palette',again:'Attempt again',sec:'Section',all:'All',wrongOnly:'Wrong/skipped only',pass:'Passage'}};
const tx=o=>o?(o[L]||o.hi||o.en||''):'';const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fmt=s=>esc(s).replace(/\[(.+?)\]/g,'<u>$1</u>');
function seg(el,cb){el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;el.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));cb(b.dataset.v)})}
document.querySelectorAll('.mk-lang').forEach(el=>seg(el,v=>{L=v;document.querySelectorAll('.mk-lang button').forEach(x=>x.setAttribute('aria-pressed',x.dataset.v===v));if(done)showRes();else if(Q.length)show()}));
seg($('#mk-part'),v=>part=v);
function build(){Q=[];D.sections.forEach(s=>{if(s.key.startsWith('D-')&&s.key!==part)return;s.q.forEach((q,i)=>Q.push(Object.assign({sec:s,ix:i},q)))});ans=Q.map(()=>-1);rev=Q.map(()=>false);vis=Q.map(()=>false)}
function opts(q){const o=q.o[L]||q.o.hi||q.o.en;return o.map((t,i)=>q.oimg?`<img src="${P+q.oimg[i]}" alt="${'ABCD'[i]}" loading="lazy">`:fmt(t))}
function qhtml(q){let h='';if(q.p){const ps=D.passages[q.p];h+=`<div class="mk-pass"><b>${T[L].pass}:</b> ${esc(ps[L]||ps.hi||ps.en)}</div>`}h+=`<p class="mk-qt">${fmt(tx(q.q))}</p>`;if(q.img)h+=`<img src="${P+q.img}" alt="" loading="lazy">`;return h}
function show(){const q=Q[cur];vis[cur]=true;const t=T[L];
$('#mk-tabs').innerHTML=D.sections.filter(s=>!s.key.startsWith('D-')||s.key===part).map(s=>{const f=Q.findIndex(x=>x.sec===s);return `<button type="button" data-i="${f}" aria-pressed="${q.sec===s}">${esc(s[L]||s.hi)}</button>`}).join('');
$('#mk-q').innerHTML=`<div class="mk-qn">${t.q} ${cur+1} ${t.of} ${Q.length} · ${esc(q.sec[L]||q.sec.hi)}</div>${qhtml(q)}<ol class="mk-opts">${opts(q).map((o,i)=>`<li><button type="button" data-o="${i}" aria-pressed="${ans[cur]===i}"><i>${'ABCD'[i]}</i><span>${o}</span></button></li>`).join('')}</ol>
<div class="mk-nav"><button type="button" class="mk-btn" data-a="prev">${t.prev}</button><button type="button" class="mk-btn rev" data-a="mark">${t.mark}</button><button type="button" class="mk-btn" data-a="clr">${t.clr}</button><button type="button" class="mk-btn pri" data-a="next">${t.next}</button><button type="button" class="mk-btn sub" data-a="sub">${t.sub}</button></div>`;
$('#mk-palh').textContent=t.pal;$('#mk-lt').textContent=t.left;
$('#mk-g').innerHTML=Q.map((x,i)=>`<button type="button" data-i="${i}" class="${rev[i]?'rv':ans[i]>=0?'an':vis[i]?'vs':''}${i===cur?' cur':''}">${i+1}</button>`).join('')}
function go(i){if(i>=0&&i<Q.length){cur=i;show();$('#mk-test').scrollIntoView({block:'start'})}}
$('#mk-q').addEventListener('click',e=>{const o=e.target.closest('[data-o]'),a=e.target.closest('[data-a]');
if(o){ans[cur]=+o.dataset.o;show()}
if(a){const k=a.dataset.a;if(k==='prev')go(cur-1);if(k==='next')cur<Q.length-1?go(cur+1):show();if(k==='mark'){rev[cur]=!rev[cur];cur<Q.length-1?go(cur+1):show()}if(k==='clr'){ans[cur]=-1;show()}if(k==='sub'&&confirmSub())finish()}});
function confirmSub(){const n=ans.filter(a=>a<0).length;return window.confirm(T[L].conf+(n?` (${n} ${T[L].sk})`:''))}
$('#mk-g').addEventListener('click',e=>{const b=e.target.closest('[data-i]');if(b)go(+b.dataset.i)});
$('#mk-tabs').addEventListener('click',e=>{const b=e.target.closest('[data-i]');if(b)go(+b.dataset.i)});
function tick(){left--;const m=Math.floor(left/60),s=left%60;$('#mk-time').textContent=String(m).padStart(2,'0')+':'+String(s).padStart(2,'0');if(left<=0)finish()}
$('#mk-go').addEventListener('click',()=>{build();cur=0;left=D.minutes*60;done=false;$('#mk-intro').hidden=true;document.body.classList.add('mk-on');$('#mk-res').hidden=true;$('#mk-test').hidden=false;show();clearInterval(tm);tm=setInterval(tick,1000);tick();$('#mk-test').scrollIntoView({block:'start'})});
let filt='all';
function finish(){clearInterval(tm);done=true;document.body.classList.remove('mk-on');$('#mk-test').hidden=true;$('#mk-res').hidden=false;showRes();$('#mk-res').scrollIntoView({block:'start'})}
function showRes(){const t=T[L];let c=0,w=0,s=0;const bys={};
Q.forEach((q,i)=>{const k=q.sec.key;bys[k]=bys[k]||{n:q.sec,c:0,w:0,s:0};if(ans[i]<0){s++;bys[k].s++}else if(ans[i]===q.a){c++;bys[k].c++}else{w++;bys[k].w++}});
const score=c*D.plus-w*D.minus,acc=c+w?Math.round(c*100/(c+w)):0;
let h=`<div class="mk-score"><div><b>${score.toFixed(2).replace(/\.00$/,'')} / ${Q.length*D.plus}</b>${t.sc}</div><div><b>${c}</b>${t.ok}</div><div><b>${w}</b>${t.no}</div><div><b>${s}</b>${t.sk}</div><div><b>${acc}%</b>${t.acc}</div></div>`;
h+=`<div class="tw"><table class="mkt"><thead><tr><th>${t.sec}</th><th>${t.ok}</th><th>${t.no}</th><th>${t.sk}</th><th>Score</th></tr></thead><tbody>`+Object.values(bys).map(b=>`<tr><td>${esc(b.n[L]||b.n.hi)}</td><td>${b.c}</td><td>${b.w}</td><td>${b.s}</td><td>${(b.c*D.plus-b.w*D.minus).toFixed(2).replace(/\.00$/,'')}</td></tr>`).join('')+'</tbody></table></div>';
h+=`<div class="mk-row" style="margin-top:14px"><span class="mk-seg" id="mk-filt"><button type="button" data-v="all" aria-pressed="${filt==='all'}">${t.all}</button><button type="button" data-v="bad" aria-pressed="${filt==='bad'}">${t.wrongOnly}</button></span><button type="button" class="mk-go" id="mk-again" style="margin:0">${t.again}</button></div>`;
h+=Q.map((q,i)=>{const st=ans[i]<0?'sk':ans[i]===q.a?'ok':'no';if(filt==='bad'&&st==='ok')return '';const o=opts(q);
return `<div class="mk-sol ${st}"><div class="mk-qn">${t.q} ${i+1} · ${esc(q.sec[L]||q.sec.hi)} · ${st==='ok'?'✔ '+t.ok:st==='no'?'✘ '+t.no:t.sk}</div>${qhtml(q)}<ol type="A">${o.map((x,j)=>`<li class="${j===q.a?'c':j===ans[i]?'w':''}">${x}${j===q.a?' ✔':''}</li>`).join('')}</ol>
<div><b>${t.your}:</b> ${ans[i]<0?t.none:'ABCD'[ans[i]]}</div><div class="mk-exp"><b>${t.exp}:</b> ${esc(tx(q.x))}</div></div>`}).join('');
$('#mk-res-in').innerHTML=h;
seg($('#mk-filt'),v=>{filt=v;showRes()});$('#mk-again').addEventListener('click',()=>$('#mk-go').click())}
window.addEventListener('beforeunload',e=>{if(tm&&!done){e.preventDefault();e.returnValue=''}});
})();
</script>"""

def _list_html(m, E):
    # crawlable question list (no answers) for search engines and quick revision
    out = []
    for s in m["sections"]:
        items = []
        for i, q in enumerate(s["q"]):
            t = q["q"].get("hi") or q["q"].get("en")
            o = q["o"].get("hi") or q["o"].get("en")
            opts = "" if q.get("oimg") else "<ul>" + "".join(f"<li>{E(x)}</li>" for x in o) + "</ul>"
            items.append(f"<li>{E(t.replace('[','').replace(']',''))}{opts}</li>")
        out.append(f'<details><summary>{E(s["hi"])} ({E(s["en"])}) — {len(s["q"])} प्रश्न</summary><ol>{"".join(items)}</ol></details>')
    return "".join(out)

def build(ctx):
    E, page, crumbs, SITE, OUT, UPDATED = ctx["E"], ctx["page"], ctx["crumbs"], ctx["SITE"], ctx["OUT"], ctx["UPDATED"]
    M = ctx["MOCKS"]; urls = []; cards = {}
    os.makedirs(OUT + "/mock", exist_ok=True)
    for m in M:
        ex = EXAMS[m["exam"]]; p = "../"
        nq = sum(len(s["q"]) for s in m["sections"] if not s["key"].startswith("D-")) + max((len(s["q"]) for s in m["sections"] if s["key"].startswith("D-")), default=0)
        total = nq * m["plus"]
        title = f'{m["exam"]} {m["year"]} Previous Year Paper — {m["date_hi"]} पाली {m["shift"]} | ऑनलाइन मॉक टेस्ट हिंदी व English'
        desc = f'{m["exam"]} {m["year"]} परीक्षा ({m["date_hi"]}, पाली {m["shift"]}, {m["time"]}) का असली प्रश्न-पत्र ऑनलाइन मॉक टेस्ट के रूप में — {nq} प्रश्न, {total} अंक, {m["minutes"]} मिनट, हिंदी व English में, हर प्रश्न का उत्तर व व्याख्या के साथ।'
        ch, cj = crumbs([("होम", "index.html"), ("PYQ", "pyq.html"), (f'{m["exam"]} Previous Year Paper', ex["index"]), (f'{m["date_hi"]} पाली {m["shift"]}', None)], p)
        has_d = [s for s in m["sections"] if s["key"].startswith("D-")]
        part_ui = ""
        if has_d:
            part_ui = '<div class="mk-row"><b>भाग D की भाषा:</b><span class="mk-seg" id="mk-part">' + "".join(f'<button type="button" data-v="{s["key"]}" aria-pressed="{str(s["key"]=="D-HI").lower()}">{E(s["hi"])} ({E(s["en"])})</button>' for s in sorted(has_d, key=lambda s: s["key"] != "D-HI")) + '</span></div>'
        lang = '<span class="mk-seg mk-lang"><button type="button" data-v="hi" aria-pressed="true">हिंदी</button><button type="button" data-v="en" aria-pressed="false">English</button></span>'
        secs = " · ".join(f'{E(s["hi"])} {len(s["q"])}' for s in m["sections"] if not s["key"].startswith("D-")) + (" · अंग्रेज़ी या हिंदी 20" if has_d else "")
        body = f'''<div class="hero-in"><div class="wrap">{ch}<h1>{E(m["title_hi"])}</h1>
<p class="lead">{E(m["exam"])} {m["year"]} की {E(m["date_hi"])} की पाली {m["shift"]} ({E(m["time"])}) में पूछे गए असली प्रश्न — असली परीक्षा जैसे टाइमर व अंकन के साथ ऑनलाइन हल करें। जमा करते ही स्कोर, सही उत्तर और हर प्रश्न की व्याख्या हिंदी व English में।</p>
<div class="mk-info"><span>{nq} प्रश्न</span><span>{total} अंक</span><span>{m["minutes"]} मिनट</span><span>सही +{m["plus"]}</span><span>गलत −{m["minus"]}</span><span>हिंदी + English</span></div></div></div>
<main class="wrap">{MCSS}
<section id="mk-intro" class="mk-start"><h2 style="margin-top:4px">टेस्ट शुरू करें</h2><p style="margin:4px 0 10px;color:var(--mute)">{secs}</p>
<div class="mk-row"><b>प्रश्नों की भाषा:</b>{lang}</div>{part_ui}
<button type="button" class="mk-go" id="mk-go">टेस्ट शुरू करें →</button>
<p style="font-size:14px;color:var(--mute);margin:10px 0 0">टेस्ट के बीच कभी भी भाषा बदल सकते हैं। टेस्ट पूरी तरह फ्री है — कोई लॉगिन नहीं।</p></section>
<section id="mk-test" hidden><div class="mk-bar"><span><span id="mk-lt">बचा समय</span>: <span class="t" id="mk-time">{m["minutes"]}:00</span></span>{lang}</div>
<div class="mk-tabs" id="mk-tabs"></div><div class="mk-grid"><div class="mk-q" id="mk-q"></div>
<aside class="mk-pal"><h3 id="mk-palh">प्रश्न सूची</h3><div class="g" id="mk-g"></div><div class="mk-leg"><s style="background:#12a150"></s>उत्तर दिया<s style="background:#7a3fb5"></s>रिव्यू<s style="background:#fde2e2;border:1px solid #e88"></s>देखा, उत्तर नहीं<s style="background:#f4f4f4;border:1px solid #ccc"></s>नहीं देखा</div></aside></div></section>
<section id="mk-res" hidden><div class="mk-bar"><span class="t">परिणाम / Result</span>{lang}</div><div id="mk-res-in"></div></section>
<h2>इस पेपर के सभी प्रश्न (उत्तर टेस्ट जमा करने के बाद दिखेंगे)</h2><div class="mk-list">{_list_html(m, E)}</div>
<div class="note">प्रश्न आयोग की परीक्षा में पूछे गए हैं; उत्तर आयोग की उत्तर कुंजी के अनुसार हैं। व्याख्या, अनुवाद और टेस्ट का स्वरूप हमारी टीम ने तैयार किया है। कोई गलती दिखे तो WhatsApp 9711449696 पर बताएँ।</div>
<p><a href="{p}{ex["index"]}">← {E(m["exam"])} के सभी पिछले प्रश्न-पत्र (तिथि व पाली-वार)</a></p>
</main>
<script type="application/json" id="mkdata">{json.dumps({k: m[k] for k in ("minutes", "plus", "minus", "passages", "sections")}, ensure_ascii=False).replace("</", "<\\/")}</script>{ENGINE}'''
        quiz = {"@context": "https://schema.org", "@type": "Quiz", "name": m["title_hi"], "description": desc, "inLanguage": ["hi", "en"],
                "educationalLevel": "Competitive exam", "about": {"@type": "Thing", "name": f'{m["exam"]} Constable Examination'},
                "provider": {"@type": "EducationalOrganization", "name": "Target with Ankit", "url": SITE + "/"},
                "isAccessibleForFree": True, "url": f'{SITE}/mock/{m["slug"]}.html'}
        html_ = page(f'mock/{m["slug"]}.html', title, desc, body, [cj, quiz], "pyq.html", p,
                     search=f'{m["exam"]} {m["year"]} {m["date"]} shift {m["shift"]} previous year paper online mock test Hindi English with explanations')
        html_ = html_.replace("<body>", '<body data-p="../">', 1)
        open(f'{OUT}/mock/{m["slug"]}.html', "w").write(html_)
        urls.append((f'mock/{m["slug"]}.html', UPDATED, 0.8, "monthly"))
        cards.setdefault(m["exam"], []).append(m)
    # exam index pages
    for exam, ex in EXAMS.items():
        ms = cards.get(exam, [])
        if not ms: continue
        by = {}
        for m in ms: by.setdefault(m["year"], []).append(m)
        sec = "".join(f'<h2>{E(exam)} {y} — तिथि व पाली-वार पेपर ({len(v)})</h2><div class="mk-cards">' + "".join(
            f'<a href="mock/{m["slug"]}.html"><b>{E(m["date_hi"])} — पाली {m["shift"]}</b><span>{E(m["time"])} · हिंदी + English · व्याख्या सहित</span></a>' for m in v) + '</div>'
            for y, v in sorted(by.items(), reverse=True))
        ch, cj = crumbs([("होम", "index.html"), ("PYQ", "pyq.html"), (f'{exam} Previous Year Paper', None)])
        faq = [("क्या ये असली SSC GD प्रश्न-पत्र हैं?", "हाँ, ये प्रश्न SSC GD परीक्षा की संबंधित तिथि और पाली में पूछे गए थे और उत्तर आयोग की उत्तर कुंजी के अनुसार हैं। व्याख्या व अनुवाद हमारी टीम ने तैयार किया है।"),
               ("क्या टेस्ट हिंदी और English दोनों में है?", "हाँ, टेस्ट शुरू करने से पहले या बीच में कभी भी भाषा बदल सकते हैं। भाग D में अंग्रेज़ी या हिंदी — जो आपने परीक्षा में चुनी हो — वही चुनें।"),
               ("SSC GD पेपर में कितने प्रश्न और कितना समय होता है?", "80 प्रश्न, 160 अंक और 60 मिनट; सही उत्तर पर +2 और गलत पर −0.25 अंक। चार भाग — तर्कशक्ति, सामान्य ज्ञान, प्रारंभिक गणित और अंग्रेज़ी/हिंदी — हर भाग से 20 प्रश्न।")]
        fj = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
        il = {"@context": "https://schema.org", "@type": "ItemList", "name": ex["title"], "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": m["title_hi"], "url": f'{SITE}/mock/{m["slug"]}.html'} for i, m in enumerate(ms)]}
        body = f'''<div class="hero-in"><div class="wrap">{ch}<h1>{E(ex["h1"])}</h1><p class="lead">{E(ex["lead"])}</p>
<div class="mk-info"><span>{len(ms)} पेपर</span><span>80 प्रश्न · 60 मिनट</span><span>+2 / −0.25</span><span>हिंदी + English</span><span>फ्री</span></div></div></div>
<main class="wrap">{MCSS}{sec}
<div class="note">नई तिथियों और पालियों के पेपर लगातार जोड़े जा रहे हैं।</div>
<h2>अक्सर पूछे जाने वाले प्रश्न</h2>''' + "".join(f'<details class="faq"><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '</main>'
        open(f'{OUT}/{ex["index"]}', "w").write(page(ex["index"], ex["title"], ex["desc"], body, [cj, il, fj], "pyq.html",
             search=f'{exam} previous year papers date and shift wise online mock tests in Hindi and English'))
        urls.append((ex["index"], UPDATED, 0.85, "weekly"))
    return urls

def cards_html(M, E, prefix=""):
    out = []
    for exam, ex in EXAMS.items():
        ms = [m for m in M if m["exam"] == exam]
        if ms: out.append(f'<a href="{prefix}{ex["index"]}"><b>{E(exam)} Previous Year Paper</b><span>{len(ms)} पाली-वार मॉक टेस्ट · हिंदी + English · व्याख्या सहित</span></a>')
    return ('<div class="pset">' + "".join(out) + '</div>') if out else ""
