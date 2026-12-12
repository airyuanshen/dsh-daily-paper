论文标题：Latent Collaboration in Multi-Agent Systems
中文：多智能体系统中的隐空间协作
论文链接：https://proceedings.mlr.press/v306/zou26k.html（PDF: https://raw.githubusercontent.com/mlresearch/v306/main/assets/zou26k/zou26k.pdf；代码: https://github.com/Gen-Verse/LatentMAS）
作者：Jiaru Zou, Ruizhong Qiu, Gaotang Li, Xiyuan Yang, Katherine Tieu, et al.
研究机构：普林斯顿大学、斯坦福大学、伊利诺伊大学厄巴纳-香槟分校（UIUC）
发表状态：ICML 2026 主会 Full Paper（CCF-A），已正式发表，PMLR 306:168813–168847

核心问题

现有 LLM 多智能体系统几乎都用自然语言通信：每个 Agent 把内部推理解码成文本，下一个 Agent 再把文本重新编码进上下文。可读、可插拔，但复杂任务的一条轨迹动辄上万 token，解码和重编码都是额外开销；离散 token 又只是连续内部表示的有损投影。既然单模型已经能在隐空间连续推理，能不能把这种隐思考直接变成 Agent 间的通信语言——不写文本、只传内部状态，而且完全不训练？

① 核心方法

LatentMAS 分两步。第一，每个 Agent 做隐思考（latent thought）生成：把最后一层隐藏状态作为下一步的输入向量，自回归生成 m 个 latent thought，绕过逐 token 解码；由于输出和输入 embedding 分布不一致，作者用一个线性对齐矩阵 W_a ≈ W_out^† W_in 把它映射回输入空间，只算一次、不训练。第二，跨 Agent 传隐空间工作记忆：一个 Agent 生成完后，把它全部 L 层的 KV 缓存（推理时保存的键值对，含输入上下文和刚生成的隐思考）取出来，按层拼到下一个 Agent 的缓存前面，后者就在前者的完整内部状态上继续生成；只有最后一个 Agent 解码文本答案。顺序式（Planner→Critic→Refiner→Solver）和层级式（领域 Agent + Summarizer）都按这个流程跑；不同角色由不同 prompt 指定，但共用同一骨干，Agent 之间只通过 KV 缓存交互。作者还从表达力和复杂度上给了分析：要无损表示同样多的隐思考，文本至少需要 Ω(d_h m/log|V|) 个 token；相同模型、相同输入下，KV 传递与显式输入等价。

② 主要结果

1. 9 个 benchmark（数学、科学、代码、常识）、5 个 backbone（Qwen3-4B/8B/14B、Llama-3.2-3B、Llama-3.1-8B）、顺序和层级两种 MAS。对单模型的平均相对提升是 14.6%/13.3%，对同架构文本 MAS 只有 2.8%/4.6%——摘要里的 14.6% 是对单模型的平均提升，不是对文本 MAS 的。
2. Qwen3-14B 顺序式：HumanEval+ 86.5 对 81.1，MBPP+ 75.7 对 72.8；AIME24 66.7 对 63.3，AIME25 63.3 对 60.0；GPQA-Diamond 52.0 对 51.5。代码和竞赛数学提升最明显，但不是全面占优：GSM8K 4B 88.2 对 89.8，ARC-C 8B/14B 94.4/95.6 对 94.6/95.9。
3. 效率是更稳的收益：输出 token 比文本 MAS 少 70.8%（顺序）/83.7%（层级），端到端快 4.0x/4.3x；论文报告的整体 token 降幅 59.4%–87.9%。

③ 通俗理解

像两位厨师接力：文本 MAS 是第一位把每步想法写成菜谱，第二位读完再重新理解；LatentMAS 是把第一位灶台上的半成品、火候和手感（KV 缓存）直接端给第二位，后者接着做，最后装盘才写成文字。省掉写菜谱、读菜谱，也少了转述丢失的信息。

④ 最值得关注的点

已有工作要么在单模型内部做隐式推理（COCONUT、CODI），要么只共享预填充阶段的 KV 缓存；这篇把隐思考生成和跨 Agent 隐状态传递合进一个端到端框架。它推进的不是某个 benchmark 的分数，而是通信介质：从“生成并重编码文本”变成“按层搬运 KV”，token 降七到八成、端到端快约 4 倍。后续可以往异构 Agent 的层对齐/适配器、用后训练学协作协议、隐空间解释与调试三个方向走。边界也清楚：所有 Agent 目前共用同一骨干，异构 Agent 需要额外的层对齐或适配器，精度增益也对任务敏感；短期它更像“同等精度下大幅降本”的通信层，而不是普遍涨点的万能方法。

⑤ 一句话读懂创新点

过去多智能体靠文本传话，贵且有损；LatentMAS 让每个 Agent 在隐空间连续推理，并把前一个 Agent 的 KV 缓存按层拼进下一个 Agent 的缓存，整条链不落文本、只在最后解码——不训练就把通信开销降了七到八成，精度与文本 MAS 基本持平或略好。
