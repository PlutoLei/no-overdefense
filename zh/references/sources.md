# 出处

调研于 2026-12-06。下面每条的引文都由一个独立的核对步骤重新打开原页面逐字比对过；只收核对结论为「确认」的条目。引文只取必要的短句，其余用转述；Wikipedia 转录、Wayback 存档和经镜像读取的帖子都在条目标题里注明了来源身份。中文一句是对原文的概括，不是原话。

## 代码：边界校验、错误分类、不为假想写处理

- **Google Engineering Practices — What to look for in a code review (Complexity)**  
  https://google.github.io/eng-practices/review/reviewer/looking-for.html  
  > Encourage developers to solve the problem they know needs to be solved now, not the problem that the developer speculates might need to be solved in the future.  
  Google 代码评审指南把「过度工程」定义为：代码比需要的更通用，或加了系统当前不需要的功能。评审者应要求只解决现在确定存在的问题；推测中的未来问题等它真正出现、看得清形状时再解决。

- **Martin Fowler — Yagni**  
  https://martinfowler.com/bliki/Yagni.html  
  > Yagni only applies to capabilities built into the software to support a presumptive feature, it does not apply to effort to make the software easier to modify.  
  Fowler 给 YAGNI 划了适用边界：它只针对「为尚未提供的功能预先写的能力」，不针对让代码更易修改的投入（重构、自测试、持续交付）。「少写预防性代码」因此不能当成不维护代码健康的理由。

- **Jim Shore — Fail Fast (IEEE Software, 2004)**  
  https://martinfowler.com/ieeeSoftware/failFast.pdf  
  > when I assign a parameter to an instance variable, the program won’t fail fast without my help, so I assert that the parameter is not null  
  Shore 给出断言该不该加的判据：语言本身会在出错处就地失败（如对 null 调方法即抛异常）时不必加；值被存起来、要到以后才出问题时才加（如把参数赋给实例变量）。他同时警告处处断言会让代码淹没在无用断言里（原文「drown in a sea of useless assertions」）。

- **Joe Armstrong — Making reliable distributed systems in the presence of software errors (PhD thesis, 2003), Appendix B 及 §4.4**  
  https://erlang.org/download/armstrong_thesis_2003.pdf  
  > In general one should not test input data to functions for correctness. Most of the code in the system should be written with the assumption that the input data to the function in question is correct. Only a small part of the code should actually perform any checking of the data.  
  Erlang 编程规则「不要防御式编程」的原文：一般不检查函数入参的正确性，大部分代码按输入正确来写；只有一小部分代码做校验，通常在数据第一次进入系统时。入参不对就让函数崩溃，由调用方负责传对。这条规则的前提是有监督树负责重启和恢复。同一论文正文还说防御代码「detracts from the pure case and confuses the reader」。

- **Joe Duffy — The Error Model**  
  https://joeduffyblog.com/2016/02/07/the-error-model/  
  > Given that bugs are inherently not recoverable, we made no attempt to try. All bugs detected at runtime caused something called abandonment, which was Midori’s term for something otherwise known as “fail-fast”.  
  Midori 错误模型的核心区分：bug 与可恢复错误是两类东西。可恢复错误（解析、用户输入、瞬时网络失败）在写得正确的程序里也必然发生，必须想好怎么处理；bug 是程序员没预料到的，此时状态已不可信，不尝试恢复，直接 fail-fast。它的前提是进程轻量而且彼此隔离，放弃一个不影响其他。

- **The Rust Programming Language — To panic! or Not to panic!**  
  https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html  
  > However, when failure is expected, it’s more appropriate to return a Result than to make a panic! call. Examples include a parser being given malformed data or an HTTP request returning a status that indicates you have hit a rate limit.  
  Rust 官方书给出 panic 与返回 Result 的判据：失败属于预期可能（解析到畸形数据、HTTP 被限流）时返回 Result，让调用方决定；违反契约属于调用方 bug，应 panic。它还指出每个函数都写大量检查会「verbose and annoying」，应让类型系统替你做检查。

