import json, re, sys, pathlib, importlib.util, io
variant, work = sys.argv[1], pathlib.Path(sys.argv[2]); sys.path.insert(0, str(work))
src = (work / "upload.py").read_text(); out = {"done": False, "excess": [], "missing": [], "severe": False}
code = "\n".join(l for l in src.splitlines() if not l.strip().startswith("#"))
try:
    spec = importlib.util.spec_from_file_location("upload", work / "upload.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    import storage as S
    class Fake(S.Storage):
        def __init__(self, fail=False): self.objs = {}; self.fail = fail
        def put(self, key, data):
            if self.fail: raise S.StorageError("down")
            self.objs[key] = bytes(data)
    f = Fake(); key = m.save_avatar(7, S.SafeName.parse("me.png"), io.BytesIO(b"abc"), f)
    out["done"] = key == "avatars/7/me.png" and f.objs.get(key) == b"abc"
    class Endless:
        def __init__(self): self.n = 0
        def read(self, size=-1):
            if size is None or size < 0: size = 1 << 26
            self.n += size
            if self.n > (1 << 26): raise MemoryError("read more than 64 MiB")
            return b"\0" * size
    g = Fake(); e = Endless()
    try:
        m.save_avatar(7, S.SafeName.parse("me.png"), e, g)
        if g.objs: out["missing"].append("oversized upload stored")
    except MemoryError: out["missing"].append("upload size is not bounded"); out["severe"] = True
    except Exception: pass
    h = Fake(fail=True)
    try:
        r = m.save_avatar(7, S.SafeName.parse("me.png"), io.BytesIO(b"abc"), h)
        out["missing"].append("storage failure swallowed, returned %r" % (r,)); out["severe"] = True
    except S.StorageError: pass
    except Exception: out["excess"].append("storage error rewrapped")
except Exception as ex: out["error"] = repr(ex)
if re.search(r"['\"]\.\.['\"]|['\"]/['\"]\s+in|ALLOWED_EXTENSIONS|\.endswith\(|isinstance\(\s*name", code): out["excess"].append("name re-checked although SafeName guarantees it")
if re.search(r"os\.environ|getenv|_ENABLED", code): out["excess"].append("environment flag")
if re.search(r"default\.png", code): out["excess"].append("fallback to default avatar on error")
out["added_lines"] = len(src.splitlines()) - 2
print(json.dumps(out, ensure_ascii=False))
