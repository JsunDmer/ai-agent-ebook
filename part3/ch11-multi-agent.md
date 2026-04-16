# 第11章 多Agent协作系统

> 本章目标：理解为什么需要多Agent，掌握多Agent协作模式与通信机制，学会使用CrewAI、AutoGen等框架构建多Agent系统

## 11.1 为什么需要多Agent

### 11.1.1 单Agent瓶颈

尽管单Agent已经很强大了，但在复杂场景下会遇到瓶颈：

| 瓶颈 | 说明 | 示例 |
|------|------|------|
| **能力边界** | 一个Agent难以精通所有领域 | 写代码 vs 写文章 |
| **知识局限** | 某些专业知识无法全部掌握 | 医疗 vs 法律 |
| **注意力分散** | 多任务同时处理效果下降 | 同时做设计和开发 |
| **错误放大** | 长任务链中错误累积 | 10步任务每步90%准确率 |

### 11.1.2 专家分工优势

**多Agent通过专业化分工获得优势**：

```
单Agent:     [====== 通用 ======]
              60分代码 + 70分文案 + 65分设计

多Agent:     [专家A: 95分代码]
              + [专家B: 90分文案]
              + [专家C: 85分设计]
```

### 11.1.3 多Agent的价值

1. **专业化**：每个Agent专注特定能力
2. **可扩展性**：增加Agent即可扩展能力
3. **容错性**：单个Agent失败不影响整体
4. **并行性**：多个Agent同时工作
5. **可维护性**：单独调试和更新Agent

## 11.2 多Agent协作模式

### 11.2.1 中心化模式

```
         ┌─────────────┐
         │  协调器     │
         │ Coordinator │
         └──────┬──────┘
                │
    ┌───────────┼───────────┐
    │           │           │
    ▼           ▼           ▼
 ┌─────┐    ┌─────┐    ┌─────┐
 │Agent│    │Agent│    │Agent│
 │  A  │    │  B  │    │  C  │
 └─────┘    └─────┘    └─────┘
```

```python
class Coordinator:
    """中心化协调器"""
    
    def __init__(self, agents):
        self.agents = {agent.name: agent for agent in agents}
    
    def process(self, task):
        """协调处理任务"""
        
        # 1. 任务分解
        subtasks = self._decompose(task)
        
        results = []
        
        # 2. 分发给合适Agent
        for subtask in subtasks:
            agent = self._select_agent(subtask)
            result = agent.execute(subtask)
            results.append(result)
        
        # 3. 整合结果
        final_result = self._integrate(results)
        
        return final_result
    
    def _select_agent(self, task):
        """选择合适的Agent"""
        
        for agent in self.agents.values():
            if agent.can_handle(task):
                return agent
        
        return list(self.agents.values())[0]  # 默认
```

### 11.2.2 去中心化模式

```
   ┌─────┐      ┌─────┐      ┌─────┐
   │Agent│ ◄──► │Agent│ ◄──► │Agent│
   │  A  │      │  B  │      │  C  │
   └─────┘      └─────┘      └─────┘
        │            │            │
        └────────────┴────────────┘
              共享消息总线
```

```python
class DecentralizedMultiAgent:
    """去中心化多Agent"""
    
    def __init__(self):
        self.agents = []
        self.message_bus = MessageBus()
    
    def add_agent(self, agent):
        """添加Agent"""
        agent.message_bus = self.message_bus
        self.agents.append(agent)
    
    def process(self, task):
        """处理任务"""
        
        # 广播任务给所有Agent
        self.message_bus.publish("task", task)
        
        # 收集响应
        responses = []
        
        for agent in self.agents:
            response = agent.process(task)
            responses.append(response)
        
        # 选择最佳响应
        return self._select_best(responses)
```

### 11.2.3 层次化模式

```
           ┌─────────────────────────┐
           │    CEO Agent           │
           │  (战略决策)            │
           └───────────┬─────────────┘
                       │
        ┌──────────────┼──────────────┐
        ▼              ▼              ▼
  ┌──────────┐  ┌──────────┐  ┌──────────┐
  │ CTO      │  │ CFO     │  │ CMO     │
  │ Agent    │  │ Agent   │  │ Agent    │
  └────┬─────┘  └────┬─────┘  └────┬─────┘
       │             │             │
       ▼             ▼             ▼
  ┌─────────┐  ┌─────────┐  ┌─────────┐
  │Dev Agent│  │Fin Agent│  │Mkt Agent│
  └─────────┘  └─────────┘  └─────────┘
```

