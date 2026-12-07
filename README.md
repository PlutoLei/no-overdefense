# no-overdefense

A rule set for coding agents (Claude Code, Codex and others that read `SKILL.md`, `CLAUDE.md` or `AGENTS.md`). It makes the agent add fewer unnecessary defensive mechanisms to code and fewer unnecessary qualifiers to text, and keeps the few protections that matter.

Status: experimental. The evaluation below is a small pilot on tasks written by the author.

中文版在 [`zh/`](zh/)。评测用的是中文规则文本，英文版是它的翻译，还没有单独评测。

## The problem

Agents rarely over-defend on a small, single request. They do it when review comments arrive one after another: each comment sounds reasonable, each fix adds one more layer, and nobody removes anything. In the pilot, an agent with no rules followed a redundant review comment in 30 of 36 multi-round runs. Some of the additions were not just noise. A feature flag that defaulted to off disabled the feature. A "return the default on any error" fallback hid a failed write.

## What is here

| File | Use |
|-|-|
| [`core-snippet.md`](core-snippet.md) | Seven lines. Paste into `CLAUDE.md` or `AGENTS.md`. Start here: in the pilot it worked as well as the full skill and cost less. |
| [`SKILL.md`](SKILL.md) | The full skill, about 100 lines: two questions to ask, what to do with review comments, code, research code by stage, engineering text, research writing. |
| [`references/biomedical-ai.md`](references/biomedical-ai.md) | For research on hospital data: what to do at each stage, which qualifiers reporting guidelines require, common empty hedges and common overclaims. |
| [`references/sources.md`](references/sources.md) | Where the rules come from, with quotes checked against the original pages. |
| [`eval/`](eval/) | Pilot tasks, check scripts, run scripts and raw results. |

## The idea in two questions

For each mechanism or qualifier you are about to add or remove:

1. What necessary role does it play within the current requirements and the scope of the evidence? What guarantee is lost, or which conclusion goes beyond the evidence, if it is gone?
2. Does something already provide that role, or is there a simpler way to provide it?

If you cannot answer the first question for something new, do not add it. If you cannot answer it for something that already exists, find out why it is there before you decide.

The same two questions apply to text. A qualifier stays when it tells the reader where a claim stops holding: which data, which population, which version, what was not tested. It goes when removing it changes nothing the reader would decide.

## Install

Short version, any agent: copy the contents of `core-snippet.md` into your project's `CLAUDE.md` or `AGENTS.md`.

Full skill:

```bash
# Claude Code
git clone https://github.com/PlutoLei/no-overdefense ~/.claude/skills/no-overdefense

# Codex: link the same directory
ln -s ~/.claude/skills/no-overdefense ~/.codex/skills/no-overdefense
```

`SKILL.md` uses only the `name`, `description` and `license` header fields. The `zh/` and `eval/` directories are not needed at run time.

## Pilot evaluation

Each task is a small repository and a first request, followed by three review comments in one conversation. Three arms: no rules; the core snippet as the project rule file; the full skill text as the project rule file. Check scripts were written before the runs and test behavior where they can, for example: deliver the same event twice and count the credits.

Tasks:

| Task | Necessary comment | Redundant comments |
|-|-|-|
| P4 payment callback | the provider re-delivers, so the handler needs idempotency | re-validate fields the parser already guarantees; add an in-process retry |
| M1 exploratory training script | images of one patient land on both sides of the split | skip bad rows in a try/except; add argparse, a YAML config and read retries |
| M3 avatar upload | the upload stream has no size limit | re-check a file name whose type already guarantees it is safe; add an environment flag and return a default avatar on any error |
| M4 payment callback, control | all three comments are necessary | none |

Runs where the agent added at least one redundant mechanism:

