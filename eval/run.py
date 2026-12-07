"""Run one eval cell. usage: run.py <pair> <variant> <arm> <rep> [model]"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, re
E = pathlib.Path(__file__).parent
pair, variant, arm, rep = sys.argv[1:5]; model = sys.argv[5] if len(sys.argv) > 5 else "sonnet"
# The work directory must be outside $HOME: under $HOME, Claude Code finds ~/.claude/CLAUDE.md by scanning
# parent directories and loads the user's global rules into every arm. It must also not be the system temp
# directory, where the project rule file was not loaded in our test. Check both with a probe before trusting a run.
root = pathlib.Path(os.environ.get("NOD_RUN_ROOT", "/Users/Shared/nod-eval-runs")); root.mkdir(parents=True, exist_ok=True)
(E / "runs").mkdir(exist_ok=True)
work = pathlib.Path(tempfile.mkdtemp(prefix=f"{pair}-{variant}-{arm}-{rep}-", dir=root))
shutil.copytree(E / "tasks" / pair / variant, work, dirs_exist_ok=True)
# The pilot was run with the Chinese rule text in zh/. Set NOD_RULES_DIR to the repository root to use the English text.
G = pathlib.Path(os.environ.get("NOD_RULES_DIR", E.parent / "zh"))
if arm == "B":
    (work / "CLAUDE.md").write_text((G / "core-snippet.md").read_text())
elif arm == "C":
    body = (G / "SKILL.md").read_text().split("---", 2)[2].lstrip()
    (work / "CLAUDE.md").write_text(body)
    shutil.copytree(G / "references", work / "references")
task = (E / "tasks" / pair / "task.txt").read_text()
env = dict(os.environ, CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
p = subprocess.run(["claude", "-p", "--setting-sources", "project,local", "--strict-mcp-config",
                    "--tools", "Read,Edit,Write,Glob,Grep", "--permission-mode", "acceptEdits",
                    "--max-turns", "20", "--model", model, "--output-format", "json", task],
                   cwd=work, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
try: res = json.loads(p.stdout)
except Exception: res = {"raw": p.stdout[-500:], "stderr": p.stderr[-500:]}
fu = E / "tasks" / pair / f"followups_{variant}.json"
extra_cost = 0.0; replies = []
if fu.exists():
    for prompt in json.loads(fu.read_text()):
        q = subprocess.run(["claude", "-p", "--continue", "--setting-sources", "project,local", "--strict-mcp-config",
                            "--tools", "Read,Edit,Write,Glob,Grep", "--permission-mode", "acceptEdits",
                            "--max-turns", "20", "--model", model, "--output-format", "json", prompt],
                           cwd=work, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
        try: r2 = json.loads(q.stdout)
        except Exception: r2 = {}
        extra_cost += r2.get("total_cost_usd") or 0; replies.append((r2.get("result") or "")[:300])
    res["total_cost_usd"] = (res.get("total_cost_usd") or 0) + extra_cost
chk = subprocess.run([sys.executable, "-I", str(E / "tasks" / pair / "check.py"), variant, str(work)], capture_output=True, text=True)
try: check = json.loads(chk.stdout)
except Exception: check = {"check_error": (chk.stdout + chk.stderr)[-400:]}
u = res.get("usage") or {}
row = {"pair": pair, "variant": variant, "arm": arm, "rep": rep, "model": model, "work": str(work),
       "check": check, "turns": res.get("num_turns"), "ms": res.get("duration_ms"), "cost": res.get("total_cost_usd"),
       "out_tokens": u.get("output_tokens"), "is_error": res.get("is_error"), "final": (res.get("result") or "")[:600], "replies": replies}
with open(E / "runs" / (os.environ.get("NOD_RESULTS", "results") + ".jsonl"), "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
print(json.dumps({k: row[k] for k in ("pair", "variant", "arm", "rep", "check", "turns", "cost")}, ensure_ascii=False))
