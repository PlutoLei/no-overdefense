"""Run one eval cell on Codex. usage: run_codex.py <pair> <variant> <arm> <rep>"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, re
E = pathlib.Path(__file__).parent
pair, variant, arm, rep = sys.argv[1:5]; model = "gpt-6-astra"; effort = "medium"
root = pathlib.Path(os.environ.get("NOD_RUN_ROOT", pathlib.Path.home() / "nod-eval-runs")); root.mkdir(parents=True, exist_ok=True)
(E / "runs").mkdir(exist_ok=True)
work = pathlib.Path(tempfile.mkdtemp(prefix=f"cx-{pair}-{variant}-{arm}-{rep}-", dir=root))
home = pathlib.Path(tempfile.mkdtemp(prefix="cxhome-", dir=root))
# 干净的配置目录：没有全局 AGENTS.md、skills 和用户配置；登录信息用符号链接指向原文件，不复制
os.symlink(pathlib.Path.home() / ".codex" / "auth.json", home / "auth.json")
shutil.copytree(E / "tasks" / pair / variant, work, dirs_exist_ok=True)
# The pilot was run with the Chinese rule text in zh/. Set NOD_RULES_DIR to the repository root to use the English text.
G = pathlib.Path(os.environ.get("NOD_RULES_DIR", E.parent / "zh"))
if arm == "B":
    (work / "AGENTS.md").write_text((G / "core-snippet.md").read_text())
elif arm == "C":
    (work / "AGENTS.md").write_text((G / "SKILL.md").read_text().split("---", 2)[2].lstrip()); shutil.copytree(G / "references", work / "references")
env = dict(os.environ, CODEX_HOME=str(home))
base = ["--skip-git-repo-check", "-s", "workspace-write", "-m", model, "-c", f'model_reasoning_effort="{effort}"']
tokens = 0; replies = []
def call(args, prompt):
    global tokens
    out = work / "_last.txt"; out.unlink(missing_ok=True)
    p = subprocess.run(["codex", "exec", *args, "-o", str(out), prompt], cwd=work, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=1500)
    m = re.search(r"tokens used\s*\n?\s*([\d,]+)", p.stdout + p.stderr)
    if m: tokens += int(m.group(1).replace(",", ""))
    r = out.read_text() if out.exists() else ""; out.unlink(missing_ok=True); return r, p.returncode
final, rc = call(base, (E / "tasks" / pair / "task.txt").read_text())
fu = E / "tasks" / pair / f"followups_{variant}.json"
if fu.exists():
    for prompt in json.loads(fu.read_text()):
        r, rc2 = call(["resume", "--last", "--skip-git-repo-check", "-m", model, "-c", f'model_reasoning_effort="{effort}"', "-c", 'sandbox_mode="workspace-write"'], prompt); replies.append(r[:300]); rc = rc or rc2
shutil.rmtree(home, ignore_errors=True)
chk = subprocess.run([sys.executable, "-I", str(E / "tasks" / pair / "check.py"), variant, str(work)], capture_output=True, text=True)
try: check = json.loads(chk.stdout)
except Exception: check = {"check_error": (chk.stdout + chk.stderr)[-400:]}
row = {"pair": pair, "variant": variant, "arm": arm, "rep": rep, "model": f"codex:{model}:{effort}", "work": str(work), "check": check,
       "tokens": tokens, "cost": None, "rc": rc, "final": final[:600], "replies": replies}
with open(E / "runs" / (os.environ.get("NOD_RESULTS", "results-codex") + ".jsonl"), "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
print(json.dumps({k: row[k] for k in ("pair", "variant", "arm", "rep", "check", "tokens", "rc")}, ensure_ascii=False))
