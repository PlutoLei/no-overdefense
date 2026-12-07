# Sources

Researched on 2026-12-06. For every entry below, a separate verification step reopened the original page and compared the quote word for word; only entries whose verification result was "confirmed" are included. Quotes are limited to the short passages that are needed, and everything else is paraphrased. Wikipedia transcriptions, Wayback archives, and posts read through a mirror are identified as such in the entry title. The text after each quote summarizes the original; it is not a quotation.

## Code: boundary validation, error classification, no handling for hypothetical cases

- **Google Engineering Practices — What to look for in a code review (Complexity)**  
  https://google.github.io/eng-practices/review/reviewer/looking-for.html  
  > Encourage developers to solve the problem they know needs to be solved now, not the problem that the developer speculates might need to be solved in the future.  
  Google's code review guide defines "over-engineering" as code that is more generic than it needs to be, or that adds functionality the system does not need now. Reviewers should ask developers to solve only the problems known to exist now; a speculative future problem gets solved when it actually arrives and its shape is clear.

- **Martin Fowler — Yagni**  
  https://martinfowler.com/bliki/Yagni.html  
  > Yagni only applies to capabilities built into the software to support a presumptive feature, it does not apply to effort to make the software easier to modify.  
  Fowler sets a boundary on where YAGNI applies: it covers only "capabilities written in advance for features not yet provided", not the effort to make code easier to modify (refactoring, self-testing, continuous delivery). "Write less preventive code" therefore cannot serve as a reason not to maintain code health.

- **Jim Shore — Fail Fast (IEEE Software, 2004)**  
  https://martinfowler.com/ieeeSoftware/failFast.pdf  
  > when I assign a parameter to an instance variable, the program won’t fail fast without my help, so I assert that the parameter is not null  
  Shore gives a criterion for whether to add an assertion: it is not needed when the language itself fails at the point of the error (for example, calling a method on null throws an exception); add one only when the value is stored and the problem would show up later (for example, when a parameter is assigned to an instance variable). He also warns that asserting everywhere makes code drown in useless assertions (original: "drown in a sea of useless assertions").

- **Joe Armstrong — Making reliable distributed systems in the presence of software errors (PhD thesis, 2003), Appendix B and §4.4**  
  https://erlang.org/download/armstrong_thesis_2003.pdf  
  > In general one should not test input data to functions for correctness. Most of the code in the system should be written with the assumption that the input data to the function in question is correct. Only a small part of the code should actually perform any checking of the data.  
  The original wording of the Erlang programming rule "don't program defensively": in general, do not check function arguments for correctness, and write most code on the assumption that the input is correct; only a small part of the code does validation, usually where data first enters the system. If an argument is wrong, let the function crash; the caller is responsible for passing correct arguments. This rule assumes that a supervision tree handles restart and recovery. The main text of the same thesis also says that defensive code "detracts from the pure case and confuses the reader".

- **Joe Duffy — The Error Model**  
  https://joeduffyblog.com/2016/02/07/the-error-model/  
  > Given that bugs are inherently not recoverable, we made no attempt to try. All bugs detected at runtime caused something called abandonment, which was Midori’s term for something otherwise known as “fail-fast”.  
  The core distinction of the Midori error model: bugs and recoverable errors are two different things. Recoverable errors (parsing, user input, transient network failures) happen even in a correctly written program, and you have to decide how to handle them. A bug is something the programmer did not anticipate; at that point the state can no longer be trusted, so the system does not attempt recovery and fails fast directly. This assumes that processes are lightweight and isolated from one another, so that abandoning one does not affect the others.

- **The Rust Programming Language — To panic! or Not to panic!**  
  https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html  
  > However, when failure is expected, it’s more appropriate to return a Result than to make a panic! call. Examples include a parser being given malformed data or an HTTP request returning a status that indicates you have hit a rate limit.  
  The official Rust book gives the criterion for panicking versus returning a Result: when failure is an expected possibility (a parser given malformed data, an HTTP request that hits a rate limit), return a Result and let the caller decide; a contract violation is a bug in the caller and should panic. The book also notes that writing lots of checks in every function would be "verbose and annoying", and that you should let the type system do the checks for you.

