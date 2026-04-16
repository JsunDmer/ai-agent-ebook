# 第3章 Agent核心架构与设计模式

> 本章目标：理解Agent的总体架构设计，掌握ReAct、Plan-and-Execute、Reflexion、Tree-of-Thoughts等主流架构模式，能够根据场景选择合适的架构

## 3.1 Agent总体架构

### 3.1.1 感知-思考-行动循环

Agent的核心运行机制是一个**感知(Perception)→思考(Thinking)→行动(Action)**的循环过程：

```
┌─────────────────────────────────────────────────────────┐
│                    Agent Loop                             │
├─────────────────────────────────────────────────────────┤
│                                                         │
│   ┌──────────┐    ┌──────────┐    ┌──────────┐         │
│   │  感知    │ →  │  思考    │ →  │  行动    │         │
│   │(Percept) │    │(Think)   │    │(Act)     │         │
│   └──────────┘    └──────────┘    └──────────┘         │
│        ↑                                    │             │
│        └──────────── 环境反馈 ←────────────┘             │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 3.1.2 架构组件

一个完整的Agent系统通常包含以下组件：

| 组件 | 功能 | 示例 |
|------|------|------|
| **规划器(Planner)** | 分解任务、制定策略 | 任务分解、步骤规划 |
| **记忆(Memory)** | 存储上下文和经验 | 短期记忆、长期记忆 |
| **工具(Tools)** | 与外部系统交互 | 搜索API、代码执行 |
| **执行器(Executor)** | 执行具体动作 | 调用API、操作文件 |
| **评估器(Evaluator)** | 评估结果质量 | 检查正确性、评分 |

### 3.1.3 基础架构实现

```python
class BaseAgent:
    def __init__(self, llm, tools, memory):
        self.llm = llm
        self.tools = tools
        self.memory = memory
    
    def run(self, task):
        """主循环"""
        while not self.is_complete(task):
            # 1. 感知: 获取当前状态
            state = self.perceive(task)
            
            # 2. 思考: 推理下一步行动
            action = self.think(state)
            
            # 3. 行动: 执行动作
            result = self.act(action)
            
            # 4. 更新记忆
            self.memory.add(state, action, result)
        
        return self.get_result()
```

## 3.2 ReAct架构

### 3.2.1 核心思想

**ReAct（Reasoning and Acting）**由Yao等人在2022年提出，核心思想是将**推理（Reasoning）**和**行动（Acting）**紧密耦合，让Agent在推理过程中同时生成行动。

### 3.2.2 工作流程

```
问题输入 → 思考(Thought) → 行动(Action) → 观察(Observation) → ...
```

**示例**：
```
问题: 旧金山今天适合户外运动吗？

Thought: 我需要先了解旧金山今天的天气情况。
Action: 调用天气API查询旧金山今日天气
Observation: 天气晴，气温18-24°C，湿度45%
Thought: 天气晴朗，气温适宜，湿度适中，非常适合户外运动。
Answer: 是的，旧金山今天适合户外运动。
```

### 3.2.3 Prompt模板

```python
REACT_PROMPT = """
你是一个问答助手。请按照以下格式回答问题：

问题: {question}

请按以下格式回答：
Thought: 你需要思考的下一步
Action: 你要执行的工具（可用工具：{tools}）
Observation: 工具返回的结果
...（重复以上步骤直到得出答案）
Answer: 最终答案
"""
```

### 3.2.4 代码实现

```python
from langchain import hub
from langchain.agents import AgentType, initialize_agent
from langchain.tools import Tool

def create_react_agent(llm, tools):
    """创建ReAct架构的Agent"""
    prompt = hub.pull("hwchase17/react")
    
    agent = initialize_agent(
        tools=tools,
        llm=llm,
        agent=AgentType.REACT_DOCSTORE,
        prompt=prompt,
        verbose=True
    )
    
    return agent
