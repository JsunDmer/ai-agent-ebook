# 第8章 模型微调与定制

> 本章目标：理解为什么需要微调，掌握Full Train、LoRA、QLoRA等微调技术，学会构建微调数据工程，了解Agent专项微调与模型部署

## 8.1 为什么需要微调

### 8.1.1 Prompt的天花板

尽管Prompt工程可以显著提升LLM的表现，但存在明显的上限：

| 问题 | 表现 | 原因 |
|------|------|------|
| **风格固定** | 无法改变模型的基础说话方式 | 训练时已形成 |
| **知识局限** | 某些领域知识无法通过Prompt注入 | 训练数据不包含 |
| **格式约束** | 复杂输出格式不稳定 | 模型对格式理解有限 |
| **能力边界** | 特定能力无法通过指令激活 | 训练时未学到 |

### 8.1.2 RAG vs Fine-tuning

在第7章我们讨论了RAG，本节深入对比两种技术：

| 维度 | RAG | Fine-tuning |
|------|-----|-------------|
| **知识更新** | 实时（秒级） | 需要训练（小时级） |
| **训练成本** | 无需GPU | 需要GPU资源 |
| **可解释性** | 高（可追溯来源） | 低（隐含权重） |
| **幻觉控制** | 基于真实文档 | 依赖训练数据 |
| **适用场景** | 知识密集型 | 能力定制型 |

### 8.1.3 何时选择Fine-tuning

**适合微调的场景**：
- 需要模型学习特定的输出格式
- 需要模型掌握特定领域的语言风格
- 需要显著提升特定任务的表现
- 需要降低推理成本（vs RAG）

**不适合微调的场景**：
- 知识需要频繁更新
- 数据量不足以训练
- 需要快速迭代
- 预算有限

## 8.2 微调技术全景

### 8.2.1 Full Training（全参数训练）

**全参数训练**更新模型的所有参数：

```python
from transformers import Trainer, TrainingArguments

# 准备数据
train_dataset = Dataset.from_json("train.json")
eval_dataset = Dataset.from_json("eval.json")

# 训练配置
training_args = TrainingArguments(
    output_dir="./output",
    per_device_train_batch_size=4,
    per_device_eval_batch_size=4,
    num_train_epochs=3,
    learning_rate=5e-6,
    weight_decay=0.01,
    evaluation_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
)

# 初始化模型
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    torch_dtype=torch.float16,
    device_map="auto"
)

# 训练
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
)

trainer.train()
```

**优缺点**：
- 优点：效果最好，可完全定制模型行为
- 缺点：资源消耗大，需要多卡GPU

### 8.2.2 LoRA（Low-Rank Adaptation）

**LoRA**通过添加低秩矩阵来微调，大大减少参数量：

```
原始权重: W (d × k)
LoRA添加: ΔW = BA (d × r) · (r × k), r << min(d,k)

训练时只更新B和A，W保持不变
```

```python
from peft import LoraConfig, get_peft_model, TaskType

# LoRA配置
lora_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=16,              # 秩
    lora_alpha=32,    # 缩放因子
    lora_dropout=0.1, # Dropout
    target_modules=[   # 目标层
        "q_proj", "k_proj", "v_proj", "o_proj",
        "gate_proj", "up_proj", "down_proj"
    ],
    bias="none",
)

# 应用LoRA
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()
# 输出: trainable params: 4,194,304 || all params: 6,742,609,920 || trainable%: 0.06%
```

### 8.2.3 QLoRA（Quantized LoRA）

**QLoRA**结合量化技术，进一步减少显存占用：

```python
from bitsandbytes import BitsAndBytesConfig
from peft import prepare_model_for_kbit_training

# 量化配置
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True,
)

# 加载量化模型
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-70b-hf",
    quantization_config=bnb_config,
    device_map="auto",
)

# 准备训练
model = prepare_model_for_kbit_training(model)

# 应用LoRA
model = get_peft_model(model, lora_config)
```

### 8.2.4 其他PEFT技术

| 技术 | 原理 | 参数量 |
|------|------|--------|
| **LoRA** | 低秩矩阵近似 | 0.1-1% |
| **QLoRA** | LoRA + 4bit量化 | 更低 |
| **Adapter** | 插入适配器层 | 1-3% |
| **Prefix Tuning** | 添加前缀向量 | <0.1% |
| **Prompt Tuning** | 微调软提示 | <0.01% |

