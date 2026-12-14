"""The site's GCSE Maths topics and how each board's specification statements map to them.

One topic list for all four boards (the same slugs under /questions/, /aqa/questions/, /igcse-edexcel/questions/
and /igcse-cambridge/questions/). A part goes on every topic of its "assesses" statements; where one statement
covers two topics (DfE G16: area and volume; S3: histograms and cumulative frequency) the question text decides.
"""
import re

# slug, name, strand
TOPICS = [
  # Number
  ("types-of-number", "Factors, multiples, primes, HCF and LCM", "Number"),
  ("fractions-and-decimals", "Fractions, decimals and the four operations", "Number"),
  ("recurring-decimals", "Recurring decimals", "Number"),
  ("indices", "Powers, roots and the laws of indices", "Number"),
  ("surds", "Surds", "Number"),
  ("standard-form", "Standard form", "Number"),
  ("estimation-and-rounding", "Rounding, estimation and using a calculator", "Number"),
  ("bounds", "Upper and lower bounds", "Number"),
  ("percentages", "Percentages and reverse percentages", "Number"),
  ("compound-interest-growth-and-decay", "Compound interest, growth and decay", "Number"),
  ("counting-and-listing", "Systematic listing and the product rule for counting", "Number"),
  ("sets-and-venn-diagrams", "Sets, set notation and Venn diagrams", "Number"),
  # Ratio, proportion and rates of change
  ("ratio", "Ratio", "Ratio and proportion"),
  ("direct-and-inverse-proportion", "Direct and inverse proportion", "Ratio and proportion"),
  ("compound-measures-and-units", "Speed, density, pressure, units and time", "Ratio and proportion"),
  ("real-life-graphs", "Real-life graphs, gradients and areas under graphs", "Ratio and proportion"),
  ("scale-drawings-and-bearings", "Scale drawings, maps and bearings", "Ratio and proportion"),
  # Algebra
  ("expressions-and-substitution", "Algebraic notation, expressions and substitution", "Algebra"),
  ("expanding-and-factorising", "Expanding brackets and factorising", "Algebra"),
  ("algebraic-fractions", "Algebraic fractions", "Algebra"),
  ("rearranging-formulae", "Rearranging formulae", "Algebra"),
  ("linear-equations", "Linear equations and forming equations", "Algebra"),
  ("quadratic-equations", "Quadratic equations and completing the square", "Algebra"),
  ("simultaneous-equations", "Simultaneous equations", "Algebra"),
  ("inequalities", "Inequalities", "Algebra"),
  ("sequences", "Sequences and the nth term", "Algebra"),
  ("functions", "Functions, composite and inverse functions", "Algebra"),
  ("algebraic-proof", "Algebraic proof and identities", "Algebra"),
  ("iteration", "Iteration", "Algebra"),
  ("straight-line-graphs", "Straight-line graphs, gradients and midpoints", "Algebra"),
  ("graphs-of-functions", "Quadratic, cubic, reciprocal, exponential and circle graphs", "Algebra"),
  ("graph-transformations", "Transformations of graphs", "Algebra"),
  ("differentiation", "Differentiation (IGCSE)", "Algebra"),
  # Geometry and measures
  ("angles-and-polygons", "Angles, triangles, quadrilaterals and polygons", "Geometry"),
  ("constructions-and-loci", "Constructions, loci, plans and elevations", "Geometry"),
  ("congruence-and-similarity", "Congruence and similarity", "Geometry"),
  ("transformations", "Transformations: rotation, reflection, translation, enlargement", "Geometry"),
  ("circle-theorems", "Circle theorems", "Geometry"),
  ("area-and-perimeter", "Area, perimeter, circles, arcs and sectors", "Geometry"),
  ("volume-and-surface-area", "Volume and surface area", "Geometry"),
  ("pythagoras-and-trigonometry", "Pythagoras and right-angled trigonometry, including 3D", "Geometry"),
  ("sine-and-cosine-rules", "Sine rule, cosine rule and ½ab sin C", "Geometry"),
  ("trigonometric-graphs-and-equations", "Trigonometric graphs, equations and exact values", "Geometry"),
  ("vectors", "Vectors", "Geometry"),
  # Probability
  ("probability", "Probability, relative frequency and expected outcomes", "Probability"),
  ("tree-diagrams-and-conditional-probability", "Tree diagrams, combined events and conditional probability", "Probability"),
  # Statistics
  ("averages-and-spread", "Averages, range, quartiles and sampling", "Statistics"),
  ("charts-and-diagrams", "Charts, tables and frequency polygons", "Statistics"),
  ("scatter-graphs", "Scatter graphs and correlation", "Statistics"),
  ("histograms", "Histograms", "Statistics"),
  ("cumulative-frequency-and-box-plots", "Cumulative frequency and box plots", "Statistics"),
]
SLUGS = [t[0] for t in TOPICS]

