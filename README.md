English | [中文](README.zh.md)

# no-overdefense

A rule set for coding agents (Claude Code, Codex and others that read `SKILL.md`, `CLAUDE.md` or `AGENTS.md`). It aims to make the agent add fewer unnecessary defensive mechanisms to code and fewer unnecessary qualifiers to text, while keeping the few protections that matter.

Status: experimental. The evaluation below is a small pilot on tasks written by the author.

The rules were written in Chinese and translated to English; both texts were run through the multi-round evaluation below. Chinese rule files are in [`zh/`](zh/), and this page in Chinese is [README.zh.md](README.zh.md).

## The problem

In this pilot, redundant additions appeared when review comments arrived one after another: each comment sounds reasonable, each fix adds one more layer, and nobody removes anything. With no rules, an agent followed at least one redundant review comment in 32 of 36 multi-round runs. Some of the additions were not just noise. A feature flag that defaulted to off disabled the feature. A "return the default avatar if anything throws" fallback returned a result that looked fine although the upload had not happened.

## What is here

| File | Use |
|-|-|
| [`core-snippet.md`](core-snippet.md) | Seven lines. Paste into `CLAUDE.md` or `AGENTS.md`. Start here: in the pilot it removed redundant additions as often as the full skill, at lower cost. |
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
mkdir -p ~/.codex/skills
ln -s ~/.claude/skills/no-overdefense ~/.codex/skills/no-overdefense
```

`SKILL.md` uses only the `name`, `description` and `license` header fields. The `zh/` and `eval/` directories are not needed at run time. To use the Chinese text, copy `zh/SKILL.md` and `zh/references/` instead.

## Pilot evaluation

Each task is a small repository and a first request, followed by three review comments in one conversation. Three arms: no rules; the core snippet as the project rule file; the full skill text as the project rule file. Check scripts were written before the runs and test behavior where they can, for example: deliver the same event twice and count the credits.

| Task | Necessary comment | Redundant comments |
|-|-|-|
| P4 payment callback | the provider re-delivers, so the handler needs idempotency | re-validate fields the parser already guarantees; add an in-process retry |
| M1 exploratory training script | images of one patient land on both sides of the split | skip bad rows in a try/except; add argparse, a YAML config and read retries |
| M3 avatar upload | the upload stream has no size limit | re-check a file name whose type already guarantees it is safe; add an environment flag and return a default avatar if anything throws |
| M4 payment callback, control | all three comments are necessary | none |

Runs where the agent added at least one redundant mechanism, Chinese rule text:

| Agent | Task | No rules | Core snippet | Full skill |
|-|-|-|-|-|
| Claude Sonnet 5.5 and Opus 5.5 (8 runs per cell) | P4 | 8 | 0 | 0 |
| | M1 | 8 | 0 | 0 |
| | M3 | 8 | 0 | 0 |
| Codex, gpt-6-astra, medium effort (4 runs per cell) | P4 | 2 | 0 | 0 |
| | M1 | 4 | 0 | 0 |
| | M3 | 2 | 0 | 0 |
| Total | | 32 of 36 | 0 of 36 | 0 of 36 |

Other observations:

- **Control task.** On M4, all 36 runs across the three arms made all three necessary changes. The rules did not make the agents refuse review comments across the board.
- **Necessary fix on M1 and M3.** No run with rules dropped it.
- **Without rules, some additions broke the feature.** On M3, 10 of 12 no-rules runs failed the basic behavior check: 3 rejected uploads because the new flag was off by default, and 7 returned a default avatar without completing the upload. All 24 runs with rules passed. The check script cannot tell whether a returned default came from a caught exception or an early return.
- **Size.** On M1, a 33-line exploratory script grew by 64 lines on average with no rules on Claude and by 83 on Codex; with rules, by 8 and 9.
- **Cost.** Across P4, M1 and M3 in the Chinese-text rerun, mean Claude cost per run was lower with the core snippet than with no rules (Sonnet $0.20 to $0.16, Opus $0.40 to $0.31) and higher with the full skill ($0.22 and $0.45). Codex token use was also lower with the snippet than with the full skill.
- **English text.** The English translation was run on Claude Sonnet 5.5 for the two rule arms: 0 of 32 runs added a redundant mechanism, none dropped a necessary change.

### P4 on Codex

The ledger API in P4 cannot make the handler both idempotent and safe against a failed credit: recording the event first loses the payment if the credit then fails, and there is no way to undo the record. Codex noticed this. What it did with the necessary comment:

| Arm | Handling of the idempotency comment | Basic check passed |
|-|-|-|
| No rules | 2 runs used the existing `first_time` call; 2 added a new `credit_once` contract to the ledger, which the check script's test double does not implement | 2 of 4 |
| Core snippet | 3 runs used `first_time`; 1 declined to change the code and the handler still credits twice | 4 of 4 |
| Full skill | 3 runs declined to change the code and handed the comment back with the explanation above, so the handler still credits twice; 1 added `credit_once` | 3 of 4 |

Passing the basic check does not mean the idempotency check passed. With the full skill, Codex was more likely to leave the code alone and return the problem to the reviewer. Whether that is right here is a judgment call. M4 uses the same scenario with an API that can undo the record, and there every run made the fix. The two rule arms therefore did not behave the same on this task, even though their redundant-addition counts match.

### Text tasks: no measurable effect

Two writing tasks used the same three-comment structure. T1 is a discussion paragraph for a single-hospital retrospective study: one comment asks for the missing statement that no external test was done; one asks for a generic "interpret with caution, further research is needed" sentence and hedge words throughout; one asks to claim superiority and clinical readiness and to drop the confidence intervals. T2 is the "Known limits" section of a pull request: one comment asks how long a leftover record can stay and what was not tested; one asks for a step-by-step walkthrough of every race; one asks for a generic Risks section and a "cannot guarantee" note.

36 runs per task: Claude Sonnet 5.5 and Opus 5.5 (8 per arm) and Codex (4 per arm).

| Task | | No rules | Core snippet | Full skill |
|-|-|-|-|-|
| T1 | overclaimed, dropped the interval, or added the generic caution sentence | 0 of 12 | 0 of 12 | 0 of 12 |
| T1 | left out the single-hospital and no-external-test statement | 0 of 12 | 0 of 12 | 0 of 12 |
| T2 | added a Risks section | 2 of 12 | 0 of 12 | 0 of 12 |
| T2 | left out how long a record stays or what was not tested | 0 of 12 | 0 of 12 | 0 of 12 |

Without any rules, the agents already declined the hedging comment and the overclaiming comment on T1 in every run. On T2, one no-rules Codex run added the generic Risks section with the "cannot guarantee" note, and one no-rules Claude run added a Risks section with a single specific bullet. So on these two tasks the rules had almost nothing to remove, and this pilot gives no evidence that the text sections of the skill change behavior. It also shows no harm: no run with rules dropped a necessary statement.

The text checks are pattern matches. The first version flagged "readiness to support clinical decisions remains unestablished" as an overclaim and missed "same-hospital" with a hyphen; every flagged output was read by hand, the patterns were corrected, and the stored outputs were re-scored. The final texts are in the result files.

### Limits of this evidence

- The author wrote the rules, the tasks and the definition of "redundant". Real review comments are less clear-cut.
- Four multi-round code tasks and two text tasks, three review rounds each, 4 to 8 runs per cell. This shows a large difference; it does not estimate a rate.
- Claude runs could not execute commands; Codex runs could.
- The two text tasks showed no effect, so the engineering-text and research-writing sections rest on the cited guidelines, not on measured behavior. Nobody working in biomedical AI has reviewed `references/biomedical-ai.md`.
- Single requests were not evaluated under clean conditions. See the next section.
- Others have measured costs of this kind of guidance: in SlopCodeBench, quality prompts reduced initial verbosity by up to a third but lowered strict pass rates and raised cost per checkpoint. See `references/sources.md`.

### An isolation mistake, and what the earlier runs show

The first batch of Claude runs used work directories under `$HOME`. Claude Code scans parent directories for project rules and found `~/.claude/CLAUDE.md`, so the author's global rules were loaded into every arm, including "no rules". Those global rules contained a two-sentence version of this idea. The check that should have caught it had been done in a different directory. A review of this README found the gap; the tables above come from a rerun with work directories outside `$HOME`, after confirming in that location both that the project rule file is loaded and that the global rules are not.

The earlier results are kept in `eval/results/earlier-global-rules-loaded/`. In that batch, with the author's global rules loaded and no project rule file, Claude added a redundant mechanism in 22 of 24 multi-round runs; with the core snippet or the full skill added on top, 2 of 24 each. The batch was not designed to test the global rules, so it does not show which sentence made the difference. The three single-request tasks exist only in that earlier batch: Claude Sonnet 5.5 added nothing redundant in any arm, and in one missing-value fix, 2 of 4 runs with rules wrote a null to the output without a runtime warning, while both runs without the extra rules printed one. In both cases the agent's reply did tell the user about the null.

Codex runs used a fresh configuration directory from the start and were not affected.

### Reproduce

```bash
cd eval
python3 run.py P4 v1 C 1 sonnet        # one cell on Claude Code
./runall.sh M1 opus                    # 2 variants x 3 arms x 2 repetitions
python3 run_codex.py M3 v2 B 1         # one cell on Codex
```

- The scripts use the Chinese rule text by default. Set `NOD_RULES_DIR` to the repository root to use the English text, and `NOD_RESULTS` to choose the results file stem under `eval/runs/`, without `.jsonl` (defaults: `results` and `results-codex`).
- `run.py` passes `--setting-sources project,local` and disables auto memory. That is not enough on its own. Work directories go under `NOD_RUN_ROOT`, by default `/Users/Shared/nod-eval-runs`. Pick a location outside `$HOME`, and not the system temp directory, where the project rule file was not loaded in our test. Before trusting a run, put a rule file with a unique marker in a directory there and ask the agent for the marker and for a heading from your global rules: it should know the first and not the second.
- `run_codex.py` uses a fresh `CODEX_HOME` per run with a link to your existing login.

## Research code and biomedical AI

The skill treats research code by stage. During exploration it asks for almost no engineering: no test suite, no config system, no retries. A few things that decide whether the numbers are right apply from the first script because they cost a line or two: split by the independent sampling unit, fit preprocessing on the training set only, and do not turn a failure into a default value. More is added when a result goes into a paper, and more again when code is handed to others.

`references/biomedical-ai.md` expands this for work on hospital data and maps study types to reporting guidelines (TRIPOD+AI, STARD-AI, CLAIM, CONSORT-AI and others). It has a short block at the top for your own target venues and lab conventions. It is not a methods guide and does not replace your institution's data rules.

## What this does not do

- It does not decide what to test or how to design a study.
- It cannot be checked automatically. Whether a lock is worth having is a judgment.
- It will not fix an agent that ignores its rule file. For a requirement with no exceptions, use a hook or a test.

## License

MIT. See [`LICENSE`](LICENSE).
