# 第一部分小结

## 核心概念回顾

### 第1章：走进AI Agent的世界

| 概念 | 关键点 |
|------|--------|
| **AI Agent定义** | 具有感知、推理、决策、执行能力的智能系统 |
| **四大特征** | 自主性、反应性、主动性、社会能力 |
| **vs 传统AI** | 目标驱动 vs 规则驱动，多轮交互 vs 单次响应 |
| **发展历程** | 符号主义 → 强化学习 → LLM驱动 |
| **应用领域** | 个人助理、编程辅助、内容创作、数据分析、客服、研究助手 |

### 第2章：大模型基础

| 概念 | 关键点 |
|------|--------|
| **Transformer** | 自注意力机制为核心，编码器-解码器架构 |
| **训练范式** | 预训练 → 指令微调 → 对齐训练 |
| **涌现能力** | 规模超过阈值后出现的新能力 |
| **思维链** | 通过中间推理步骤提升复杂问题回答质量 |
| **上下文窗口** | 模型一次处理的token数量 |
| **模型选择** | 闭源 vs 开源，按场景需求选型 |

## 关键术语表

| 英文 | 中文 |
|------|------|
| AI Agent / Agent | 智能体 |
| Transformer | Transformer架构 |
| Large Language Model (LLM) | 大语言模型 |
| Self-Attention | 自注意力机制 |
| Multi-Head Attention | 多头注意力 |
| Pre-training | 预训练 |
| Instruction Tuning | 指令微调 |
| RLHF | 人类反馈强化学习 |
| Chain of Thought (CoT) | 思维链 |
| Emergent Abilities | 涌现能力 |
| Hallucination | 幻觉 |
| Context Window | 上下文窗口 |
| Retrieval-Augmented Generation (RAG) | 检索增强生成 |

## 推荐阅读清单

### 入门必读

1. [What is an AI Agent? - AWS](https://aws.amazon.com/what-is/ai-agents/)
2. [Attention Is All You Need](https://arxiv.org/abs/1706.03762)

### 进阶推荐

3. [ReAct: Synergizing Reasoning and Acting](https://arxiv.org/abs/2210.03629)
4. [Training language models with human feedback](https://arxiv.org/abs/2203.02155)
5. [A Survey on Language Model Agent](https://arxiv.org/abs/2302.11382)

## 实践项目建议

完成本部分学习后，建议尝试：

1. **基础实践**：调用LLM API，实现简单的问答助手
2. **进阶实践**：使用LangChain构建对话链，管理上下文
3. **挑战任务**：构建能够调用搜索工具的简单Agent

---

**下一步**：进入第二部分，学习Agent核心原理（第3-7章）
