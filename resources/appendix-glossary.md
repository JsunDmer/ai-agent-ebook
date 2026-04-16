# 附录B: 术语表

> 本术语表收集了全书中出现的专业术语，按字母排序

## B.1 A-C

| 英文术语 | 中文术语 | 章节 | 说明 |
|----------|----------|------|------|
| **Agent / AI Agent** | 智能体 | Ch1 | 能够感知、推理、决策和执行的智能系统 |
| **Alignment Tuning** | 对齐训练 | Ch2 | 使模型输出符合人类偏好的训练阶段 |
| **Attention Mechanism** | 注意力机制 | Ch2 | Transformer的核心组件，用于建模序列关系 |
| **AutoGen** | - | Ch11 | Microsoft开发的多Agent框架 |
| **AWQ** | 激活感知量化 | Ch9 | 一种量化方法 |
| **BERT** | - | Ch2 | Google的预训练语言模型 |

## B.2 D-F

| 英文术语 | 中文术语 | 章节 | 说明 |
|----------|----------|------|------|
| **DPO** | 直接偏好优化 | Ch2 | 一种对齐训练方法 |
| **Embedding** | 向量化 | Ch7 | 将文本转为向量表示 |
| **Emergent Abilities** | 涌现能力 | Ch2 | 大模型规模超过阈值后出现的新能力 |
| **Few-shot** | 少样本学习 | Ch4 | 提供少量示例帮助模型理解任务 |
| **Fine-tuning** | 微调 | Ch8 | 在预训练模型基础上进行定制训练 |
| **Function Calling** | 函数调用 | Ch6 | LLM调用外部函数的能力 |

## B.3 G-I

| 英文术语 | 中文术语 | 章节 | 说明 |
|----------|----------|------|------|
| **GPT** | 生成式预训练Transformer | Ch2 | OpenAI的语言模型系列 |
| **Gradient Descent** | 梯度下降 | Ch8 | 优化算法 |
| **Hallucination** | 幻觉 | Ch2 | 模型生成看似正确但实际错误的内容 |
| **Instruction Tuning** | 指令微调 | Ch2 | 让模型理解指令的训练阶段 |

## B.4 L-O

| 英文术语 | 中文术语 | 章节 | 说明 |
|----------|----------|------|------|
| **LangChain** | - | Ch3 | 流行的LLM应用开发框架 |
| **LLM** | 大语言模型 | Ch1 | 大规模语言模型 |
| **LoRA** | 低秩适配 | Ch8 | 高效微调技术 |
| **MCP** | 模型上下文协议 | Ch6 | Anthropic推出的Agent工具连接协议 |

## B.5 P-R

| 英文术语 | 中文术语 | 章节 | 说明 |
|----------|----------|------|------|
| **PEFT** | 参数高效微调 | Ch8 | 只需微调少量参数的技术 |
| **Prompt Engineering** | 提示工程 | Ch4 | 设计有效Prompt的技术 |
| **QLoRA** | 量化LoRA | Ch8 | LoRA结合量化的技术 |
| **RAG** | 检索增强生成 | Ch7 | 将检索与生成结合的技术 |

## B.6 S-Z

| 英文术语 | 中文术语 | 章节 | 说明 |
|----------|----------|------|------|
| **Self-Attention** | 自注意力 | Ch2 | Transformer的核心机制 |
| **Self-Refine** | 自我改进 | Ch9 | 让模型自我评估改进输出 |
| **Speculative Decoding** | 投机解码 | Ch9 | 推理加速技术 |
| **Test-time Compute** | 推理时计算 | Ch9 | 在推理时分配更多计算资源 |
| **ToT (Tree of Thoughts)** | 思维树 | Ch3 | 探索多推理路径的架构 |
| **Transformer** | - | Ch2 | 当前LLM的核心架构 |
| **Vector Database** | 向量数据库 | Ch7 | 存储和检索向量数据的数据库 |
| **Zero-shot** | 零样本学习 | Ch4 | 不提供示例让模型执行任务 |

## B.7 框架与工具

| 名称 | 类型 | 说明 |
|------|------|------|
| **LangChain** | 框架 | LLM应用开发框架 |
| **LangGraph** | 框架 | 多Agent编排框架 |
| **CrewAI** | 框架 | 多Agent开发框架 |
| **AutoGen** | 框架 | Microsoft多Agent框架 |
| **LlamaIndex** | 框架 | RAG开发框架 |
| **Unsloth** | 工具 | 高效微调工具 |
| **LLaMA-Factory** | 工具 | 微调训练框架 |
| **vLLM** | 工具 | 高效推理引擎 |
| **Chroma** | 数据库 | 向量数据库 |
| **Pinecone** | 数据库 | 云端向量数据库 |

## B.8 评估基准

| 名称 | 全称 | 评估内容 |
|------|------|----------|
| **MMLU** | Massive Multitask Language Understanding | 多任务语言理解 |
| **Big-Bench** | - | 复杂推理 |
| **HumanEval** | - | 代码生成 |
| **MATH** | - | 数学推理 |
| **RAGAS** | RAG Assessment | RAG效果评估 |
