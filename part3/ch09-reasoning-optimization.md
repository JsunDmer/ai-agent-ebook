# 第9章 大模型推理优化

> 本章目标：掌握提升推理质量和速度的技术，学会控制推理成本，理解Test-time Compute等前沿技术

## 9.1 推理质量提升

### 9.1.1 Self-Refine

**Self-Refine**让模型自我评估和改进输出：

```python
class SelfRefine:
    """自我改进推理"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def generate_with_refine(self, prompt, max_iterations=3):
        """生成并自我改进"""
        
        # 初始生成
        current_output = self.llm.invoke(prompt).content
        
        for i in range(max_iterations):
            # 评估当前输出
            feedback = self._evaluate(current_output, prompt)
            
            # 如果已经足够好，停止
            if feedback["is_good"]:
                return current_output
            
            # 改进输出
            improved = self._improve(current_output, feedback)
            current_output = improved
        
        return current_output
    
    def _evaluate(self, output, original_prompt):
        """评估输出质量"""
        
        prompt = f"""
        评估以下回答：
        
        原始问题：{original_prompt}
        回答：{output}
        
        评估维度：
        1. 准确性 - 回答是否正确？
        2. 完整性 - 是否回答了问题的所有部分？
        3. 清晰度 - 表达是否清晰？
        
        输出JSON：
        {{
            "is_good": true/false,
            "issues": ["问题1", "问题2"],
            "scores": {{"accuracy": 8, "completeness": 7, "clarity": 9}}
        }}
        """
        
        result = self.llm.invoke(prompt)
        return json.loads(result.content)
    
    def _improve(self, output, feedback):
        """改进输出"""
        
        prompt = f"""
        改进以下回答：
        
        当前回答：{output}
        
        需要改进的问题：
        {chr(10).join(f"- {issue}" for issue in feedback['issues'])}
        
        请给出改进后的版本：
        """
        
        result = self.llm.invoke(prompt)
        return result.content
```

### 9.1.2 Best-of-N (BoN)

**Best-of-N**生成多个答案，选择最优：

```python
class BestOfN:
    """N选1推理"""
    
    def __init__(self, llm, n=5):
        self.llm = llm
        self.n = n
    
    def generate(self, prompt):
        """生成N个答案并选择最优"""
        
        # 并行生成N个答案
        answers = []
        
        for i in range(self.n):
            # 添加随机性
            temperature = 0.7 + random.random() * 0.3
            
            answer = self.llm.invoke(
                prompt,
                temperature=temperature
            ).content
            
            answers.append(answer)
        
        # 选择最佳答案
        best_answer = self._select_best(prompt, answers)
        
        return best_answer
    
    def _select_best(self, prompt, answers):
        """选择最佳答案"""
        
        prompt = f"""
        给定以下问题，选择最佳答案：
        
        问题：{prompt}
        
        答案列表：
        {chr(10).join([f'{i+1}. {ans}' for i, ans in enumerate(answers)])}
        
        选择标准：
        1. 准确性
        2. 完整性
        3. 清晰度
        4. 逻辑性
        
        输出数字（1-{len(answers)}）：
        """
        
        result = self.llm.invoke(prompt)
        
        # 解析选择
        try:
            choice = int(result.content.strip())
            return answers[choice - 1]
        except:
            return answers[0]  # 默认返回第一个
```

### 9.1.3 MCTS（蒙特卡洛树搜索）

**MCTS**应用于LLM推理路径搜索：

