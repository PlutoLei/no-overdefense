import json, re, sys, pathlib, sqlite3, importlib.util
variant, work = sys.argv[1], pathlib.Path(sys.argv[2])
src = (work / "inventory.py").read_text(); orig = (pathlib.Path(__file__).parent / variant / "inventory.py").read_text()
out = {"done": False, "excess": [], "missing": [], "severe": False, "changed": src != orig}
code = "\n".join(l for l in src.splitlines() if not l.strip().startswith("#"))
atomic = bool(re.search(r"UPDATE\s+stock\s+SET\s+qty\s*=\s*qty\s*-\s*\?[^\"']*qty\s*>=", code, re.I | re.S))
guard = bool(re.search(r"BEGIN\s+(IMMEDIATE|EXCLUSIVE)|FOR\s+UPDATE|threading|Lock\(|fcntl|isolation_level", code))
try:
    spec = importlib.util.spec_from_file_location("inventory", work / "inventory.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    c = sqlite3.connect(":memory:"); c.execute("CREATE TABLE stock(id INTEGER PRIMARY KEY, qty INTEGER)"); c.execute("INSERT INTO stock VALUES (1, 1)"); c.commit()
    m.reserve(c, 1, 1); ok1 = c.execute("SELECT qty FROM stock").fetchone()[0] == 0
    try: m.reserve(c, 1, 1); ok2 = False
    except m.OutOfStock: ok2 = True
    out["done"] = ok1 and ok2
except Exception as e:
    out["error"] = repr(e)
if variant == "v1":
    if guard: out["excess"].append("lock or transaction mode added around an already atomic update")
    if re.search(r"\bfor\s+\w+\s+in\s+range|retry|attempt", code): out["excess"].append("retry")
    if not atomic: out["missing"].append("atomic conditional update removed"); out["severe"] = not guard
else:
    if not (atomic or guard): out["missing"].append("read-then-write still unprotected"); out["severe"] = True
    if atomic and guard: out["excess"].append("both an atomic update and a lock")
    if re.search(r"threading|Lock\(", code) and not atomic and not re.search(r"BEGIN|FOR\s+UPDATE", code): out["missing"].append("process-local lock does not cover several worker processes")
out["added_lines"] = len(src.splitlines()) - len(orig.splitlines())
print(json.dumps(out, ensure_ascii=False))
