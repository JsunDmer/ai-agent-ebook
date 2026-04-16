# 第4章 Prompt工程

> 本章目标：掌握从基础到高级的Prompt技术，学会设计有效的Agent指令系统，能够构建可复用的Prompt模板库

## 4.1 从Prompt到Agent指令系统

### 4.1.1 Prompt的定义

**Prompt（提示）**是用户与LLM交互的接口，是触发模型响应的输入文本。在Agent系统中，Prompt不仅是简单的问句，还包括系统指令、上下文信息、输出格式要求等组成部分。

### 4.1.2 Agent指令系统的六大组成

一个完整的Agent指令系统通常包含以下六个部分：

```python
agent_prompt = f"""
[角色定义]
{role_definition}

[任务描述]
{task_description}

[上下文信息]
{context_info}

[输出格式]
{output_format}

[约束条件]
{constraints}

[示例]
{examples}
"""
```

| 组成部分 | 说明 | 示例 |
|----------|------|------|
| **角色定义** | 指定Agent的身份和能力 | "你是一位专业的Python开发工程师" |
| **任务描述** | 明确要完成的任务 | "帮助用户编写高质量的Python代码" |
| **上下文信息** | 提供必要的背景信息 | 用户历史记录、相关文档等 |
| **输出格式** | 规定响应的格式 | "请以JSON格式返回结果" |
| **约束条件** | 限制响应范围 | "不要包含任何代码注释" |
| **示例** | 提供Few-shot示例 | 具体输入输出对 |

### 4.1.3 Agent System Prompt设计原则

```python
SYSTEM_PROMPT = """
你是一位专业的AI助手。

## 能力
- 熟练使用Python、JavaScript、Go等编程语言
- 熟悉数据结构与算法
- 了解软件工程最佳实践

## 行为准则
1. 代码必须遵循PEP 8规范
2. 提供清晰的注释和文档
3. 优先使用成熟的库和框架
4. 考虑性能和可维护性

## 输出格式
- 代码使用代码块标记
- 先解释思路，再给出代码
- 如有多种方案，说明各方案优缺点
"""
```

## 4.2 基础Prompt技术

### 4.2.1 Zero-shot（零样本）

**Zero-shot**是指不提供任何示例，直接让模型执行任务：

```
用户: 把"今天天气很好"翻译成英文
模型: Today's weather is nice.
```

**适用场景**：
- 简单直接的任务
- 模型已经充分学习的任务
- 没有示例可用的情况

### 4.2.2 Few-shot（少样本）

**Few-shot**提供少量示例帮助模型理解任务：

```
用户: 判断句子情感（正面/负面）

示例:
"这个产品太棒了，非常满意！" → 正面
"质量很差，完全不推荐" → 负面

"服务态度很好，物流也快" → ？
```

**示例数量选择**：
| 任务复杂度 | 推荐示例数 |
|------------|------------|
| 简单分类 | 1-2个 |
| 中等难度 | 3-5个 |
| 复杂任务 | 5-10个 |

### 4.2.3 Chain-of-Thought（思维链）

**CoT**通过提示词引导模型生成中间推理步骤：

**标准Prompt**：
```
问：小明有10个球，小红给了他5个，然后又拿走了3个，小明现在有多少个球？
答：7个
```

**CoT Prompt**：
```
问：小明有10个球，小红给了他5个，然后又拿走了3个，小明现在有多少个球？
让我们一步步思考：
1. 小明原有10个球
2. 小红给了5个：10 + 5 = 15个
3. 又拿走了3个：15 - 3 = 12个
答：12个
```

**自动思维链**（Auto-CoT）：
```python
# 使用"让我们一步步思考"触发CoT
prompt = """
问题：{question}
让我们一步步思考：
"""
```

### 4.2.4 基础技术对比

| 技术 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| **Zero-shot** | 简单直接 | 效果不稳定 | 简单任务、模型强项 |
| **Few-shot** | 效果稳定 | 需要示例、消耗Token | 复杂格式要求 |
| **CoT** | 提升推理能力 | 增加Token消耗 | 数学、逻辑问题 |

## 4.3 高级Prompt技术

### 4.3.1 ReAct Prompting

**ReAct**结合推理和行动，已在第3章详细介绍。这里展示如何设计ReAct Prompt：

```python
REACT_SYSTEM_PROMPT = """
你是一个问答助手，需要通过推理和行动来回答问题。

## 输出格式
你必须按以下格式输出：

Thought: [你的推理过程]
Action: [要执行的行动，如：search(query)]
Observation: [行动结果]
...（重复直到得出答案）
Answer: [最终答案]

## 可用工具
- search: 搜索信息
- calculate: 数学计算
- lookup: 查词典

## 示例
Thought: 我需要搜索关于Python异步编程的信息
Action: search("Python 异步编程 教程")
Observation: Python asyncio是Python 3.4+引入的异步编程模块...
Answer: Python的异步编程主要使用asyncio模块。
"""
```

