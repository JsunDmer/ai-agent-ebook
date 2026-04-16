# 附录D: 论文阅读清单

> 本附录按章节整理了推荐阅读的论文，分为必读、选读和最佳实践文档

## D.1 基础认知篇 (第1-2章)

### 必读论文

| 论文 | 链接 | 说明 |
|------|------|------|
| Attention Is All You Need | [arXiv:1706.03762](https://arxiv.org/abs/1706.03762) | Transformer原论文 |
| Language Models are Few-Shot Learners | [arXiv:2005.14165](https://arxiv.org/abs/2005.14165) | GPT-3论文 |
| Training language models to follow instructions with human feedback | [arXiv:2203.02155](https://arxiv.org/abs/2203.02155) | RLHF论文 |

### 选读论文

| 论文 | 链接 | 说明 |
|------|------|------|
| Emergent Abilities of Large Language Models | [arXiv:2206.07682](https://arxiv.org/abs/2206.07682) | 涌现能力研究 |
| A Survey on Large Language Model based Human-Computer Communication | [arXiv:2302.11382](https://arxiv.org/abs/2302.11382) | LLM人机交互综述 |
| A Survey of Transformer Language Models | [arXiv:2401.00801](https://arxiv.org/abs/2401.00801) | Transformer综述 |

## D.2 核心原理篇 (第3-7章)

### 必读论文

| 论文 | 链接 | 说明 |
|------|------|------|
| ReAct: Synergizing Reasoning and Acting in Language Models | [arXiv:2210.03629](https://arxiv.org/abs/2210.03629) | ReAct架构 |
| Tree of Thoughts: Deliberate Problem Solving | [arXiv:2305.08291](https://arxiv.org/abs/2305.08291) | ToT架构 |
| Retrieval-Augmented Generation for LLMs | [arXiv:2205.00445](https://arxiv.org/abs/2205.00445) | RAG原论文 |

### 选读论文

| 论文 | 链接 | 说明 |
|------|------|------|
| Reflexion: Language Agents with Verbal Reinforcement Learning | [arXiv:2303.11366](https://arxiv.org/abs/2303.11366) | 反思机制 |
| Self-Refine: Iterative Refinement with Self-Feedback | [arXiv:2305.14167](https://arxiv.org/abs/2305.14167) | 自我改进 |
| Chain-of-Thought Prompting Elicits Reasoning | [arXiv:2201.11903](https://arxiv.org/abs/2201.11903) | CoT提示 |
| DSPy: Compiling Language Models | [arXiv:2310.03714](https://arxiv.org/abs/2310.03714) | Prompt优化 |

### 高级RAG

| 论文 | 链接 | 说明 |
|------|------|------|
| Self-RAG: Learning to Retrieve, Generate, and Critique | [arXiv:2401.15854](https://arxiv.org/abs/2401.15854) | Self-RAG |
| Corrective RAG | [GitHub](https://github.com/MiniMaxAI/CorrectiveRAG) | CRAG实现 |
| Advanced RAG Techniques | [arXiv:2401.05856](https://arxiv.org/abs/2401.05856) | 高级RAG综述 |

## D.3 进阶能力篇 (第8-12章)

### 必读论文

| 论文 | 链接 | 说明 |
|------|------|------|
| LoRA: Low-Rank Adaptation of Large Language Models | [arXiv:2106.09685](https://arxiv.org/abs/2106.09685) | LoRA原论文 |
| QLoRA: Efficient Finetuning | [arXiv:2305.14314](https://arxiv.org/abs/2305.14314) | QLoRA |

### 选读论文

| 论文 | 链接 | 说明 |
|------|------|------|
| LLaDA: Large Language Distillation with Diffusion | [论文](https://arxiv.org/abs/...) | 知识蒸馏 |
| Speculative Decoding | [arXiv:2302.01318](https://arxiv.org/abs/2302.01318) | 投机解码 |
| LLaVA: Large Language and Vision Assistant | [arXiv:2304.08485](https://arxiv.org/abs/2304.08485) | 多模态 |
| Voyager: An Open Agent | [arXiv:2305.16291](https://arxiv.org/abs/2305.16291) | 自主学习Agent |

### 微调实践

| 资源 | 链接 |
|------|------|
| LLaMA-Factory | [GitHub](https://github.com/hiyouga/LLaMA-Factory) |
| Unsloth | [GitHub](https://github.com/unslothai/unsloth) |
| axolotl | [GitHub](https://github.com/axolotl-ai/axolotl) |

## D.4 实战项目篇 (第13-15章)

### 推荐项目

| 项目 | 链接 | 说明 |
|------|------|------|
| LangChain ChatDB | [GitHub](https://github.com/langchain-ai/chatdb) | 数据分析 |
| ResearchGPT | [GitHub](https://github.com/yukaked/ResearchGPT) | 研究助手 |
| Vanna.ai | [vanna.ai](https://vanna.ai/) | NL2SQL |

## D.5 行业最佳实践

### 论文集

| 资源 | 链接 |
|------|------|
| LLM Survey Collection | [ Papers with Code](https://paperswithcode.com/area/llms) |
| Agent Survey | [arXiv:2309.07864](https://arxiv.org/abs/2309.07864) |
| RAG Survey | [arXiv:2402.19473](https://arxiv.org/abs/2402.19473) |

### 博客与教程

| 资源 | 链接 |
|------|------|
| OpenAI Blog | [blog.openai.com](https://blog.openai.com) |
| Anthropic Blog | [anthropic.com/blog](https://www.anthropic.com/blog) |
| Lilian Weng Blog | [lilianweng.github.io](https://lilianweng.github.io) |

## D.6 阅读建议

### 入门路径

1. **第一阶段**：阅读Transformer和GPT论文，理解基础
2. **第二阶段**：阅读ReAct、CoT、ToT，理解Agent架构
3. **第三阶段**：阅读RAG论文，理解知识增强

### 进阶路径

1. **微调**：LoRA → QLoRA → 实践框架
2. **多Agent**：CrewAI → AutoGen → LangGraph
3. **自我进化**：Voyager → Constitutional AI

### 实践建议

1. 先运行开源实现，理解原理
2. 在实际项目中应用，积累经验
3. 参与社区讨论，跟进最新进展