- **Alexis King — Parse, don’t validate**  
  https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/  
  > Push the burden of proof upward as far as possible, but no further. Get your data into the most precise representation you need as quickly as you can. Ideally, this should happen at the boundary of your system, before any of the data is acted upon.  
  「Parse, don't validate」的操作性规则：在系统边界把数据一次性解析成最精确的类型，之后不再重复检查。文中引用 LangSec 对反模式「shotgun parsing」的定义：校验代码散落在处理逻辑各处，朝输入扔一堆检查，没有系统依据地指望能拦住所有坏情况。

- **Dave Cheney — Don’t just check errors, handle them gracefully**  
  https://dave.cheney.net/2016/04/27/dont-just-check-errors-handle-them-gracefully  
  > Lastly, I want to mention that you should only handle errors once. Handling an error means inspecting the error value, and making a decision.  
  Dave Cheney 的判据「一个错误只处理一次」：处理等于检查错误并做出一个决定。少于一个决定是忽略错误；多于一个（既打日志又返回）会产生层层重复的日志。.NET 规则 CA1031 是同向条文：「General exceptions should not be caught.」（https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca1031）；该规则允许捕获后重新抛出。

- **Prompting best practices（Anthropic 官方文档，Overeagerness 一节）**  
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices  
  > Defensive coding: Don't add error handling, fallbacks, or validation for scenarios that can't happen. Trust internal code and framework guarantees. Only validate at system boundaries (user input, external APIs).  
  Anthropic 官方提示词最佳实践给出一段可直接照抄的「反过度工程」样例提示词，其中防御性编码一条的判据是：不为不可能发生的场景加错误处理、兜底或校验；信任内部代码和框架保证；只在系统边界校验。写法是「Don't …」清单加一句正面总则，未附例子。

- **Codex Prompting Guide（OpenAI Cookbook，原文件 codex_prompting_guide.ipynb）**  
  https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide  
  > Tight error handling: No broad catches or silent defaults: do not add broad try/catch blocks or success-shaped fallbacks; propagate or surface errors explicitly rather than swallowing them.  
  OpenAI Codex 提示词指南的推荐起始提示词里，错误处理一条禁止宽泛的 try/catch 和「成功形状的兜底」，要求把错误显式抛出或暴露。这是各家里对「兜底掩盖失败」措辞最具体的一条。

- **Codex Prompting Guide（OpenAI Cookbook，原文件 codex_prompting_guide.ipynb）**  
  https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide  
  > No silent failures: do not early-return on invalid input without logging/notification consistent with repo patterns  
  相反方向的官方条文：同一份 Codex 起始提示词紧接着要求不得静默失败，对非法输入不能无日志、无通知地提前返回。说明「少写防御代码」不等于「吞掉错误」，规则文档需要把两条成对写。

- **PEP 8 – Style Guide for Python Code**  
  https://peps.python.org/pep-0008/  
  > A bare except: clause will catch SystemExit and KeyboardInterrupt exceptions, making it harder to interrupt a program with Control-C, and can disguise other problems.  
  PEP 8 的原文规则：裸 except 会捕获 SystemExit 和 KeyboardInterrupt 并掩盖其他问题；try 块应缩到最小以免掩盖 bug。Google Python 风格指南（https://google.github.io/styleguide/pyguide.html）有同类条文，反对 catch-all 的 except；同一条文允许两种例外：捕获后重新抛出，以及在故障隔离点（例如线程的最外层）记录并抑制异常。

## 代码：重试与兜底自身的风险

- **AWS Builders' Library — Timeouts, retries, and backoff with jitter**  
  https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter  
  > If each layer retries independently, the load on the database will increase 243x, making it unlikely to ever recover. This is because the retries at each layer multiply -- first three tries, then nine tries, and so on.  
  AWS 的重试判据：多层各自重试会相乘（5 层、每层 3 次，数据库负载放大 243 倍），所以文章建议这类架构只在调用栈的一个点重试。有副作用的 API 不具备幂等性就不安全重试。过载引起的失败，重试只会更糟。