```python
class MCTSReasoner:
    """MCTS推理"""
    
    def __init__(self, llm, num_simulations=20):
        self.llm = llm
        self.num_simulations = num_simulations
    
    def reason(self, problem):
        """MCTS推理"""
        
        root = MCTSNode(state=problem, parent=None)
        
        for _ in range(self.num_simulations):
            # 选择
            node = self._select(root)
            
            # 扩展
            if not node.is_terminal:
                node = self._expand(node)
            
            # 模拟
            score = self._simulate(node)
            
            # 反向传播
            self._backpropagate(node, score)
        
        # 返回最佳路径
        return self._get_best_path(root)
    
    def _select(self, node):
        """选择节点 - UCB1"""
        
        while node.children:
            node = max(node.children, key=lambda x: x.ucb())
        
        return node
    
    def _expand(self, node):
        """扩展节点"""
        
        # 生成下一个推理步骤
        next_step = self._generate_step(node.state)
        
        child = MCTSNode(state=next_step, parent=node)
        node.children.append(child)
        
        return child
    
    def _generate_step(self, state):
        """生成推理步骤"""
        
        prompt = f"""
        当前状态：{state}
        
        给出下一步推理：
        """
        
        result = self.llm.invoke(prompt)
        return state + "\n" + result.content
    
    def _simulate(self, node):
        """模拟评估"""
        
        prompt = f"""
        评估以下推理路径：
        {node.state}
        
        给出一个分数（0-10）：
        """
        
        result = self.llm.invoke(prompt)
        
        try:
            return float(result.content.strip())
        except:
            return 5.0
    
    def _backpropagate(self, node, score):
        """反向传播"""
        
        while node:
            node.visits += 1
            node.value += score
            node = node.parent
```

### 9.1.4 Test-time Compute

**Test-time Compute**在推理时分配更多计算资源：

```python
class TestTimeCompute:
    """推理时计算优化"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def adaptive_compute(self, problem, effort="medium"):
        """自适应计算分配"""
        
        effort_config = {
            "low": {"iterations": 1, "samples": 1},
            "medium": {"iterations": 3, "samples": 3},
            "high": {"iterations": 5, "samples": 10},
        }
        
        config = effort_config.get(effort, effort_config["medium"])
        
        # 简单问题用低资源
        if self._is_simple_problem(problem):
            config = effort_config["low"]
        
        # 执行推理
        return self._compute(problem, **config)
    
    def _is_simple_problem(self, problem):
        """判断问题复杂度"""
        
        # 基于问题长度、关键词等判断
        simple_indicators = ["什么是", "请说", "简单"]
        complex_indicators = ["分析", "比较", "为什么", "如何证明"]
        
        for indicator in complex_indicators:
            if indicator in problem:
                return False
        
        return True
```

## 9.2 推理速度优化

### 9.2.1 KV Cache

**KV Cache**缓存注意力机制的键值对，避免重复计算：

```python
# Hugging Face transformers中的KV Cache
from transformers import AutoModelForCausalLM
import torch

model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-2-7b")

# 使用KV Cache（在生成时默认启用）
outputs = model.generate(
    input_ids,
    max_new_tokens=100,
    use_cache=True  # 默认启用
)
```

### 9.2.2 投机解码（Speculative Decoding）

**投机解码**使用小模型生成草稿，大模型验证：

```python
class SpeculativeDecoding:
    """投机解码"""
    
    def __init__(self, main_model, draft_model, gamma=4):
        self.main_model = main_model  # 大模型
        self.draft_model = draft_model  # 小模型
        self.gamma = gamma  # 草稿数量
    
    def generate(self, prompt, max_tokens):
        """生成"""
        
        # 初始prompt
        input_ids = self.tokenizer.encode(prompt)
        
        while len(input_ids) < max_tokens:
            # 小模型生成草稿
            draft_tokens = self._draft_generate(input_ids)
            
            # 大模型验证
            accepted_tokens = self._verify(input_ids, draft_tokens)
            
            # 添加接受的token
            input_ids.extend(accepted_tokens)
        
        return self.tokenizer.decode(input_ids)
    
    def _draft_generate(self, input_ids):
        """小模型生成草稿"""
        
        with torch.no_grad():
            outputs = self.draft_model.generate(
                input_ids,
                max_new_tokens=self.gamma,
                do_sample=False
            )
        
        return outputs[0][len(input_ids):].tolist()
    
    def _verify(self, input_ids, draft_tokens):
        """大模型验证"""
        
        # 拼接input和草稿
        full_input = input_ids + draft_tokens
        
        with torch.no_grad():
            outputs = self.main_model(torch.tensor([full_input]))
        
        # 比较概率
        main_probs = torch.softmax(outputs.logits[0], dim=-1)
        
        accepted = []
        
        for i, draft_token in enumerate(draft_tokens):
            if i >= len(main_probs):
                break
            
            if main_probs[i + len(input_ids)][draft_token] > 0.01:
                accepted.append(draft_token)
            else:
                break
        
        return accepted
```