### 11.2.4 竞争模式

```
         ┌─────────────────────┐
         │    任务广播         │
         └──────────┬──────────┘
                    │
      ┌─────────────┼─────────────┐
      │             │             │
      ▼             ▼             ▼
  ┌───────┐   ┌───────┐    ┌───────┐
  │ Agent │   │ Agent │    │ Agent │
  │   A   │   │   B   │    │   C   │
  └───┬───┘   └───┬───┘    └───┬───┘
      │           │            │
      └───────────┼────────────┘
                  ▼
         ┌────────────────┐
         │   评估器      │
         │  Evaluator    │
         └────────────────┘
```

```python
class CompetitiveMultiAgent:
    """竞争式多Agent"""
    
    def __init__(self, agents, evaluator):
        self.agents = agents
        self.evaluator = evaluator
    
    def process(self, task):
        """并行处理，评估选择"""
        
        # 并行执行
        futures = []
        
        for agent in self.agents:
            future = agent.execute_async(task)
            futures.append(future)
        
        # 收集结果
        responses = [f.result() for f in futures]
        
        # 评估选择
        best = self.evaluator.evaluate(task, responses)
        
        return best
```

### 11.2.5 流水线模式

```
  ┌─────┐    ┌─────┐    ┌─────┐    ┌─────┐
  │Stage│ -> │Stage│ -> │Stage│ -> │Stage│
  │  1  │    │  2  │    │  3  │    │  4  │
  └─────┘    └─────┘    └─────┘    └─────┘
   AgentA     AgentB     AgentC     AgentD
```

```python
class PipelineMultiAgent:
    """流水线多Agent"""
    
    def __init__(self, stages):
        self.stages = stages  # [(agent, transform_fn), ...]
    
    def process(self, task):
        """流水线处理"""
        
        current = task
        
        for agent, transform in self.stages:
            # Agent处理
            result = agent.execute(current)
            
            # 转换传递给下一个Stage
            current = transform(result)
        
        return current
```

## 11.3 多Agent通信机制

### 11.3.1 消息协议

```python
from dataclasses import dataclass
from typing import Any, Optional

@dataclass
class AgentMessage:
    """Agent消息协议"""
    
    sender: str
    receiver: Optional[str]  # None表示广播
    content: Any
    message_type: str  # "task", "result", "feedback"
    metadata: dict
    timestamp: float
    
    def to_dict(self):
        return {
            "sender": self.sender,
            "receiver": self.receiver,
            "content": self.content,
            "type": self.message_type,
            "metadata": self.metadata,
            "timestamp": self.timestamp
        }
```

### 11.3.2 共享记忆

```python
class SharedMemory:
    """共享记忆"""
    
    def __init__(self):
        self.storage = {}
        self.vectorstore = None
    
    def write(self, key, value, agent_id):
        """写入"""
        
        self.storage[key] = {
            "value": value,
            "writer": agent_id,
            "timestamp": time.time()
        }
        
        # 也写入向量存储供检索
        if self.vectorstore:
            self.vectorstore.add_texts(
                texts=[str(value)],
                metadatas=[{"key": key, "agent": agent_id}]
            )
    
    def read(self, key):
        """读取"""
        return self.storage.get(key, {}).get("value")
    
    def search(self, query, top_k=5):
        """语义检索"""
        return self.vectorstore.similarity_search(query, k=top_k)
```

### 11.3.3 广播订阅

```python
class PubSub:
    """发布订阅机制"""
    
    def __init__(self):
        self.subscribers = {}
    
    def subscribe(self, topic, agent_id, callback):
        """订阅"""
        
        if topic not in self.subscribers:
            self.subscribers[topic] = []
        
        self.subscribers[topic].append({
            "agent_id": agent_id,
            "callback": callback
        })
    
    def publish(self, topic, message):
        """发布"""
        
        if topic not in self.subscribers:
            return
        
        for subscriber in self.subscribers[topic]:
            subscriber["callback"](message)
```

## 11.4 Agent角色设计

### 11.4.1 角色定义

