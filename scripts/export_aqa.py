#!/usr/bin/env python3
"""
export_aqa.py — data for the AQA section (/aqa/) from the AQA Maths question bank
(Dropbox\\Teaching\\Maths\\AQA\\Question Bank: data/index.js, data/img/*.js).

    python scripts/export_aqa.py --bank "<Question Bank folder>"            # writes boards/aqa/data/*.json
    python scripts/export_aqa.py --bank "<Question Bank folder>" --images   # also public/img/<bundle>/*.webp

Same shape as the OCR export: mark-scheme crops are per part, the examiners' report is text only, every part
has a difficulty (from the report wording; `fromReport` is false where there was no report comment and it was
judged from the question), and later parts carry `context` (the crops of the earlier parts with the stem).
The bank tags each part with AQA's 88 statements split into our 148 sub-topics; the site's "statements" are
those 148 leaves, grouped under AQA's lettered sections A to S.
"""
import argparse, base64, io, json, pathlib, re
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

TOPICS = [
  ("proof", "Proof, including contradiction", "Pure", "A1.1 A1.2 A1.3 A1.4"),
  ("indices-and-surds", "Indices and surds", "Pure", "B1 B2"),
  ("quadratics", "Quadratics and the discriminant", "Pure", "B3.1 B3.2 B3.3 B3.4"),
  ("simultaneous-equations", "Simultaneous equations", "Pure", "B4"),
  ("inequalities", "Inequalities", "Pure", "B5.1 B5.2 B5.3"),
  ("algebraic-methods", "Algebraic methods: polynomials, factor theorem and rational expressions", "Pure", "B6.1 B6.2 B6.3"),
  ("graphs-and-transformations", "Graphs and transformations", "Pure", "B7.1 B7.3 B7.4 B9.1 B9.2"),
  ("functions", "Functions, composite and inverse functions, modulus", "Pure", "B7.2 B8.1 B8.2 B11"),
  ("partial-fractions", "Partial fractions", "Pure", "B10 H6"),
  ("straight-lines", "Straight lines", "Pure", "C1.1 C1.2 C1.3"),
  ("circles", "Circles", "Pure", "C2.1 C2.2"),
  ("parametric-equations", "Parametric equations", "Pure", "C3 C4"),
  ("binomial-expansion", "Binomial expansion", "Pure", "D1.1 D1.2"),
  ("sequences-and-series", "Sequences and series", "Pure", "D2.1 D2.2 D3 D4 D5.1 D5.2 D6"),
  ("trigonometric-ratios", "Trigonometric ratios, graphs, radians and the sine and cosine rules", "Pure", "E1.1 E1.2 E3.1 E3.2"),
  ("small-angle-approximations", "Small-angle approximations", "Pure", "E2"),
  ("reciprocal-trig-functions", "Reciprocal and inverse trigonometric functions", "Pure", "E4.1 E4.2"),
  ("trig-identities", "Trigonometric identities and proofs", "Pure", "E5.1 E5.2 E8"),
  ("trigonometric-equations", "Solving trigonometric equations", "Pure", "E7"),
  ("double-angle-formulae", "Compound and double-angle formulae, R cos(θ ± α)", "Pure", "E6.1 E6.2 E6.3"),
  ("trigonometric-modelling", "Trigonometry in context", "Pure", "E9"),
  ("exponentials-and-logs", "Exponentials and logarithms", "Pure", "F1 F2 F3 F4 F5 F6"),
  ("exponential-modelling", "Exponential growth, decay and modelling", "Pure", "F7"),
  ("differentiation", "Differentiation: first principles, gradients, stationary points", "Pure", "G1.1 G1.2 G1.3 G1.4 G2.1 G2.2 G3.1 G3.2 G3.3 G3.4"),
  ("differentiation-rules", "Chain, product and quotient rules; connected rates of change", "Pure", "G4.1 G4.2 G4.3 G4.4"),
  ("implicit-and-parametric-differentiation", "Implicit and parametric differentiation", "Pure", "G5.1 G5.2"),
  ("differential-equations", "Differential equations", "Pure", "G6 H7 H8"),
  ("integration", "Integration: standard integrals, definite integrals and areas", "Pure", "H1 H2.1 H2.2 H3.1 H3.2 H4"),
  ("integration-by-parts-and-substitution", "Integration by parts and by substitution", "Pure", "H5.1 H5.2"),
  ("numerical-methods", "Numerical methods: roots, iteration and Newton–Raphson", "Pure", "I1 I2.1 I2.2 I4"),
  ("trapezium-rule", "Trapezium rule and numerical integration", "Pure", "I3"),
  ("vectors", "Vectors", "Pure", "J1.1 J1.2 J2 J3 J4 J5"),
  ("sampling", "Sampling", "Statistics", "K1.1 K1.2"),
  ("data-presentation", "Data presentation: histograms, box plots, measures and outliers", "Statistics", "L1.1 L1.2 L3.1 L3.2 L4.1 L4.2"),
  ("correlation-and-regression", "Correlation and regression", "Statistics", "L2.1 L2.2"),
  ("probability", "Probability, including conditional probability", "Statistics", "M1 M2.1 M2.2 M2.3 M3"),
  ("binomial-distribution", "Discrete distributions and the binomial distribution", "Statistics", "N1.1 N1.2"),
  ("normal-distribution", "Normal distribution", "Statistics", "N2.1 N2.2 N2.3 N2.4 N3"),
  ("hypothesis-testing", "Hypothesis testing", "Statistics", "O1.1 O1.2 O2 O3"),
  ("large-data-set", "The large data set", "Statistics", ""),  # flagged by lds
  ("kinematics", "Kinematics: language and graphs", "Mechanics", "P1 Q1 Q2.1 Q2.2"),
  ("constant-acceleration", "Constant acceleration (SUVAT)", "Mechanics", "Q3.1 Q3.2"),
  ("variable-acceleration", "Variable acceleration", "Mechanics", "Q4.1 Q4.2"),
  ("projectiles", "Projectiles", "Mechanics", "Q5"),
  ("forces-and-newtons-laws", "Forces, Newton's laws and connected particles", "Mechanics", "R1 R2.1 R3 R4.1"),
  ("friction-and-forces-in-a-plane", "Friction, resultant forces and motion in a plane", "Mechanics", "R2.2 R4.2 R5 R6"),
  ("moments", "Moments", "Mechanics", "S1"),
]
SECTIONS = {"A": "Proof", "B": "Algebra and functions", "C": "Coordinate geometry in the (x, y) plane", "D": "Sequences and series", "E": "Trigonometry",
  "F": "Exponentials and logarithms", "G": "Differentiation", "H": "Integration", "I": "Numerical methods", "J": "Vectors", "K": "Statistical sampling",
  "L": "Data presentation and interpretation", "M": "Probability", "N": "Statistical distributions", "O": "Statistical hypothesis testing",
  "P": "Quantities and units in mechanics", "Q": "Kinematics", "R": "Forces and Newton's laws", "S": "Moments"}