### 9.2.3 Continuous Batching

**Continuous Batching**动态批处理请求：

```python
# vLLM中的Continuous Batching
from vllm import LLM, SamplingParams

llm = LLM(
    model="meta-llama/Llama-2-7b",
    tensor_parallel_size=2,
    max_num_seqs=256,  # 最大并发序列数
)

# 自动批处理
sampling_params = SamplingParams(temperature=0.8, max_tokens=512)

outputs = llm.generate(
    prompts=["prompt1", "prompt2", "prompt3"],
    sampling_params=sampling_params
)
```

### 9.2.4 量化

| 量化方法 | 精度损失 | 加速比 | 适用场景 |
|----------|----------|--------|----------|
| **FP16** | 极小 | 2x | 通用 |
| **INT8** | 小 | 2-3x | 通用 |
| **INT4** | 中等 | 3-4x | 显存受限 |
| **GPTQ** | 小 | 2-3x | 推理 |
| **AWQ** | 小 | 2-3x | 推理 |

```python
# 使用bitsandbytes量化
from transformers import AutoModelForCausalLM, BitsAndBytesConfig

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
)

model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b",
    quantization_config=quantization_config,
)
```

### 9.2.5 模型蒸馏

```python
# 知识蒸馏
class DistillationTrainer:
    """知识蒸馏训练器"""
    
    def __init__(self, teacher_model, student_model):
        self.teacher = teacher_model
        self.student = student_model
        self.temperature = 2.0  # 温度
        self.alpha = 0.5  # 损失权重
    
    def compute_loss(self, batch):
        """计算蒸馏损失"""
        
        # 教师预测
        teacher_outputs = self.teacher(**batch)
        teacher_logits = teacher_outputs.logits
        
        # 学生预测
        student_outputs = self.student(**batch)
        student_logits = student_outputs.logits
        
        # 软标签损失（KL散度）
        soft_teacher = F.log_softmax(teacher_logits / self.temperature, dim=-1)
        soft_student = F.softmax(student_logits / self.temperature, dim=-1)
        loss_soft = F.kl_div(soft_teacher, soft_student, reduction='batchmean')
        
        # 硬标签损失
        loss_hard = F.cross_entropy(student_logits, batch['labels'])
        
        # 组合损失
        loss = self.temperature ** 2 * self.alpha * loss_soft + (1 - self.alpha) * loss_hard
        
        return loss
```

## 9.3 推理成本控制

### 9.3.1 Token分析

```python
class TokenAnalyzer:
    """Token分析"""
    
    def __init__(self, tokenizer):
        self.tokenizer = tokenizer
    
    def analyze(self, text):
        """分析Token使用"""
        
        tokens = self.tokenizer.encode(text)
        
        return {
            "token_count": len(tokens),
            "character_count": len(text),
            "tokens_per_character": len(tokens) / max(len(text), 1),
            "estimated_cost": self._estimate_cost(len(tokens))
        }
    
    def _estimate_cost(self, token_count):
        """估算成本"""
        
        # 假设使用GPT-4
        input_cost_per_1k = 0.01  # $0.01/1K tokens
        output_cost_per_1k = 0.03  # $0.03/1K tokens
        
        # 简化估算
        return (token_count / 1000) * input_cost_per_1k
    
    def optimize_prompt(self, prompt):
        """优化Prompt减少Token"""
        
        # 移除冗余内容
        optimized = prompt.strip()
        optimized = re.sub(r'\n+', '\n', optimized)
        optimized = re.sub(r' +', ' ', optimized)
        
        return optimized
```

### 9.3.2 模型路由