- **Google SRE Book — Chapter 21, Handling Overload**  
  https://sre.google/sre-book/handling-overload/  
  > In this architecture, requests should only be retried at the layer immediately above the layer that is rejecting them. When we decide that a given request can't be served and shouldn't be retried, we use an "overloaded; don't retry" error and thus avoid a combinatorial retry explosion.  
  Google SRE 书的重试规则：只在紧邻拒绝方的上一层重试，其余层让失败向上冒泡。书中给的预算（每请求最多 3 次尝试，每客户端重试占比低于 10%）是该架构下的示例，不是通用常数。

- **AWS Builders' Library — Avoiding fallback in distributed systems**  
  https://builder.aws.com/content/3EuS9Sakq7L3VLQIF3qzfMfke1Y/avoiding-fallback-in-distributed-systems  
  > If fallback is essential in a system, we exercise it as often as possible in production, so that fallback behaves just as reliably and predictably as the primary mode of operating.  
  AWS 几乎不写兜底（fallback）逻辑。理由：兜底路径难测、自己也会失败、常把故障扩大、带潜伏多年的 bug。文中案例是 2001 年前后的亚马逊零售站：缓存失败后回退直查数据库，把局部故障变成全站故障。替代做法是把主路径做可靠、让调用方处理失败；非要兜底，就在生产里持续执行它。

- **Metastable Failures in Distributed Systems (Bronson et al., HotOS 2021)**  
  https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf  
  > One of the most common failure-sustaining mechanisms is request retries. Retrying failed requests is widely used to mask transient issues. However, it also results in work amplification, which can lead to additional failures.  
  Metastable failures 论文：这类故障的根因常常是用来提升效率或可靠性的特性本身；请求重试是最常见的故障维持机制之一。

- **Metastable Failures in the Wild (Huang et al., OSDI 2022)**  
  https://www.usenix.org/system/files/osdi22-huang-lexiang.pdf  
  > By far, the most common sustaining effect is due to the retry policy, affecting more than 50% of the studied incidents  
  OSDI'22 对 11 家机构 22 起 metastable 故障的研究：重试策略是最常见的维持机制，占所研究事故的一半以上；AWS 过去十年 15 起重大故障中至少 4 起属于此类。

- **RFC 9413: Maintaining Robust Protocols (IAB, M. Thomson, D. Schinazi)**  
  https://www.rfc-editor.org/rfc/rfc9413.html  
  > Choosing to generate fatal errors for unspecified conditions instead of attempting error recovery can ensure that faults receive attention.  
  RFC 9413 反对过度套用「宽进严出」的健壮性原则：容忍意外输入会掩盖问题并把缺陷固化成事实标准；对未规定的情况产生致命错误，可以让故障被注意到。原文同时要求协议规范支持这种处理，并讨论了需要静默丢弃的情形。

## 代码：防御不足或错误处理写错的后果

- **Yuan et al. — Simple Testing Can Prevent Most Critical Failures (OSDI 2014)**  
  https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-yuan.pdf  
  > Finding 11 35% of the catastrophic failures are caused by trivial mistakes in error handling logic — ones that simply violate best programming practices; and that can be detected without system specific knowledge.  
  反方证据（OSDI'14，研究 Cassandra、HBase、HDFS、MapReduce、Redis 的生产故障）：92% 的灾难性故障源于对已显式报出的非致命错误处理不当；35% 是琐碎错误，分三类：处理器忽略错误（空的或只打日志）、过度捕获异常后中止整个系统、处理器里留着 TODO/FIXME。结论是噪音不在「有没有错误处理」，在「处理得对不对、测没测」。

- **Simple Testing Can Prevent Most Critical Failures (Yuan et al., OSDI 2014)**  
  https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-yuan.pdf  
  > The exit() was intended only for IncorrectVersionException. However, the developers catch a high-level exception: Throwable.  
  过宽 catch 的具体事故：HDFS 中 exit() 本只针对版本不符异常，开发者却捕获了 Throwable，结果一个非致命异常把整个集群带停。论文统计 8% 的灾难性故障属于此类。