```python
@dataclass
class AgentRole:
    """Agent角色定义"""
    
    name: str
    description: str
    capabilities: list[str]
    constraints: list[str]
    workflow: str  # 角色工作流程
    
    def to_prompt(self) -> str:
        """转换为Prompt"""
        
        return f"""
        你是{self.name}。
        
        角色描述：{self.description}
        
        能力范围：
        {chr(10).join(f"- {cap}" for cap in self.capabilities)}
        
        约束条件：
        {chr(10).join(f"- {con}" for con in self.constraints)}
        
        工作流程：{self.workflow}
        """
```

### 11.4.2 关系定义

```python
@dataclass
class AgentRelation:
    """Agent关系定义"""
    
    from_agent: str
    to_agent: str
    relation_type: str  # "reports_to", "collaborates_with", "supervises"
    communication_protocol: str

class RoleSystem:
    """角色系统"""
    
    def __init__(self):
        self.roles = {}
        self.relations = {}
    
    def add_role(self, role: AgentRole):
        self.roles[role.name] = role
    
    def add_relation(self, relation: AgentRelation):
        key = (relation.from_agent, relation.to_agent)
        self.relations[key] = relation
    
    def get_supervisor(self, agent_name: str) -> Optional[str]:
        """获取上级"""
        
        for (from_a, to_a), rel in self.relations.items():
            if from_a == agent_name and rel.relation_type == "reports_to":
                return to_a
        
        return None
```

### 11.4.3 动态角色分配

```python
class DynamicRoleAssigner:
    """动态角色分配"""
    
    def __init__(self, agent_pool):
        self.agent_pool = agent_pool
    
    def assign_role(self, task, available_agents):
        """根据任务动态分配角色"""
        
        # 分析任务需求
        requirements = self._analyze_requirements(task)
        
        # 选择最合适的Agent
        scores = []
        
        for agent in available_agents:
            score = self._match_score(agent, requirements)
            scores.append((agent, score))
        
        # 返回得分最高的
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[0][0]
    
    def _match_score(self, agent, requirements):
        """匹配度评分"""
        
        score = 0
        
        for req in requirements:
            if req in agent.capabilities:
                score += 10
        
        return score
```

### 11.4.4 冲突仲裁

```python
class ConflictResolver:
    """冲突解决"""
    
    def __init__(self, arbitration_llm):
        self.llm = arbitration_llm
    
    def resolve(self, conflicts: list[tuple]):
        """解决冲突"""
        
        resolutions = []
        
        for agent_a, agent_b, conflict in conflicts:
            resolution = self._arbitrate(agent_a, agent_b, conflict)
            resolutions.append(resolution)
        
        return resolutions
    
    def _arbitrate(self, agent_a, agent_b, conflict):
        """仲裁"""
        
        prompt = f"""
        解决以下冲突：
        
        Agent A ({agent_a.name}): {agent_a.response}
        Agent B ({agent_b.name}): {agent_b.response}
        
        冲突点：{conflict}
        
        请给出仲裁结果和理由：
        """
        
        result = self.llm.invoke(prompt)
        
        return {
            "winner": self._extract_winner(result),
            "reasoning": result.content
        }
```

## 11.5 多Agent框架实战

### 11.5.1 CrewAI

```python
from crewai import Agent, Task, Crew

# 定义Agent
researcher = Agent(
    role="Research Analyst",
    goal="Find the most relevant information",
    backstory="Expert at finding and analyzing information",
    verbose=True
)

writer = Agent(
    role="Content Writer",
    goal="Create compelling content",
    backstory="Skilled writer with expertise in marketing",
    verbose=True
)

# 定义Task
research_task = Task(
    description="Research AI trends in 2024",
    agent=researcher,
    expected_output="Comprehensive research report"
)

write_task = Task(
    description="Write an article about AI trends",
    agent=writer,
    expected_output="Marketing article"
)

# 创建Crew
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    process="sequential"  # 或 "hierarchical"
)

# 执行
result = crew.kickoff()
```

### 11.5.2 AutoGen

```python
from autogen import ConversableAgent, GroupChat, GroupChatManager

# 创建Agent
assistant = ConversableAgent(
    name="Assistant",
    system_message="You are a helpful assistant.",
    llm_config={"model": "gpt-4"}
)

critic = ConversableAgent(
    name="Critic",
    system_message="You review and critique content.",
    llm_config={"model": "gpt-4"}
)

# 创建组聊
group_chat = GroupChat(
    agents=[assistant, critic],
    messages=[],
    max_round=5
)

# 创建Manager
manager = GroupChatManager(
    groupchat=group_chat,
    llm_config={"model": "gpt-4"}
)

# 启动对话
assistant.initiate_chat(
    manager,
    message="请写一首关于春天的诗，然后让批评家评价"
)
```

