# 附录C: 工具资源

> 本附录整理了书中提到的开源框架、模型、API服务和学习资源链接

## C.1 开源框架

### C.1.1 Agent开发框架

| 框架 | GitHub | 说明 | 适用场景 |
|------|--------|------|----------|
| **LangChain** | [langchain-ai/langchain](https://github.com/langchain-ai/langchain) | LLM应用开发框架 | 通用 |
| **LangGraph** | [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | 多Agent编排 | 复杂工作流 |
| **CrewAI** | [crewaiInc/crewai](https://github.com/crewaiInc/crewai) | 多Agent协作 | 多Agent系统 |
| **AutoGen** | [microsoft/autogen](https://github.com/microsoft/autogen) | 多Agent对话 | 多Agent系统 |
| **LlamaIndex** | [run-llama/llama_index](https://github.com/run-llama/llama_index) | RAG框架 | 知识库 |
| **AutoGPT** | [significant-gravitas/AutoGPT](https://github.com/significant-gravitas/AutoGPT) | 自主Agent | 实验项目 |

### C.1.2 微调工具

| 框架 | GitHub | 说明 |
|------|--------|------|
| **LLaMA-Factory** | [hiyouga/LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory) | 统一微调框架 |
| **Unsloth** | [unslothai/unsloth](https://github.com/unslothai/unsloth) | 高效微调 |
| **Axolotl** | [axolotl-ai/axolotl](https://github.com/axolotl-ai/axolotl) | 微调工具 |

### C.1.3 推理优化

| 框架 | GitHub | 说明 |
|------|--------|------|
| **vLLM** | [vllm-project/vllm](https://github.com/vllm-project/vllm) | 高效推理 |
| **Ollama** | [ollama/ollama](https://github.com/ollama/ollama) | 本地LLM |
| **Text Generation Inference** | [huggingface/text-generation-inference](https://github.com/huggingface/text-generation-inference) | HuggingFace推理 |

## C.2 模型资源

### C.2.1 开源模型

| 模型 | HuggingFace | 说明 |
|------|-------------|------|
| **LLaMA 3** | [meta-llama/Meta-Llama-3](https://huggingface.co/meta-llama/Meta-Llama-3-70B) | Meta开源 |
| **Qwen 2** | [Qwen/Qwen2](https://huggingface.co/Qwen/Qwen2-72B) | 阿里开源 |
| **DeepSeek** | [deepseek-ai/DeepSeek-LLM](https://huggingface.co/deepseek-ai/DeepSeek-LLM-67B) | 深度求索 |
| **LLaVA** | [liuhaotian/llava-v1.5](https://huggingface.co/liuhaotian/llava-v1.5-13b) | 多模态 |
| **Phi-3** | [microsoft/Phi-3](https://huggingface.co/microsoft/phi-3-mini-128k-instruct) | 微软小模型 |

### C.2.2 Embedding模型

| 模型 | HuggingFace | 维度 |
|------|-------------|------|
| **text-embedding-3-small** | OpenAI API | 1536 |
| **text-embedding-3-large** | OpenAI API | 3072 |
| **bge-small-zh-v1.5** | [BAAI/bge-small-zh-v1.5](https://huggingface.co/BAAI/bge-small-zh-v1.5) | 512 |
| **bge-base-zh-v1.5** | [BAAI/bge-base-zh-v1.5](https://huggingface.co/BAAI/bge-base-zh-v1.5) | 768 |
| **multilingual-e5** | [intfloat/multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 1024 |

## C.3 API服务

### C.3.1 LLM API

| 服务商 | API文档 | 说明 |
|--------|---------|------|
| **OpenAI** | [platform.openai.com](https://platform.openai.com/docs) | GPT-4, GPT-4 Turbo |
| **Anthropic** | [docs.anthropic.com](https://docs.anthropic.com) | Claude 3.5 |
| **Google Gemini** | [ai.google.dev](https://ai.google.dev/docs) | Gemini Pro/Ultra |
| **阿里通义千问** | [tongyi.aliyun.com](https://tongyi.aliyun.com) | Qwen系列 |
| **Moonshot** | [platform.moonshot.cn](https://platform.moonshot.cn) | Kimi |

### C.3.2 搜索API

| 服务 | API文档 | 说明 |
|------|---------|------|
| **Serper** | [serper.dev](https://serper.dev) | Google搜索 |
| **Tavily** | [tavily.com](https://tavily.com) | 语义搜索 |
| **Bing Search** | [microsoft.com/bing](https://www.microsoft.com/bing) | Bing搜索 |

### C.3.3 数据库

| 服务 | 类型 | 说明 |
|------|------|------|
| **Pinecone** | 向量数据库 | 云端 |
| **Weaviate** | 向量数据库 | 开源 |
| **Chroma** | 向量数据库 | 轻量级 |
| **Milvus** | 向量数据库 | 大规模 |
| **Neo4j** | 图数据库 | 知识图谱 |

## C.4 学习资源

### C.4.1 官方文档

| 资源 | 链接 |
|------|------|
| **LangChain Docs** | [python.langchain.com](https://python.langchain.com/docs) |
| **OpenAI Cookbook** | [github.com/openai/openai-cookbook](https://github.com/openai/openai-cookbook) |
| **HuggingFace Transformers** | [huggingface.co/transformers](https://huggingface.co/transformers) |
| **Anthropic Docs** | [docs.anthropic.com](https://docs.anthropic.com) |

### C.4.2 学习教程

| 资源 | 链接 |
|------|------|
| **Prompt Engineering Guide** | [promptingguide.ai](https://www.promptingguide.ai/) |
| **LLM University** | [learn.deeplearning.ai](https://learn.deeplearning.ai/) |
| **HuggingFace Course** | [huggingface.co/learn](https://huggingface.co/learn) |

### C.4.3 社区

| 社区 | 链接 |
|------|------|
| **HuggingFace** | [huggingface.co](https://huggingface.co) |
| **LangChain Discord** | [discord.gg/langchain](https://discord.gg/langchain) |
| **AI Agent社区** | [github.com/agents](https://github.com/topics/ai-agents) |

## C.5 推荐工具组合

### C.5.1 快速原型

```
LLM: OpenAI GPT-4
框架: LangChain
向量库: Chroma
搜索: Serper
前端: Streamlit
```

### C.5.2 生产级

```
LLM: Claude 3.5 / 自托管开源模型
框架: LangGraph / AutoGen
向量库: Pinecone / Milvus
搜索: Tavily
部署: Kubernetes
```

### C.5.3 成本优化

```
LLM: Qwen 2 / LLaMA 3
框架: LlamaIndex
向量库: Weaviate
微调: LLaMA-Factory
推理: vLLM
```
