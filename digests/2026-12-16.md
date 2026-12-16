论文标题：Why Does RL Generalize Better Than SFT? A Data-Centric Perspective on VLM Post-Training
中文：为什么 RL 比 SFT 泛化更好？——从数据视角看 VLM 后训练
论文链接：https://openaccess.thecvf.com/content/CVPR2026/html/Lu_Why_Does_RL_Generalize_Better_Than_SFT_A_Data-Centric_Perspective_CVPR_2026_paper.html（PDF: https://openaccess.thecvf.com/content/CVPR2026/papers/Lu_Why_Does_RL_Generalize_Better_Than_SFT_A_Data-Centric_Perspective_CVPR_2026_paper.pdf；arXiv: https://arxiv.org/abs/2602.10815；代码: https://github.com/byyx666/DC-SFT）
作者：Aojun Lu, Tao Feng, Hangjie Yuan, Wei Li, Yanan Sun
研究机构：四川大学、清华大学、浙江大学
发表状态：CVPR 2026 主会 Full Paper（CCF-A），已正式发表，CVF Open Access 论文集已公开（正式版见 IEEE Xplore）

核心问题

视觉语言模型（VLM）后训练中，强化学习（RL，如组相对策略优化 GRPO）通常比监督微调（SFT）有更好的分布外（OOD）泛化，常见解释是 RL 靠探索和奖励信号学到了更一般的东西。但作者注意到，GRPO 的组内优势计算本身就会筛数据：每个 prompt 采样一组回答，若全对或全错，组内奖励方差为零，这条样本几乎不产生梯度，真正被更新的只有“有对有错”的中等难度样本；SFT 却对所有样本一视同仁。那么，RL 的 OOD 优势有多少来自这种隐式的难度筛选——如果直接把难样本从 SFT 数据里删掉，能否复现甚至超过 RL 的泛化？

① 核心方法

作者用初始化模型对每条训练样本采样 8 个回答，按对错分成 easy（全对）、medium（有对有错）、hard（全错），在 ImageNet 分类（100 类、每类 100 张）和 RefCOCO 指代表达定位（1 万条）上分别用三个子集做等量 SFT，再测分布内（ID）与 OOD（ImageNet-R/A、Ref-L4/Lisa）。结果 hard 子集让 ID 升而 OOD 大跌，medium 子集则兼顾两者。据此提出难度筛选的 SFT（DC-SFT）：训练前先过滤样本，SFT-M 只用 medium，SFT-EM 用 easy+medium（即删掉 hard），其余流程与标准 SFT 完全一致，不引入新网络、奖励模型或 RL 循环，代价只是预先做 8 次采样来估计难度。作者进一步发现，hard 样本的梯度范数显著大于 easy/medium，少量 hard 样本即可主导更新。

② 主要结果

1. 只训 hard 子集（Qwen2.5-VL-7B）时，相对初始化基线，ImageNet 从 78.26 升到 85.34（+7.08），但 ImageNet-R 从 57.32 跌到 43.25（−14.07），ImageNet-A 从 41.13 跌到 34.93（−6.20）；只训 medium 子集时 ImageNet 85.52（+7.26），ImageNet-R 58.67、ImageNet-A 42.49，均略高于基线。
2. 相对标准 SFT，DC-SFT 的 SFT-EM 在 Qwen2.5-VL-3B 上把四项 OOD 平均分从 56.50 提到 59.44，高于 GRPO 的 58.31；在 7B 上 SFT-M 的 OOD 平均为 60.41，高于 GRPO 的 59.48，SFT-EM 的 ImageNet-R/ImageNet-A 进一步达到 55.90/44.57（SFT 为 49.58/39.14，GRPO 为 51.38/43.65）。
3. 成本与稳定性（Qwen2.5-VL-7B）：DC-SFT 在 ImageNet 和 RefCOCO 上分别比 GRPO 快 4.9× 和 3.2×；GRPO 训练中途在 ImageNet-R、Ref-L4 上出现明显掉点，DC-SFT 更稳。标准 SFT 里 hard 样本只占 13.5%，但只要往 SFT-EM 中混入 5% 的 hard 样本，ImageNet-R 就掉 3.74、ImageNet-A 掉 2.51（相对 SFT-EM）。
4. 多模态推理（MMK12/MMMU/WeMath/MathVerse/MathVista/MathVision，Qwen2.5-VL-7B）：SFT-M 平均 55.32，高于标准 SFT 的 53.88 和 GRPO 的 53.12；MiniCPM-V-4 上 SFT-EM 的 ImageNet-R 60.91，高于 SFT 的 48.56 和 GRPO 的 56.70。

③ 通俗理解

像老师带学生刷题：RL 像只讲“有时对、有时错”的题，全对或全错的题产生不了梯度，老师也就不花时间；SFT 却把整本题库平均刷一遍，其中一小撮“怎么做都错”的难题反而梯度最大，把模型带偏。DC-SFT 先把这类题挑出去，再正常刷剩下的题；结果多数 OOD 指标反而比上 RL 补习班好，训练时间还省了 3–5 倍。

④ 最值得关注的点

此前“SFT 记数据、RL 学泛化”的对比多从优化目标解释；本文把问题拉回数据分布：RL 的优势可以复现为一个很简单的数据筛选操作，且 hard 样本虽只占 13.5%，却因梯度大而主导 SFT。这给了一个便宜的强基线——在加 RL 之前先看难度分布；也提醒我们，GRPO 式“全对/全错组零优势”的隐式过滤本身就在改变训练分布。代价是完全丢掉 hard 会牺牲一点 ID 性能（7B ImageNet 91.44 vs SFT 93.70）；边界是实验集中在 ≤7B 的 Qwen2.5-VL/MiniCPM-V-4、以参数高效微调（LoRA）为主，且 RL 对照只有 GRPO。后续可以把难度估计做成在线、自适应的，或在 ID 与 OOD 之间做更细的取舍。

⑤ 一句话读懂创新点

过去把 RL 的 OOD 优势归因于探索和奖励目标；本文指出 GRPO 的组内优势会把全对/全错样本的梯度清零，真正被学的是中等难度样本，于是直接用“删掉 hard 样本的 SFT”就复现并超过了 RL 的泛化，且更快更稳。
