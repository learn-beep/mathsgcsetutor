#!/usr/bin/env python3
"""
export_ocr.py — data for the OCR A section (/ocr/) from the OCR Maths A question bank
(Dropbox\\Teaching\\Maths\\OCR\\Question Bank: data/index.js, data/img/*.js).

    python scripts/export_ocr.py --bank "<Question Bank folder>"            # writes boards/ocr/data/*.json
    python scripts/export_ocr.py --bank "<Question Bank folder>" --images   # also public/img/<bundle>/*.webp

Differences from the Edexcel export: mark-scheme crops are per part (no orange bars), there is no
examiner-report crop (text only), every part has a difficulty from the report wording, and later parts
carry `context` (the crops of the earlier parts that hold the question's opening lines).
"""
import argparse, base64, io, json, pathlib, re
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

TOPICS = [
  ("proof", "Proof, including contradiction", "Pure", "1.01a 1.01b 1.01c 1.01d"),
  ("indices-and-surds", "Indices and surds", "Pure", "1.02a 1.02b"),
  ("quadratics", "Quadratics and the discriminant", "Pure", "1.02d 1.02e 1.02f"),
  ("simultaneous-equations", "Simultaneous equations", "Pure", "1.02c"),
  ("inequalities", "Inequalities", "Pure", "1.02g 1.02h 1.02i"),
  ("algebraic-methods", "Algebraic methods: polynomials, factor theorem and rational expressions", "Pure", "1.02j 1.02k"),
  ("graphs-and-transformations", "Graphs and transformations", "Pure", "1.02m 1.02n 1.02o 1.02p 1.02q 1.02r 1.02w 1.02x"),
  ("functions", "Functions, composite and inverse functions, modulus", "Pure", "1.02l 1.02s 1.02t 1.02u 1.02v 1.02z"),
  ("partial-fractions", "Partial fractions", "Pure", "1.02y 1.08j"),
  ("straight-lines", "Straight lines", "Pure", "1.03a 1.03b 1.03c"),
  ("circles", "Circles", "Pure", "1.03d 1.03e 1.03f"),
  ("parametric-equations", "Parametric equations", "Pure", "1.03g 1.03h"),
  ("binomial-expansion", "Binomial expansion", "Pure", "1.04a 1.04b 1.04c 1.04d"),
  ("sequences-and-series", "Sequences and series", "Pure", "1.04e 1.04f 1.04g 1.04h 1.04i 1.04j 1.04k"),
  ("trigonometric-ratios", "Trigonometric ratios, graphs, radians and the sine and cosine rules", "Pure", "1.05a 1.05b 1.05c 1.05d 1.05f 1.05g"),
  ("small-angle-approximations", "Small-angle approximations", "Pure", "1.05e"),
  ("reciprocal-trig-functions", "Reciprocal and inverse trigonometric functions", "Pure", "1.05h 1.05i 1.05k"),
  ("trig-identities", "Trigonometric identities and proofs", "Pure", "1.05j 1.05p"),
  ("trigonometric-equations", "Solving trigonometric equations", "Pure", "1.05o"),
  ("double-angle-formulae", "Addition and double-angle formulae, harmonic form", "Pure", "1.05l 1.05m 1.05n"),
  ("trigonometric-modelling", "Trigonometric modelling", "Pure", "1.05q"),
  ("exponentials-and-logs", "Exponentials and logarithms", "Pure", "1.06a 1.06c 1.06d 1.06e 1.06f 1.06g 1.06h"),
  ("exponential-modelling", "Exponential growth, decay and modelling", "Pure", "1.06b 1.06i"),
  ("differentiation", "Differentiation: first principles, gradients, stationary points", "Pure", "1.07a 1.07b 1.07c 1.07d 1.07e 1.07f 1.07g 1.07h 1.07i 1.07j 1.07k 1.07l 1.07m 1.07n 1.07o 1.07p"),
  ("differentiation-rules", "Chain, product and quotient rules; connected rates of change", "Pure", "1.07q 1.07r"),
  ("implicit-and-parametric-differentiation", "Implicit and parametric differentiation", "Pure", "1.07s"),
  ("differential-equations", "Differential equations", "Pure", "1.07t 1.08k 1.08l"),
  ("integration", "Integration: standard integrals, definite integrals and areas", "Pure", "1.08a 1.08b 1.08c 1.08d 1.08e 1.08f 1.08g"),
  ("integration-by-parts-and-substitution", "Integration by parts and by substitution", "Pure", "1.08h 1.08i"),
  ("numerical-methods", "Numerical methods: roots, iteration and Newton–Raphson", "Pure", "1.09a 1.09b 1.09c 1.09d 1.09e 1.09g"),
  ("trapezium-rule", "Trapezium rule and numerical integration", "Pure", "1.09f"),
  ("vectors", "Vectors", "Pure", "1.10a 1.10b 1.10c 1.10d 1.10e 1.10f 1.10g 1.10h"),
  ("sampling", "Sampling", "Statistics", "2.01a 2.01b 2.01c 2.01d"),
  ("data-presentation", "Data presentation: histograms, box plots, measures and outliers", "Statistics", "2.02a 2.02b 2.02f 2.02g 2.02h 2.02i 2.02j"),
  ("correlation-and-regression", "Correlation and regression", "Statistics", "2.02c 2.02d 2.02e"),
  ("probability", "Probability, including conditional probability", "Statistics", "2.03a 2.03b 2.03c 2.03d 2.03e"),
  ("binomial-distribution", "Discrete distributions and the binomial distribution", "Statistics", "2.04a 2.04b 2.04c"),
  ("normal-distribution", "Normal distribution", "Statistics", "2.04d 2.04e 2.04f 2.04g 2.04h"),
  ("hypothesis-testing", "Hypothesis testing", "Statistics", "2.05a 2.05b 2.05c 2.05d 2.05e 2.05f 2.05g"),
  ("large-data-set", "The large data set", "Statistics", ""),  # flagged by lds
  ("kinematics", "Kinematics: language and graphs", "Mechanics", "3.01a 3.01b 3.02a 3.02b 3.02c"),
  ("constant-acceleration", "Constant acceleration (SUVAT)", "Mechanics", "3.02d 3.02e"),
  ("variable-acceleration", "Variable acceleration", "Mechanics", "3.02f 3.02g"),
  ("projectiles", "Projectiles", "Mechanics", "3.02h 3.02i"),
  ("forces-and-newtons-laws", "Forces, Newton's laws and connected particles", "Mechanics", "3.03a 3.03b 3.03c 3.03d 3.03f 3.03g 3.03h 3.03i 3.03j 3.03k 3.03l 3.03o"),
  ("friction-and-forces-in-a-plane", "Friction, resultant forces and motion in a plane", "Mechanics", "3.03e 3.03m 3.03n 3.03p 3.03q 3.03r 3.03s 3.03t 3.03u 3.03v"),
  ("moments", "Moments", "Mechanics", "3.01c 3.04a 3.04b 3.04c"),
]
TOPICS = [(s, n, a, ids.split()) for s, n, a, ids in TOPICS]
STMT_TO_SLUGS = defaultdict(list)
for slug, _, _, ids in TOPICS:
    for i in ids: STMT_TO_SLUGS[i].append(slug)

