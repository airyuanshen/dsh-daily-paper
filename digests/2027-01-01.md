论文标题：Scaling Small Agents Through Strategy Auctions
中文：通过策略拍卖扩展小模型智能体
论文链接：https://proceedings.mlr.press/v306/alazraki26a.html（PDF：https://raw.githubusercontent.com/mlresearch/v306/main/assets/alazraki26a/alazraki26a.pdf；HST-BENCH：https://github.com/facebookresearch/hst-bench）
作者：Lisa Alazraki, William F. Shen, Yoram Bachrach, Akhil Mathur
研究机构：帝国理工学院、剑桥大学、Meta Superintelligence Labs
发表状态：ICML 2026 主会 Full Paper（CCF-A），已正式发表，PMLR 306 论文集已公开（pp. 1706–1766）

核心问题

小模型智能体在简单任务上接近大模型，但任务一复杂就掉队：在 HST-BENCH 上，最便宜的 4B agent 在简单题能达到 32B 约 87%（deep search）和 92%（coding）的 pass@1（单次通过率），最高难度档只剩 25% 和 17%。系统因此常默认用最大模型，代价高；现有路由器要么先跑完整轨迹再选（对百万 token 级的 agent 轨迹不现实），要么训练读任务描述的分类器，既需额外训练，又在任务变难时失灵——复杂任务的成败要到中间执行才见分晓。能否不训练路由器，让 agent 用自己的解题计划竞价，把任务分给合适价位的模型，并让便宜模型从历史竞标中学会改进计划？

① 核心方法

SALE（Strategy Auctions for Workload Efficiency）把每道题当成一单外包：候选 agent 先不执行，只写一份高层计划作为标书。实验用 Qwen3 4B/8B/14B/32B，按“成本减价值”打分：成本为每百万 token 价格乘以计划长度（长计划通常意味着更长轨迹和更高失败重跑风险）；价值由计划文本的归一化 token 熵（作者用作信息量代理）和评审团的 0–5 分加权组成，评审团由四个模型组成、含自评。成本减价值最低者中标执行。所有标书与输赢结果进入共享拍卖记忆；新任务来时，比临时赢家更便宜的 agent 检索相似历史任务，对照赢家/输家标书改写计划，只有改写后的成本减价值更低才替换临时赢家。全程不训练路由网络，只在开发集调几个评分权重，拍卖开销平均不到总推理成本的 1%。真正改变的是路由信号从任务描述换成 agent 的计划，并把“选谁做”与“落选者改计划”接成在线闭环。

② 主要结果

1. 在 753 题的 HST-BENCH（deep search 354、coding 399，按人工解答时长分 5 档）上，SALE 的 pass@1 在 deep search 为 67.3，超过最强单模型 32B 的 63.8（+3.5 个百分点）；coding 为 61.1 对 58.4（+2.7 个百分点）。
2. 平均执行单价从 32B 的 $0.36/Mt 降到 $0.21/Mt（deep search）和 $0.27/Mt（coding）；对 32B 的依赖平均减少 52%（deep search 降 65%、coding 降 40%），总花费降低 35%（两领域分别 42% 和 25%）。
3. WTP、CARROT、TO-Router、FrugalGPT 等路由基线要么 pass@1 不如最大模型，要么省不下钱；例如 coding 最高难度档，WTP 的 pass@1 只有 6.3%，而 32B 为 22.8%。
4. 去掉记忆的 SALE 仍有 66.4（deep search）/59.9（coding）的 pass@1，说明策略竞价本身已经有效；加上记忆后，4B 被选中的比例从 3.7% 升到 11.1%（deep search）、从 1.4% 升到 5.3%（coding）。

③ 通俗理解

像课题组接横向项目：不再按项目名称固定派团队，而是让四位报价不同的老师各写一页方案。报价按“单价 × 方案长度”算，质量由四人互评再结合方案的信息量，选性价比最高的中标。没中标的便宜团队会翻看同类项目的历史标书，研究赢家怎么写，改完再投；确实更好才换人。这样便宜团队能逐渐接到更难的活，总报价下降，完成质量反而更高。

④ 最值得关注的点

已有路由要么训练分类器读任务描述，要么对多次完整执行做级联，信号与成败隔着一层。SALE 把信号前移到计划：计划短、生成便宜，却已经包含分解方式、工具选择和预期困难，可在真正执行前判断该派谁。共享拍卖记忆又把每次竞标变成下一次的上下文，落选的小模型通过对照输赢样本改写计划，逐步扩大可接任务范围，test-time routing 与 test-time self-improvement 被接进同一个机制。这说明提升 agent 系统未必靠继续放大单模型，协调机制本身也能同时改善效果与成本。主实验是 Qwen3 4B–32B 和 deep search/coding 两类任务；最高难度档 deep search 仅 32 题，32B 也远非前沿规模；跨模型族只有附录的 Gemma 3 初步结果，真实工具成本与更多长程任务也待验证。后续可把工具成本/时延纳入拍卖，或让评审团与记忆策略随任务分布在线更新。

⑤ 一句话读懂创新点

过去小模型靠训练好的路由器按任务描述静态分派，或全用大模型；本文让不同大小的 agent 用解题计划竞标，按成本与同行评分选人，再用共享拍卖记忆让落选的小模型照着历史赢家改计划，在不训练路由器的情况下把 deep search/coding 的 pass@1 提高 3.5/2.7 个百分点、总花费降低 35%，并把 32B 的执行份额压到约一半。
