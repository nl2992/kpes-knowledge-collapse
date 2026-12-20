"""E88: build a self-contained HTML task for independent, correctness-blind semantic grouping of the 200 BLEnD free-form items.
The annotator sees the question and the distinct answers (shuffled, no model names, no correctness labels, no earlier groups) and gives equal numbers to answers that mean the same.
Output is git-ignored (BLEnD text is dataset content, check the licence before sharing outside the project): data/raw/blend/e88_annotation/annotate_grouping.html"""
import collections, json, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from e87_llm_equivalence import load, norm

rows, items, final, qtext = load(); by = collections.defaultdict(list)
for i in sorted(rows): by[rows[i]["item"]].append(i)
rng = random.Random(88); data = []
for it in items:
    seen = {}; 
    for i in by[it]:
        k = rows[i]["answer"].strip()
        if k and k not in seen: seen[k] = i
    ans = list(seen); rng.shuffle(ans)
    data.append({"id": it, "question": qtext[it], "answers": ans})
key = {d["id"]: d["answers"] for d in data}
out = ROOT / "data/raw/blend/e88_annotation"; out.mkdir(parents=True, exist_ok=True)
html = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Answer grouping task</title><style>
body{font-family:system-ui,sans-serif;max-width:900px;margin:20px auto;padding:0 12px;color:#111}.card{border:1px solid #bbb;border-radius:8px;padding:12px;margin:12px 0}.card.done{background:#f0f8f0}
.q{font-size:1.1em;font-weight:600;margin-bottom:8px}.row{display:flex;align-items:center;gap:10px;margin:4px 0}.row input{width:56px;font-size:1em}.row .a{flex:1}
button{font-size:1em;padding:6px 12px;margin-right:8px}#bar{position:sticky;top:0;background:#fff;padding:8px 0;border-bottom:1px solid #ccc}</style></head><body>
<h2>Answer grouping task</h2>
<p><b>What to do.</b> Each box is one question with the distinct answers that several systems gave. Type the same number next to answers that mean the same thing for that question, ignoring spelling, wording, language and formatting (for example 7 and "July" are the same answer to a question about a month). Give a different number to answers that differ in meaning. You do <b>not</b> need to decide whether an answer is correct, and no model names are shown. If an answer is empty, unreadable or means nothing for the question, give it its own number. Work alone, without looking at any reference answers or other annotators' work. Progress saves in this browser automatically. When finished, press <b>Download</b> and send back the file.</p>
<div id="bar"><span id="prog"></span> <button onclick="dl()">Download results (CSV)</button> <label><input type="checkbox" onchange="hide=this.checked;draw()"> hide finished questions</label> <button onclick="if(confirm('Clear all saved answers?')){localStorage.removeItem(K);S={};draw()}">Clear</button></div><div id="main"></div>
<script>
const DATA=__DATA__, K="e88_grouping_v1"; let S=JSON.parse(localStorage.getItem(K)||"{}"), hide=false;
function save(){localStorage.setItem(K,JSON.stringify(S))}
function done(d){return d.answers.every((a,j)=>(S[d.id+"|"+j]||"").trim()!=="")}
function draw(){const m=document.getElementById("main");m.innerHTML="";let n=0;
DATA.forEach(d=>{const ok=done(d);if(ok)n++;if(hide&&ok)return;const c=document.createElement("div");c.className="card"+(ok?" done":"");
const q=document.createElement("div");q.className="q";q.dir="auto";q.textContent=d.question;c.appendChild(q);
d.answers.forEach((a,j)=>{const r=document.createElement("div");r.className="row";const i=document.createElement("input");i.value=S[d.id+"|"+j]||"";i.inputMode="numeric";
i.onchange=()=>{S[d.id+"|"+j]=i.value;save();c.className="card"+(done(d)?" done":"");upd()};const t=document.createElement("span");t.className="a";t.dir="auto";t.textContent=a;r.appendChild(i);r.appendChild(t);c.appendChild(r)});m.appendChild(c)});upd()}
function upd(){document.getElementById("prog").textContent=DATA.filter(done).length+" / "+DATA.length+" questions finished"}
function q(s){s=String(s);return '"'+s.replace(/"/g,'""')+'"'}
function dl(){const L=["item_id,answer_index,answer,group"];DATA.forEach(d=>d.answers.forEach((a,j)=>L.push([d.id,j,a,S[d.id+"|"+j]||""].map(q).join(","))));
const b=new Blob(["\\ufeff"+L.join("\\r\\n")],{type:"text/csv"});const u=URL.createObjectURL(b);const x=document.createElement("a");x.href=u;x.download="grouping_results.csv";x.click()}
draw();
</script></body></html>""".replace("__DATA__", json.dumps(data, ensure_ascii=False))
(out / "annotate_grouping.html").write_text(html, encoding="utf-8"); (out / "key.json").write_text(json.dumps(key, ensure_ascii=False), encoding="utf-8")
print(len(data), "items", sum(len(d["answers"]) for d in data), "answers ->", out / "annotate_grouping.html")