- **Cloudflare outage on November 18, 2025 (Cloudflare Blog)**  
  https://blog.cloudflare.com/18-november-2025-outage/  
  > Hardening ingestion of Cloudflare-generated configuration files in the same way we would for user-generated input  
  Cloudflare 2025-11-18 全网故障：内部生成的特征文件体积翻倍，超过预分配上限（200 个特征），代码对 Err 直接 unwrap 导致 panic。整改第一条是把内部生成的配置当作用户输入一样校验。这同时说明：上限这类防御触发后的行为必须被设计过。

- **Channel File 291 Incident: Root Cause Analysis (CrowdStrike, 2024-08-06)**  
  https://www.crowdstrike.com/wp-content/uploads/2024/08/Channel-File-291-Incident-Root-Cause-Analysis-08.06.2024.pdf  
  > A runtime array bounds check was missing for Content Interpreter input fields on Channel File 291  
  CrowdStrike 2024-07 事故根因分析：内容解释器缺少运行时数组边界检查，读取第 21 个输入时越界，导致系统崩溃。修复措施就是补上边界检查和输入数量校验。这是边界校验缺失的典型案例。

- **G. K. Chesterton — Chesterton's Fence 一节 (Wikipedia，转录《The Thing》原文)**  
  https://en.wikipedia.org/wiki/G._K._Chesterton#Chesterton's_Fence  
  > If you don't see the use of it, I certainly won't let you clear it away. Go away and think. Then, when you can come back and tell me that you do see the use of it, I may allow you to destroy it.  
  Chesterton's fence：看不出用途的东西不能直接拆，弄清用途之后才可以拆。用于「删除已有防御之前」的检验。原文出自 1929 年《The Thing》，这里引的是维基百科转录的原书段落。

## 文字：哪些限定该删、哪些必须留

- **Steven Pinker, Why Academics Stink at Writing (The Chronicle Review, 2014；作者个人站 PDF 的存档副本)**  
  https://web.archive.org/web/2015id_/https://stevenpinker.com/files/pinker/files/why_academics_stink_at_writing.pdf  
  > Better still, the writer can qualify the statement—that is, spell out the circumstances in which it does not hold  
  Pinker 的建议：能写明结论在什么情况下不成立时，用具体的 qualify 代替语气词式的对冲。本 skill 没有把「写不出具体条件」当作删除不确定性的理由。能给出量级和确定度时，直接用不带对冲的句子写出来。

- **OpenAI Model Spec（公开仓库 main 分支），Express uncertainty 一节**  
  https://raw.githubusercontent.com/openai/model_spec/main/model_spec.md  
  > A rule-of-thumb is to communicate uncertainty whenever doing so would (or should) influence the user's behavior  
  OpenAI Model Spec 给出了何时表达不确定性的检验：这条不确定性是否会（或应该）改变读者的行为。权重看两项：不确定程度，和信息错误的后果。

- **OpenAI Model Spec（公开仓库 main 分支），Express uncertainty 一节**  
  https://raw.githubusercontent.com/openai/model_spec/main/model_spec.md  
  > confident right answer > hedged right answer > no answer > hedged wrong answer > confident wrong answer  
  OpenAI Model Spec 给出了结果排序：对冲不是免费的，带对冲的正确答案比自信的正确答案差；但带对冲的错误答案比自信的错误答案好。对策是先用推理和工具提高把握；提高之后仍然存在、会影响读者判断的不确定性照样要表达。

- **Sherman Kent, Words of Estimative Probability (CIA Center for the Study of Intelligence)，The Lurking Weasel 一节**  
  https://www.cia.gov/resources/csi/static/Words-of-Estimative-Probability.pdf  
  > What we consciously or subconsciously seek is an expression which conveys a definite meaning but at the same time either absolves us completely of the responsibility or makes the estimate at enough removes from ourselves as not to implicate us.  
  Sherman Kent 指出「似乎、显然、据称」这类词的问题：既想表达明确含义，又想撇清责任。检验方法是看作者有没有说明凭什么这样判断、理由有多重。