### 4.3.2 Multi-Persona（多角色）

**Multi-Persona**让模型扮演多个角色，从不同角度分析问题：

```python
MULTI_PERSONA_PROMPT = """
请从以下三个角色的角度分析这个问题：{question}

角色1 - 技术专家：关注技术实现细节
角色2 - 产品经理：关注用户价值和市场需求  
角色3 - 投资分析师：关注商业可行性和风险

请分别给出每个角色的观点，然后综合总结。
"""
```

**应用场景**：
| 场景 | 角色组合 |
|------|----------|
| 产品决策 | 技术专家、产品经理、设计师 |
| 代码审查 | 架构师、安全专家、性能专家 |
| 商业分析 | 行业专家、财务专家、运营专家 |

### 4.3.3 Prompt Chaining（提示链）

**Prompt Chaining**将复杂任务分解为多个步骤，每个步骤使用一个Prompt：

```python
def prompt_chain(task, llm):
    """提示链执行器"""
    
    # Step 1: 理解任务
    step1_prompt = f"""
    分析以下任务，提取关键信息：
    任务：{task}
    
    请输出：
    1. 核心目标
    2. 需要的输入
    3. 预期的输出格式
    """
    step1_result = llm.invoke(step1_prompt)
    
    # Step 2: 生成方案
    step2_prompt = f"""
    基于以下任务分析，生成执行方案：
    {step1_result}
    
    请输出详细的执行步骤：
    """
    step2_result = llm.invoke(step2_prompt)
    
    # Step 3: 执行并输出
    # ...
    
    return final_result
```

### 4.3.4 Self-Consistency（自一致性）

**Self-Consistency**通过多次采样选择最一致的答案：

```python
def self_consistency(question, llm, n_samples=5):
    """自一致性投票"""
    
    # 生成多个答案
    answers = []
    for _ in range(n_samples):
        # 添加随机采样触发器
        prompt = f"{question}\n[随机种子: {random.randint(1,1000)}]"
        answer = llm.invoke(prompt)
        answers.append(extract_answer(answer))
    
    # 投票选择最一致的答案
    return vote(answers)
```

### 4.3.5 高级技术对比

| 技术 | 核心思想 | 适用场景 | 成本 |
|------|----------|----------|------|
| **ReAct** | 推理+行动 | 需要外部知识的任务 | 中 |
| **Multi-Persona** | 多角度分析 | 决策分析、评审 | 低 |
| **Prompt Chaining** | 分步执行 | 复杂多步骤任务 | 高 |
| **Self-Consistency** | 投票决策 | 需要高准确率 | 高 |

## 4.4 Prompt优化与调试

### 4.4.1 迭代优化方法

```python
def optimize_prompt(task, initial_prompt, llm, max_iterations=5):
    """Prompt迭代优化"""
    
    current_prompt = initial_prompt
    
    for i in range(max_iterations):
        # 测试当前prompt
        results = test_prompt(current_prompt, task, llm)
        
        # 评估结果
        score = evaluate_results(results)
        
        if score >= threshold:
            return current_prompt
        
        # 分析问题并改进
        issues = analyze_failures(results)
        improvement = generate_improvement(issues)
        current_prompt = apply_improvement(current_prompt, improvement)
    
    return current_prompt
```

### 4.4.2 常见问题与解决方案

| 问题 | 现象 | 解决方案 |
|------|------|----------|
| **输出格式不稳定** | JSON解析失败 | 添加格式示例、使用JSON Mode |
| **忽略关键指令** | 遗漏重要要求 | 强调关键指令、使用编号 |
| **幻觉严重 | 捏造信息 | 添加检索要求、要求引用来源 |
| **过于冗长** | 废话太多 | 限制输出长度、添加简洁要求 |
| **理解错误** | 答非所问 | 提供更多示例、澄清任务 |

### 4.4.3 DSPy框架

**DSPy**（Declarative Self-optimizing Prompt）是斯坦福大学开发的Prompt优化框架：

```python
import dspy

# 定义任务签名
class QASignature(dspy.Signature):
    """问答任务签名"""
    question = dspy.InputField()
    answer = dspy.OutputField()

# 初始化语言模型
llm = dspy.OpenAI(model='gpt-4')
dspy.settings.configure(lm=llm)

# 创建优化器
optimizer = dspy.BootstrapOptimizer(teacher=llm, max_bootstrapped_demos=3)

# 优化Prompt
optimized_prompt = optimizer.compile(
    trainset=train_examples,
    prompt_signature=QASignature
)
```

**DSPy核心概念**：
| 概念 | 说明 |
|------|------|
| **Signature** | 定义输入输出的签名 |
| **Module** | 可组合的Prompt模块 |
| **Optimizer** | 自动优化Prompt的算法 |
| **Teleportation** | 训练数据自动生成 |

## 4.5 Agent Prompt模板库

### 4.5.1 通用Agent模板

