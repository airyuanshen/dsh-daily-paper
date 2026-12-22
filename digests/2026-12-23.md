论文标题：PACE: Predictive Adaptive Context Extraction for Long-Horizon LLM Agents
中文：PACE：面向长程 LLM 智能体的预测式自适应上下文提取
论文链接：https://aclanthology.org/2026.acl-long.1252/（PDF: https://aclanthology.org/2026.acl-long.1252.pdf）
作者：Lei Wei, Xiao Peng, et al.
研究机构：阿里巴巴国际数字商业集团、北京大学
发表状态：ACL 2026 主会 Full Paper（CCF-A，第七版目录 A 类），已正式发表，ACL Anthology 2026 论文集已公开（pp. 27184–27199）

核心问题

长程 Agent 的上下文管理是个两难：ReAct 式全量保留会随步数线性膨胀，很快撑爆窗口，冗余内容还会稀释关键信息；逐步摘要或折叠又容易过早丢掉后面还要用的信息，像 AgentFold 这类方法常需先微调模型生成折叠指令，把“怎么管理记忆”绑进任务策略，换模型或换任务都要重来。有没有办法不改模型、不微调，让 Agent 在每一步按“下一步可能要做什么”来决定每段历史保留到什么粒度？

① 核心方法

PACE 把历史交互按步切成 chunk（交互块），每块维护四种粒度：原文、详细摘要、1–2 句简摘、占位符；最近 2 块始终保留原文。每块先用 BGE-M3 编码并缓存 key，查询向量由当前问题和最近 2 块拼成；与各历史块算余弦相似度后，经 τ=0.3 的低温 softmax 得到相对权重，再按 α/β/γ 三个阈值选择粒度。阈值随压力自适应：P=max(已走步数/Tmax, 已用 token/128K)，其中 Tmax 是预估任务总步数，压力越大阈值越高、压缩越狠。摘要由 Gemini 2.5 Flash-Lite 异步生成，Agent 还可调用 glimpse（按需回看）临时取回任意块全文；整套方法不训练。

② 主要结果

1. 4 个模型（WebSailor-32B、tongyi-deepresearch-30B、DeepSeek-V3.1-671B、Claude-4-Sonnet）× 6 个 benchmark 共 24 个组合全部最优（对比 ReAct、Summary Agent、Folding Agent）。如 tongyi-deepresearch-30B 在 xbench-DeepResearch 81.0 vs 77.0，BrowseComp 47.6 vs 44.8；Claude-4-Sonnet 在 GAIA 76.4 vs 70.1，GAIA Level 3 为 63.2 vs 52.6（+10.6）。
2. 消融：去掉多粒度表示掉 5.3–8.3 分，去掉低温 softmax 掉 4.5–7.5 分，去掉压力自适应掉 3.1–5.8 分，去掉 glimpse 掉 2.3–4.9 分。
3. 上下文增长：GAIA Level 3 上 ReAct 第 39 步撞到 128K 上限，PACE 第 39 步只用 28.5K；第 200 步 45.1K，是第 20 步 27.1K 的 1.7 倍。
4. 超长压力测试（Gemini 2.5 Pro，把 GAIA Level 2+3 拼成一个连续会话，256K 预算，只测不爆窗的持续步数）：PACE 走了 4,897 步（把自适应速率 λ 调到 1.0），Folding 954 步，ReAct 74 步。

③ 通俗理解

像整理一场不断延长的会议纪要：不是把整本丢给老板，也不是每页只写一句摘要，而是按当前议题给每段历史打相关度——最相关的贴原文，其次贴详细摘要，再次一句话，最低只留页码；越接近时间上限整体压得越狠；最近两段永远原文，老板追问细节还能把任意一段原文调出来。

④ 最值得关注的点

此前上下文管理要么是固定截断/摘要，要么像 AgentFold 那样把折叠能力训练进模型；PACE 给出第三条路：把上下文管理做成与策略解耦的推理时模块，用“下一步相关性”做软检索，再叠加多粒度表示和预算压力。消融里多粒度和低温 softmax 最关键，说明收益不只是“检索相似历史”，而是“按需选择细节层级”。它对开源和闭源模型都即插即用，适合先作为长程 Agent 的强基线。局限也清楚：相关性目前只是 BGE-M3 语义相似度，Tmax 取各 benchmark 验证集任务长度的 95 分位；后续可以学任务自适应的打分/压缩器，或和 RL 训练的记忆工具结合。

⑤ 一句话读懂创新点

过去上下文管理靠全量保留或固定摘要/微调折叠；PACE 不改模型，用下一步相关性打分动态决定每段历史用原文、详摘、简摘还是占位符，并随预算压力自动加压，在 4 个模型 6 个 benchmark 上稳定超过 Folding/Summary/ReAct。