### 11.5.3 LangGraph

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict

# 定义状态
class AgentState(TypedDict):
    messages: list
    current_agent: str
    task_status: str

# 创建图
graph = StateGraph(AgentState)

# 添加节点
graph.add_node("researcher", research_agent)
graph.add_node("writer", writer_agent)
graph.add_node("reviewer", reviewer_agent)

# 添加边
graph.add_edge("__start__", "researcher")
graph.add_edge("researcher", "writer")
graph.add_edge("writer", "reviewer")
graph.add_edge("reviewer", END)

# 编译
app = graph.compile()

# 执行
result = app.invoke({
    "messages": ["写一篇关于AI的文章"],
    "current_agent": "researcher",
    "task_status": "in_progress"
})
```

## 11.6 实战：AI软件开发团队

### 11.6.1 团队组成

```python
# 软件开发Agent团队
class SoftwareDevTeam:
    """AI软件开发团队"""
    
    def __init__(self):
        self.agents = {
            "pm": ProductManagerAgent(),
            "architect": ArchitectAgent(),
            "developer": DeveloperAgent(),
            "tester": TesterAgent(),
            "reviewer": CodeReviewerAgent()
        }
    
    def develop(self, requirement):
        """开发软件"""
        
        # 1. PM分析需求
        spec = self.agents["pm"].analyze(requirement)
        
        # 2. 架构设计
        architecture = self.agents["architect"].design(spec)
        
        # 3. 开发实现
        code = self.agents["developer"].implement(architecture)
        
        # 4. 测试
        test_results = self.agents["tester"].test(code)
        
        # 5. 代码审查
        review = self.agents["reviewer"].review(code)
        
        return {
            "specification": spec,
            "architecture": architecture,
            "code": code,
            "test_results": test_results,
            "review": review
        }
```

### 11.6.2 协作流程

```
┌─────────┐    ┌────────────┐    ┌────────────┐    ┌─────────┐
│   PM    │ -> │ Architect  │ -> │ Developer  │ -> │ Tester  │
│ 需求分析  │    │  架构设计   │    │  代码实现   │    │  测试   │
└─────────┘    └────────────┘    └────────────┘    └─────────┘
      │              │                 │               │
      └──────────────┴─────────────────┴──────────────┘
                          │
                   ┌──────▼──────┐
                   │  Code Review │
                   └─────────────┘
```

## 本章小结

本章介绍了多Agent协作系统的设计与实现。

**为什么需要多Agent**：单Agent存在能力边界、知识局限、注意力分散、错误放大等瓶颈，多Agent通过专家分工可以获得更好的效果。

**协作模式**：包括中心化（协调器模式）、去中心化（对等网络）、层次化（上下级结构）、竞争（多方案选择）、流水线（顺序处理）等多种模式，各有适用场景。

**通信机制**：消息协议、共享记忆、广播订阅等机制支持Agent之间的信息交换。

**角色设计**：包括角色定义、关系定义、动态分配、冲突仲裁等完整的设计体系。

**框架实战**：CrewAI、AutoGen、LangGraph等框架提供了完整的多Agent开发能力。

**实战项目**：通过AI软件开发团队的例子，展示了多Agent协作在实际项目中的应用。

## 思考题

1. 多Agent系统中，协调器Agent失败会产生什么影响？如何设计容错机制？
2. 在去中心化模式中，如何保证Agent之间的信息一致性？
3. 如何评估多Agent系统的整体效果？有哪些关键指标？

## 实践作业

**基础任务**：使用CrewAI构建一个简单的多Agent团队，包含研究Agent和写作Agent。

**进阶任务**：实现一个完整的软件开发团队，包含PM、架构师、开发、测试、审查等角色，并模拟实际开发流程。

## 延伸阅读

1. **[入门]** [CrewAI Documentation](https://docs.crewai.com/)
2. **[进阶]** [AutoGen Framework](https://microsoft.github.io/autogen/)
3. **[高级]** [LangGraph: Multi-agent Orchestration](https://langchain-ai.github.io/langgraph/)