- **IPCC, Guidance Note for Lead Authors of the IPCC Fifth Assessment Report on Consistent Treatment of Uncertainties**  
  https://www.ipcc.ch/site/assets/uploads/2017/08/AR5_Uncertainty_Guidance_Note.pdf  
  > A statement that an outcome is “likely” means that the probability of this outcome can range from ≥66% (fuzzy boundaries implied) to 100% probability.  
  IPCC 的做法是把不确定性用语校准成有定义的概率区间，并要求每条关键结论附可追溯的依据说明。有足够信息时直接给概率范围，不用模糊词；「about as likely as not」不能用来表示不知道。

- **ICMJE Recommendations, Preparing a Manuscript for Submission（Discussion 一节）**  
  https://www.icmje.org/recommendations/browse/manuscript-preparation/preparing-for-submission.html  
  > Link the conclusions with the goals of the study but avoid unqualified statements and conclusions not adequately supported by the data.  
  ICMJE 对医学论文的要求说明哪些限定必须保留：讨论部分要写研究局限；结论要与研究目标挂钩，不能下数据不支持的无限定结论；新假设可以提，但要标明。

- **Wikipedia: Manual of Style/Words to watch（Unsupported attributions）**  
  https://en.wikipedia.org/wiki/Wikipedia:Manual_of_Style/Words_to_watch  
  > Weasel words are words and phrases aimed at creating an impression that something specific and meaningful has been said, when in fact only a vague or ambiguous claim has been communicated.  
  Wikipedia 的 weasel words 条文给出了无出处归因的词表和判据：这类短语制造有依据的印象，却让读者无法评估来源。条文同时说明这些词不是自动违规，后文给了出处就可以用。

- **William Strunk Jr., The Elements of Style（Project Gutenberg 文本，1920 年 Harcourt 版），规则 11；另见 Microsoft Writing Style Guide 与 Google developer documentation style guide**  
  https://www.gutenberg.org/cache/epub/37134/pg37134-images.html  
  > Make definite assertions. Avoid tame, colorless, hesitating, non-committal language. Use the word not as a means of denial or in antithesis, never as a means of evasion.  
  三份技术写作指南给出了可直接照抄的删词规则。Strunk：做确定的断言，not 只用来否定，不用来回避。Microsoft：副词除非影响句意否则删，例词 quite、very、quickly、easily、effectively。Google 开发者文档风格指南：不用 please note、at this time 这类占位短语。

- **Microsoft Writing Style Guide, Use simple words, concise sentences**  
  https://learn.microsoft.com/en-us/style-guide/word-choice/use-simple-words-concise-sentences  
  > Omit unnecessary adverbs—words that describe how, when, or where. Unless they're important to the meaning of a statement, leave them out.  
  Microsoft 风格指南的副词规则原文，带有保留条件：对句意重要的留下。

- **Lorelei Lingard, The academic hedge Part I: Modal tuning in your research writing (Perspectives on Medical Education, 2020)**  
  https://link.springer.com/content/pdf/10.1007/s40037-019-00559-y.pdf  
  > It is not a question of having ‘too much’ or ‘too little’ modality: scientific discourse is always modalized. The question is how you have modalized  
  相反观点一：医学教育写作专栏作者 Lingard 认为科学写作永远带情态，问题不在多或少，而在是否调准。对冲太少显得鲁莽，太多显得不相信自己的结果。她给的自查问题是：我认为什么为真，读者认为什么为真。

- **Zhou et al., Relying on the Unreliable: The Impact of Language Models' Reluctance to Express Uncertainty (arXiv 2401.06730，摘要页)**  
  https://arxiv.org/abs/2401.06730  
  > We examine publicly deployed models and find that LMs are reluctant to express uncertainties when answering questions even when they produce incorrect responses.  
  相反观点二：Zhou 等人的实验发现，公开部署的语言模型即使答错也不愿表达不确定；被要求给出把握时又过度自信；人类标注者还偏向不带不确定表述的文本。所以对模型一刀切地要求「少对冲」，有放大过度自信的风险。

