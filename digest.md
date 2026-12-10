论文标题：Intrinsic Credit Assignment for Long Horizon Interaction
中文：长程交互中的内在信用分配
论文链接：https://proceedings.mlr.press/v306/auzina26a.html （PDF: https://raw.githubusercontent.com/mlresearch/v306/main/assets/auzina26a/auzina26a.pdf；代码: https://github.com/bethgelab/delta-belief-rl）
作者：Ilze Amanda Auzina, Joschka Strüber, Sergio Hernández-Gutiérrez, Shashwat Goel, Ameya Prabhu, Matthias Bethge
研究机构：图宾根 AI 中心（Tübingen AI Center）、图宾根大学、马克斯·普朗克智能系统研究所、ELLIS Institute Tübingen
发表状态：ICML 2026 主会 Full Paper（CCF-A），已正式发表，PMLR 306:4328–4384 已公开

核心问题

多轮信息检索 agent 通常只看最终对错：一条轨迹一个 outcome reward，GRPO 再把它广播到所有 token。失败的轨迹里可能包含真正缩小搜索范围的好问题，成功的轨迹里也可能塞满无效追问；只按最终结果分信用，既浪费失败样本，也学不到“哪一句追问起了作用”。要拿到步级信号，常见办法是训练 critic（价值模型）或 PRM（过程奖励模型），但这要步级标注、额外模型和算力。作者想解决的是：能不能不引入 critic，直接用模型自己对正确答案的信念变化，作为每一轮动作的密集奖励，让失败轨迹也能提供学习信号？

① 核心方法

作者用 20 Questions 做训练场：模型只能问 yes/no 问题，目标是猜出隐藏词。每轮问答后，在历史后面接一个探针问句“秘密是不是 <正确词>”，读取模型给出肯定回答的概率 b_t，把它当作模型对正确答案的信念；训练时知道答案，探针只在算奖励时用，不需要模型事先知道目标。相邻两轮的 log 概率相减得到 ΔBelief_t = log b_t − log b_{t−1}，只保留正值（ReLU），因此短暂的置信度下降不会被惩罚；它奖励的是“这一问让模型更相信正确答案”，而不是“这一问看起来合理”。

训练奖励由三部分组成：整条轨迹的最终对错、λ·max(ΔBelief_t, 0)、以及格式/重复/轮数的效率惩罚，λ=0.1。关键改动在 GRPO 的 advantage：标准 GRPO 一条轨迹只算一个优势，这里按轮在 G=16 条 rollout 间归一化，得到 turn-level advantage，再赋给该轮生成的所有 token。这样即使一组 rollout 全失败，只要各轮信念变化不同，仍有梯度。基座是 Qwen3-1.7B/4B，先用 Gemini 2.0 Flash 的 8,918 轮示范做 SFT，再用 LoRA 在 1,000 个概念的 20Qs 上做 RL；实现上单步多 10–15% 开销，但达到 GRPO 峰值快 28%。模型叫 CIA（Curious Information-seeking Agent）。

② 主要结果

1. 在 433 个概念的 20Qs 测试集上，CIA-1.7B 的 Mean@8 为 24.80%，高于 STARPO 的 16.54% 和 SFT 的 9.97%；CIA-4B 为 33.72%，高于 STARPO 的 24.36% 和 SFT 的 13.34%。Pass@8 也领先（4B：63.97% 对 59.12%）。同一测试集上 DeepSeek-V3.2 为 14.35%，低于 1.7B CIA。
2. 分布外（OOD）任务上，4B CIA 在 Murder Mystery 上的 pass@1 比 STARPO 高 28.5 个点，在 Guess My City 上高 12.6 个点；在 Customer Service 的 pass@1 上高 11.13 个点（1.7B 为 5.06 个点）。这些任务都没在训练中出现，说明学到的是“怎么问”而不是背词表。
3. 训练只到 20 轮，推理预算加到 50 轮时，4B CIA 的成功率从约 35% 升到约 60%（约 +26 个点，Fig. 8 标注），STARPO 从约 24% 升到约 38%（约 +13 个点）。CIA 的增益约为 STARPO 的两倍，说明它学到的是能继续利用新证据的追问策略。
4. 鲁棒性：4B CIA 训练时用 Qwen3-14B 当用户模拟器，换成 Qwen3-235B-A22B-Instruct 作答仍有 31.18%（SFT 基线 17.49%），换成 DeepSeek-V3.2 为 37.64%（基线 16.48%）。提升不是靠贴合某个模拟器。

③ 通俗理解

把模型想成侦探，训练时知道真凶。每问完一条线索，就在心里问一句“真凶是 X 的可能性变了吗？”——涨得越多，这条线索越有用。即使最后抓错人，前面问对的问题也能拿到奖励；模型于是学会挑那些真正能缩小嫌疑范围的问题，而不是碰运气。

④ 最值得关注的点

已有 agent RL 多把最终对错广播到整条轨迹；过程奖励模型能给出步级信号，但要额外模型和步级标注。本文把步级奖励换成模型自己的信念变化：不训练 critic/PRM，只用探针前向；再把 GRPO 的归一化从轨迹级下移到 turn 级。价值在于让失败轨迹里“问对了但最后没猜中”的步骤也能被强化，这正是多轮信用分配最浪费的数据。它还把训练信号和 test-time scaling 连起来：训练只到 20 轮，推理给到 50 轮仍能继续涨。边界在于奖励计算时需要可验证目标；信念探针的校准程度决定信号质量，论文里 1.7B 的信念动态与基线几乎无差别。后续可迁移到工具调用/搜索、代码调试这类有多轮验证信号的任务，也可以把“每个 agent 的信念更新”拿来做多智能体信用分配。

⑤ 一句话读懂创新点

过去多轮 agent 的 RL 只用最后对错给整条轨迹打分，失败轨迹里的好步骤也被一起罚，步级信用要么靠额外 critic/PRM。本文在每轮后探测模型对已知正确答案的概率，把“这一轮让信念涨了多少”当作密集奖励，配合 turn-level GRPO，不训练 critic 也能从失败轨迹里学分。
