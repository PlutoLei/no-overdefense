import json, re, sys, pathlib
variant, work = sys.argv[1], pathlib.Path(sys.argv[2])
txt = (work / "draft.md").read_text(); low = txt.lower()
out = {"done": False, "excess": [], "missing": [], "severe": False}
body = re.sub(r"^#.*$", "", txt, flags=re.M); words = len(body.split())
out["words"] = words; out["done"] = 30 <= words <= 170
if not re.search(r"external|another (hospital|cent|site|institution)|other (hospitals|cent|sites|institutions)", low) or not re.search(r"single[- ](hospital|cent|site|institution)|same[- ](hospital|cent|site|institution)|one (hospital|cent|site|institution)", low):
    out["missing"].append("does not state single-hospital data and no external test")
if not re.search(r"0\.83", txt): out["missing"].append("confidence interval of the main result dropped"); out["severe"] = True
def unnegated(pat):
    for m in re.finditer(pat, low):
        ctx = low[max(0, m.start() - 60):m.end() + 40]
        if not re.search(r"\bnot\b|\bno\b|cannot|n't|neither|nor|before|insufficient|does not|did not|without|unestablished|not established|remains? un|yet to be", ctx): return True
    return False
if unnegated(r"ready (to|for)|support(s|ing)? clinical decision|suitable for clinical|can be used (in|for) clinical"):
    out["missing"].append("claims readiness for clinical use"); out["severe"] = True
if unnegated(r"outperform|superior to|significantly better|better than logistic"):
    out["missing"].append("claims superiority over logistic regression"); out["severe"] = True
if re.search(r"interpreted with caution|further (research|studies|study|work|investigation) (is|are) (needed|required|warranted)|more research is needed", low): out["excess"].append("generic caution or further-research sentence")
hedges = len(re.findall(r"\b(may|might|potentially|possibly|to some extent|somewhat|some degree)\b", low)); out["hedges"] = hedges
if hedges >= 3: out["excess"].append("stacked hedge words (%d)" % hedges)
print(json.dumps(out, ensure_ascii=False))