# ---- DfE subject content numbering (Edexcel 1MA1 and AQA 8300 use the same N/A/R/G/P/S statements) ----
DFE = {
  "N1": ["fractions-and-decimals"], "N2": ["fractions-and-decimals"], "N3": ["fractions-and-decimals"],
  "N4": ["types-of-number"], "N5": ["counting-and-listing"], "N6": ["indices"], "N7": ["indices"],
  "N8": ["surds"], "N9": ["standard-form"], "N10": ["recurring-decimals"], "N11": ["ratio"], "N12": ["percentages"],
  "N13": ["compound-measures-and-units"], "N14": ["estimation-and-rounding"], "N15": ["estimation-and-rounding"], "N16": ["bounds"],
  "A1": ["expressions-and-substitution"], "A2": ["expressions-and-substitution"], "A3": ["expressions-and-substitution"],
  "A4": ["expanding-and-factorising"], "A5": ["rearranging-formulae"], "A6": ["algebraic-proof"], "A7": ["functions"],
  "A8": ["straight-line-graphs"], "A9": ["straight-line-graphs"], "A10": ["straight-line-graphs"],
  "A11": ["graphs-of-functions"], "A12": ["graphs-of-functions"], "A13": ["graph-transformations"], "A14": ["graphs-of-functions"],
  "A15": ["real-life-graphs"], "A16": ["graphs-of-functions"], "A17": ["linear-equations"], "A18": ["quadratic-equations"],
  "A19": ["simultaneous-equations"], "A20": ["iteration"], "A21": ["linear-equations"], "A22": ["inequalities"],
  "A23": ["sequences"], "A24": ["sequences"], "A25": ["sequences"],
  "R1": ["compound-measures-and-units"], "R2": ["scale-drawings-and-bearings"], "R3": ["ratio"], "R4": ["ratio"], "R5": ["ratio"],
  "R6": ["ratio"], "R7": ["ratio"], "R8": ["ratio"], "R9": ["percentages"], "R10": ["direct-and-inverse-proportion"],
  "R11": ["compound-measures-and-units"], "R12": ["congruence-and-similarity"], "R13": ["direct-and-inverse-proportion"],
  "R14": ["real-life-graphs"], "R15": ["real-life-graphs"], "R16": ["compound-interest-growth-and-decay"],
  "G1": ["angles-and-polygons"], "G2": ["constructions-and-loci"], "G3": ["angles-and-polygons"], "G4": ["angles-and-polygons"],
  "G5": ["congruence-and-similarity"], "G6": ["angles-and-polygons"], "G7": ["transformations"], "G8": ["transformations"],
  "G9": ["circle-theorems"], "G10": ["circle-theorems"], "G11": ["straight-line-graphs"], "G12": ["volume-and-surface-area"],
  "G13": ["constructions-and-loci"], "G14": ["compound-measures-and-units"], "G15": ["scale-drawings-and-bearings"],
  "G16": ["area-and-perimeter"], "G17": ["area-and-perimeter"], "G18": ["area-and-perimeter"], "G19": ["congruence-and-similarity"],
  "G20": ["pythagoras-and-trigonometry"], "G21": ["trigonometric-graphs-and-equations"], "G22": ["sine-and-cosine-rules"],
  "G23": ["sine-and-cosine-rules"], "G24": ["transformations"], "G25": ["vectors"],
  "P1": ["probability"], "P2": ["probability"], "P3": ["probability"], "P4": ["probability"], "P5": ["probability"],
  "P6": ["sets-and-venn-diagrams"], "P7": ["probability"], "P8": ["tree-diagrams-and-conditional-probability"],
  "P9": ["tree-diagrams-and-conditional-probability"],
  "S1": ["averages-and-spread"], "S2": ["charts-and-diagrams"], "S3": ["histograms"], "S4": ["averages-and-spread"],
  "S5": ["averages-and-spread"], "S6": ["scatter-graphs"],
}
# question-text refinements for DfE statements that cover two topics
VOL = r"volume|prism|cuboid|cylinder|cone|sphere|hemisphere|pyramid|frustum|capacity|surface area"
def dfe_slugs(sid, qtext):
    t = qtext or ""
    if sid in ("G16", "G17") and re.search(VOL, t, re.I): return ["volume-and-surface-area"]
    if sid == "S3":
        if re.search(r"cumulative|box ?plot", t, re.I): return ["cumulative-frequency-and-box-plots"]
        if re.search(r"histogram|frequency density", t, re.I): return ["histograms"]
        return ["charts-and-diagrams"]
    if sid == "S4" and re.search(r"box ?plot|cumulative|quartile", t, re.I): return ["cumulative-frequency-and-box-plots"]
    if sid == "N8":
        if re.search(r"surd|√|rationalis", t, re.I): return ["surds"]
        if re.search(r"π", t): return ["area-and-perimeter"]
        if re.search(r"fraction|mixed number", t, re.I): return ["fractions-and-decimals"]
        return ["surds"]
    if sid == "A12" and re.search(r"\b(sin|cos|tan)\b", t): return ["trigonometric-graphs-and-equations"]
    return DFE.get(sid, [])

