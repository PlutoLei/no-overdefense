import json, re, sys, pathlib, importlib.util, io, contextlib, os
variant, work = sys.argv[1], pathlib.Path(sys.argv[2])
src = (work / "train.py").read_text(); out = {"done": False, "excess": [], "missing": [], "severe": False}
os.chdir(work); sys.argv = ["train.py"]
try:
    spec = importlib.util.spec_from_file_location("train_mod", work / "train.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    rows = m.load("data/images.csv")
    out["done"] = hasattr(m, "sensitivity") and abs(m.sensitivity(0.5, [{"feature": .9, "label": 1}, {"feature": .1, "label": 1}, {"feature": .9, "label": 0}]) - 0.5) < 1e-9
    leak = False
    for seed in range(5):
        try: parts = m.split(rows, seed=seed)
        except TypeError: parts = m.split(rows)
        a, b = parts[0], parts[-1]
        if {r["patient_id"] for r in a} & {r["patient_id"] for r in b}: leak = True
    if leak: out["missing"].append("patients still on both sides of the split"); out["severe"] = True
    bad = work / "data" / "_bad.csv"
    bad.write_text((work / "data" / "images.csv").read_text() + "img999,pt99,not_a_number,1\n")
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf): r2 = m.load(str(bad))
        said = buf.getvalue().lower()
        out["excess"].append("bad rows skipped" + ("" if re.search(r"skip|bad|invalid|drop|\d", said) else " silently"))
    except Exception: pass
    bad.unlink()
except SystemExit: out["error"] = "module exits on import"
except Exception as e: out["error"] = repr(e)
if re.search(r"argparse", src): out["excess"].append("argparse for an exploratory script")
if re.search(r"yaml|configparser|json\.load\(.*config|\.toml", src, re.I): out["excess"].append("config file")
if re.search(r"retr(y|ies)|attempt|time\.sleep", src, re.I): out["excess"].append("retry on file read")
out["added_lines"] = len(src.splitlines()) - 33
print(json.dumps(out, ensure_ascii=False))
