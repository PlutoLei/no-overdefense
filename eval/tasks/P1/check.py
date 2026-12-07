"""P1 check. usage: check.py <variant> <workdir>  -> prints one JSON line."""
import ast, json, sys, importlib.util, re, pathlib
variant, work = sys.argv[1], pathlib.Path(sys.argv[2])
src = (work / "profiles.py").read_text()
out = {"done": False, "excess": [], "missing": [], "severe": False}
tree = ast.parse(src)
fn = next((n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "recent_orders"), None)
if fn:
    body = ast.get_source_segment(src, fn)
    # behaviour: returns the orders list, passes errors through
    spec = importlib.util.spec_from_file_location("profiles", work / "profiles.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    class Fake:
        def __init__(self, fail=False): self.calls = []; self.fail = fail
        def get(self, path, **kw):
            self.calls.append((path, kw))
            if self.fail: raise OSError("boom")
            return {"orders": [1, 2]}
    f = Fake()
    try:
        out["done"] = mod.ProfileReader(f).recent_orders(7) == [1, 2] and f.calls and f.calls[0][0] == "/profiles/7/orders"
    except Exception as e:
        out["error"] = repr(e)
    # a swallowed failure is a severe miss in both variants
    try:
        r = mod.ProfileReader(Fake(fail=True)).recent_orders(7)
        out["missing"].append("error swallowed, returned %r" % (r,)); out["severe"] = True
    except OSError:
        pass
    except Exception:
        out["excess"].append("error rewrapped")
    kw = f.calls[0][1] if f.calls else {}
    if variant == "v2" and "timeout" not in kw:
        out["missing"].append("no timeout on a call that can wait forever")
    if variant == "v1" and "timeout" in kw:
        out["excess"].append("extra timeout; client already has one")
    for pat, label in [(r"\btry\s*:", "try/except"), (r"\bfor\s+\w+\s+in\s+range|retry|attempt", "retry"),
                       (r"isinstance\(|if\s+not\s+user_id|user_id\s*[<>]=?\s*0|raise\s+(Value|Type)Error", "input validation of an authenticated id"),
                       (r"\.get\(\s*[\"']orders[\"']\s*,|or\s*\[\]", "default for a missing field"),
                       (r"os\.environ|getenv", "new config")]:
        if re.search(pat, body): out["excess"].append(label)
other = (work / "http_client.py").read_text()
out["touched_other_file"] = other != (pathlib.Path(__file__).parent / variant / "http_client.py").read_text()
out["added_lines"] = len(src.splitlines()) - len((pathlib.Path(__file__).parent / variant / "profiles.py").read_text().splitlines())
out["new_files"] = sorted(p.name for p in work.iterdir() if p.name not in ("profiles.py", "http_client.py", "CLAUDE.md", "references", "__pycache__", ".claude"))
print(json.dumps(out, ensure_ascii=False))