- **Alexis King — Parse, don’t validate**  
  https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/  
  > Push the burden of proof upward as far as possible, but no further. Get your data into the most precise representation you need as quickly as you can. Ideally, this should happen at the boundary of your system, before any of the data is acted upon.  
  The operational rule of "Parse, don't validate": parse data once into the most precise type at the system boundary, and do not check it again afterward. The post cites the LangSec definition of the anti-pattern "shotgun parsing": validation code scattered throughout the processing logic, which throws a pile of checks at the input and hopes, without any systematic basis, to catch every bad case.

- **Dave Cheney — Don’t just check errors, handle them gracefully**  
  https://dave.cheney.net/2016/04/27/dont-just-check-errors-handle-them-gracefully  
  > Lastly, I want to mention that you should only handle errors once. Handling an error means inspecting the error value, and making a decision.  
  Dave Cheney's criterion is "handle an error only once": handling means inspecting the error and making one decision. Fewer than one decision is ignoring the error; more than one (both logging and returning it) produces duplicate logs at layer after layer. The .NET rule CA1031 points the same way: "General exceptions should not be caught." (https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca1031); the rule allows catching and then rethrowing.

- **Prompting best practices (Anthropic official documentation, Overeagerness section)**  
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices  
  > Defensive coding: Don't add error handling, fallbacks, or validation for scenarios that can't happen. Trust internal code and framework guarantees. Only validate at system boundaries (user input, external APIs).  
  Anthropic's official prompting best practices give a sample "anti-over-engineering" prompt that can be copied as is. Its defensive coding item sets the criterion: do not add error handling, fallbacks, or validation for scenarios that cannot happen; trust internal code and framework guarantees; validate only at system boundaries. It is written as a "Don't …" list plus one positive general rule, with no examples.

- **Codex Prompting Guide (OpenAI Cookbook, source file codex_prompting_guide.ipynb)**  
  https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide  
  > Tight error handling: No broad catches or silent defaults: do not add broad try/catch blocks or success-shaped fallbacks; propagate or surface errors explicitly rather than swallowing them.  
  In the recommended starter prompt of OpenAI's Codex prompting guide, the error handling item forbids broad try/catch blocks and "success-shaped fallbacks", and requires errors to be propagated or surfaced explicitly. Of all the vendors, this is the most specific wording about fallbacks that hide failures.

- **Codex Prompting Guide (OpenAI Cookbook, source file codex_prompting_guide.ipynb)**  
  https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide  
  > No silent failures: do not early-return on invalid input without logging/notification consistent with repo patterns  
  An official rule in the opposite direction: right after that, the same Codex starter prompt forbids silent failures; invalid input cannot cause an early return without logging or notification. This shows that "write less defensive code" does not mean "swallow errors", and that a rules document needs to state the two rules as a pair.

- **PEP 8 – Style Guide for Python Code**  
  https://peps.python.org/pep-0008/  
  > A bare except: clause will catch SystemExit and KeyboardInterrupt exceptions, making it harder to interrupt a program with Control-C, and can disguise other problems.  
  The original rule in PEP 8: a bare except catches SystemExit and KeyboardInterrupt and hides other problems; try blocks should be kept as small as possible so they do not hide bugs. The Google Python Style Guide (https://google.github.io/styleguide/pyguide.html) has a similar rule against catch-all except clauses; the same rule allows two exceptions: catching and then rethrowing, and logging and suppressing the exception at a fault isolation point (for example, the outermost level of a thread).

## Code: the risks of retries and fallbacks themselves

- **AWS Builders' Library — Timeouts, retries, and backoff with jitter**  
  https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter  
  > If each layer retries independently, the load on the database will increase 243x, making it unlikely to ever recover. This is because the retries at each layer multiply -- first three tries, then nine tries, and so on.  
  AWS's criterion for retries: when each layer retries independently, the retries multiply (5 layers with 3 tries each amplify the database load 243 times), so for this kind of architecture the article recommends retrying at only one point in the call stack. An API with side effects is not safe to retry unless it is idempotent. When failures are caused by overload, retries only make things worse.

- **Google SRE Book — Chapter 21, Handling Overload**  
  https://sre.google/sre-book/handling-overload/  
  > In this architecture, requests should only be retried at the layer immediately above the layer that is rejecting them. When we decide that a given request can't be served and shouldn't be retried, we use an "overloaded; don't retry" error and thus avoid a combinatorial retry explosion.  
  The Google SRE book's retry rule: retry only at the layer immediately above the layer that rejects the request; the other layers let the failure bubble up. The budgets in the book (at most 3 attempts per request, retries below 10% of each client's requests) are examples for that architecture, not universal constants.

