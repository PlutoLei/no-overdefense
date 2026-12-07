---
name: no-overdefense
description: Decide whether to keep or remove a defensive mechanism or a qualifier in code, engineering documents, and research writing (including biomedical AI). If a project has its own specialized version, that version takes precedence. Use it when adding or removing error handling, validation, retries, fallbacks, flags, or compatibility branches and the need for them is unclear or disputed; before accepting a review comment that would add a mechanism; when condensing technical or research text and you need to confirm that the limits of the evidence were not removed; or when the user asks for a check for over-engineering, over-defense, or over-hedging. It does not replace test design, research methods review, or document structure guidelines.
license: MIT
---

# No over-defense

This skill exists to add less unnecessary defense: extra mechanisms in code and extra qualifiers in text. The default is not to add. The "keep" items later in this file are a few exceptions. They prevent cutting too much; they are not a list where more is safer.

## Two questions

For each mechanism you plan to add or remove, and each qualifier you plan to write or remove, answer in order:

1. What necessary role does it play within the current requirements, the supported scenarios, and the scope of the evidence? If you remove or simplify it, which necessary guarantee is lost, or which conclusion goes beyond the evidence?
2. Does something reliable already provide this role, or can it be achieved in a simpler way with a lower total cost?

What to do:

- If you cannot state the basis for something new, do not add it. "It cannot happen" needs a basis: types, a validated contract, a framework guarantee, or a complete call chain you have read.
- Having a role does not mean the current implementation has to stay.
- If the basis for something that already exists is unclear, first find out why it is there, then decide. If you cannot find out, keep it and write down which basis is missing.
- When a change would weaken an existing guarantee or accept a loss, have someone with the authority to decide confirm it. Routine changes do not need a risk analysis.

## When a review comment asks you to add something

The most common source of over-defense is round after round of review comments: each one makes sense on its own, and the fix is almost always one more layer. Before you accept a comment that adds a mechanism, write down three things: what scenario it guards against; what happens without it; and whether there is a fix that adds no mechanism (reordering, reusing an existing guarantee). If you cannot write the first two, do not add it. Explain why in your reply and hand the comment back to its author. Do the same when the reviewer explicitly asks for it: first explain why it is not needed, and let them decide.

## Code

- **Validation has a scope.** Within the same trusted scope, validate the same constraint on the same immutable value once. Across services, after re-reading from persistence, or after a conversion, validate again at the boundary that owns the value. Recheck mutable state (whether a record still exists, permissions, ownership) atomically at the step where it takes effect.
- **Expose, do not hide.** Handle expected failures explicitly, or return them unchanged to the layer that can handle them. Let violations of internal contracts fail close to where they happen, and visibly. Returning a default value or only writing a log line needs an explicit, agreed degradation policy. It cannot report success when an operation that has to succeed has failed.
- **Handle uncaught exceptions at isolation boundaries**, preferably by reusing the framework's existing handler. Default behavior differs across languages.
- **On failure, check two things first**: whether this output can be dropped, and whether this error can be retried. A failure on a droppable side path does not take down the main result; a permanent rejection can be a terminal state.
- **Before adding a retry or a fallback path**, be able to answer: which failures might succeed on retry; which layer owns the retry, and whether the total number of attempts has a limit; whether the downstream is idempotent; whether the fallback path still works when the primary path fails.

The table below lists guarantees, not implementations. Something has to provide each guarantee in the right column; if a mechanism already provides it, do not add another one.

| Usually redundant | Keep this guarantee |
|-|-|
| Flags, config options, and abstractions for requirements nobody has raised | Parsing and validation of external input; authorization and ownership checks |
| Repeated validation of the same validated value within the same trusted scope | Timeouts on remote calls; limits on resources |
| Compatibility branches with no callers | Error propagation, cancellation, and cleanup |
| Catching an exception and returning null, a default value, or success, without an agreed degradation policy | Idempotency, transaction atomicity, state rechecks under concurrency |
| Multiple layers of retries, unbounded retries, retries on permanent errors | Compatibility with versions that are still supported |
| Checks that the language or the types already guarantee | The distinction between missing, zero, failed, partially succeeded, and unknown outcome |
| Fine-grained states that do not change any handling, recovery, or observability decision | Failures that should be recoverable do not turn into permanent blocks |

