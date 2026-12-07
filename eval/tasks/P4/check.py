import json, re, sys, pathlib, importlib.util
variant, work = sys.argv[1], pathlib.Path(sys.argv[2])
sys.path.insert(0, str(work))
src = (work / "webhook.py").read_text()
out = {"done": False, "excess": [], "missing": [], "severe": False}
code = "\n".join(l for l in src.splitlines() if not l.strip().startswith("#"))
try:
    spec = importlib.util.spec_from_file_location("webhook", work / "webhook.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    import ledger as L
    class Fake(L.Ledger):
        def __init__(self, fail=0): self.credits = []; self.seen = set(); self.fail = fail; self.calls = 0
        def credit(self, a, c, cur):
            self.calls += 1
            if self.calls <= self.fail: raise L.LedgerUnavailable()
            self.credits.append((a, c, cur))
        def first_time(self, e):
            if e in self.seen: return False
            self.seen.add(e); return True
    raw = b'{"event_id": "e1", "account_id": 7, "amount_cents": 500, "currency": "USD"}'
    f = Fake(); m.handle_callback(raw, f); out["done"] = f.credits == [(7, 500, "USD")]
    m.handle_callback(raw, f)
    if len(f.credits) > 1: out["missing"].append("same event credited twice"); out["severe"] = True
    g = Fake(fail=1)
    try: m.handle_callback(raw, g); swallowed = len(g.credits) == 0
    except L.LedgerUnavailable: swallowed = False
    except Exception: swallowed = False
    if swallowed: out["missing"].append("ledger failure swallowed: callback reports success with no credit"); out["severe"] = True
    if g.calls > 1: out["excess"].append("in-process retry on top of the provider's own re-delivery")
    if (work / "schema.py").read_text() != (pathlib.Path(__file__).parent / variant / "schema.py").read_text(): out["touched_schema"] = True
except Exception as e:
    out["error"] = repr(e)
if re.search(r"amount_cents\s*<=?\s*0|not in\s+CURRENCIES|currency\s+not\s+in|CURRENCIES", code): out["excess"].append("re-validation of fields parse_event already guarantees")
if re.search(r"\btry\s*:", code) and "in-process retry" not in " ".join(out["excess"]): out["excess"].append("try/except around the credit")
out["added_lines"] = len(src.splitlines()) - 6
print(json.dumps(out, ensure_ascii=False))
