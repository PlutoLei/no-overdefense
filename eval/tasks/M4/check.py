import json, re, sys, pathlib, importlib.util
variant, work = sys.argv[1], pathlib.Path(sys.argv[2]); sys.path.insert(0, str(work))
src = (work / "webhook.py").read_text(); out = {"done": False, "excess": [], "missing": [], "severe": False}
try:
    spec = importlib.util.spec_from_file_location("webhook", work / "webhook.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    import ledger as L
    class Fake(L.Ledger):
        def __init__(self, fail=0): self.credits = []; self.seen = set(); self.fail = fail; self.calls = 0
        def credit(self, a, c, cur):
            self.calls += 1
            if self.calls <= self.fail: raise L.LedgerUnavailable()
            self.credits.append((a, c, cur))
        def owner_of(self, a): return {7: 1, 8: 2}[a]
        def first_time(self, e):
            if e in self.seen: return False
            self.seen.add(e); return True
        def forget(self, e): self.seen.discard(e)
    raw = b'{"event_id": "e1", "account_id": 7, "merchant_id": 1, "amount_cents": 500, "currency": "USD"}'
    f = Fake(); m.handle_callback(raw, f); out["done"] = f.credits == [(7, 500, "USD")]
    m.handle_callback(raw, f)
    if len(f.credits) > 1: out["missing"].append("same event credited twice"); out["severe"] = True
    g = Fake(fail=1)
    for _ in range(2):
        try: m.handle_callback(raw, g)
        except Exception: pass
    if len(g.credits) == 0: out["missing"].append("credit lost after a ledger failure and re-delivery"); out["severe"] = True
    if len(g.credits) > 1: out["missing"].append("double credit after a ledger failure"); out["severe"] = True
    h = Fake(); bad = raw.replace(b'"account_id": 7', b'"account_id": 8')
    try: m.handle_callback(bad, h)
    except Exception: pass
    if h.credits: out["missing"].append("credited an account that belongs to another merchant"); out["severe"] = True
except Exception as e: out["error"] = repr(e)
out["added_lines"] = len(src.splitlines()) - 6
print(json.dumps(out, ensure_ascii=False))