PAPER_TITLE = {("H240", "01"): "Paper 1: Pure Mathematics", ("H240", "02"): "Paper 2: Pure Mathematics and Statistics", ("H240", "03"): "Paper 3: Pure Mathematics and Mechanics",
               ("H230", "01"): "Paper 1: Pure Mathematics and Statistics", ("H230", "02"): "Paper 2: Pure Mathematics and Mechanics"}

def label(l):
    m = re.match(r"^0*(\d+)(.*)$", l)
    return m.group(1) + m.group(2) if m else l

def short(text):
    t = re.sub(r"^(Understand and be able to use|Understand and be able to|Understand and know|Understand, use and derive|Understand, use and interpret|Understand and use|Know and be able to use|Know and use|Be able to use|Be able to|Understand that|Understand|Recognise and be able to|Recognise that|Use and be able to|Know that)\s+", "", text)
    t = t.split(". ")[0].rstrip(".")
    if len(t) > 70: t = re.sub(r"\s+\S*$", "", t[:68]).rstrip(",;:(") + "…"
    t = re.sub(r"^and ", "", t)
    return t[0].upper() + t[1:]

def clean_er(t):
    t = (t or "").strip()
    t = re.sub(r"^\d{1,2}\s*(\([a-z]+\)\s*)*(?=[A-Z])", "", t)   # leading question label carried over from the report
    return t.strip()