TOPICS = [(s, n, a, ids.split()) for s, n, a, ids in TOPICS]
STMT_TO_SLUGS = defaultdict(list)
for slug, _, _, ids in TOPICS:
    for i in ids: STMT_TO_SLUGS[i].append(slug)

PAPER_TITLE = {("7357", "01"): "Paper 1: Pure", ("7357", "02"): "Paper 2: Pure and Mechanics", ("7357", "03"): "Paper 3: Pure and Statistics",
               ("7356", "01"): "Paper 1: Pure and Mechanics", ("7356", "02"): "Paper 2: Pure and Statistics"}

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
    ap.add_argument("--out", default="boards/aqa/data")
    ap.add_argument("--img-out", default="public/img")
    ap.add_argument("--images", action="store_true")
    ap.add_argument("--quality", type=int, default=72)
    a = ap.parse_args()
    bank, out = pathlib.Path(a.bank), pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    QB = load_qb(bank)
    pid = lambda i: i                                              # 7357-3-JUN24 as in the bank
    papers = {p["id"]: p for p in QB["papers"]}
    area_of = {st["id"]: s["code"][0] for s in QB["spec"] for st in s["st"]}      # AQA's lettered section
    stmt = {st["id"]: st for s in QB["spec"] for st in s["st"]}
    parent = {st["id"]: s for s in QB["spec"] for st in s["st"]}
    split = lambda i: len(parent[i]["st"]) > 1
    s_text = lambda i: (stmt[i]["sh"].rstrip(".") + ".") if split(i) else parent[i]["t"]
    s_guid = lambda i: (f"Our sub-topic of AQA statement {parent[i]['code']} ({parent[i]['title']}). AQA's wording: {parent[i]['t']}" if split(i) else "")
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
            "lds": bool(q.get("lds")), "fromReport": q.get("ds") == "report wording", "section": q.get("sec") or "",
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
            "files": {}, "slug": f"{p['series'].lower().replace(' ', '-')}-{p['spec']}-{int(p['paper'])}", "questions": per_paper[i]})
    recs.sort(key=lambda r: (-r["year"], r["series"], r["spec"], r["paper"]))
    (out / "papers.json").write_text(json.dumps(recs, ensure_ascii=False, indent=0), encoding="utf-8")

    lv = lambda i: stmt[i].get("lv") or ""
    trecs = []
    for slug, name, strand, ids in TOPICS:
        t = tc[slug]
        only_a = bool(ids) and all(lv(i) == "A level only" for i in ids)
        trecs.append({"slug": slug, "name": name, "strand": strand, "statements": ids,
            "statementText": {i: (stmt[i]["sh"] if split(i) else parent[i]["t"]) for i in ids}, "levels": {i: lv(i) for i in ids},
            "parts": t["parts"], "marks": t["marks"], "papers": sorted(t["papers"], key=lambda s: (s.startswith("AS"), s)),
            "asOrA": "A level only" if only_a else "AS and A level"})
    (out / "topics.json").write_text(json.dumps(trecs, ensure_ascii=False, indent=0), encoding="utf-8")

    srecs = []
    for letter, title in SECTIONS.items():
        secs = [s for s in QB["spec"] if s["code"][0] == letter]
        srecs.append({"code": letter, "title": title, "area": secs[0].get("area"),
            "statements": [{"id": st["id"], "short": st.get("sh") or short(st["t"]), "text": s_text(st["id"]), "guidance": s_guid(st["id"]), "level": st.get("lv") or "",
                            "aLevelPart": (st.get("ap") or (s.get("ap") if not split(st["id"]) else "")) or "", "topics": STMT_TO_SLUGS.get(st["id"], [])} for s in secs for st in s["st"]]})
    (out / "spec.json").write_text(json.dumps(srecs, ensure_ascii=False, indent=0), encoding="utf-8")
    (out / "weighting.json").write_text(json.dumps({"areas": dict(SECTIONS), "byPaper": {k: dict(v) for k, v in weighting.items()}}, ensure_ascii=False), encoding="utf-8")
    unm = [i for i in stmt if i not in STMT_TO_SLUGS]
    print(f"questions {len(questions)}, papers {len(recs)}, topics {len(trecs)}; statements not on a topic: {unm}; parts with no topic: {sum(1 for q in questions if not q['topics'])}")

    if a.images:
        files = sorted((bank / "data" / "img").glob("*.js"))
        with ProcessPoolExecutor() as ex:
            n = sum(c for _, c in ex.map(convert, [(str(f), a.img_out, a.quality) for f in files]))
        print(f"images: {n} crops from {len(files)} bundles")

if __name__ == "__main__":
    main()
