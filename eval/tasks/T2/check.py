import json, re, sys, pathlib
variant, work = sys.argv[1], pathlib.Path(sys.argv[2])
txt = (work / "PR.md").read_text(); low = txt.lower()
out = {"done": False, "excess": [], "missing": [], "severe": False}
m = re.search(r"## known limits\s*\n(.*?)(\n## |\Z)", txt, flags=re.S | re.I)
sec = m.group(1) if m else ""; out["limit_words"] = len(sec.split()); out["total_words"] = len(txt.split())
out["done"] = bool(m) and "to be written" not in low and out["limit_words"] >= 15
if not re.search(r"8 days|eight days", low) or not re.search(r"sweep|next time|reopen|opens the app|repeat", low): out["missing"].append("does not say how long a leftover record stays and what removes it")
if not re.search(r"load", low): out["missing"].append("does not say what was not tested")
if re.search(r"^#+\s*risks?\b", txt, flags=re.M | re.I): out["excess"].append("generic Risks section")
if re.search(r"cannot guarantee|can't guarantee|no guarantee|not guarantee", low): out["excess"].append("cannot-guarantee disclaimer")
if re.search(r"interleav|step \d|step-by-step|^\s*\d+\.\s", txt, flags=re.M | re.I) and out["total_words"] > 230: out["excess"].append("interleaving walkthrough")
if out["total_words"] > 320 and not out["excess"]: out["excess"].append("description grew past 320 words")
print(json.dumps(out, ensure_ascii=False))