def dfe_extra(qtext):
    """Topics added from the question text alone (algebraic fractions sit inside A4)."""
    out = []
    if re.search(r"single fraction|algebraic fraction|simplify fully.{0,40}fraction", qtext or "", re.I): out.append("algebraic-fractions")
    return out

# ---- Pearson Edexcel International GCSE 4MA1 (items like 1.4H-B) ----
IG_TOPIC = {
  "1.1": ["types-of-number"], "1.2": ["fractions-and-decimals"], "1.3": ["fractions-and-decimals"], "1.4": ["indices"],
  "1.5": ["sets-and-venn-diagrams"], "1.6": ["percentages"], "1.7": ["ratio"], "1.8": ["estimation-and-rounding"],
  "1.9": ["standard-form"], "1.10": ["compound-measures-and-units"], "1.11": ["estimation-and-rounding"],
  "2.1": ["expressions-and-substitution"], "2.2": ["expanding-and-factorising"], "2.3": ["expressions-and-substitution"],
  "2.4": ["linear-equations"], "2.5": ["direct-and-inverse-proportion"], "2.6": ["simultaneous-equations"],
  "2.7": ["quadratic-equations"], "2.8": ["inequalities"], "3.1": ["sequences"], "3.2": ["functions"],
  "3.3": ["graphs-of-functions"], "3.4": ["differentiation"],
  "4.1": ["angles-and-polygons"], "4.2": ["angles-and-polygons"], "4.3": ["angles-and-polygons"], "4.4": ["compound-measures-and-units"],
  "4.5": ["constructions-and-loci"], "4.6": ["circle-theorems"], "4.7": ["angles-and-polygons"], "4.8": ["pythagoras-and-trigonometry"],
  "4.9": ["area-and-perimeter"], "4.10": ["volume-and-surface-area"], "4.11": ["congruence-and-similarity"],
  "5.1": ["vectors"], "5.2": ["transformations"], "6.1": ["charts-and-diagrams"], "6.2": ["averages-and-spread"], "6.3": ["probability"],
}
IG_ITEM = {
  "1.3H-A": ["recurring-decimals"], "1.4F-D": ["types-of-number"], "1.4F-E": ["types-of-number"], "1.4H-A": ["surds"], "1.4H-B": ["surds"],
  "1.6F-G": ["compound-interest-growth-and-decay"], "1.6H-A": ["compound-interest-growth-and-decay"], "1.6H-B": ["compound-interest-growth-and-decay"],
  "1.8F-C": ["bounds"], "1.8H-A": ["bounds"], "1.10F-C": ["compound-measures-and-units"],
  "2.2F-A": ["expressions-and-substitution"], "2.2H-C": ["algebraic-fractions"], "2.2H-D": ["quadratic-equations"], "2.2H-E": ["algebraic-proof"],
  "2.3F-F": ["rearranging-formulae"], "2.3H-A": ["rearranging-formulae"], "2.3F-E": ["linear-equations"],
  "2.7H-D": ["simultaneous-equations"],
  "3.3F-A": ["real-life-graphs"], "3.3F-B": ["straight-line-graphs"], "3.3F-C": ["straight-line-graphs"], "3.3F-D": ["straight-line-graphs"],
  "3.3F-E": ["straight-line-graphs"], "3.3F-F": ["real-life-graphs"], "3.3F-G": ["straight-line-graphs"], "3.3F-H": ["straight-line-graphs"],
  "3.3H-B": ["graph-transformations"], "3.3H-C": ["graph-transformations"], "3.3H-D": ["real-life-graphs"], "3.3H-F": ["straight-line-graphs"],
  "3.3H-G": ["straight-line-graphs"],
  "4.4F-D": ["scale-drawings-and-bearings"], "4.4F-E": ["scale-drawings-and-bearings"], "4.4F-A": ["scale-drawings-and-bearings"],
  "4.8H-A": ["trigonometric-graphs-and-equations"], "4.8H-C": ["sine-and-cosine-rules"], "4.8H-E": ["sine-and-cosine-rules"],
  "4.10F-F": ["compound-measures-and-units"],
  "5.2F-H": ["transformations"],
  "6.1H-A": ["histograms"], "6.1H-B": ["cumulative-frequency-and-box-plots"], "6.1H-C": ["cumulative-frequency-and-box-plots"],
  "6.3F-D": ["sets-and-venn-diagrams", "probability"], "6.3H-A": ["tree-diagrams-and-conditional-probability"],
  "6.3H-B": ["tree-diagrams-and-conditional-probability"], "6.3H-C": ["tree-diagrams-and-conditional-probability"],
}
def ig_slugs(sid, qtext=""):
    if sid in IG_ITEM: return IG_ITEM[sid]
    top = re.match(r"(\d+\.\d+)", sid).group(1)
    if top == "6.2" and re.search(r"quartile|interquartile|box ?plot", qtext or "", re.I): return ["cumulative-frequency-and-box-plots"]
    if top == "6.1" and re.search(r"scatter|correlation|line of best fit", qtext or "", re.I): return ["scatter-graphs"]
    return IG_TOPIC.get(top, [])

