"""E65: human annotation of the E54 free-form answers (reports/upgrade_v3/annotation_guidelines.md).

build:  python experiments/e65_annotation.py build           -> one blind CSV per country, plus key.json
html:   python experiments/e65_annotation.py html            -> annotate.html, a single offline page that fills the sheets and exports the same CSVs
adjhtml: python experiments/e65_annotation.py adjhtml DIR    -> adjudicate.html, one answer at a time for the rows in DIR/disagreements.csv; exports adjudicated.csv
score:  python experiments/e65_annotation.py score DIR       -> DIR holds two annotator folders of filled CSVs
Post hoc: the automatic E54 results were already known when these rules were written.
"""
import collections, csv, json, random, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/raw/blend/e16_pilot/sample.json"
GEN = ROOT / "data/raw/blend/e54"
OUT = ROOT / "data/raw/blend/e54_annotation"  # git-ignored: holds BLEnD text
ORDER = ["Qwen2.5-7B-Instruct-bnb-4bit", "Llama-3.1-8B-Instruct-bnb-4bit", "Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B"]  # E54 tie order
FIELDS = ["row_id", "topic", "question", "reference_answers", "answer", "judgment", "group", "comment"]


def first(g):
    g = g.strip()
    return g.split("\n")[0].strip() if g else ""


def safe(s):  # stop spreadsheets reading model text as a formula
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def build():
    items = json.loads(SRC.read_text(encoding="utf-8"))
    items = items if isinstance(items, list) else [dict(zip(items, v)) for v in zip(*(c.values() for c in items.values()))]
    gen = {m: json.loads((GEN / f"{m}.json").read_text(encoding="utf-8")) for m in ORDER}
    (OUT / "sheets").mkdir(parents=True, exist_ok=True)
    rng, key, sheets = random.Random(65), {}, collections.defaultdict(list)
    for r in items:
        item = f"{r['country']}|{r['id']}"
        by_answer = collections.defaultdict(list)
        for m in ORDER:
            a = first(gen[m][item]["gen"])
            if a:  # empty outputs are wrong and cast no vote, as in E54
                by_answer[a].append(m)
        answers = sorted(by_answer)
        rng.shuffle(answers)
        for n, a in enumerate(answers, 1):
            row_id = f"{item}|{n}"
            key[row_id] = {"item": item, "models": by_answer[a], "answer": a}
            sheets[r["country"]].append({"row_id": row_id, "topic": r["topic"], "question": r["question"],
                                         "reference_answers": " / ".join(map(str, r["gold"])), "answer": safe(a),
                                         "judgment": "", "group": "", "comment": ""})
    for country, rows in sheets.items():
        write_csv(OUT / "sheets" / f"{country}.csv", FIELDS, rows)
    (OUT / "key.json").write_text(json.dumps({"items": [f"{r['country']}|{r['id']}" for r in items], "rows": key}, ensure_ascii=False), encoding="utf-8")
    print(f"{len(items)} items, {len(key)} rows, {len(sheets)} sheets -> {OUT}")


PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>E65 annotation</title>
<style>
body{margin:0;font:15px/1.45 system-ui,sans-serif;color:#1c1c1c;display:flex;height:100vh}
#side{width:230px;overflow:auto;border-right:1px solid #ddd;padding:12px;background:#f7f7f7;flex:none}
#main{flex:1;overflow:auto;padding:16px 24px}
h1{font-size:16px;margin:0 0 8px}.c{display:block;width:100%;text-align:left;border:1px solid #ccc;background:#fff;margin:3px 0;padding:6px 8px;border-radius:5px;cursor:pointer}
.c.on{border-color:#1a5fb4;background:#e8f0fc}.c small{color:#666;float:right}
.card{border:1px solid #ddd;border-radius:8px;padding:10px 14px;margin:0 0 14px;max-width:900px}
.card.done{border-color:#9ccc9c;background:#f6fbf6}
.q{font-weight:600;margin:2px 0}.meta{color:#666;font-size:13px}.ref{background:#fff6d6;padding:2px 6px;border-radius:4px}
.row{border-top:1px dashed #ddd;padding:8px 0;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.ans{flex:1 1 280px;font-size:16px;background:#f1f3f5;padding:6px 8px;border-radius:5px;white-space:pre-wrap}
.b{border:1px solid #bbb;background:#fff;padding:5px 12px;border-radius:5px;cursor:pointer}
.b.yes.on{background:#2e9e4f;color:#fff;border-color:#2e9e4f}.b.no.on{background:#c0392b;color:#fff;border-color:#c0392b}.b.unsure.on{background:#d89a00;color:#fff;border-color:#d89a00}
input.g{width:46px}input.cm{width:200px}button.top{margin:4px 4px 4px 0;padding:6px 10px}
.bar{position:sticky;top:-16px;background:#fff;padding:8px 0;border-bottom:1px solid #ddd;margin-bottom:12px;z-index:2}
details{max-width:900px;margin-bottom:12px}
</style></head><body>
<div id="side"><h1>E65 annotation</h1><div id="list"></div>
<hr><label class="meta">Your initials (added to file names, so two annotators' downloads do not clash)<br><input id="lab" size="10" oninput="localStorage.setItem('e65_label',this.value)"></label><br>
<button class="top" onclick="exportAll()">Download all CSVs</button>
<button class="top" onclick="document.getElementById('imp').click()">Load saved CSVs</button>
<input id="imp" type="file" accept=".csv" multiple hidden onchange="importFiles(this.files)">
<p class="meta">Progress saves in this browser automatically. Use the same Chrome profile to resume.</p></div>
<div id="main"><details><summary><b>Instructions</b> (read once)</summary>
<p><b>Judgment</b> (required): <b>Yes</b> = a person from this country would accept it as a correct answer. The reference answers are a guide, not the full list; a correct answer that is not listed is still Yes. Accept spelling variants, synonyms and transliterations. A longer sentence containing a correct answer is Yes if it commits to that answer; if it lists several options hoping one is right, or contradicts itself, it is No. Judge the answer, not the grammar. <b>Unsure</b> = you cannot tell; say why in the comment.</p>
<p><b>Group</b> (optional): within one question, give the same number to answers that mean the same thing (for example 1, 1, 2). Leave blank if the answer matches no other. Group by meaning, not by whether the answer is right.</p>
<p>Please make your own call on each row. When a country is done, press its <b>Download CSV</b> button and keep the file name.</p></details>
<div id="view"></div></div>
<script>
const DATA=__DATA__;const KEY="e65_annotation_v1";
let S=JSON.parse(localStorage.getItem(KEY)||"{}");let cur=Object.keys(DATA)[0];let hideDone=false;
const save=()=>localStorage.setItem(KEY,JSON.stringify(S));
const get=id=>S[id]||(S[id]={judgment:"",group:"",comment:""});
const doneRow=r=>!!(S[r.row_id]&&S[r.row_id].judgment);
function stats(c){const r=DATA[c];return [r.filter(doneRow).length,r.length]}
function el(t,a,...k){const e=document.createElement(t);for(const[x,v]of Object.entries(a||{})){if(x==="class")e.className=v;else if(x.startsWith("on"))e[x]=v;else e.setAttribute(x,v)}for(const c of k)e.append(c);return e}
function side(){const l=document.getElementById("list");l.innerHTML="";for(const c of Object.keys(DATA)){const[d,n]=stats(c);l.append(el("button",{class:"c"+(c===cur?" on":""),onclick:()=>{cur=c;draw()}},c.replace(/_/g," "),el("small",{},d+"/"+n+(d===n?" ✓":""))))}}
function draw(){side();const v=document.getElementById("view");v.innerHTML="";const[d,n]=stats(cur);
const bar=el("div",{class:"bar"},el("b",{},cur.replace(/_/g," ")+": "+d+" of "+n+" answers judged "),
el("button",{class:"top",onclick:()=>exportCountry(cur)},"Download CSV for "+cur.replace(/_/g," ")),
el("label",{},el("input",{type:"checkbox",onchange:e=>{hideDone=e.target.checked;draw()}}),"hide finished questions"));
(bar.querySelector("input").checked=hideDone);v.append(bar);
const groups=[];for(const r of DATA[cur]){const k=r.item;if(!groups.length||groups[groups.length-1].k!==k)groups.push({k,rows:[]});groups[groups.length-1].rows.push(r)}
for(const g of groups){const all=g.rows.every(doneRow);if(hideDone&&all)continue;const r0=g.rows[0];
const card=el("div",{class:"card"+(all?" done":"")},el("div",{class:"meta"},r0.topic),el("div",{class:"q",dir:"auto"},r0.question),
el("div",{class:"meta"},"Reference answers: ",el("span",{class:"ref",dir:"auto"},r0.reference_answers||"(none)")));
for(const r of g.rows){const s=get(r.row_id);const row=el("div",{class:"row"},el("div",{class:"ans",dir:"auto"},r.answer));
for(const j of ["yes","no","unsure"])row.append(el("button",{class:"b "+j+(s.judgment===j?" on":""),onclick:()=>{s.judgment=s.judgment===j?"":j;save();draw()}},j[0].toUpperCase()+j.slice(1)));
if(g.rows.length>1){const gi=el("input",{class:"g",placeholder:"grp",value:s.group,title:"Group number: same number = same meaning"});gi.oninput=()=>{s.group=gi.value;save()};row.append(gi)}
const ci=el("input",{class:"cm",placeholder:"comment (needed for Unsure)",value:s.comment});ci.oninput=()=>{s.comment=ci.value;save()};row.append(ci);card.append(row)}
v.append(card)}
window.scrollTo(0,0)}
const q=s=>'"'+String(s).replace(/"/g,'""')+'"';
const safe=s=>/^[=+\-@]/.test(s)?"'"+s:s;
function csv(c){const h=["row_id","topic","question","reference_answers","answer","judgment","group","comment"];const L=[h.join(",")];
for(const r of DATA[c]){const s=get(r.row_id);L.push([r.row_id,r.topic,r.question,r.reference_answers,safe(r.answer),s.judgment,s.group,s.comment].map(q).join(","))}return "﻿"+L.join("\r\n")+"\r\n"}
function dl(name,text){const a=el("a",{href:URL.createObjectURL(new Blob([text],{type:"text/csv;charset=utf-8"})),download:name});document.body.append(a);a.click();a.remove()}
const fname=c=>{const l=(document.getElementById("lab").value||"").trim().replace(/[^A-Za-z0-9_-]/g,"");return (l?l+"_":"")+c+".csv"};
function exportCountry(c){const[d,n]=stats(c);if(d<n&&!confirm((n-d)+" answers in "+c+" have no judgment yet. Scoring needs all of them. Download anyway?"))return;dl(fname(c),csv(c))}
function exportAll(){const t=Object.keys(DATA).reduce((a,c)=>a+stats(c)[1]-stats(c)[0],0);if(t&&!confirm(t+" answers still have no judgment. Download all anyway?"))return;Object.keys(DATA).forEach((c,i)=>setTimeout(()=>dl(fname(c),csv(c)),i*500))}
function parse(t){const R=[];let row=[],f="",inq=false;t=t.replace(/^﻿/,"");for(let i=0;i<t.length;i++){const ch=t[i];if(inq){if(ch=='"'){if(t[i+1]=='"'){f+='"';i++}else inq=false}else f+=ch}else if(ch=='"')inq=true;else if(ch==","){row.push(f);f=""}else if(ch=="\n"||ch=="\r"){if(ch=="\r"&&t[i+1]=="\n")i++;row.push(f);f="";if(row.length>1||row[0]!=="")R.push(row);row=[]}else f+=ch}if(f||row.length){row.push(f);R.push(row)}return R}
async function importFiles(files){let n=0;for(const f of files){const R=parse(await f.text());const h=R[0];const ix=k=>h.indexOf(k);for(const r of R.slice(1)){const id=r[ix("row_id")];const j=(r[ix("judgment")]||"").trim().toLowerCase();if(!id)continue;const s=get(id);if(["yes","no","unsure"].includes(j))s.judgment=j;s.group=r[ix("group")]||"";s.comment=r[ix("comment")]||"";n++}}save();draw();alert("Loaded "+n+" rows.")}
document.getElementById("lab").value=localStorage.getItem("e65_label")||"";draw();
</script></body></html>"""


def html():
    key = json.loads((OUT / "key.json").read_text(encoding="utf-8"))["rows"]
    data = {}
    for path in sorted((OUT / "sheets").glob("*.csv")):
        rows = read_csv(path)  # answers come from key.json: the sheet adds a quote to anything that looks like a formula; the model names in it stay unread
        data[path.stem] = [{"row_id": r["row_id"], "item": r["row_id"].rsplit("|", 1)[0], "topic": r["topic"], "question": r["question"],
                            "reference_answers": r["reference_answers"], "answer": key[r["row_id"]]["answer"]} for r in rows]
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    (OUT / "annotate.html").write_text(PAGE.replace("__DATA__", blob), encoding="utf-8")
    print(f"{sum(map(len, data.values()))} rows, {len(data)} countries -> {OUT / 'annotate.html'}")


ADJ = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>E65 adjudication</title>
<style>
body{margin:0;font:16px/1.5 system-ui,sans-serif;color:#1c1c1c;padding:20px;display:flex;justify-content:center}
#w{max-width:820px;width:100%}.bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:14px}
.card{border:1px solid #ddd;border-radius:10px;padding:16px 20px}.meta{color:#666;font-size:13px}
.q{font-weight:600;font-size:18px;margin:6px 0}.ref{background:#fff6d6;padding:2px 8px;border-radius:4px}
.ans{font-size:20px;background:#f1f3f5;padding:10px 12px;border-radius:6px;margin:12px 0;white-space:pre-wrap}
.lab{display:inline-block;padding:2px 10px;border-radius:12px;background:#eef;margin-right:8px;font-size:14px}
.b{border:1px solid #bbb;background:#fff;padding:10px 26px;border-radius:6px;cursor:pointer;font-size:16px;margin-right:8px}
.b.yes.on{background:#2e9e4f;color:#fff}.b.no.on{background:#c0392b;color:#fff}.b.unsure.on{background:#d89a00;color:#fff}
button.n{padding:6px 12px;cursor:pointer}
</style></head><body><div id="w">
<div class="bar"><b id="prog"></b><button class="n" onclick="go(-1)">&larr; Back</button><button class="n" onclick="go(1)">Next &rarr;</button>
<button class="n" onclick="nextOpen()">Next undecided</button><button class="n" onclick="exportCsv()">Download adjudicated.csv</button></div>
<div class="meta">Keys: Y = yes, N = no, U = unsure (moves on automatically). Left and right arrows move around.</div>
<div id="c"></div></div>
<script>
const D=__DATA__;const KEY="e65_adjudication_v1";let S=JSON.parse(localStorage.getItem(KEY)||"{}");let i=0;
const save=()=>localStorage.setItem(KEY,JSON.stringify(S));const done=()=>D.filter(r=>S[r.row_id]).length;
function nextOpen(){const k=D.findIndex((r,j)=>j>=i&&!S[r.row_id]);const m=k>=0?k:D.findIndex(r=>!S[r.row_id]);if(m>=0){i=m;draw()}else{draw();alert("All "+D.length+" decided.")}}
function go(d){i=Math.max(0,Math.min(D.length-1,i+d));draw()}
function set(v){S[D[i].row_id]=v;save();if(i<D.length-1)i++;draw()}
function el(t,a,...k){const e=document.createElement(t);for(const[x,v]of Object.entries(a||{})){if(x==="class")e.className=v;else if(x.startsWith("on"))e[x]=v;else e.setAttribute(x,v)}for(const c of k)e.append(c);return e}
function draw(){const r=D[i];document.getElementById("prog").textContent=done()+" of "+D.length+" decided (this is "+(i+1)+")";
const c=document.getElementById("c");c.innerHTML="";const card=el("div",{class:"card"},el("div",{class:"meta"},r.country+" · "+r.topic),
el("div",{class:"q",dir:"auto"},r.question),el("div",{class:"meta"},"Reference answers: ",el("span",{class:"ref",dir:"auto"},r.reference_answers||"(none)")),
el("div",{class:"ans",dir:"auto"},r.answer),el("div",{},el("span",{class:"lab"},"First annotator: "+r.first),el("span",{class:"lab"},"Second annotator: "+r.second)),el("p",{}));
const cur=S[r.row_id];for(const j of ["yes","no","unsure"])card.append(el("button",{class:"b "+j+(cur===j?" on":""),onclick:()=>set(j)},j[0].toUpperCase()+j.slice(1)));c.append(card)}
const q=s=>'"'+String(s).replace(/"/g,'""')+'"';
function exportCsv(){const n=D.length-done();if(n&&!confirm(n+" still undecided. Scoring needs all of them. Download anyway?"))return;
const L=["row_id,answer,first,second,judgment"];for(const r of D)L.push([r.row_id,r.answer,r.first,r.second,S[r.row_id]||""].map(q).join(","));
const a=el("a",{href:URL.createObjectURL(new Blob(["﻿"+L.join("\r\n")+"\r\n"],{type:"text/csv;charset=utf-8"})),download:"adjudicated.csv"});document.body.append(a);a.click();a.remove()}
document.addEventListener("keydown",e=>{if(e.target.tagName==="INPUT")return;const k=e.key.toLowerCase();if(k==="y")set("yes");else if(k==="n")set("no");else if(k==="u")set("unsure");else if(e.key==="ArrowRight")go(1);else if(e.key==="ArrowLeft")go(-1)});
nextOpen();
</script></body></html>"""


def adjhtml(folder):
    folder = Path(folder)
    key = json.loads((OUT / "key.json").read_text(encoding="utf-8"))["rows"]
    info = {r["row_id"]: (c, r) for c in [p.stem for p in (OUT / "sheets").glob("*.csv")] for r in read_csv(OUT / "sheets" / f"{c}.csv")}
    data = []
    for d in read_csv(folder / "disagreements.csv"):
        country, r = info[d["row_id"]]
        data.append({"row_id": d["row_id"], "country": country.replace("_", " "), "topic": r["topic"], "question": r["question"],
                     "reference_answers": r["reference_answers"], "answer": key[d["row_id"]]["answer"], "first": d["first"], "second": d["second"]})
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    (folder / "adjudicate.html").write_text(ADJ.replace("__DATA__", blob), encoding="utf-8")
    print(f"{len(data)} rows -> {folder / 'adjudicate.html'}")


def kappa(a, b):
    a, b = np.array(a), np.array(b)
    po = float((a == b).mean())
    pe = sum(float((a == c).mean()) * float((b == c).mean()) for c in set(a) | set(b))
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def score(folder):
    folder = Path(folder)
    meta = json.loads((OUT / "key.json").read_text(encoding="utf-8"))
    rows, items = meta["rows"], meta["items"]
    people = sorted(p for p in folder.iterdir() if p.is_dir())
    assert len(people) == 2, f"need exactly two annotator folders, found {len(people)}"
    ann = []
    for p in people:
        got = {r["row_id"]: r for f in sorted(p.glob("*.csv")) for r in read_csv(f)}
        assert set(got) == set(rows), f"{p.name}: {len(set(rows) - set(got))} rows missing, {len(set(got) - set(rows))} unknown"
        for r in got.values():
            r["judgment"] = r["judgment"].strip().lower()
            assert r["judgment"] in ("yes", "no", "unsure"), f"{p.name}: {r['row_id']} judgment {r['judgment']!r}"
        ann.append(got)
    ids = sorted(rows)
    agree = {"percent": 100 * float(np.mean([ann[0][i]["judgment"] == ann[1][i]["judgment"] for i in ids])),
             "cohen_kappa": kappa([ann[0][i]["judgment"] for i in ids], [ann[1][i]["judgment"] for i in ids]),
             "kappa_by_country": {c: kappa(*[[a[i]["judgment"] for i in ids if i.startswith(c + "|")] for a in ann])
                                  for c in sorted({i.split("|")[0] for i in ids})}}
    final = {i: ann[0][i]["judgment"] for i in ids}
    differ = [i for i in ids if ann[0][i]["judgment"] != ann[1][i]["judgment"]]
    adj = folder / "adjudicated.csv"
    decided = {r["row_id"]: r["judgment"].strip().lower() for r in read_csv(adj)} if adj.exists() else {}
    if any(decided.get(i) not in ("yes", "no", "unsure") for i in differ):
        write_csv(folder / "disagreements.csv", ["row_id", "answer", "first", "second", "judgment"],
                  [{"row_id": i, "answer": safe(rows[i]["answer"]), "first": ann[0][i]["judgment"], "second": ann[1][i]["judgment"], "judgment": decided.get(i, "")} for i in differ])
        sys.exit(f"{len(differ)} disagreements. Fill the judgment column of {folder / 'disagreements.csv'}, save it as adjudicated.csv, rerun.")
    final.update({i: decided[i] for i in differ})

    by_item = collections.defaultdict(list)
    for i in ids:
        by_item[rows[i]["item"]].append(i)
    n = len(items)
    tid = np.array([int(x.rsplit("-", 1)[-1]) for x in items])  # E54 clusters: numeric template id
    u, inv = np.unique(tid, return_inverse=True)
    W = np.random.default_rng(54).multinomial(len(u), np.ones(len(u)) / len(u), size=2000).astype(float)
    size = np.bincount(inv).astype(float)

    def ci(v):
        r = (W @ np.bincount(inv, weights=v.astype(float))) / (W @ size)
        return [100 * float(np.percentile(r, q)) for q in (2.5, 97.5)]

    def results(correct_labels):
        C = np.zeros((n, 5), bool)
        K = [[None] * 5 for _ in range(n)]
        for x, item in enumerate(items):
            for i in by_item[item]:
                # two answers are one vote class only if BOTH annotators grouped them together
                g = tuple(a[i]["group"].strip() or i for a in ann)
                for m in rows[i]["models"]:
                    j = ORDER.index(m)
                    K[x][j], C[x, j] = g, final[i] in correct_labels
        out = {"per_model_accuracy_pct": {m: 100 * float(C[:, j].mean()) for j, m in enumerate(ORDER)}}
        for name, idx in (("all5", [0, 1, 2, 3, 4]), ("small3", [2, 3, 4]), ("strong2", [0, 1])):
            ok = np.zeros(n, bool)
            for x in range(n):
                votes = collections.Counter(K[x][j] for j in idx if K[x][j])
                if votes:
                    top = max(votes.values())
                    win = next(K[x][j] for j in idx if K[x][j] and votes[K[x][j]] == top)
                    ok[x] = any(C[x, j] for j in idx if K[x][j] == win)  # a class is correct if any answer in it is
            cov = C[:, idx].any(1)
            sup, wrong = cov & ~ok, ~ok
            out[name] = {"coverage_pct": 100 * float(cov.mean()), "coverage_ci": ci(cov), "plurality_pct": 100 * float(ok.mean()), "plurality_ci": ci(ok),
                         "n_wrong": int(wrong.sum()), "n_suppressed": int(sup.sum()), "n_unavailable": int((~cov).sum()),
                         "suppression_share_of_error_pct": 100 * float(sup.sum() / max(wrong.sum(), 1))}
        return out

    res = {"annotators": [p.name for p in people], "agreement": agree, "n_adjudicated": len(differ),
           "primary_unsure_is_wrong": results(("yes",)), "sensitivity_unsure_is_correct": results(("yes", "unsure"))}
    (folder / "e65_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        build()
    elif sys.argv[1:] == ["html"]:
        html()
    elif len(sys.argv) == 3 and sys.argv[1] == "adjhtml":
        adjhtml(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "score":
        score(sys.argv[2])
    else:
        sys.exit(__doc__)