## 8.3 微调数据工程

### 8.3.1 数据格式

**指令微调数据格式**：

```json
{
    "instruction": "总结以下文章的主要内容",
    "input": "[文章内容...]",
    "output": "[总结内容...]"
}
```

**聊天数据格式**：

```json
{
    "conversations": [
        {"from": "human", "value": "你好"},
        {"from": "gpt", "value": "你好，很高兴为你服务"},
        {"from": "human", "value": "今天天气怎么样"},
        {"from": "gpt", "value": "今天天气晴朗..."}
    ]
}
```

### 8.3.2 数据质量控制

```python
class DataQualityFilter:
    """数据质量过滤器"""
    
    def __init__(self, llm=None):
        self.llm = llm
    
    def filter(self, dataset):
        """过滤低质量数据"""
        
        filtered = []
        
        for item in dataset:
            # 1. 基本检查
            if not self.basic_check(item):
                continue
            
            # 2. 长度检查
            if not self.length_check(item):
                continue
            
            # 3. LLM辅助质量检查
            if self.llm and not self.llm_quality_check(item):
                continue
            
            filtered.append(item)
        
        return filtered
    
    def basic_check(self, item):
        """基本完整性检查"""
        required = ['instruction', 'output']
        return all(k in item and item[k] for k in required)
    
    def length_check(self, item):
        """长度合理性检查"""
        output_len = len(item['output'])
        # 输出太短或太长都可能有问题
        return 50 < output_len < 2000
```

### 8.3.3 数据量经验

| 模型规模 | 建议数据量 | 说明 |
|----------|------------|------|
| 7B | 10K-50K | 质量比数量重要 |
| 13B | 20K-100K | 适当增加 |
| 70B | 50K-200K | 需要更多样化 |
| Agent专用 | 1K-10K | 聚焦高质量 |

**数据配比建议**：
- 核心任务数据：60-70%
- 通用任务数据：20-30%
- 负面/拒绝数据：5-10%

## 8.4 微调实战流程

### 8.4.1 使用Unsloth

```python
# Unsloth - 更快更省显存的微调
from unsloth import FastLanguageModel
import torch

# 加载模型
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/llama-3-8b-bnb-4bit",
    max_seq_length=2048,
    dtype=None,
    load_in_4bit=True,
)

# 添加LoRA
model = FastLanguageModel.get_peft_model(
    model,
    r=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_alpha=16,
    lora_dropout=0,
    bias="none",
    use_gradient_checkpointing=True,
)

# 训练
from unsloth import train_on_responses_only

trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=dataset,
    dataset_text_field="text",
    max_seq_length=2048,
    train_on_responses_only=True,
)

trainer.train()
```

### 8.4.2 使用LLaMA-Factory

```bash
# 命令行训练
llamafactory-cli train \
    --model_name_or_path meta-llama/Llama-3-8b \
    --dataset alpaca_gpt4_zh \
    --template llama3 \
    --finetuning_type lora \
    --lora_rank 16 \
    --lora_alpha 32 \
    --output_dir ./output \
    --per_device_train_batch_size 2 \
    --gradient_accumulation_steps 4 \
    --num_train_epochs 3 \
    --learning_rate 5e-5
```

### 8.4.3 监控与评估

```python
import wandb

# 初始化监控
wandb.init(project="llm-finetuning")

# 训练评估
def evaluate_model(model, eval_dataset):
    """评估模型"""
    
    metrics = {}
    
    # 1. 基础指标
    predictions = []
    references = []
    
    for item in eval_dataset:
        output = model.generate(item['input'])
        predictions.append(output)
        references.append(item['output'])
    
    # 2. 计算指标
    metrics['BLEU'] = compute_bleu(predictions, references)
    metrics['ROUGE'] = compute_rouge(predictions, references)
    metrics['Exact Match'] = compute_exact_match(predictions, references)
    
    return metrics
```

## 8.5 Agent专项微调

### 8.5.1 Function Calling微调

