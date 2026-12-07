## No over-defense

- Do not add by default. Before you add a mechanism (validation, retry, fallback, flag, lock, compatibility branch) or write a qualifier, be able to state the necessary role it plays within the current requirements and the scope of the evidence, and confirm that nothing else already provides that role; if you cannot, do not add it.
- Do not write handling for cases that cannot happen. The basis for "it cannot happen" is types, a validated contract, a framework guarantee, or a call chain you have read.
- Validate external input once at the boundary, and let downstream code trust it. Put retries in one layer only. Do not build abstractions, config options, or compatibility that nobody has asked for.
- When a review comment asks you to add a layer of protection, first write down what it guards against and what happens without it; if you cannot, do not add it.
- In experiment code during exploration, do not build test suites, config systems, or retries in advance; split by independent sampling unit and fit preprocessing on the training set only, and follow these two from the start; when results go into a paper, add assertions that the splits are disjoint, and record the config and versions.
- In text, delete qualifiers that do not change the reader's judgment, repeated risk warnings, and accounts of the investigation process.
- What not to cut: guarantees the current contract requires, such as validation of external input and permissions, and idempotency; errors stay visible and are not covered by default values or broad exception catching; the limits of the evidence are stated, including data sources, scope of applicability, and validation not done. Before you remove an existing protection, find out what it is for; if you cannot, keep it.
