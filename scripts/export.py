#!/usr/bin/env python3
"""
export.py — build the site's data files (and optionally the WebP crops) from the question bank app export.

It reads the app's own data (data/index.js and data/img/*.js), so it does not depend on qbank.db's schema.

Usage, from the site repo root, with the Question Bank folder in Dropbox:
    python scripts/export.py --bank "C:/Users/twhit/Dropbox/Teaching/Edexcel Maths Past Papers/Question Bank"
    python scripts/export.py --bank "<same>" --images          # also converts crops to public/img/<bundle>/*.webp
    python scripts/export.py --bank "<same>" --images --only OCT21_8MA022   # one bundle, for testing

Writes:
    src/data/questions.json   one object per question part
    src/data/papers.json      one object per paper with its parts in order
    src/data/topics.json      site topics (slug, name, strand, spec statements, counts)
    src/data/weighting.json   marks per spec area per paper
    public/img/<bundle>/*.webp (with --images; needs Pillow: pip install pillow)
"""
import argparse, base64, io, json, pathlib, re, sys
from collections import defaultdict

# ---- Spec statement -> site topic slug (the keyword map in the build brief) ----
TOPICS = [
  # slug, name, strand, statement ids
  ("proof", "Proof, including contradiction", "Pure", ["P1.1"]),
  ("indices-and-surds", "Indices and surds", "Pure", ["P2.1", "P2.2"]),
  ("quadratics", "Quadratics and the discriminant", "Pure", ["P2.3"]),
  ("simultaneous-equations", "Simultaneous equations", "Pure", ["P2.4"]),
  ("inequalities", "Inequalities", "Pure", ["P2.5"]),
  ("algebraic-methods", "Algebraic methods: polynomials, factor theorem and division", "Pure", ["P2.6"]),
  ("graphs-and-transformations", "Graphs and transformations", "Pure", ["P2.7", "P2.9"]),
  ("functions", "Functions, composite and inverse functions, modulus", "Pure", ["P2.8", "P2.11"]),
  ("partial-fractions", "Partial fractions", "Pure", ["P2.10", "P8.6"]),
  ("straight-lines", "Straight lines", "Pure", ["P3.1"]),
  ("circles", "Circles", "Pure", ["P3.2"]),
  ("parametric-equations", "Parametric equations", "Pure", ["P3.3", "P3.4"]),
  ("binomial-expansion", "Binomial expansion", "Pure", ["P4.1"]),
  ("sequences-and-series", "Sequences and series", "Pure", ["P4.2", "P4.3", "P4.4", "P4.5", "P4.6"]),
  ("trigonometric-ratios", "Trigonometric ratios, graphs, radians and the sine and cosine rules", "Pure", ["P5.1", "P5.3"]),
  ("small-angle-approximations", "Small-angle approximations", "Pure", ["P5.2"]),
  ("reciprocal-trig-functions", "Reciprocal and inverse trigonometric functions", "Pure", ["P5.4"]),
  ("trig-identities", "Trigonometric identities and proofs", "Pure", ["P5.5", "P5.8"]),
  ("trigonometric-equations", "Solving trigonometric equations", "Pure", ["P5.7"]),
  ("double-angle-formulae", "Addition and double-angle formulae, harmonic form", "Pure", ["P5.6"]),
  ("trigonometric-modelling", "Trigonometric modelling", "Pure", ["P5.9"]),
  ("exponentials-and-logs", "Exponentials and logarithms", "Pure", ["P6.1", "P6.2", "P6.3", "P6.4", "P6.5", "P6.6"]),
  ("exponential-modelling", "Exponential growth, decay and modelling", "Pure", ["P6.7"]),
  ("differentiation", "Differentiation: first principles, gradients, stationary points", "Pure", ["P7.1", "P7.2", "P7.3"]),
  ("differentiation-rules", "Chain, product and quotient rules; connected rates of change", "Pure", ["P7.4"]),
  ("implicit-and-parametric-differentiation", "Implicit and parametric differentiation", "Pure", ["P7.5"]),
  ("differential-equations", "Differential equations", "Pure", ["P7.6", "P8.7", "P8.8"]),
  ("integration", "Integration: standard integrals, definite integrals and areas", "Pure", ["P8.1", "P8.2", "P8.3", "P8.4"]),
  ("integration-by-parts-and-substitution", "Integration by parts and by substitution", "Pure", ["P8.5"]),
  ("numerical-methods", "Numerical methods: roots, iteration and Newton–Raphson", "Pure", ["P9.1", "P9.2", "P9.3", "P9.5"]),
  ("trapezium-rule", "Trapezium rule", "Pure", ["P9.4"]),
  ("vectors", "Vectors", "Pure", ["P10.1", "P10.2", "P10.3", "P10.4", "P10.5"]),
  ("sampling", "Sampling", "Statistics", ["S1.1"]),
  ("data-presentation", "Data presentation: histograms, box plots, measures and outliers", "Statistics", ["S2.1", "S2.3", "S2.4"]),
  ("correlation-and-regression", "Correlation and regression", "Statistics", ["S2.2"]),
  ("probability", "Probability, including conditional probability", "Statistics", ["S3.1", "S3.2", "S3.3"]),
  ("binomial-distribution", "Discrete distributions and the binomial distribution", "Statistics", ["S4.1"]),
  ("normal-distribution", "Normal distribution", "Statistics", ["S4.2", "S4.3"]),
  ("hypothesis-testing", "Hypothesis testing", "Statistics", ["S5.1", "S5.2", "S5.3"]),
  ("large-data-set", "The large data set", "Statistics", []),  # flagged by lds
  ("kinematics", "Kinematics: language and graphs", "Mechanics", ["M6.1", "M7.1", "M7.2"]),
  ("constant-acceleration", "Constant acceleration (SUVAT)", "Mechanics", ["M7.3"]),
  ("variable-acceleration", "Variable acceleration", "Mechanics", ["M7.4"]),
  ("projectiles", "Projectiles", "Mechanics", ["M7.5"]),
  ("forces-and-newtons-laws", "Forces, Newton's laws and connected particles", "Mechanics", ["M8.1", "M8.2", "M8.3", "M8.4"]),
  ("friction-and-forces-in-a-plane", "Friction, resultant forces and motion in a plane", "Mechanics", ["M8.5", "M8.6"]),
  ("moments", "Moments", "Mechanics", ["M9.1"]),
]
STMT_TO_SLUGS = defaultdict(list)
for slug, _, _, ids in TOPICS:
    for i in ids:
        STMT_TO_SLUGS[i].append(slug)