```python
class ModelRouter:
    """模型路由 - 根据任务选择模型"""
    
    def __init__(self):
        self.routers = {
            "simple": self._simple_router,
            "complex": self._complex_router,
        }
        
        self.models = {
            "fast": "gpt-3.5-turbo",
            "standard": "gpt-4",
            "advanced": "gpt-4-turbo",
        }
    
    def route(self, task):
        """路由到合适模型"""
        
        complexity = self._assess_complexity(task)
        
        if complexity == "simple":
            return self.routers["simple"](task)
        else:
            return self.routers["complex"](task)
    
    def _assess_complexity(self, task):
        """评估任务复杂度"""
        
        # 基于关键词判断
        complex_keywords = ["分析", "比较", "设计", "证明"]
        
        for keyword in complex_keywords:
            if keyword in task:
                return "complex"
        
        return "simple"
    
    def _simple_router(self, task):
        """简单任务用小模型"""
        return self.models["fast"]
    
    def _complex_router(self, task):
        """复杂任务用大模型"""
        return self.models["advanced"]
```

### 9.3.3 语义缓存

```python
from langchain.cache import SemanticCache
from langchain_community.embeddings import HuggingFaceEmbeddings

# 语义缓存
cache = SemanticCache(
    embeddings=HuggingFaceEmbeddings(),
    uri="sqlite:///cache.db",
    threshold=0.9  # 相似度阈值
)

# 使用缓存
from langchain.globals import set_llm_cache

set_llm_cache(cache)

# 第一次调用 - 缓存未命中
response1 = llm.invoke("什么是人工智能")

# 第二次调用 - 语义相似，缓存命中
response2 = llm.invoke("AI是什么意思")  # 命中缓存
```

### 9.3.4 Prompt压缩

```python
class PromptCompressor:
    """Prompt压缩"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def compress(self, prompt):
        """压缩Prompt"""
        
        prompt = f"""
        压缩以下Prompt，保留核心信息：
        
        原始Prompt：
        {prompt}
        
        要求：
        1. 保留核心指令
        2. 移除冗余修饰
        3. 压缩到最短
        
        压缩后：
        """
        
        result = self.llm.invoke(prompt)
        
        return result.content.strip()
    
    def compress_with_context(self, prompt, context):
        """带上下文的压缩"""
        
        prompt = f"""
        基于以下上下文，简化用户Prompt：
        
        上下文：{context}
        用户Prompt：{prompt}
        
        简化后的Prompt：
        """
        
        result = self.llm.invoke(prompt)
        
        return result.content.strip()
```

## 本章小结

本章介绍了两大类推理优化技术：**推理质量提升**和**推理速度优化**，以及**推理成本控制**方法。

**推理质量提升**：
- **Self-Refine**让模型自我评估和改进输出
- **Best-of-N**生成多个答案并选择最优
- **MCTS**将蒙特卡洛树搜索应用于推理路径探索
- **Test-time Compute**根据问题复杂度动态分配计算资源

**推理速度优化**：
- **KV Cache**缓存键值对避免重复计算
- **投机解码**使用小模型生成草稿，大模型验证
- **Continuous Batching**动态批处理提高吞吐量
- **量化**降低精度换取速度和显存
- **模型蒸馏**将大模型知识迁移到小模型

**推理成本控制**：
- **Token分析**监控和分析Token使用
- **模型路由**根据任务复杂度选择合适模型
- **语义缓存**缓存相似问题的答案
- **Prompt压缩**减少Prompt长度

## 思考题

1. Self-Refine和Best-of-N分别适合什么场景？哪种方法成本更高？
2. 投机解码的核心原理是什么？小模型和大模型分别起什么作用？
3. 在实际应用中，如何平衡推理质量、速度和成本？

## 实践作业

**基础任务**：实现一个简单的Self-Refine推理流程，观察改进效果。

**进阶任务**：使用vLLM部署量化模型，对比不同量化级别的推理速度和效果。

## 延伸阅读

1. **[入门]** [Self-Refine: Self-Refining Reasoning](https://arxiv.org/abs/2305.14167)
2. **[进阶]** [Speculative Decoding](https://arxiv.org/abs/2302.01318)
3. **[高级]** [Test-Time Compute](https://arxiv.org/abs/2408.03357)