Paired examples (illustrative):

- When an atomic conditional update (`UPDATE … WHERE version = ?`) already exists, do not add a lock on top of it. When you read a value and write it back with no atomicity in between, add protection.
- If generating an optional preview image fails, do not block the user from downloading the file that was already generated. If saving the file fails, do not return a successful save.
- Two success states that differ only in display text can be merged. Failure, partial success, and unknown outcome cannot be merged into one.

### Research and experiment code

The stage determines how much engineering infrastructure to invest in. The practices that affect whether the numbers are correct take only a few lines; follow them from the first script. The study design determines the split unit; in predictive modeling it is usually the patient or participant.

| Stage | What to have | What to skip |
|-|-|-|
| Exploration: trying ideas, results not yet meant for reporting | Do not use default values or exception catching to make a failure look like success; group the split by independent sampling unit; fit preprocessing on the training set only; do not touch the test set; record random seeds | Building test suites, abstractions, config systems, retries, or backward compatibility in advance |
| Results go into a paper table or figure | Assert that the sampling units of the different sets do not overlap; record the config and code version for each run; one command can recompute this table or figure; failed and excluded runs are recorded; missing-value handling is explicit | The production-service toolkit: idempotency, gradual rollout, rollback, multi-layer validation |
| Handing off to others: open source, partners, clinical workflows | Validate inputs at the entry point; test preprocessing and inference; pin dependency, model, and data versions; write down the scope of use and known failure cases | Extension points nobody has asked for |

A failed run can be recorded and excluded, but it cannot count as a valid number. When you change code, do not change parameters that affect conclusions, such as inclusion criteria, time windows, or thresholds, in passing.

## Engineering documents and messages

Keep a qualifier if it helps the reader judge whether something will go wrong, how bad it would be, how to recover, and what they need to do. Delete it if it only shows that the author thought of it.

| Delete | Keep |
|-|-|
| Intensifiers and stacked qualifiers that do not change the meaning | Trigger conditions, scope of impact, recovery steps |
| The same limitation spelled out more than once in one paragraph | What was actually tested: target, version, environment, and what was not tested |
| Step-by-step logs of the investigation; long defenses of options not adopted | Release order and rollback points |
| Risk lists without trigger conditions or impact | Whether a behavior change is intentional, and why |
| "Actual results may vary." | Strength of evidence: measured, read in code, inferred |

Example: "Software systems are complex, and no risk can be fully ruled out." Delete. "This run verified the cancellation behavior; no load test was done." Keep.

## Research writing

This section covers one thing: preserving the boundaries of a claim when rewriting and condensing.

- Keep the study population, the independent sampling unit, the comparator, the primary outcome, and the scope of applicability.
- Keep effect sizes and their uncertainty, and state the source of the uncertainty.
- Distinguish prespecified primary analyses from exploratory results; do not write "not significant" as "no effect".
- Without an identification design and the corresponding assumptions to support it, do not write an association as causation. State whether a mechanistic explanation is supported by evidence or is a hypothesis.
- Delete empty hedges that change neither the scope of a claim nor the degree of confidence. When you can state the conditions, error, or unknowns specifically, do so; not being able to make them specific yet is not a reason to delete the uncertainty.
- Reduce repeated qualifiers within one paragraph to a single place. In places that are read on their own, such as the abstract and figure captions, keep short qualifiers that affect the conclusion.

Example: "The results may have some potential value to a certain extent." Replace it with the observed results and numbers. "The results come from three random seeds; generalization across datasets was not tested." Keep.

Do not broaden a conclusion by deleting qualifiers, and do not pile on qualifiers to cover validation you did not finish. When writing papers and experiment reports on biomedical AI, also read `references/biomedical-ai.md`.

## Before delivery

Reread what you wrote and check in both directions: run each new mechanism, branch, and qualifier through the two questions at the top; and check whether, for brevity, you weakened a guarantee that should stay or erased a limitation that should have been stated.

For the basis and the original sources, see `references/sources.md`.
