#!/usr/bin/env python3
"""
export_gcse.py — site data for one board from Tom's GCSE/IGCSE Maths question bank exports
(Question Bank folder: data/index.js and data/img/*.js).

    python3 scripts/export_gcse.py --board edexcel         --bank "<1MA1 Question Bank>"  [--images]   -> src/data
    python3 scripts/export_gcse.py --board aqa             --bank "<8300 Question Bank>"  [--images]   -> boards/aqa/data
    python3 scripts/export_gcse.py --board igcse-edexcel   --bank "<4MA1 Question Bank>"  [--images]   -> boards/igcse-edexcel/data
    python3 scripts/export_gcse.py --board igcse-cambridge --bank "<0580 Question Bank>"  [--images]   -> boards/igcse-cambridge/data

Crops go to public/img/<CODE>_<prefix>/ (the code keeps the four boards' bundles apart: JUN24_1H exists in 1MA1, 8300 and 4MA1).
Mark schemes: Edexcel 1MA1 and Cambridge 0580 show the whole question with this part's rows marked (msBands);
AQA 8300 and Edexcel 4MA1 have a crop per part. The examiners' report is shown as text.
"""
import argparse, base64, io, json, pathlib, re, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from topics_gcse import TOPICS, slugs_for, topic_statements, dfe_extra, FAMILY

BOARD = {
  "edexcel":         dict(code="1MA1", out="src/data", qual="GCSE", name="Pearson Edexcel GCSE (9–1) Mathematics 1MA1, Higher tier"),
  "aqa":             dict(code="8300", out="boards/aqa/data", qual="GCSE", name="AQA GCSE Mathematics 8300, Higher tier"),
  "igcse-edexcel":   dict(code="4MA1", out="boards/igcse-edexcel/data", qual="International GCSE", name="Pearson Edexcel International GCSE Mathematics A 4MA1, Higher tier"),
  "igcse-cambridge": dict(code="0580", out="boards/igcse-cambridge/data", qual="IGCSE", name="Cambridge IGCSE Mathematics 0580, Extended"),
}
STRANDS = ["Number", "Ratio and proportion", "Algebra", "Geometry", "Probability", "Statistics"]

def paper_title(board, p):
    c, pap, y = BOARD[board]["code"], p["paper"], p["year"]
    if board in ("edexcel", "aqa"):
        n = int(pap[0]); return f"Paper {n}{'H'}: {'Non-calculator' if n == 1 else 'Calculator'}"
    if board == "igcse-edexcel":
        return f"Paper {pap}" + (" (regional)" if pap.endswith("R") else "")
    new = y >= 2025
    if pap.startswith("2"): return f"Paper {pap}: " + ("Non-calculator" if new else "Short answer")
    return f"Paper {pap}: " + ("Calculator" if new else "Structured")

def calc_allowed(board, p):
    if board in ("edexcel", "aqa"): return not p["paper"].startswith("1")
    if board == "igcse-edexcel": return True
    return not (p["paper"].startswith("2") and p["year"] >= 2025)

def label(l):
    m = re.match(r"^0*(\d+)(.*)$", l)
    return m.group(1) + m.group(2) if m else l

def short(text):
    t = re.sub(r"^(understand and use|know and use|use and apply|use|understand|know|apply|calculate|recognise and use|recognise|identify)\s+", "", text.strip(), flags=re.I)
    t = re.sub(r"\s+", " ", t).split("; ")[0].rstrip(".")
    if len(t) > 72: t = re.sub(r"\s+\S*$", "", t[:70]).rstrip(",;:(") + "…"
    return t[:1].upper() + t[1:]

def clean_er(t):
    t = re.sub(r"\s+", " ", (t or "")).strip()
    t = re.sub(r"^(Question\s*)?\d{1,2}(\s*\([a-z]{1,4}\))*\s*(?=[A-Z])", "", t)
    return t.strip()

def tidy_mc(lines):
    out = []
    for m in lines or []:
        m = re.sub(r"\s+", " ", m).strip()
        if m: out.append(m)
    return out