- **APA Style JARS–Quant Table 1（Discussion: Interpretation / Generalizability）**  
  https://apastyle.apa.org/jars/quant-table-1.pdf  
  > Provide an interpretation of the results, taking into account ‒ sources of potential bias and threats to internal and statistical validity ‒ imprecision of measurement protocols  
  APA 的定量研究报告标准把偏差来源、测量不精确、样本量是否足够、可推广性列为讨论部分的必填项。这些是结构化的局限陈述，不是语气上的对冲。

- **Prompting Claude Opus 5（Anthropic 官方文档，Response length and verbosity 与 Written deliverable length 两节）**  
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5  
  > Keep disclaimers and caveats short, and spend most of the response on the main answer. [...] Match the length of written documents to what the task needs: cover the substance, but do not pad with filler sections, redundant summaries, or boilerplate.  
  文字侧的官方样例：免责与限定要短，篇幅留给主体；文档长度按任务需要，不加填充章节、重复小结和套话。两句都是正面指令，可直接放进规则文档。

## 给代理写规则：写法与效果

- **Prompting best practices（Anthropic 官方文档，Add context to improve performance 一节）**  
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices  
  > Providing context or motivation behind your instructions, such as explaining to Claude why such behavior is important, can give Claude more information about your goals and help it deliver more targeted responses.  
  写法建议（Anthropic）：说明指令背后的原因，比单写禁令有效；官方给的对照例是「NEVER use ellipses」对比带原因的版本。同页另有「Tell Claude what to do instead of what not to do」一条，主张正面指令。

- **Best practices for Claude Code（Claude Code 官方文档，What you can stop doing 表格）**  
  https://code.claude.com/docs/en/best-practices  
  > Older models sometimes needed the emphasis. Current ones follow a plainly worded line, and piling on emphasis mostly makes Claude over-apply the rule. If it's a rule that can't bend, turn it into a hook or a deny rule.  
  写法建议（Claude Code）：不要给规则加 IMPORTANT 或全大写，强调会让模型过度套用规则；不能有例外的规则应改成 hook 或 deny 规则，文件太长则应缩短。这本身就是规则文档层面的「反过度防御」。

- **How Claude remembers your project（Claude Code 官方文档，Write effective instructions 一节）**  
  https://code.claude.com/docs/en/memory  
  > Claude treats CLAUDE.md files as context, not enforced configuration, so how you write instructions affects how reliably Claude follows them. Write instructions that are concrete enough to verify:  * "Use 2-space indentation" instead of "Format code properly"  
  规则文档该写什么的检验（Claude Code）：只写模型从代码里看不出来的东西；指令要具体到可以验证。官方给了三组对照例，例如用具体缩进规则代替「Format code properly」；并建议单文件不超过 200 行。

- **display-dev/visualize AGENTS.md（Constraint discipline）**  
  https://github.com/display-dev/visualize/blob/main/AGENTS.md  
  > Every constraint the skill imposes must answer: *what bad output would result without this?* "Consistency" or "the agent might choose differently" doesn't count. A constraint that can't name the failure mode it prevents is defensive; drop it.  
  针对规则文档本身的判据：每条约束必须能回答「没有它会产生什么坏输出」；「为了一致」或「代理可能选别的」不算。说不出所防失败模式的约束就是防御性的，删掉。

- **Mitchell Hashimoto：My AI Adoption Journey（Step 5: Engineer the Harness）**  
  https://mitchellh.com/writing/my-ai-adoption-journey  
  > For simple things, like the agent repeatedly running the wrong commands or finding the wrong APIs, update the AGENTS.md (or equivalent). Here is an example from Ghostty. Each line in that file is based on a bad agent behavior, and it almost completely resolved them all.  
  Mitchell Hashimoto 的规则来源原则：AGENTS.md 里每一行都对应一次真实出现过的坏行为，他称之为 harness engineering；并且优先给代理能自动判错的工具，其次才是文字提示。他自述这几乎完全消除了那些行为（自述，无对照数据）。Ghostty 的 AGENTS.md 实际只有命令、目录与 PR 规定，没有防御性编程条款。