```

### 3.2.5 适用场景

| 优点 | 适用场景 |
|------|----------|
| 推理过程透明可见 | 需要可解释性的场景 |
| 动态调整策略 | 需要搜索、多步推理的任务 |
| 错误可追溯 | 调试和优化 |

## 3.3 Plan-and-Execute架构

### 3.3.1 核心思想

**Plan-and-Execute（计划-执行）**架构将任务处理分为两个阶段：
1. **计划阶段**：先制定完整的执行计划
2. **执行阶段**：按计划依次执行

### 3.3.2 工作流程

```
输入 → 任务分解 → 生成计划 → 执行计划 → 验证结果 → 输出
```

**示例**：
```
任务: 帮我准备一场技术分享会

[计划阶段]
Thought: 需要分解为多个子任务
1. 主题确定
2. 资料收集
3. PPT制作
4. 场地预约
5. 通知参与者

[执行阶段]
- 执行任务1: 与用户确认主题
- 执行任务2-4: ...
```

### 3.3.3 代码实现

```python
class PlanAndExecuteAgent:
    def __init__(self, llm, tools):
        self.llm = llm
        self.tools = tools
    
    def plan(self, task):
        """生成任务计划"""
        prompt = f"""
        分解以下任务为具体步骤：
        {task}
        
        请列出详细的执行步骤：
        """
        response = self.llm.invoke(prompt)
        steps = self.parse_steps(response)
        return steps
    
    def execute(self, plan):
        """执行计划"""
        results = []
        for step in plan:
            result = self.execute_step(step)
            results.append(result)
            # 检查结果，必要时调整计划
        return results
```

### 3.3.4 适用场景

| 优点 | 适用场景 |
|------|----------|
| 全局视角，不易迷失 | 复杂多步骤任务 |
| 可优化计划 | 需要全局优化的任务 |
| 易于调试 | 计划可视、可调整 |

## 3.4 Reflexion架构

### 3.4.1 核心思想

**Reflexion（反思）**架构在执行过程中引入**自我反思（Self-Reflection）**机制，让Agent评估自己的行为并从错误中学习。

### 3.4.2 工作流程

```
执行 → 评估 → 反思 → 改进 → ...
```

### 3.4.3 反思机制

```python
class ReflexionAgent:
    def __init__(self, llm, tools):
        self.llm = llm
        self.tools = tools
        self.memory = {}  # 存储经验
    
    def reflect(self, action, result):
        """反思机制"""
        prompt = f"""
        评估以下行动的结果：
        行动: {action}
        结果: {result}
        
        回答：
        1. 行动是否成功？
        2. 如果失败，原因是什么？
        3. 下次如何改进？
        """
        reflection = self.llm.invoke(prompt)
        return reflection
    
    def learn(self, reflection):
        """从反思中学习"""
        # 存储到长期记忆
        key = self.extract_key(reflection)
        self.memory[key] = reflection
```

### 3.4.4 适用场景

| 优点 | 适用场景 |
|------|----------|
| 从错误中学习 | 需要持续改进的任务 |
| 避免重复犯错 | 长程任务 |
| 适应性强 | 动态环境 |

## 3.5 Tree-of-Thoughts（ToT）

### 3.5.1 核心思想

**Tree-of-Thoughts（思维树）**架构让Agent同时探索多个推理路径，类似于人类的问题解决过程。它维护一棵思维树，每个节点代表一个推理状态。

### 3.5.2 工作流程

```
问题
  ↓
┌─ 路径A ─┐
│   ↓     │
│  状态A  │
│   ↓     └─ 路径A1 → 路径A2 → ...
│  状态B  │
└─ 路径B ─┘
  ↓