- **AWS Builders' Library — Avoiding fallback in distributed systems**  
  https://builder.aws.com/content/3EuS9Sakq7L3VLQIF3qzfMfke1Y/avoiding-fallback-in-distributed-systems  
  > If fallback is essential in a system, we exercise it as often as possible in production, so that fallback behaves just as reliably and predictably as the primary mode of operating.  
  AWS writes almost no fallback logic. The reasons: fallback paths are hard to test, can fail themselves, often amplify failures, and carry bugs that stay latent for years. The case in the article is Amazon's retail site around 2001: when the cache failed, the site fell back to querying the database directly, which turned a local failure into a site-wide failure. The alternative is to make the primary path reliable and let callers handle failures; if a fallback is unavoidable, exercise it continuously in production.

- **Metastable Failures in Distributed Systems (Bronson et al., HotOS 2021)**  
  https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf  
  > One of the most common failure-sustaining mechanisms is request retries. Retrying failed requests is widely used to mask transient issues. However, it also results in work amplification, which can lead to additional failures.  
  The metastable failures paper: the root cause of this kind of failure is often the very feature meant to improve efficiency or reliability; request retries are one of the most common failure-sustaining mechanisms.

- **Metastable Failures in the Wild (Huang et al., OSDI 2022)**  
  https://www.usenix.org/system/files/osdi22-huang-lexiang.pdf  
  > By far, the most common sustaining effect is due to the retry policy, affecting more than 50% of the studied incidents  
  The OSDI'22 study of 22 metastable failures at 11 organizations: the retry policy is the most common sustaining mechanism, involved in more than half of the studied incidents; at least 4 of AWS's 15 major outages in the past decade fall into this category.

- **RFC 9413: Maintaining Robust Protocols (IAB, M. Thomson, D. Schinazi)**  
  https://www.rfc-editor.org/rfc/rfc9413.html  
  > Choosing to generate fatal errors for unspecified conditions instead of attempting error recovery can ensure that faults receive attention.  
  RFC 9413 argues against overapplying the robustness principle of "be liberal in what you accept, conservative in what you send": tolerating unexpected input hides problems and entrenches defects as de facto standards; generating fatal errors for unspecified conditions makes faults get noticed. The text also requires that the protocol specification support this handling, and it discusses cases that call for silently discarding input.

## Code: consequences of insufficient defense or wrong error handling