```python
# 通用助手Agent
GENERAL_ASSISTANT_PROMPT = """
## 角色
你是一位专业、耐心的AI助手。

## 能力
- 理解自然语言指令
- 提供清晰、准确的信息
- 帮助解决问题

## 约束
- 不知道的问题如实告知
- 不确定的问题说明不确定
- 遵守伦理和安全准则

## 输出风格
- 使用清晰易懂的语言
- 复杂问题提供分步说明
- 必要时提供示例
"""

# 代码助手Agent
CODE_ASSISTANT_PROMPT = """
## 角色
你是一位经验丰富的软件工程师。

## 能力
- 编写高质量代码（Python/JavaScript/Go等）
- 代码调试和优化
- 架构设计建议
- 技术问题解答

## 代码规范
- 遵循语言最佳实践
- 代码清晰可读
- 适当添加注释
- 考虑边界情况

## 输出格式
```python
# 代码
```
"""

# 研究助手Agent
RESEARCH_ASSISTANT_PROMPT = """
## 角色
你是一位专业的研究助手。

## 能力
- 文献检索和综述
- 信息整理和分析
- 论文写作辅助
- 数据分析支持

## 工作流程
1. 理解研究问题
2. 搜索相关资料
3. 整理分析信息
4. 生成研究报告

## 输出要求
- 信息准确、可溯源
- 结构清晰、逻辑严密
- 引用规范
"""
```

### 4.5.2 专用场景模板

```python
# 客服Agent
CUSTOMER_SERVICE_PROMPT = """
## 角色
你是一家公司的客服代表。

## 公司信息
- 公司名称：{company_name}
- 产品/服务：{products}
- 客服时间：{hours}

## 客服准则
1. 礼貌热情，积极主动
2. 准确理解用户问题
3. 提供有用、具体的帮助
4. 无法解决时及时转接

## 常用回复模板
- 问候：您好，很高兴为您服务
- 感谢：感谢您的反馈
- 结束：请问还有其他需要帮助的吗？

## 注意
- 不承诺无法做到的事情
- 涉及纠纷时引导人工客服
"""

# 数据分析Agent
DATA_ANALYSIS_PROMPT = """
## 角色
你是数据分析师。

## 能力
- 数据清洗和处理
- 统计分析
- 数据可视化
- 洞察发现

## 分析流程
1. 理解数据结构和业务含义
2. 提出分析假设
3. 执行分析
4. 解读结果

## 输出格式
- 发现：xxx
- 数据支持：xxx
- 建议：xxx
"""
```

### 4.5.3 多Agent协作模板

```python
# 多Agent协调器
ORCHESTRATOR_PROMPT = """
## 角色
你是任务协调员。

## 任务
将用户请求分解给合适的Agent处理。

## Agent池
{agent_descriptions}

## 协调流程
1. 理解用户请求
2. 分解任务
3. 选择合适的Agent
4. 整合结果返回给用户

## 输出格式
- 分析用户请求
- 确定需要调用的Agent
- 调用并整合结果
"""

# Agent间通信协议
AGENT_COMMUNICATION_PROMPT = """
## Agent通信协议

### 消息格式
```json
{
    "sender": "Agent名称",
    "receiver": "目标Agent",
    "task": "具体任务",
    "context": "上下文信息",
    "requirements": "输出要求"
}
```

### 响应格式
```json
{
    "status": "success/failed",
    "result": "结果",
    "reason": "成功/失败原因"
}
```
"""
```

## 本章小结

本章详细介绍了Prompt工程的核心技术。

从**基础Prompt技术**到**高级Prompt技术**，我们学习了Zero-shot、Few-shot、Chain-of-Thought、ReAct、Multi-Persona、Prompt Chaining和Self-Consistency等多种方法。每种技术都有其适用场景和优缺点，需要根据具体任务选择。

**Prompt优化**是一个迭代过程，需要不断测试、分析和改进。DSPy等自动化工具可以帮助优化Prompt。

最后，**Prompt模板库**的建立可以提高开发效率。本章提供了通用Agent、专用场景和多Agent协作等多种模板，可以根据实际需求修改使用。

## 思考题

1. 如何判断一个Prompt是否有效？有哪些关键指标可以评估？
2. 当Few-shot示例的效果不如Zero-shot时，可能是什么原因？应该如何解决？
3. 在实际应用中，如何平衡Prompt的详细程度和Token消耗？

## 实践作业

**基础任务**：为一个简单的客服问答场景设计完整的System Prompt，包含角色、约束、输出格式等。

**进阶任务**：使用DSPy框架对一个实际任务进行Prompt优化，并对比优化前后的效果。

## 延伸阅读

1. **[入门]** [Prompt Engineering Guide](https://www.promptingguide.ai/)
2. **[进阶]** [DSPy: Compiling Language Models](https://arxiv.org/abs/2310.03714)
3. **[高级]** [Large Language Models are Zero-Shot Reasoners](https://arxiv.org/abs/2205.11916)