def load_qb(bank):
    js = (bank / "data" / "index.js").read_text(encoding="utf-8")
    return json.loads(js[js.index("{"): js.rstrip().rstrip(";").rindex("}") + 1])

def img(code, name):
    if not name: return None
    pre = "_".join(name.split("_")[:2])
    return f"/img/{code}_{pre}/{pathlib.Path(name).stem}.webp"

def convert(args):
    f, img_out, quality, code = args
    from PIL import Image
    txt = pathlib.Path(f).read_text(encoding="utf-8")
    m = re.match(r'QBIMG_LOADED\("([^"]+)",(\{.*\})\);?\s*$', txt, re.S)
    bundle = json.loads(m.group(2))
    n = 0
    for name, data in bundle.items():
        pre = "_".join(name.split("_")[:2])
        dest = pathlib.Path(img_out) / f"{code}_{pre}"; dest.mkdir(parents=True, exist_ok=True)
        im = Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1]))).convert("L")
        im.save(dest / (pathlib.Path(name).stem + ".webp"), "WEBP", quality=quality, method=4)
        n += 1
    return n

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", required=True, choices=list(BOARD))
    ap.add_argument("--bank", required=True)
    ap.add_argument("--img-out", default="public/img")
    ap.add_argument("--images", action="store_true")
    ap.add_argument("--quality", type=int, default=70)
    a = ap.parse_args()
    B = BOARD[a.board]; code = B["code"]
    bank, out = pathlib.Path(a.bank), pathlib.Path(B["out"]); out.mkdir(parents=True, exist_ok=True)
    QB = load_qb(bank)
    papers = {p["id"]: p for p in QB["papers"]}
    stmt = {st["id"]: dict(st, sec=s) for s in QB["spec"] for st in s["st"]}
    byid = {q["id"]: q for q in QB["q"]}
    pid = lambda p: f"{code}-{p['paper']}-{p['prefix'].split('_')[0]}"
    questions, per_paper = [], defaultdict(list)
    weighting = defaultdict(lambda: defaultdict(int))
    tc = defaultdict(lambda: {"parts": 0, "marks": 0, "papers": set()})
    strand_of = {s: st for s, _, st in TOPICS}
    no_topic = 0
    for q in QB["q"]:
        p = papers[q["p"]]
        A = [s for s, r in q.get("st", []) if r == "A"]; C = [s for s, r in q.get("st", []) if r != "A"]
        slugs = []
        qtx = q.get("qt", "") + " " + " ".join(q.get("mc") or [])
        for sid in A:
            for s in slugs_for(a.board, sid, qtx):
                if s not in slugs: slugs.append(s)
        if FAMILY[a.board] == "dfe" and any(x in ("A4", "A17", "A18", "A6") for x in A):
            for s in dfe_extra(qtx):
                if s not in slugs: slugs.append(s)
        if not slugs:
            for sid in C:
                for s in slugs_for(a.board, sid, qtx):
                    if s not in slugs: slugs.append(s)
        if not slugs: no_topic += 1
        typ = next((s[2:] for s in q.get("sk", []) if s.startswith("T ")), "")
        feats = [s[2:] for s in q.get("sk", []) if s.startswith("F ")]
        bands = q.get("mb") or []
        rec = {
            "id": f"{pid(p)}-{q['l']}", "paperId": pid(p), "bundle": f"{code}_{p['prefix']}", "series": p["series"], "year": p["year"],
            "paper": p["paper"], "paperName": paper_title(a.board, p), "area": strand_of.get(slugs[0], "") if slugs else "",
            "question": label(q["l"]), "marks": q["m"], "level": p["paper"], "difficulty": (q.get("d") if q.get("d") in ("Easy", "Hard") else None),
            "topics": slugs, "statements": A + C, "assesses": A, "type": typ, "calc": calc_allowed(a.board, p),
            "commands": q.get("cmd", []), "features": feats, "mistakes": [],
            "text": re.sub(r"\s+", " ", q.get("qt", "")).strip(), "erText": clean_er(q.get("et")),
            "crop": img(code, q.get("qi")), "msCrop": img(code, q.get("mi")), "erCrop": None,
            "msBands": bands if bands else [],
            "context": [img(code, byid[c]["qi"]) for c in q.get("cp", []) if c in byid and byid[c].get("qi")],
            "fromReport": bool(q.get("et")),
        }
        questions.append(rec); per_paper[rec["paperId"]].append(rec["id"])
        for s in slugs[:1]: weighting[rec["paperId"]][strand_of[s]] += q["m"]
        for s in slugs:
            t = tc[s]; t["parts"] += 1; t["marks"] += q["m"]; t["papers"].add(f"Paper {p['paper']}")
    (out / "questions.json").write_text(json.dumps(questions, ensure_ascii=False), encoding="utf-8")

    recs = []
    for p in QB["papers"]:
        i = pid(p)
        recs.append({"id": i, "bundle": f"{code}_{p['prefix']}", "series": p["series"], "year": p["year"], "qual": B["qual"], "spec": code,
            "paper": p["paper"], "name": paper_title(a.board, p), "calc": calc_allowed(a.board, p), "area": "", "total": p["total"],
            "files": {}, "slug": f"{p['series'].lower().replace(' ', '-')}-{code.lower()}-{p['paper'].lower()}", "questions": per_paper[i]})
    mon = {"January": 1, "March": 3, "June": 6, "November": 11}
    recs.sort(key=lambda r: (-r["year"], -mon.get(r["series"].split()[0], 0), r["paper"]))
    (out / "papers.json").write_text(json.dumps(recs, ensure_ascii=False, indent=0), encoding="utf-8")

    ts = topic_statements(a.board, list(stmt))
    trecs = []
    for slug, name, strand in TOPICS:
        t = tc[slug]
        if not t["parts"]: continue
        ids = ts[slug]
        trecs.append({"slug": slug, "name": name, "strand": strand, "statements": ids,
            "statementText": {i: stmt[i]["t"] for i in ids}, "levels": {i: stmt[i].get("lv") or "" for i in ids},
            "parts": t["parts"], "marks": t["marks"], "papers": sorted(t["papers"])})
    (out / "topics.json").write_text(json.dumps(trecs, ensure_ascii=False, indent=0), encoding="utf-8")

    srecs = []
    for s in QB["spec"]:
        srecs.append({"code": s["code"], "title": re.sub(r"^\S+\s+", "", s["title"]) if re.match(r"^[\dE.]+\s", s["title"]) else s["title"], "area": s.get("area"),
            "statements": [{"id": st["id"], "short": st.get("sh") or short(st["t"]), "text": st["t"], "guidance": st.get("g") or "", "level": st.get("lv") or "",
                            "aLevelPart": st.get("ap") or "", "topics": slugs_for(a.board, st["id"], "")} for st in s["st"]]})
    (out / "spec.json").write_text(json.dumps(srecs, ensure_ascii=False, indent=0), encoding="utf-8")
    (out / "weighting.json").write_text(json.dumps({"areas": {s: s for s in STRANDS}, "byPaper": {k: dict(v) for k, v in weighting.items()}}, ensure_ascii=False), encoding="utf-8")
    if not (out / "booklet.json").exists(): (out / "booklet.json").write_text("{}", encoding="utf-8")
    unm = [i for i in stmt if not slugs_for(a.board, i, "")]
    print(f"{a.board}: questions {len(questions)}, papers {len(recs)}, topics {len(trecs)}; statements not on a topic: {unm}; parts with no topic: {no_topic}")

    if a.images:
        files = sorted((bank / "data" / "img").glob("*.js"))
        with ProcessPoolExecutor(2) as ex:
            n = sum(ex.map(convert, [(str(f), a.img_out, a.quality, code) for f in files]))
        print(f"images: {n} crops from {len(files)} bundles")

if __name__ == "__main__":
    main()