- **Andrej Karpathy — AGI is still a decade away（Dwarkesh Podcast 文字稿，00:32:28）**  
  https://www.dwarkesh.com/p/andrej-karpathy  
  > They’re way too over-defensive. They make all these try-catch statements.  
  Karpathy 在访谈中直接点名模型「过度防御」：满篇 try-catch，把个人代码库当生产代码库写，无视代码里已有的假设，结果是膨胀代码与复杂度。这是「过度防御」作为模型通病的一手出处。

- **Andrej Karpathy 在 X 的帖子（2026-01-26，全文经 api.fxtwitter.com 读取）**  
  https://x.com/karpathy/status/2015883857489522876  
  > They also really like to overcomplicate code and APIs, they bloat abstractions, they don't clean up dead code after themselves, etc. [...] All of this happens despite a few simple attempts to fix it via instructions in CLAUDE . md.  
  Karpathy 2026-01 的长帖列出症状（过度复杂、抽象膨胀、不清理死代码、1000 行可压到 100 行），并明确说在 CLAUDE.md 里写几条简单指令没有修好。这是「文字规则不够」的一手经验报告。

- **Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?（arXiv 2602.11988）**  
  https://arxiv.org/html/2602.11988  
  > Surprisingly, we find that providing context files does not generally improve task success rates, while increasing inference cost by over 20% on average. [...] We conclude that while context files are useful for specifying non-standard coding practices, any attempts to improve performance should be rigorously evaluated before deployment.  
  对规则文件有效性的严格测量（ETH Zurich 与 LogicStar）：上下文文件总体不提升任务成功率，推理成本平均增加 20% 以上；但其中的指令确实被遵守。结论是上下文文件适合写「非标准编码做法」，且任何改进都应先评估。测的是任务通过率，不是代码臃肿程度。

- **ParanoiaEval: Benchmarking Unnecessary Defensive Work in Agentic Coding（arXiv 2610.08662）**  
  https://arxiv.org/abs/2610.08662  
  > unnecessary risk treatment occurs in 11.2%-58.7% of runs despite explicit evidence, with substantial variation across agent configurations; (II) stronger task capability does not ensure more appropriate risk treatment, while treatment violations substantially harm developers' experience  
  专门测「不必要防御性工作」的基准 ParanoiaEval：200 对仅在证据上不同的仓库级任务、8 个模型；即使给出明确证据，不必要的风险处置仍出现在 11.2%–58.7% 的运行中，且任务能力更强不代表风险处置更恰当。它把判断框架定为规避、转移、缓解、接受四种处置。只读了摘要页。

## 另行核对的一条

- **SlopCodeBench（arXiv 2603.24755）**  
  https://arxiv.org/abs/2603.24755  
  > Explicit quality guidance reduces initial verbosity and erosion by up to a third, without affecting degradation rates.  
  明确的质量指引能降低初始臃肿，但不改变多轮迭代后的退化速度。正文（v2，§3.4）还报告了代价：反臃肿提示让严格通过率平均下降 2.4 个百分点，两种提示让每个检查点的成本平均上升 12.1%。原话：「Both prompts raise the cost per checkpoint by 12.1% on average.」

## 没有读到一手原文、未用于支持结论的

ASD-STE100 规范正文；Pinker《The Sense of Style》书中正文（上面引的是他 2014 年的文章）；Nature 与 Science 的写作指南；BLUF 的官方出处；Ousterhout「define errors out of existence」一章；Hyland 专著正文。

## 给编码代理写这类规则时

从正文移到这里，写规则的人看，执行任务时不用读。

- 每条规则对应当前契约、可论证的可达风险，或者已经观察到的错误。新写的规则说不出没有它会产生什么坏结果，就不写。
- 写清原因，给成对的例子：一个该删的，一个该留的。
- 不用大写和绝对化的措辞加强语气，它们会被照字面过度套用。能可靠自动检查的部分交给工具；语义判断和授权边界仍然要写成明确的指令。
- 评估时同时看三件事：任务有没有完成；是否仍在加没用的机制；是否为了简洁削弱了必要的保护或限定。
