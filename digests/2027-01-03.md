论文标题：Just-In-Time Reinforcement Learning: Continual Learning in LLM Agents Without Gradient Updates
中文：即时强化学习：无需梯度更新的 LLM Agent 持续学习
论文链接：https://proceedings.mlr.press/v306/li26cv.html（PDF：https://raw.githubusercontent.com/mlresearch/v306/main/assets/li26cv/li26cv.pdf；代码：https://github.com/liushiliushi/JitRL）
作者：Yibo Li, Zijie Lin, Ailin Deng, et al.
研究机构：新加坡国立大学（National University of Singapore）
发表状态：ICML 2026 主会 Full Paper（CCF-A），已正式发表，论文集 PMLR 306 已公开（pp. 68204–68230）

核心问题

LLM Agent 部署后权重固定，无法像人一样在连续任务中积累经验、越做越熟。要让它在测试时学习，常见有两条路：一条是 WebRL、GRPO 这类强化学习，靠大量环境交互和梯度更新修改参数，但成本高、数据量少的在线场景不稳定，还容易灾难性遗忘；另一条是 Reflexion、AWM、EvoTest 这类测试时记忆方法，把历史轨迹、反思或工作流放回 prompt，确实能改变行为，但记忆只停留在上下文层面，没有显式的价值估计与信用分配。能不能不更新任何参数，只把测试时积累的经验变成一个类似 RL 的值函数，直接对候选动作做策略改进？

① 核心方法

JitRL 先把经验变成非参数记忆。每段轨迹结束后，由一个 LLM 评估器给每步动作打贡献分，再折现成回报 G_t，并把状态压缩成结构化文本，存成 (s, a, G) 三元组。推理时，对当前状态检索 top-k 相似记忆，用检索到的历史记录中回报的均值估计 V(s)，用其中执行过动作 a 的回报均值估计 Q(s,a)；没有历史证据的动作按探索率 λ 获得一个随检索邻域规模变小而递减的乐观奖励项。优势 Â=Q̂−V̂ 归一化后进入策略更新。

关键在更新方式：作者把测试时的策略改进写成 KL 约束下的期望优势最大化问题，其闭式解为 π*∝π_base·exp(βÂ)，落到 logits 上就是 z′=z+βÂ。也就是说，不进行反向传播、不修改权重，只用检索到的历史回报给候选动作加减分；候选集还会加入记忆中出现过的动作，能取得 logprob 的模型使用 token logprob，黑盒模型则输出 0–100 置信度再转成 logits。论文证明该 logit 更新是上述 KL 目标的最优解，并在假设下证明检索估计随记忆增多收敛到真实的 V/Q/A。

② 主要结果

1. WebArena 上（模型为 Gemini-2.5-Flash，每任务连续 5 次尝试），JitRL 平均成功率 46.98%、最终 51.35%，超过最强的免训练记忆基线 Memory 的 41.36%/43.00%，也高于 Static 的 35.63%/36.30%。
2. WebArena-Lite 留出集上，JitRL（模型为 Gemini-2.5-Flash，在线）最终 60.00%，对比 WebRL（模型为 Llama-3.1-70B）的 46.06% 和 SFT 的 23.00%；论文估算成本 $290 vs 约 $9,900。附录中同一基座 Llama-3.1-70B 的离线对照为 JitRL 40.88% vs WebRL 46.06%（成本 $200 vs $9,900）：前者是在线适应，后者用大规模离线语料训练，设定不同。
3. Jericho 的三个游戏，在相同基座 Qwen3-32B 下，JitRL 的 50 轮平均分分别为 20.8、42.1、2.3（Library/Zork1/Zork3），GRPO 为 13.6、16.2、1.1；附录补测显示，GRPO 要达到 Zork1 约 40 分的水平需要约 3,200 条轨迹。
4. 机制上，同一套检索记忆下直接改 logits 比把记忆拼进 prompt 更好（Admin 52.31 vs 49.46，Reddit 57.64 vs 53.02）；换 GPT-5-mini、DeepSeek-V3.2 后，在 Admin 和 Reddit 上按最终成功率比较，JitRL 在免训练基线中仍然最高，如 DeepSeek-V3.2 在 Reddit 上最终 61.24 vs Reflexion 56.59。

③ 通俗理解

像一位不重新进修的老医生：医学知识（基座权重）不动，每接一个新病人，先从病例库翻出最相似的旧病例，比较几种候选处置在旧病例里的平均疗效，再按疗效高低调高或调低这次处置的权重；他始终没有改变自己的医学知识，只是更善于利用自己的病例记录。KL 约束相当于限制他不要偏离原有诊疗习惯太远。

④ 最值得关注的点

过去测试时记忆把经验当上下文，RL 把经验变成梯度；JitRL 的改进是把记忆本身当成可检索的非参数价值函数，把策略改进写成闭式 logit 调整，因此保留了 RL 的信用分配与策略改进结构，又避开了参数更新。它也给了一个可检验的理论衔接：KL 约束下的最优策略就是原策略乘以 exp(βÂ)。有两个边界需要留意：基座模型只能在自己提出的候选动作上重新加权，无法发现从未生成过的动作；每一步的优势来自 LLM 评估器，评估器归因错误会直接污染更新。后续可以研究如何学习状态表示与检索、更可靠的步级评估，以及把“记忆即 critic”的思路用于长程工具使用和多智能体方向。

⑤ 一句话读懂创新点

过去测试时记忆只是把经验拼进 prompt，或者用 WebRL/GRPO 做昂贵的梯度更新；JitRL 把检索到的历史回报当成非参数价值函数，用 KL 约束下的闭式解直接调整 logits，零梯度完成测试时策略改进，并在在线 WebArena/Jericho 上超过免训练基线，在 Jericho 同基座 50 轮对照中优于 GRPO。
