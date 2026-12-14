论文标题：SOAR: Supervision from Observation for Agentic Reinforcement Learning
中文：SOAR：用环境观测为 Agent 强化学习提供监督
论文链接：https://aclanthology.org/2026.acl-long.1624/（PDF: https://aclanthology.org/2026.acl-long.1624.pdf；代码: https://github.com/Mimasss2/SOAR）
作者：Meng Li, Lei Li, Xiting Wang, Yi Yuan, Zheng Wei, et al.
研究机构：中国人民大学高瓴人工智能学院、腾讯平台与内容事业群
发表状态：ACL 2026 主会 Long Paper（Full Paper，CCF-A），已正式发表，ACL Anthology 论文集已公开（pp. 35175–35197）

核心问题

Agent 做多轮工具调用时，主流做法是结果驱动的强化学习（outcome-driven RL）：GRPO 只按最终结果给整条轨迹算一个优势（advantage），再广播给模型生成的思考/动作 token；环境返回的 observation（环境观测）在损失里置零。模型因此只在学“哪个动作最后能赢”，没有动力去建模“这个动作会让环境返回什么”。作者测到，HotpotQA、Bamboogle 这类搜索任务里 observation 占轨迹 token 的一半以上；训练中动作熵下降、observation 熵上升——策略对自己的动作越来越确定，对动作后果的预测却没跟上。作者认为这正是 Agent 只会“碰对动作”、不理解环境响应的原因。已有的补法（过程奖励模型 PRM、轮级奖励重分配、额外奖励模型）都要额外的标注、模型或规则；能不能不加这些，直接把环境反馈也变成监督？

① 核心方法

SOAR 保留 GRPO 主体，只改优势（advantage）的分配。模型生成的思考/动作 token 仍用结果优势（outcome advantage）；每段 observation token 则额外获得一个正优势：先算前面那个动作的 token 平均熵 E(a)，对同一轨迹内各轮动作的熵做标准化得到 ΔE，再取权重 σ(−ΔE)——动作相对越自信，随后那段环境反馈的权重越大；权重乘 λ=0.2 后加到该段每个 observation token 上。权重过 stop-gradient（停止梯度）；损失归一化从只数策略 token 改成数整条轨迹所有 token。这样目标里除了结果项，还多了一项“在自信动作之后把环境返回的 observation 预测得更准”，可以看作让策略顺带学一个同策略（on-policy）的动作条件世界模型；不引入新参数、新前向或额外网络，熵直接由已有 log-prob 算出。消融验证了必要性：去掉 observation 项、把熵权重换成均匀、或用绝对熵替代相对熵，都会掉点。

② 主要结果

1. 数学与知识推理（Qwen2.5-3B/7B-Instruct，5 个数学基准、4 个多跳 QA 基准和 GAIA）：SOAR 把 GRPO 的平均分从 51.6/57.7 提到 55.2/61.1；7B 的 AIME25 从 23.0 到 33.3，MATH500 从 79.4 到 84.2。3B 的数学均值 51.7→56.4，知识推理均值 51.4→54.0。
2. 深度搜索（Qwen3-8B/14B，GAIA、WebWalkerQA、SealQA、FRAMES）：平均分从 37.4/37.9 提到 41.2/44.3，相对 +10.2%/+16.9%；14B 的 FRAMES 46.6→61.6，WebWalkerQA 45.5→48.5。GAIA Lv.3（仅 12 题）从 16.7 掉到 8.3，作者归因于小样本中的单题差异，整体仍提升。
3. 消融（Qwen2.5-3B，数学+知识均值）：完整 55.2；去掉 observation 优势项降到 52.0；把熵权重换成均匀 52.9；用绝对熵替代相对熵 53.5。
4. 换用 ARPO 或 Reinforce++ 也有增益（51.5→52.3、50.2→52.9）；测试时多采样（pass@k）也始终高于 GRPO。

③ 通俗理解

像练车时只按“最后有没有到终点”打分：学员会记住哪条路能到，却不会从方向盘的反馈里学“这一把打过去车会怎么偏”，于是上了高速还在乱打方向、频繁修正。SOAR 的做法是，每当学员比较笃定地做完一个动作，就让他把随后车身的真实反应也认真记下来、纳入练习——不是多给奖励，而是让“动作—后果”本身成为学习材料。练久了，他在打方向之前就能更准地预判车会怎么走，也就少做无效操作。

④ 最值得关注的点

已有 agentic RL 的密集监督基本来自结果重分配、PRM 或额外奖励模型；搜索任务里 observation 即使占了一半以上 token，也因不是策略采样而被排除在损失外。SOAR 真正新增的是：不引入新模型或新前向，直接用动作熵判断哪段环境反馈值得学，把 observation 的似然放进同一个 GRPO 目标，相当于让策略在学动作的同时，顺带学一个以动作为条件的同策略世界模型。它把环境反馈从“条件”变成了“监督”，这和 PRM 是不同的一条路，也和前面的诊断对上：训练后 observation 的似然上升、工具调用错误下降。边界在于：熵低只说明策略自信，不等于动作正确，自信但错误的动作，它后面的 observation 同样会被加强；λ=0.2 是固定超参，目前只验证了文本 observation 和不超过 14B 的模型。后续可以把置信度门控变成可学习、和正确性耦合的信号，把 observation 监督扩展到多智能体（其他 agent 的消息就是 observation）、GUI/具身视觉观测，以及更大模型。

⑤ 一句话读懂创新点

过去 agentic RL 把环境返回的 observation 当上下文、在优势里置零，只学“哪个动作能赢”；SOAR 把 observation token 也纳入优化，用前一个动作的相对负熵给正优势，让模型在自信动作之后学会预测环境反馈，以几乎零额外开销把“动作—后果”变成密集监督。
