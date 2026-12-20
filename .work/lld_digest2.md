论文标题：On Group Relative Policy Optimization Collapse in Agent Search: The Lazy Likelihood-Displacement
中文：搜索智能体中组相对策略优化的崩溃：懒惰似然位移
论文链接：https://proceedings.mlr.press/v306/deng26k.html（PDF: https://raw.githubusercontent.com/mlresearch/v306/main/assets/deng26k/deng26k.pdf；代码: https://github.com/vengdeng/LLDS-On-Group-Relative-Policy-Optimization-Collapse-in-Search-R1）
作者：Wenlong Deng, Yushu Li, Boying Gong, Yi Ren, Christos Thrampoulidis, Xiaoxiao Li
研究机构：不列颠哥伦比亚大学（UBC）、Vector Institute、Meta AI、牛津大学
发表状态：ICML 2026 主会 Full Paper（CCF-A），已正式发表，PMLR 306 论文集已公开（pp. 24058–24082）

核心问题

工具集成强化学习（如 Search-R1）让 LLM 多轮调用搜索引擎，只按最终答案对错给奖励，再用 GRPO 按组内相对回报更新。这个配方在搜索问答里常训到一半突然崩溃：奖励下跌、梯度范数飙升、熵爆炸，模型甚至退化到不调用工具或输出无意义 token。已有解释多归因于训练-推理不一致或错误样本概率低，却没讲清为什么崩溃前总先出现“奖励还在涨、正确轨迹的似然却在下滑”的时期，也没说明工具反馈的作用。作者要回答的是：GRPO 在工具集成搜索中为什么会逐步崩溃，能否只用最终结果奖励就在崩溃前把它稳住？

① 核心方法

作者把这一失败模式称为“懒惰似然位移”（LLD）：训练中正确轨迹的似然会停滞甚至持续下降，错误轨迹的似然也在下降。因为错误轨迹的前缀常与正确轨迹高度重合，低置信错误轨迹会产生更大的负向梯度，把共享前缀一起拉低。LLD 分三段演化：早期似然停滞、随后缓慢下降、最后加速下降并伴随梯度爆炸与熵爆炸，形成“似然下降→低置信→梯度放大→更剧烈似然下降”的循环。工具集成场景有两个放大器：一是正确与错误轨迹在第一步搜索上高度相似（后期约 60% 的错误轨迹也能检到相同文档）；二是工具返回的文档是分布外文本，模型在反馈后给后续动作的概率系统性偏低，使这些低似然错误动作的预测误差权重更大、负向梯度更强。

LLDS 是即插即用的似然保持正则项。它只对组内优势非负（A≥0）的响应动作生效：逐 token 比较更新前后的对数似然，只有某个动作总似然确实下降时，才惩罚该动作中导致下降的 token（对 max(0, Δ) 求和），动作整体没下降就不惩罚。这样只纠正“本该更自信却更不自信”的部分，而非对整条回答加统一 KL。对容易退化成单轮搜索的模型，LLDS-MA 调低最终答案 token 的正则权重，让模型别急着收尾，把概率留给搜索和中间推理。目标为 GRPO 目标加 λ 倍 LLDS（默认 λ=0.2，7B-Instruct 用 0.3），不需要额外奖励模型或过程标注。训练用 Qwen2.5-3B/7B Base/Instruct，在 NQ+HotpotQA 上以 Wikipedia 2018、E5、每次 3 篇文档、最多 3 轮工具调用进行。

② 主要结果

1. 7 个搜索问答基准（NQ、TriviaQA、PopQA、HotpotQA、2WikiMultiHopQA、MuSiQue、Bamboogle，EM）上，四个 Qwen2.5 设置平均分均提升：3B-Base 0.312→0.360（LLDS）/0.440（LLDS-MA）；3B-Instruct 0.336→0.441；7B-Base 0.350→0.480；7B-Instruct 0.396→0.483。作者报告后三者相对提升 31.3%/37.1%/22.0%。
2. 多跳提升最大：7B-Base 上 HotpotQA 0.326→0.486，2Wiki 0.297→0.469，MuSiQue 0.125→0.232，Bamboogle 0.360→0.508。
3. 不靠密集奖励也超过强基线：Tree-GRPO 在 3B/7B 上平均 EM 0.424/0.439，LLDS 在 3B-Instruct/7B-Instruct 上 0.441/0.483；LLDS 直接加到 GSPO 上，3B-Instruct 从 0.331 到 0.451（+36.3%）。
4. 稳定性：四个 Qwen2.5 设置中的 vanilla GRPO 都在 300 步内崩溃，3B-Instruct 上 λ=0.2 的 LLDS 至少稳定到 500 步；LLDS-MA 还把 3B-Base 每题合法搜索次数从 1.0 提到 2.0 以上。附录里 Llama3.2-3B-Base 的平均 EM 从 0.212 到 0.427。

③ 通俗理解

像小组对答案：一个组员写对了正确解法的前半段，却因查到的资料不熟写错后半段；GRPO 按整组表现给分，错误解法因“出乎意料”获得更大梯度权重，把大家共用的正确前半段一起拉低，下次更没信心，越改越糟。LLDS 不重写整份答案，只检查每个动作的总置信度是否下降；若下降，就只把导致下降的 token 往回拉一点。LLDS-MA 则少纠正最后答案的几个 token，让模型别急着收尾，多检索几步。

④ 最值得关注的点

此前解决搜索 Agent 训练不稳，主流是加步骤级奖励或额外监督（StepSearch、CriticSearch、Tree-GRPO），代价是过程标注、外部裁判或树状 rollout；本文把问题前移到优化动力学：崩溃前正确轨迹的似然已在下降，这本身可作为早期诊断信号，且只用最终结果奖励加选择性正则就能稳住训练，平均表现超过这些密集奖励方法。方法上的新意是“选择性”：不是对所有响应加统一 KL，而是只在动作总似然下降时惩罚其中拉低似然的 token；答案 token 少管一点还能解锁多轮搜索，说明正则加在哪里会改变探索行为。后续可问：代码执行、数据库、MCP 等工具和更长程任务中 LLD 是否同样主导崩溃；能否用在线似然监测做早停或回滚；选择性正则能否推广到其他 group-based RL 目标。实验目前集中在固定检索器（Wikipedia 2018 + E5）、最多 3 轮训练工具调用和 3B–7B 模型，跨工具与更长程的迁移尚未覆盖。

⑤ 一句话读懂创新点

过去用 GRPO 训搜索 Agent 只看最终对错，训练常中途崩溃，通常靠步骤级奖励或树状 rollout 来补。本文发现崩溃前正确轨迹的似然已在持续下降（LLD），并只对“整体似然下降的动作”中拉低似然的 token 做选择性正则，不加密集监督就把 7 个问答基准的平均 EM 拉高（7B-Base 0.350→0.480），还超过 Tree-GRPO。