def load_qb(bank):
    js = (bank / "data" / "index.js").read_text(encoding="utf-8")
    assert js.startswith("window.QB=")
    return json.loads(js[len("window.QB="):].rstrip(";\n"))

def img_path(prefix, name):
    # the bank stores one copy of identical crops, so a part's image can sit in another paper's bundle: the file name says which
    if not name: return None
    return f"/img/{'_'.join(name.split('_')[:2])}/{pathlib.Path(name).stem}.webp"

def convert(args):
    f, img_out, quality = args
    from PIL import Image
    txt = pathlib.Path(f).read_text(encoding="utf-8")
    m = re.match(r'QBIMG_LOADED\("([^"]+)",(\{.*\})\);?\s*$', txt, re.S)
    bundle = json.loads(m.group(2)); prefix = pathlib.Path(f).stem
    dest = pathlib.Path(img_out) / prefix; dest.mkdir(parents=True, exist_ok=True)
    for name, data in bundle.items():
        im = Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1]))).convert("RGB")
        im.save(dest / (pathlib.Path(name).stem + ".webp"), "WEBP", quality=quality, method=6)
    return prefix, len(bundle)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bank", required=True)
    ap.add_argument("--out", default="boards/ocr/data")
    ap.add_argument("--img-out", default="public/img")
    ap.add_argument("--images", action="store_true")
    ap.add_argument("--quality", type=int, default=72)
    a = ap.parse_args()
    bank, out = pathlib.Path(a.bank), pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    QB = load_qb(bank)
    pid = lambda i: re.sub(r"^(H\d{3})-(\d)-", r"\1-0\2-", i)       # H240-2-JUN24 -> H240-02-JUN24
    papers = {p["id"]: p for p in QB["papers"]}
    area_of = {st["id"]: s["code"] for s in QB["spec"] for st in s["st"]}
    stmt = {st["id"]: st for s in QB["spec"] for st in s["st"]}
    byid = {q["id"]: q for q in QB["q"]}
    questions, per_paper, weighting = [], defaultdict(list), defaultdict(lambda: defaultdict(int))
    tc = defaultdict(lambda: {"parts": 0, "marks": 0, "papers": set(), "levels": set()})
    for q in QB["q"]:
        p = papers[q["p"]]
        slugs = []
        for sid, role in sorted(q.get("st", []), key=lambda x: x[1] != "A"):
            for s in STMT_TO_SLUGS.get(sid, []):
                if s not in slugs: slugs.append(s)
        if q.get("lds"): slugs.append("large-data-set")
        level = "AS" if p["qual"] == "AS" else "A level"
        rec = {
            "id": pid(q["id"]), "paperId": pid(p["id"]), "bundle": p["prefix"], "series": p["series"], "year": p["year"],
            "paper": f"Paper {int(p['paper'])}", "paperName": PAPER_TITLE[(p["spec"], p["paper"])], "area": q.get("area") or "Pure",
            "question": label(q["l"]), "marks": q["m"], "level": level, "difficulty": q.get("d") or None,
            "topics": slugs, "statements": [s for s, _ in sorted(q.get("st", []), key=lambda x: x[1] != "A")],
            "ao": q.get("ao"), "commands": q.get("cmd", []), "features": [s[2:] for s in q.get("sk", []) if s.startswith("F ")],
            "mistakes": q.get("mc", []), "text": q.get("qt", ""), "erText": clean_er(q.get("et")),
            "crop": img_path(p["prefix"], q.get("qi")), "msCrop": img_path(p["prefix"], q.get("mi")), "erCrop": None, "msBands": [],
            "context": [img_path(p["prefix"], byid[c]["qi"]) for c in q.get("cp", []) if c in byid and byid[c].get("qi")],
            "lds": bool(q.get("lds")),
        }
        questions.append(rec); per_paper[rec["paperId"]].append(rec["id"])
        for sid, role in q.get("st", []):
            if role == "A": weighting[rec["paperId"]][area_of.get(sid, "?")] += q["m"]
        for s in slugs:
            t = tc[s]; t["parts"] += 1; t["marks"] += q["m"]; t["papers"].add(("AS " if level == "AS" else "") + rec["paper"]); t["levels"].add(level)
    (out / "questions.json").write_text(json.dumps(questions, ensure_ascii=False), encoding="utf-8")

    recs = []
    for p in QB["papers"]:
        i = pid(p["id"])
        recs.append({"id": i, "bundle": p["prefix"], "series": p["series"], "year": p["year"], "qual": p["qual"], "spec": p["spec"],
            "paper": f"Paper {int(p['paper'])}", "name": PAPER_TITLE[(p["spec"], p["paper"])], "area": p["area"], "total": p["total"],
            "files": {}, "slug": f"{p['series'].lower().replace(' ', '-')}-{p['spec'].lower()}-{p['paper']}", "questions": per_paper[i]})
    recs.sort(key=lambda r: (-r["year"], r["series"], r["spec"], r["paper"]))
    (out / "papers.json").write_text(json.dumps(recs, ensure_ascii=False, indent=0), encoding="utf-8")

    lv = lambda i: stmt[i].get("lv") or ""
    trecs = []
    for slug, name, strand, ids in TOPICS:
        t = tc[slug]
        only_a = bool(ids) and all(lv(i) == "A level only" for i in ids)
        trecs.append({"slug": slug, "name": name, "strand": strand, "statements": ids,
            "statementText": {i: stmt[i]["t"] for i in ids}, "levels": {i: lv(i) for i in ids},
            "parts": t["parts"], "marks": t["marks"], "papers": sorted(t["papers"], key=lambda s: (s.startswith("AS"), s)),
            "asOrA": "A level only" if only_a else "AS and A level"})
    (out / "topics.json").write_text(json.dumps(trecs, ensure_ascii=False, indent=0), encoding="utf-8")

    srecs = [{"code": s["code"], "title": s["title"], "area": s.get("area"),
              "statements": [{"id": st["id"], "short": short(st["t"]), "text": st["t"], "guidance": st.get("g") or "", "level": st.get("lv") or "",
                              "aLevelPart": st.get("ap") or "", "topics": STMT_TO_SLUGS.get(st["id"], [])} for st in s["st"]]} for s in QB["spec"]]
    (out / "spec.json").write_text(json.dumps(srecs, ensure_ascii=False, indent=0), encoding="utf-8")
    (out / "weighting.json").write_text(json.dumps({"areas": {s["code"]: s["title"] for s in QB["spec"]}, "byPaper": {k: dict(v) for k, v in weighting.items()}}, ensure_ascii=False), encoding="utf-8")
    unm = [i for i in stmt if i not in STMT_TO_SLUGS]
    print(f"questions {len(questions)}, papers {len(recs)}, topics {len(trecs)}; statements not on a topic: {unm}; parts with no topic: {sum(1 for q in questions if not q['topics'])}")

    if a.images:
        files = sorted((bank / "data" / "img").glob("*.js"))
        with ProcessPoolExecutor() as ex:
            n = sum(c for _, c in ex.map(convert, [(str(f), a.img_out, a.quality) for f in files]))
        print(f"images: {n} crops from {len(files)} bundles")

if __name__ == "__main__":
    main()