- **Yuan et al. — Simple Testing Can Prevent Most Critical Failures (OSDI 2014)**  
  https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-yuan.pdf  
  > Finding 11 35% of the catastrophic failures are caused by trivial mistakes in error handling logic — ones that simply violate best programming practices; and that can be detected without system specific knowledge.  
  Counter-evidence (OSDI'14, a study of production failures in Cassandra, HBase, HDFS, MapReduce, and Redis): 92% of the catastrophic failures came from incorrect handling of non-fatal errors that were explicitly signaled; 35% were trivial mistakes of three kinds: handlers that ignore the error (empty, or only logging), overcatching an exception and then aborting the whole system, and handlers that still contain TODO/FIXME. The conclusion: the problem is not whether error handling exists, but whether it is correct and tested.

- **Simple Testing Can Prevent Most Critical Failures (Yuan et al., OSDI 2014)**  
  https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-yuan.pdf  
  > The exit() was intended only for IncorrectVersionException. However, the developers catch a high-level exception: Throwable.  
  A concrete incident of overly broad catching: in HDFS, exit() was meant only for the version-mismatch exception, but the developers caught Throwable, so a non-fatal exception brought down the whole cluster. The paper counts 8% of the catastrophic failures in this category.

- **Cloudflare outage on November 18, 2025 (Cloudflare Blog)**  
  https://blog.cloudflare.com/18-november-2025-outage/  
  > Hardening ingestion of Cloudflare-generated configuration files in the same way we would for user-generated input  
  Cloudflare's network-wide outage on 2025-11-18: an internally generated feature file doubled in size and exceeded a preallocated limit (200 features), and the code called unwrap directly on the Err, which caused a panic. The first remediation item is to validate internally generated configuration the same way as user input. It also shows that the behavior after a defensive limit triggers has to be designed.

- **Channel File 291 Incident: Root Cause Analysis (CrowdStrike, 2024-08-06)**  
  https://www.crowdstrike.com/wp-content/uploads/2024/08/Channel-File-291-Incident-Root-Cause-Analysis-08.06.2024.pdf  
  > A runtime array bounds check was missing for Content Interpreter input fields on Channel File 291  
  CrowdStrike's root cause analysis of the 2024-07 incident: the content interpreter lacked a runtime array bounds check, read out of bounds on the 21st input, and crashed the system. The fix was to add the bounds check and validate the number of inputs. This is a typical case of missing boundary validation.

- **G. K. Chesterton — Chesterton's Fence section (Wikipedia, transcription of the original text of *The Thing*)**  
  https://en.wikipedia.org/wiki/G._K._Chesterton#Chesterton's_Fence  
  > If you don't see the use of it, I certainly won't let you clear it away. Go away and think. Then, when you can come back and tell me that you do see the use of it, I may allow you to destroy it.  
  Chesterton's fence: you cannot simply tear down something whose use you do not see; you can tear it down after you find out what it is for. It serves as the test before removing an existing defense. The original comes from *The Thing* (1929); the quote here is the passage of the book as transcribed on Wikipedia.

## Text: which qualifiers to delete and which have to stay

- **Steven Pinker, Why Academics Stink at Writing (The Chronicle Review, 2014; archived copy of the PDF on the author's personal site)**  
  https://web.archive.org/web/2015id_/https://stevenpinker.com/files/pinker/files/why_academics_stink_at_writing.pdf  
  > Better still, the writer can qualify the statement—that is, spell out the circumstances in which it does not hold  
  Pinker's advice: when you can spell out the circumstances in which a conclusion does not hold, use that specific qualification instead of hedge words. This skill does not treat "cannot state the specific conditions" as a reason to delete uncertainty. When you can give the magnitude and the degree of certainty, state them directly in a sentence without a hedge.

- **OpenAI Model Spec (public repository, main branch), Express uncertainty section**  
  https://raw.githubusercontent.com/openai/model_spec/main/model_spec.md  
  > A rule-of-thumb is to communicate uncertainty whenever doing so would (or should) influence the user's behavior  
  The OpenAI Model Spec gives a test for when to express uncertainty: whether the uncertainty would (or should) change the reader's behavior. The weight depends on two things: the degree of uncertainty, and the consequences of the information being wrong.

- **OpenAI Model Spec (public repository, main branch), Express uncertainty section**  
  https://raw.githubusercontent.com/openai/model_spec/main/model_spec.md  
  > confident right answer > hedged right answer > no answer > hedged wrong answer > confident wrong answer  
  The OpenAI Model Spec gives a ranking of outcomes: hedging is not free, and a hedged right answer is worse than a confident right answer; but a hedged wrong answer is better than a confident wrong answer. The remedy is to first raise confidence with reasoning and tools; uncertainty that remains after that and would affect the reader's judgment still has to be expressed.

- **Sherman Kent, Words of Estimative Probability (CIA Center for the Study of Intelligence), The Lurking Weasel section**  
  https://www.cia.gov/resources/csi/static/Words-of-Estimative-Probability.pdf  
  > What we consciously or subconsciously seek is an expression which conveys a definite meaning but at the same time either absolves us completely of the responsibility or makes the estimate at enough removes from ourselves as not to implicate us.  
  Sherman Kent points out the problem with words like "seemingly", "apparently", and "reportedly": they try to convey a definite meaning while disclaiming responsibility. The test is whether the author explains the basis for the judgment and how much weight that basis carries.

- **IPCC, Guidance Note for Lead Authors of the IPCC Fifth Assessment Report on Consistent Treatment of Uncertainties**  
  https://www.ipcc.ch/site/assets/uploads/2017/08/AR5_Uncertainty_Guidance_Note.pdf  
  > A statement that an outcome is “likely” means that the probability of this outcome can range from ≥66% (fuzzy boundaries implied) to 100% probability.  
  The IPCC approach calibrates uncertainty terms to defined probability ranges, and requires each key finding to come with a traceable account of its basis. When there is enough information, give the probability range directly instead of vague words; "about as likely as not" cannot be used to mean "we don't know".

- **ICMJE Recommendations, Preparing a Manuscript for Submission (Discussion section)**  
  https://www.icmje.org/recommendations/browse/manuscript-preparation/preparing-for-submission.html  
  > Link the conclusions with the goals of the study but avoid unqualified statements and conclusions not adequately supported by the data.  
  ICMJE's requirements for medical papers show which qualifiers have to stay: the Discussion states the study's limitations; conclusions are linked to the study goals, without unqualified conclusions that the data do not support; new hypotheses can be proposed, but they are labeled as such.

- **Wikipedia: Manual of Style/Words to watch (Unsupported attributions)**  
  https://en.wikipedia.org/wiki/Wikipedia:Manual_of_Style/Words_to_watch  
  > Weasel words are words and phrases aimed at creating an impression that something specific and meaningful has been said, when in fact only a vague or ambiguous claim has been communicated.  
  Wikipedia's weasel words guideline gives a word list and a criterion for unsupported attributions: these phrases create the impression of a basis while leaving the reader unable to evaluate the source. The guideline also says these words are not automatically violations; they can be used if a source follows.

- **William Strunk Jr., The Elements of Style (Project Gutenberg text, 1920 Harcourt edition), Rule 11; see also the Microsoft Writing Style Guide and the Google developer documentation style guide**  
  https://www.gutenberg.org/cache/epub/37134/pg37134-images.html  
  > Make definite assertions. Avoid tame, colorless, hesitating, non-committal language. Use the word not as a means of denial or in antithesis, never as a means of evasion.  
  Three technical writing guides give deletion rules that can be copied as is. Strunk: make definite assertions; use not to deny, not to evade. Microsoft: delete adverbs unless they affect the meaning of the sentence; the examples are quite, very, quickly, easily, and effectively. Google developer documentation style guide: do not use filler phrases such as please note and at this time.

- **Microsoft Writing Style Guide, Use simple words, concise sentences**  
  https://learn.microsoft.com/en-us/style-guide/word-choice/use-simple-words-concise-sentences  
  > Omit unnecessary adverbs—words that describe how, when, or where. Unless they're important to the meaning of a statement, leave them out.  
  The original wording of the adverb rule in the Microsoft style guide, with its condition: keep adverbs that are important to the meaning.

- **Lorelei Lingard, The academic hedge Part I: Modal tuning in your research writing (Perspectives on Medical Education, 2020)**  
  https://link.springer.com/content/pdf/10.1007/s40037-019-00559-y.pdf  
  > It is not a question of having ‘too much’ or ‘too little’ modality: scientific discourse is always modalized. The question is how you have modalized  
  Opposing view 1: Lingard, who writes a column on writing in medical education, argues that scientific writing is always modalized; the question is not too much or too little, but whether it is tuned correctly. Too little hedging seems reckless; too much seems like you do not believe your own results. Her self-check question is: what do I think is true, and what does the reader think is true?

- **Zhou et al., Relying on the Unreliable: The Impact of Language Models' Reluctance to Express Uncertainty (arXiv 2401.06730, abstract page)**  
  https://arxiv.org/abs/2401.06730  
  > We examine publicly deployed models and find that LMs are reluctant to express uncertainties when answering questions even when they produce incorrect responses.  
  Opposing view 2: in experiments by Zhou et al., publicly deployed language models were reluctant to express uncertainty even when they answered incorrectly; when asked to state their confidence, they were overconfident; and human annotators preferred text without expressions of uncertainty. So a blanket demand that models "hedge less" risks amplifying overconfidence.

- **APA Style JARS–Quant Table 1 (Discussion: Interpretation / Generalizability)**  
  https://apastyle.apa.org/jars/quant-table-1.pdf  
  > Provide an interpretation of the results, taking into account ‒ sources of potential bias and threats to internal and statistical validity ‒ imprecision of measurement protocols  
  The APA reporting standards for quantitative research list sources of bias, imprecision of measurement, adequacy of sample size, and generalizability as required items in the Discussion. These are structured statements of limitations, not hedges in tone.

- **Prompting Claude Opus 5 (Anthropic official documentation, Response length and verbosity and Written deliverable length sections)**  
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5  
  > Keep disclaimers and caveats short, and spend most of the response on the main answer. [...] Match the length of written documents to what the task needs: cover the substance, but do not pad with filler sections, redundant summaries, or boilerplate.  
  An official example on the text side: keep disclaimers and caveats short, and spend the length on the main content; match document length to what the task needs, without filler sections, redundant summaries, or boilerplate. Both sentences are positive instructions that can go directly into a rules document.

## Writing rules for agents: how to write them and what effect they have

- **Prompting best practices (Anthropic official documentation, Add context to improve performance section)**  
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices  
  > Providing context or motivation behind your instructions, such as explaining to Claude why such behavior is important, can give Claude more information about your goals and help it deliver more targeted responses.  
  Writing advice (Anthropic): explaining the reason behind an instruction works better than a bare prohibition; the official contrasting example is "NEVER use ellipses" versus a version that gives the reason. The same page also has the item "Tell Claude what to do instead of what not to do", which favors positive instructions.

- **Best practices for Claude Code (Claude Code official documentation, What you can stop doing table)**  
  https://code.claude.com/docs/en/best-practices  
  > Older models sometimes needed the emphasis. Current ones follow a plainly worded line, and piling on emphasis mostly makes Claude over-apply the rule. If it's a rule that can't bend, turn it into a hook or a deny rule.  
  Writing advice (Claude Code): do not add IMPORTANT or all caps to rules, because emphasis makes the model over-apply them; a rule that cannot have exceptions should become a hook or a deny rule, and a file that is too long should be shortened. This is itself "anti-over-defense" at the level of the rules document.

- **How Claude remembers your project (Claude Code official documentation, Write effective instructions section)**  
  https://code.claude.com/docs/en/memory  
  > Claude treats CLAUDE.md files as context, not enforced configuration, so how you write instructions affects how reliably Claude follows them. Write instructions that are concrete enough to verify:  * "Use 2-space indentation" instead of "Format code properly"  
  A test for what a rules document should contain (Claude Code): write only what the model cannot see from the code; make instructions concrete enough to verify. The documentation gives three pairs of contrasting examples, such as a specific indentation rule instead of "Format code properly", and recommends keeping a single file under 200 lines.

- **display-dev/visualize AGENTS.md (Constraint discipline)**  
  https://github.com/display-dev/visualize/blob/main/AGENTS.md  
  > Every constraint the skill imposes must answer: *what bad output would result without this?* "Consistency" or "the agent might choose differently" doesn't count. A constraint that can't name the failure mode it prevents is defensive; drop it.  
  A criterion for the rules document itself: every constraint has to answer "what bad output would result without it"; "for consistency" or "the agent might choose differently" does not count. A constraint that cannot name the failure mode it prevents is defensive; delete it.

- **Mitchell Hashimoto: My AI Adoption Journey (Step 5: Engineer the Harness)**  
  https://mitchellh.com/writing/my-ai-adoption-journey  
  > For simple things, like the agent repeatedly running the wrong commands or finding the wrong APIs, update the AGENTS.md (or equivalent). Here is an example from Ghostty. Each line in that file is based on a bad agent behavior, and it almost completely resolved them all.  
  Mitchell Hashimoto's principle for where rules come from: every line in AGENTS.md corresponds to a bad behavior that actually happened, which he calls harness engineering; he also gives priority to tools that let the agent detect its errors automatically, with text prompts second. He reports that this almost completely eliminated those behaviors (self-reported, no controlled data). Ghostty's AGENTS.md actually contains only commands, directories, and PR rules, with no rules on defensive programming.

- **Andrej Karpathy — AGI is still a decade away (Dwarkesh Podcast transcript, 00:32:28)**  
  https://www.dwarkesh.com/p/andrej-karpathy  
  > They’re way too over-defensive. They make all these try-catch statements.  
  In the interview, Karpathy explicitly calls models "over-defensive": try-catch everywhere, writing a personal codebase as if it were a production codebase, ignoring assumptions already in the code, with bloated code and complexity as the result. This is a first-hand source for "over-defense" as a common problem of models.

- **Andrej Karpathy's post on X (2026-01-26, full text read through api.fxtwitter.com)**  
  https://x.com/karpathy/status/2015883857489522876  
  > They also really like to overcomplicate code and APIs, they bloat abstractions, they don't clean up dead code after themselves, etc. [...] All of this happens despite a few simple attempts to fix it via instructions in CLAUDE . md.  
  Karpathy's long post from 2026-01 lists the symptoms (overcomplication, bloated abstractions, dead code not cleaned up, 1000 lines that could be cut to 100), and says explicitly that a few simple instructions in CLAUDE.md did not fix them. This is a first-hand experience report that "text rules are not enough".

- **Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents? (arXiv 2602.11988)**  
  https://arxiv.org/html/2602.11988  
  > Surprisingly, we find that providing context files does not generally improve task success rates, while increasing inference cost by over 20% on average. [...] We conclude that while context files are useful for specifying non-standard coding practices, any attempts to improve performance should be rigorously evaluated before deployment.  
  A rigorous measurement of how effective rule files are (ETH Zurich and LogicStar): context files do not improve task success rates overall, and they increase inference cost by more than 20% on average; but the instructions in them are indeed followed. The conclusion is that context files are suited to "non-standard coding practices", and that any improvement should be evaluated first. The study measures task pass rates, not code bloat.

- **ParanoiaEval: Benchmarking Unnecessary Defensive Work in Agentic Coding (arXiv 2610.08662)**  
  https://arxiv.org/abs/2610.08662  
  > unnecessary risk treatment occurs in 11.2%-58.7% of runs despite explicit evidence, with substantial variation across agent configurations; (II) stronger task capability does not ensure more appropriate risk treatment, while treatment violations substantially harm developers' experience  
  ParanoiaEval, a benchmark that specifically measures "unnecessary defensive work": 200 pairs of repository-level tasks that differ only in the evidence, and 8 models. Even with explicit evidence, unnecessary risk treatment still occurs in 11.2%–58.7% of runs, and stronger task capability does not mean more appropriate risk treatment. It frames the judgment as four treatments: avoid, transfer, mitigate, and accept. Only the abstract page was read.

## One entry checked separately

- **SlopCodeBench (arXiv 2603.24755)**  
  https://arxiv.org/abs/2603.24755  
  > Explicit quality guidance reduces initial verbosity and erosion by up to a third, without affecting degradation rates.  
  Explicit quality guidance reduces initial bloat, but does not change the rate of degradation over multiple iterations. The main text (v2, §3.4) also reports the cost: anti-bloat prompts lowered the strict pass rate by 2.4 percentage points on average, and both prompts raised the cost per checkpoint by 12.1% on average. Original wording: "Both prompts raise the cost per checkpoint by 12.1% on average."

## Not read in the primary source, so not used to support conclusions

The ASD-STE100 specification text; the text of Pinker's book *The Sense of Style* (the quote above is from his 2014 article); the writing guides of Nature and Science; the official source of BLUF; Ousterhout's chapter "define errors out of existence"; the text of Hyland's monograph.

## When writing rules like these for coding agents

Moved here from the main file. It is for people who write rules; you do not need to read it while executing a task.

- Each rule corresponds to a current contract, a reachable risk that can be argued for, or an error that has already been observed. If a new rule cannot state what bad result would occur without it, do not write it.
- State the reason, and give paired examples: one to delete, one to keep.
- Do not use capital letters or absolute wording for emphasis; they get over-applied literally. Hand the parts that can be checked reliably and automatically to tools; semantic judgment and authorization boundaries still need to be written as explicit instructions.
- When evaluating, look at three things together: whether the task was completed; whether useless mechanisms are still being added; and whether necessary protections or qualifiers were weakened for brevity.