PAPER_NAME = {"01": "Paper 1", "02": "Paper 2", "03": "Paper 3", "21": "Paper 2 (Statistics)", "22": "Paper 2 (Mechanics)", "31": "Paper 3 (Statistics)", "32": "Paper 3 (Mechanics)"}

def label(l):
    """'04' -> '4', '07a' -> '7(a)', '12(ii)(b)' kept."""
    m = re.match(r"^0*(\d+)(.*)$", l)
    if not m: return l
    n, rest = m.group(1), m.group(2)
    if rest and not rest.startswith("("):
        rest = "(" + rest + ")"
    return n + rest

def load_qb(bank):
    js = (bank / "data" / "index.js").read_text(encoding="utf-8")
    assert js.startswith("window.QB="), "unexpected index.js"
    return json.loads(js[len("window.QB="):].rstrip(";\n"))

def img_path(prefix, name):
    return f"/img/{prefix}/{pathlib.Path(name).stem}.webp" if name else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bank", required=True, help="Question Bank folder (contains data/index.js)")
    ap.add_argument("--out", default="src/data")
    ap.add_argument("--img-out", default="public/img")
    ap.add_argument("--images", action="store_true", help="convert crops to WebP")
    ap.add_argument("--only", help="only this bundle prefix (testing)")
    ap.add_argument("--quality", type=int, default=72)
    a = ap.parse_args()
    bank, out = pathlib.Path(a.bank), pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    QB = load_qb(bank)
    papers = {p["id"]: p for p in QB["papers"]}
    area_of = {st["id"]: s["code"] for s in QB["spec"] for st in s["st"]}
    area_title = {s["code"]: s["title"] for s in QB["spec"]}
    stmt_text = {st["id"]: st["t"] for s in QB["spec"] for st in s["st"]}
    stmt_level = {st["id"]: st.get("lv") for s in QB["spec"] for st in s["st"]}

    questions, per_paper, weighting = [], defaultdict(list), defaultdict(lambda: defaultdict(int))
    topic_counts = defaultdict(lambda: {"parts": 0, "marks": 0, "papers": set(), "levels": set()})
    for q in QB["q"]:
        p = papers[q["p"]]
        if a.only and p["prefix"] != a.only: continue
        slugs = []
        for sid, _role in q.get("st", []):
            for s in STMT_TO_SLUGS.get(sid, []):
                if s not in slugs: slugs.append(s)
        if q.get("lds"): slugs.append("large-data-set")
        level = "AS" if p["qual"] == "AS" else "A level"
        rec = {
            "id": q["id"], "paperId": p["id"], "bundle": p["prefix"],
            "series": p["series"], "year": p["year"], "paper": PAPER_NAME.get(p["paper"], p["name"]),
            "paperName": p["name"], "area": p["area"], "question": label(q["l"]),
            "marks": q["m"], "level": level, "difficulty": None if q["d"] == "Not rated" else q["d"],
            "topics": slugs, "statements": [s for s, _ in q.get("st", [])],
            "ao": q.get("ao"), "commands": q.get("cmd", []), "features": q.get("fl", []),
            "mistakes": q.get("mc", []), "text": q.get("qt", ""), "erText": q.get("et") or "",
            "crop": img_path(p["prefix"], q.get("qi")), "msCrop": img_path(p["prefix"], q.get("mi")),
            "erCrop": img_path(p["prefix"], q.get("ei")), "msBands": q.get("mb") or [],
            "lds": bool(q.get("lds")),
        }
        questions.append(rec)
        per_paper[p["id"]].append(rec["id"])
        for sid, role in q.get("st", []):
            if role == "A":  # assesses
                weighting[p["id"]][area_of.get(sid, "?")] += q["m"]
        for s in slugs:
            tc = topic_counts[s]; tc["parts"] += 1; tc["marks"] += q["m"]; tc["papers"].add(rec["paper"]); tc["levels"].add(level)

    (out / "questions.json").write_text(json.dumps(questions, ensure_ascii=False), encoding="utf-8")

    paper_recs = []
    for pid, p in papers.items():
        if a.only and p["prefix"] != a.only: continue
        paper_recs.append({"id": pid, "bundle": p["prefix"], "series": p["series"], "year": p["year"], "qual": p["qual"],
            "spec": p["spec"], "paper": PAPER_NAME.get(p["paper"], p["name"]), "name": p["name"], "area": p["area"],
            "total": p["total"], "files": {"qp": p["qp"], "ms": p["ms"], "er": p["er"]},
            "slug": f"{p['series'].lower().replace(' ', '-')}-{p['spec'].lower()}-{p['paper']}",
            "questions": per_paper[pid]})
    paper_recs.sort(key=lambda r: (-r["year"], r["series"], r["spec"], r["paper"]))
    (out / "papers.json").write_text(json.dumps(paper_recs, ensure_ascii=False, indent=0), encoding="utf-8")

    topic_recs = []
    for slug, name, strand, ids in TOPICS:
        tc = topic_counts[slug]
        topic_recs.append({"slug": slug, "name": name, "strand": strand, "statements": ids,
            "statementText": {i: stmt_text.get(i, "") for i in ids}, "levels": {i: stmt_level.get(i) for i in ids},
            "parts": tc["parts"], "marks": tc["marks"], "papers": sorted(tc["papers"]),
            "asOrA": "AS and A level" if "AS" in tc["levels"] else "A level only"})
    (out / "topics.json").write_text(json.dumps(topic_recs, ensure_ascii=False, indent=0), encoding="utf-8")

    spec_recs = []
    for sec in QB["spec"]:
        spec_recs.append({"code": sec["code"], "title": sec["title"], "area": sec.get("area"),
            "statements": [{"id": st["id"], "short": st.get("sh") or "", "text": st["t"], "guidance": st.get("g") or "",
                            "level": st.get("lv") or "", "aLevelPart": st.get("ap") or "",
                            "topics": STMT_TO_SLUGS.get(st["id"], [])} for st in sec["st"]]})
    (out / "spec.json").write_text(json.dumps(spec_recs, ensure_ascii=False, indent=0), encoding="utf-8")
    (out / "weighting.json").write_text(json.dumps({"areas": area_title, "byPaper": {k: dict(v) for k, v in weighting.items()}}, ensure_ascii=False), encoding="utf-8")
    print(f"questions {len(questions)}, papers {len(paper_recs)}, topics {len(topic_recs)} -> {out}")

    if a.images:
        from PIL import Image
        img_dir = bank / "data" / "img"
        n = 0
        for f in sorted(img_dir.glob("*.js")):
            prefix = f.stem
            if a.only and prefix != a.only: continue
            txt = f.read_text(encoding="utf-8")
            m = re.match(r'QBIMG_LOADED\("([^"]+)",(\{.*\})\);?\s*$', txt, re.S)
            if not m: print("skip", f.name); continue
            bundle = json.loads(m.group(2))
            dest = pathlib.Path(a.img_out) / prefix; dest.mkdir(parents=True, exist_ok=True)
            for name, data in bundle.items():
                raw = base64.b64decode(data.split(",", 1)[1])
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                target = dest / (pathlib.Path(name).stem + ".webp")
                if not target.exists():
                    im.save(target, "WEBP", quality=a.quality, method=6)
                n += 1
            print(f"{prefix}: {len(bundle)} crops")
        print(f"images: {n}")

if __name__ == "__main__":
    main()