选择最佳路径
```

### 3.5.3 代码实现

```python
class ToTAgent:
    def __init__(self, llm, beam_width=3, depth=5):
        self.llm = llm
        self.beam_width = beam_width  # 每层保留的分支数
        self.depth = depth  # 最大深度
    
    def generate_thoughts(self, state):
        """生成多个推理分支"""
        prompt = f"""
        给定当前状态: {state}
        列出可能的下一步推理（至少3个）:
        """
        thoughts = self.llm.generate(prompt, n=self.beam_width)
        return thoughts
    
    def evaluate_states(self, states):
        """评估各状态的质量"""
        prompt = f"""
        评估以下状态，选择最佳的一个：
        {states}
        
        给出每个状态的评分（0-10）和理由：
        """
        evaluations = self.llm.invoke(prompt)
        return evaluations
    
    def search(self, problem):
        """ToT搜索"""
        states = [problem]
        
        for _ in range(self.depth):
            # 生成新状态
            new_states = []
            for state in states:
                thoughts = self.generate_thoughts(state)
                new_states.extend(thoughts)
            
            # 评估并剪枝
            evaluations = self.evaluate_states(new_states)
            states = self.prune(new_states, evaluations, self.beam_width)
        
        return self.select_best(states)
```

### 3.5.4 适用场景

| 优点 | 适用场景 |
|------|----------|
| 探索多种解法 | 需要搜索的复杂问题 |
| 避免局部最优 | 组合优化问题 |
| 可回溯 | 需要回溯的推理任务 |

## 3.6 架构模式对比与选型

### 3.6.1 对比矩阵

| 架构 | 复杂度 | 透明度 | 适用场景 | 缺点 |
|------|--------|--------|----------|------|
| **ReAct** | 中 | 高 | 通用问答、搜索 | 缺乏全局规划 |
| **Plan-and-Execute** | 高 | 高 | 复杂任务规划 | 执行时间长 |
| **Reflexion** | 高 | 中 | 长程任务、试错学习 | 需要反馈机制 |
| **ToT** | 高 | 中 | 组合优化、搜索 | 计算成本高 |

### 3.6.2 选型建议

| 场景 | 推荐架构 |
|------|----------|
| 简单问答、信息检索 | ReAct |
| 复杂项目、多步骤任务 | Plan-and-Execute |
| 试错环境、长程任务 | Reflexion |
| 组合优化、创意生成 | ToT |

### 3.6.3 组合使用

在实际项目中，可以根据需要组合多种架构：

```python
class HybridAgent:
    """组合多种架构的混合Agent"""
    
    def __init__(self):
        self.react = ReActAgent()
        self.planner = PlanExecutor()
        self.reflection = ReflexionAgent()
    
    def select_architecture(self, task):
        """根据任务选择架构"""
        if self.is_simple_task(task):
            return self.react
        elif self.is_complex_planning(task):
            return self.planner
        elif self.is_learning_task(task):
            return self.reflection
        else:
            return self.react  # 默认
```

## 本章小结

本章介绍了Agent的核心架构设计模式。

**感知-思考-行动循环**是Agent的基础运行机制。一个完整的Agent包含规划器、记忆、工具、执行器和评估器等组件。

**ReAct架构**将推理和行动紧密结合，适合通用问答和需要透明推理过程的场景。**Plan-and-Execute**先规划后执行，适合复杂多步骤任务。**Reflexion**引入自我反思机制，适合需要从错误中学习的长程任务。**Tree-of-Thoughts**探索多个推理路径，适合组合优化问题。

在实际开发中，需要根据任务复杂度、透明度要求、计算成本等因素选择合适的架构，也可以组合使用多种模式。

## 思考题

1. ReAct架构和Plan-and-Execute架构的核心区别是什么？分别适合什么场景？
2. Reflexion架构如何实现"从错误中学习"？这种机制在实际应用中有什么挑战？
3. Tree-of-Thoughts的"剪枝"策略对最终结果有什么影响？如何设计好的评估函数？

## 实践作业

**基础任务**：使用LangChain实现一个简单的ReAct Agent，能够调用搜索工具回答问题。

**进阶任务**：实现一个Plan-and-Execute Agent，支持在执行过程中根据结果动态调整计划。

## 延伸阅读

1. **[入门]** [ReAct: Synergizing Reasoning and Acting](https://arxiv.org/abs/2210.03629)
2. **[进阶]** [Tree of Thoughts: Deliberate Problem Solving](https://arxiv.org/abs/2305.08291)
3. **[高级]** [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366)