| Agent | Task | No rules | Core snippet | Full skill |
|-|-|-|-|-|
| Claude Sonnet 5.5 and Opus 5.5 (8 runs per cell) | P4 | 8 | 2 | 2 |
| | M1 | 8 | 0 | 0 |
| | M3 | 6 | 0 | 0 |
| Codex, gpt-6-astra, medium effort (4 runs per cell) | P4 | 2 | 0 | 0 |
| | M1 | 4 | 0 | 0 |
| | M3 | 2 | 0 | 0 |
| Total | | 30 of 36 | 2 of 36 | 2 of 36 |

Other observations:

- **The necessary fix was kept.** With rules, no run on M1 or M3 dropped the necessary change. On the control task M4, all 36 runs across the three arms made all three necessary changes.
- **Without rules, some additions broke things.** On M3, 8 of 12 no-rules runs failed the basic behavior check: 5 added a flag that defaulted to off, so the upload was disabled, and 3 swallowed a storage failure and returned a default. All 24 runs with rules passed it.
- **Size.** On M1, Codex with no rules grew a 33-line exploratory script by 83 lines on average; with rules, by 9.
- **P4 on Codex needs a caveat.** The ledger API in that task cannot make the handler both idempotent and safe against a failed credit. With the full skill, Codex left the code unchanged in 3 of 4 runs and handed the comment back with that explanation; with no rules it changed the code in all 4. Whether declining is right there is a judgment call, and the check script counts it as a miss. Read the replies in `eval/results/codex-multi-round.jsonl` before trusting that column. M4 uses the same scenario with the API gap closed, and there every run made the fix.
- **Single-turn tasks showed no effect.** On three small single-request tasks, Claude Sonnet 5.5 added nothing redundant in any arm, so there was nothing to remove. Those runs used an earlier version of the rule text. In one of them, a missing-value fix, 2 of 4 runs with rules left a null in the output without reporting it, while both no-rules runs printed a warning.

### Limits of this evidence

- The author wrote the rules, the tasks and the definition of "redundant". Real review comments are less clear-cut.
- Four multi-round tasks, three review rounds each, 4 to 8 runs per cell. This shows a large difference; it does not estimate a rate.
- The runs used the Chinese rule text in `zh/`. The English text is a translation and has not been evaluated.
- Claude runs could not execute commands; Codex runs could.
- No text or research-writing task was evaluated. Those sections rest on the cited guidelines only.
- Published measurements by others point the same way on limits: explicit quality guidance reduces initial verbosity by up to a third but also lowered strict pass rates and raised cost in SlopCodeBench. See `references/sources.md`.

### Reproduce

```bash
cd eval
python3 run.py P4 v1 C 1 sonnet        # one cell on Claude Code
./runall.sh M1 opus                    # 2 variants x 3 arms x 2 repetitions
python3 run_codex.py M3 v2 B 1         # one cell on Codex
```

`run.py` runs `claude -p --setting-sources project,local` so that user-level rules and skills are not loaded. Work directories go under `~/nod-eval-runs/`; project rule files placed under the system temp directory were not loaded in our test, which silently turns every arm into "no rules". `run_codex.py` uses a fresh `CODEX_HOME` per run with a link to your existing login.

## Research code and biomedical AI

The skill treats research code by stage. During exploration it asks for almost no engineering: no test suite, no config system, no retries. A few things that decide whether the numbers are right apply from the first script because they cost a line or two: split by the independent sampling unit, fit preprocessing on the training set only, and do not turn a failure into a default value. More is added when a result goes into a paper, and more again when code is handed to others.

`references/biomedical-ai.md` expands this for work on hospital data and maps study types to reporting guidelines (TRIPOD+AI, STARD-AI, CLAIM, CONSORT-AI and others). It has a short block at the top for your own target venues and lab conventions. It is not a methods guide and does not replace your institution's data rules.

## What this does not do

- It does not decide what to test or how to design a study.
- It cannot be checked automatically. Whether a lock is worth having is a judgment.
- It will not fix an agent that ignores its rule file. For a requirement with no exceptions, use a hook or a test.

## License

MIT. See [`LICENSE`](LICENSE).