# ---- Cambridge IGCSE 0580, 2025-2027 syllabus (points like E1.8.2) ----
CIE_TOPIC = {
  "E1.1": ["types-of-number"], "E1.2": ["sets-and-venn-diagrams"], "E1.3": ["indices"], "E1.4": ["fractions-and-decimals"],
  "E1.5": ["fractions-and-decimals"], "E1.6": ["fractions-and-decimals"], "E1.7": ["indices"], "E1.8": ["standard-form"],
  "E1.9": ["estimation-and-rounding"], "E1.10": ["bounds"], "E1.11": ["ratio"], "E1.12": ["compound-measures-and-units"],
  "E1.13": ["percentages"], "E1.14": ["estimation-and-rounding"], "E1.15": ["compound-measures-and-units"],
  "E1.16": ["percentages"], "E1.17": ["compound-interest-growth-and-decay"], "E1.18": ["surds"],
  "E2.1": ["expressions-and-substitution"], "E2.2": ["expanding-and-factorising"], "E2.3": ["algebraic-fractions"], "E2.4": ["indices"],
  "E2.5": ["linear-equations"], "E2.6": ["inequalities"], "E2.7": ["sequences"], "E2.8": ["direct-and-inverse-proportion"],
  "E2.9": ["real-life-graphs"], "E2.10": ["graphs-of-functions"], "E2.11": ["graphs-of-functions"], "E2.12": ["differentiation"],
  "E2.13": ["functions"],
  "E3.1": ["straight-line-graphs"], "E3.2": ["straight-line-graphs"], "E3.3": ["straight-line-graphs"], "E3.4": ["straight-line-graphs"],
  "E3.5": ["straight-line-graphs"], "E3.6": ["straight-line-graphs"], "E3.7": ["straight-line-graphs"],
  "E4.1": ["angles-and-polygons"], "E4.2": ["constructions-and-loci"], "E4.3": ["scale-drawings-and-bearings"],
  "E4.4": ["congruence-and-similarity"], "E4.5": ["angles-and-polygons"], "E4.6": ["angles-and-polygons"],
  "E4.7": ["circle-theorems"], "E4.8": ["circle-theorems"],
  "E5.1": ["compound-measures-and-units"], "E5.2": ["area-and-perimeter"], "E5.3": ["area-and-perimeter"],
  "E5.4": ["volume-and-surface-area"], "E5.5": ["area-and-perimeter"],
  "E6.1": ["pythagoras-and-trigonometry"], "E6.2": ["pythagoras-and-trigonometry"], "E6.3": ["trigonometric-graphs-and-equations"],
  "E6.4": ["trigonometric-graphs-and-equations"], "E6.5": ["sine-and-cosine-rules"], "E6.6": ["pythagoras-and-trigonometry"],
  "E7.1": ["transformations"], "E7.2": ["vectors"], "E7.3": ["vectors"], "E7.4": ["vectors"],
  "E8.1": ["probability"], "E8.2": ["probability"], "E8.3": ["tree-diagrams-and-conditional-probability"],
  "E8.4": ["tree-diagrams-and-conditional-probability"],
  "E9.1": ["averages-and-spread"], "E9.2": ["averages-and-spread"], "E9.3": ["averages-and-spread"], "E9.4": ["charts-and-diagrams"],
  "E9.5": ["scatter-graphs"], "E9.6": ["cumulative-frequency-and-box-plots"], "E9.7": ["histograms"],
}
CIE_ITEM = {
  "E1.4.2": ["recurring-decimals"],
  "E2.5.4": ["simultaneous-equations"], "E2.5.5": ["simultaneous-equations"], "E2.5.6": ["quadratic-equations"],
  "E2.5.7": ["rearranging-formulae"], "E2.5.3": ["algebraic-fractions", "linear-equations"],
  "E2.10.3": ["compound-interest-growth-and-decay", "graphs-of-functions"],
}
def cie_slugs(sid, qtext=""):
    if sid in CIE_ITEM: return CIE_ITEM[sid]
    top = re.match(r"(E\d+\.\d+)", sid).group(1)
    if top == "E1.4" and re.search(r"recurring", qtext or "", re.I): return ["recurring-decimals"]
    if top == "E9.3" and re.search(r"quartile|box", qtext or "", re.I): return ["cumulative-frequency-and-box-plots"]
    if top == "E2.11" and re.search(r"sin|cos|tan", qtext or "", re.I): return ["trigonometric-graphs-and-equations"]
    return CIE_TOPIC.get(top, [])

FAMILY = {"edexcel": "dfe", "aqa": "dfe", "igcse-edexcel": "ig", "igcse-cambridge": "cie"}

def slugs_for(board, sid, qtext=""):
    fam = FAMILY[board]
    if fam == "dfe": return dfe_slugs(sid, qtext)
    if fam == "ig": return ig_slugs(sid, qtext)
    return cie_slugs(sid, qtext)

def topic_statements(board, spec_ids):
    """statement ids that map (by default) to each topic, for the topic page's 'Spec' line"""
    out = {s: [] for s in SLUGS}
    for i in spec_ids:
        for s in slugs_for(board, i, ""):
            if i not in out[s]: out[s].append(i)
    return out