```python
# Function Calling数据准备
function_calling_data = [
    {
        "messages": [
            {"role": "user", "content": "北京天气怎么样？"},
            {"role": "assistant", "content": "", 
             "tool_calls": [
                 {"type": "function", "function": {
                     "name": "get_weather",
                     "arguments": {"city": "北京"}
                 }}
             ]},
            {"role": "tool", "content": "北京今天晴，20-28°C"},
            {"role": "assistant", "content": "北京今天天气晴朗，气温20-28°C，非常适合外出。"}
        ]
    },
    # ... 更多数据
]
```

### 8.5.2 ReAct微调

```python
# ReAct格式数据
react_data = [
    {
        "messages": [
            {"role": "user", "content": "谁执导了《盗梦空间》？"},
            {"role": "assistant", "content": "让我搜索一下。\nThought: 我需要搜索这部电影的信息。\nAction: search_baidu | 盗梦空间 导演\nObservation: 《盗梦空间》由克里斯托弗·诺兰执导。\nAnswer: 《盗梦空间》由克里斯托弗·诺兰执导。"}
        ]
    }
]
```

### 8.5.3 领域知识微调

```python
# 领域知识数据
domain_data = [
    {
        "instruction": "作为医学助手，回答以下问题",
        "input": "高血压的诊断标准是什么？",
        "output": "根据《中国高血压防治指南》，高血压的诊断标准为：在未使用降压药物的情况下，非同日3次测量诊室血压，SBP≥140mmHg和（或）DBP≥90mmHg..."
    }
]
```

## 8.6 模型部署与服务化

### 8.6.1 vLLM部署

```python
# vLLM服务
from vllm import LLM, SamplingParams

# 初始化
llm = LLM(
    model="./output/lora_adapter",
    tokenizer="meta-llama/Llama-2-7b-hf",
    tensor_parallel_size=4,
    gpu_memory_utilization=0.9,
)

# 推理
sampling_params = SamplingParams(
    temperature=0.7,
    max_tokens=512,
)

outputs = llm.generate(
    prompts=["用户输入"],
    sampling_params=sampling_params,
)

print(outputs[0].outputs[0].text)
```

### 8.6.2 Ollama本地部署

```bash
# 量化模型导出
llamafactory-cli export \
    --model_name_or_path meta-llama/Llama-2-7b \
    --adapter_model ./output/lora \
    --template llama3 \
    --finetuning_type lora \
    --export_quantization_bit 4 \
    --export_quantization_method gptq \
    --export_path ./model-4bit

# 使用Ollama
ollama run custom-model
```

### 8.6.3 TGI部署

```bash
# 使用Text Generation Inference
docker run --gpus all -p 8080:8080 \
    ghcr.io/huggingface/text-generation-inference:latest \
    --model-id meta-llama/Llama-2-70b-hf \
    --quantize fuse-optimized \
    --max-input-length 4096 \
    --max-total-tokens 8192
```

## 本章小结

本章介绍了模型微调与定制的完整技术栈。

**为什么需要微调**：Prompt工程存在天花板，当需要模型学习特定风格、格式或领域知识时，微调是必要的选择。

**微调技术对比**：全参数训练效果最好但资源消耗大，LoRA通过低秩矩阵实现高效微调，QLoRA结合量化进一步降低门槛。

**数据工程**：高质量的微调数据需要合理格式、严格的质量控制和适当的数据量配比。

**Agent专项微调**：针对Function Calling、ReAct等Agent特定能力进行专项微调，可以显著提升Agent表现。

**部署服务化**：vLLM、Ollama、TGI等技术可以实现高效的模型服务化，满足生产环境需求。

## 思考题

1. 在实际项目中，如何决定使用RAG还是Fine-tuning？有哪些关键决策因素？
2. LoRA的"秩(r)"应该如何选择？r=8和r=64的区别是什么？
3. Agent微调和通用微调的数据准备有什么不同？

## 实践作业

**基础任务**：使用LLaMA-Factory在一个小型数据集上微调模型，观察训练过程和效果变化。

**进阶任务**：实现一个完整的Function Calling微调流程，包括数据准备、训练、评估和部署。

## 延伸阅读

1. **[入门]** [LoRA: Low-Rank Adaptation](https://arxiv.org/abs/2106.09685)
2. **[进阶]** [QLoRA: Efficient Finetuning](https://arxiv.org/abs/2305.14314)
3. **[高级]** [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory)
