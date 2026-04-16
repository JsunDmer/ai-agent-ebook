# 第12章 Agent自主学习与自我进化

> 本章目标：理解Agent从静态到动态的演进，掌握经验学习、自我改进、知识蒸馏等技术，能够构建具有学习能力的Agent系统

## 12.1 从静态到动态的Agent

### 12.1.1 核心问题

传统Agent是**静态的**——它的能力在训练时就固定了：

```
静态Agent:
  输入 → 固定行为 → 输出
  (无法从经验中学习和改进)
```

**静态Agent的问题**：
1. 无法适应新环境
2. 重复犯同样的错误
3. 知识不会累积
4. 每次都是从头开始

### 12.1.2 愿景：自我进化Agent

**动态Agent**可以从经验中学习：

```
动态Agent:
  输入 → 行为 → 反馈 → 学习 → 改进
  (持续从经验中进化)
```

### 12.1.3 学习层次

```
┌─────────────────────────────────────────────┐
│           Agent学习层次                      │
├─────────────────────────────────────────────┤
│                                             │
│  L4: 元学习 (Learn to Learn)               │
│     - 学习如何学习                           │
│     - 快速适应新任务                         │
│                                             │
│  L3: 持续学习 (Continuous Learning)        │
│     - 边做边学                               │
│     - 不遗忘旧技能                           │
│                                             │
│  L2: 经验学习 (Experience Learning)        │
│     - 从成功/失败中学习                      │
│     - 积累经验教训                           │
│                                             │
│  L1: 零样本泛化 (Zero-shot Generalization) │
│     - 泛化到新任务                           │
│     - 基础能力                               │
│                                             │
└─────────────────────────────────────────────┘
```

## 12.2 经验学习机制

### 12.2.1 经验回放

```python
class ExperienceReplay:
    """经验回放"""
    
    def __init__(self, capacity=10000):
        self.capacity = capacity
        self.buffer = []
        self.position = 0
    
    def push(self, state, action, reward, next_state, done):
        """添加经验"""
        
        if len(self.buffer) < self.capacity:
            self.buffer.append(None)
        
        self.buffer[self.position] = (state, action, reward, next_state, done)
        self.position = (self.position + 1) % self.capacity
    
    def sample(self, batch_size):
        """采样经验"""
        return random.sample(self.buffer, batch_size)
    
    def __len__(self):
        return len(self.buffer)
```

### 12.2.2 少样本自适应

**少样本学习**让Agent快速适应新任务：

```python
class FewShotLearner:
    """少样本学习"""
    
    def __init__(self, llm, examples):
        self.llm = llm
        self.examples = examples  # 少量示例
    
    def adapt(self, task, new_examples):
        """自适应新任务"""
        
        # 构建少样本Prompt
        prompt = self._build_prompt(task, new_examples)
        
        # 获得适应后的能力
        response = self.llm.invoke(prompt)
        
        return response.content
    
    def _build_prompt(self, task, examples):
        """构建Prompt"""
        
        example_text = "\n\n".join([
            f"输入: {ex['input']}\n输出: {ex['output']}"
            for ex in examples
        ])
        
        return f"""
        任务: {task}
        
        示例:
        {example_text}
        
        学习以上模式，处理新输入:
        """
```

### 12.2.3 Voyager案例

**Voyager**是一个著名的自主学习Agent，在Minecraft游戏中表现出色：

```python
class VoyagerAgent:
    """Voyager风格Agent"""
    
    def __init__(self, llm, skill_library):
        self.llm = llm
        self.skill_library = skill_library  # 技能库
    
    def learn_skill(self, task):
        """学习新技能"""
        
        # 1. 尝试当前技能
        success = self._try_current_skills(task)
        
        if not success:
            # 2. 生成新技能代码
            new_skill = self._generate_skill(task)
            
            # 3. 在环境中验证
            if self._verify_skill(new_skill):
                # 4. 加入技能库
                self.skill_library.add(new_skill)
                
                return True
        
        return False
    
    def _verify_skill(self, skill):
        """在环境中验证技能"""
        
        # 简化实现
        for attempt in range(3):
            result = self.execute_skill(skill)
            
            if result.success:
                return True
        
        return False
```

## 12.3 自我改进循环

### 12.3.1 Generate-Evaluate-Improve

```python
class SelfImproveLoop:
    """自我改进循环"""
    
    def __init__(self, llm, evaluator):
        self.llm = llm
        self.evaluator = evaluator
        self.history = []
    
    def improve(self, task, initial_solution):
        """自我改进"""
        
        current = initial_solution
        best = initial_solution
        best_score = self._evaluate(task, current)
        
        for iteration in range(5):
            # 1. 生成改进
            improved = self._generate_improvement(task, current)
            
            # 2. 评估
            score = self._evaluate(task, improved)
            
            # 3. 更新最佳
            if score > best_score:
                best = improved
                best_score = score
            
            current = improved
            
            # 记录历史
            self.history.append({
                "iteration": iteration,
                "solution": current,
                "score": score
            })
        
        return best, best_score
    
    def _generate_improvement(self, task, current):
        """生成改进"""
        
        prompt = f"""
        任务：{task}
        
        当前解法：
        {current}
        
        请分析当前解法的问题，并给出改进版本：
        """
        
        return self.llm.invoke(prompt).content
    
    def _evaluate(self, task, solution):
        """评估"""
        
        return self.evaluator.evaluate(task, solution)
```

### 12.3.2 Self-Play

**Self-Play**让Agent与自己对抗学习：

```python
class SelfPlayAgent:
    """自我对弈学习"""
    
    def __init__(self, llm):
        self.llm = llm
        self.policy = {}
    
    def play(self, game_state):
        """对弈"""
        
        # 当前策略
        move = self.policy.get(game_state)
        
        if not move:
            # 新状态，探索
            move = self._explore(game_state)
        
        return move
    
    def learn_from_game(self, game_history):
        """从对局学习"""
        
        # 分析对局
        analysis = self._analyze_game(game_history)
        
        # 更新策略
        for state, move, outcome in game_history:
            if outcome == "win":
                # 强化
                self.policy[state] = move
            elif outcome == "lose":
                # 避免
                del self.policy[state]
    
    def _analyze_game(self, game_history):
        """分析对局"""
        
        prompt = f"""
        分析以下对局，找出关键决策点：
        {game_history}
        
        给出分析：
        """
        
        return self.llm.invoke(prompt).content
```

### 12.3.3 Constitutional AI

**Constitutional AI**通过规则指导Agent改进：

```python
class ConstitutionalAI:
    """宪法AI"""
    
    def __init__(self, llm, principles):
        self.llm = llm
        self.principles = principles  # 原则列表
    
    def critique_and_revise(self, response):
        """批评和修改"""
        
        # 1. 批评
        critique = self._critique(response)
        
        # 2. 如果有问题，修改
        if critique["has_issues"]:
            revised = self._revise(response, critique)
            return revised
        
        return response
    
    def _critique(self, response):
        """批评响应"""
        
        principles_text = "\n".join([
            f"- {p}" for p in self.principles
        ])
        
        prompt = f"""
        根据以下原则，批评响应：
        
        原则：
        {principles_text}
        
        响应：{response}
        
        是否有违反原则的地方？如果有，具体指出：
        """
        
        result = self.llm.invoke(prompt)
        
        return {
            "has_issues": "有" in result.content or "违反" in result.content,
            "issues": result.content
        }
    
    def _revise(self, response, critique):
        """修改响应"""
        
        prompt = f"""
        修改以下响应，消除问题：
        
        原始响应：{response}
        
        问题：{critique['issues']}
        
        修改后：
        """
        
        return self.llm.invoke(prompt).content
```

## 12.4 知识蒸馏与迁移

### 12.4.1 大模型到小模型

```python
class KnowledgeDistillation:
    """知识蒸馏"""
    
    def __init__(self, teacher_model, student_model):
        self.teacher = teacher_model
        self.student = student_model
        self.temperature = 2.0
    
    def distill(self, dataset):
        """蒸馏"""
        
        for batch in dataset:
            # 教师预测
            teacher_logits = self.teacher(batch)
            
            # 学生预测
            student_logits = self.student(batch)
            
            # 蒸馏损失
            loss = self._distillation_loss(
                student_logits,
                teacher_logits,
                temperature=self.temperature
            )
            
            # 更新学生
            self.student.update(loss)
    
    def _distillation_loss(self, student_logits, teacher_logits, temperature):
        """蒸馏损失"""
        
        # 软标签损失
        soft_teacher = F.softmax(teacher_logits / temperature, dim=-1)
        soft_student = F.log_softmax(student_logits / temperature, dim=-1)
        
        loss_soft = F.kl_div(soft_student, soft_teacher, reduction='batchmean')
        
        # 加权
        loss = temperature ** 2 * loss_soft
        
        return loss
```

### 12.4.2 跨任务迁移

```python
class TaskTransfer:
    """跨任务迁移"""
    
    def __init__(self, source_agent, target_tasks):
        self.source = source_agent
        self.target_tasks = target_tasks
    
    def transfer(self, target_task):
        """迁移到新任务"""
        
        # 1. 提取源任务知识
        source_knowledge = self.source.extract_knowledge()
        
        # 2. 适配目标任务
        adapted = self._adapt_knowledge(source_knowledge, target_task)
        
        # 3. 微调
        self._fine_tune(adapted, target_task)
    
    def _adapt_knowledge(self, knowledge, task):
        """适配知识"""
        
        prompt = f"""
        将以下知识适配到新任务：
        
        源知识：{knowledge}
        
        目标任务：{task}
        
        适配后的知识：
        """
        
        return self.llm.invoke(prompt).content
```

### 12.4.3 多Agent知识共享

```python
class MultiAgentKnowledgeSharing:
    """多Agent知识共享"""
    
    def __init__(self, agents):
        self.agents = agents
        self.knowledge_base = {}
    
    def share_knowledge(self, agent_id):
        """共享知识"""
        
        agent = self.agents[agent_id]
        
        # 提取知识
        knowledge = agent.extract_experience()
        
        # 存入知识库
        self.knowledge_base[agent_id] = knowledge
        
        # 广播给其他Agent
        for other_id, other_agent in self.agents.items():
            if other_id != agent_id:
                other_agent.ingest_knowledge(knowledge)
    
    def query_knowledge(self, task):
        """查询知识"""
        
        # 语义搜索
        results = self._semantic_search(task)
        
        return results
```

## 12.5 实战：能从经验中学习的Agent

### 12.5.1 系统架构

```python
class LearningAgent:
    """具有学习能力的Agent"""
    
    def __init__(self, config):
        self.llm = config.llm
        self.memory = ExperienceMemory(config.memory_size)
        self.learner = SelfImproveLoop(config.llm, config.evaluator)
        self.policy = Policy()
    
    def run(self, task):
        """运行任务"""
        
        # 1. 尝试当前策略
        result = self._execute_with_policy(task)
        
        # 2. 评估结果
        success = self._evaluate_result(task, result)
        
        # 3. 记录经验
        self.memory.add(task, result, success)
        
        # 4. 如果失败，尝试学习改进
        if not success:
            self._learn_from_failure(task, result)
        
        return result
    
    def _learn_from_failure(self, task, failed_result):
        """从失败中学习"""
        
        # 获取相似任务的经验
        similar_experiences = self.memory.get_similar(task)
        
        # 尝试改进
        improved_solution = self.learner.improve(
            task,
            failed_result,
            similar_experiences
        )
        
        # 测试改进方案
        if self._test_solution(improved_solution):
            # 更新策略
            self.policy.update(task, improved_solution)
        
        return improved_solution
```

### 12.5.2 完整流程

```python
# 使用示例

# 初始化
config = LearningAgentConfig(
    llm=OpenAILLM("gpt-4"),
    memory_size=1000
)

agent = LearningAgent(config)

# 任务列表
tasks = [
    "分析销售数据并生成报告",
    "写一个排序算法",
    "翻译这段英文",
    "解释量子计算原理"
]

# 运行多轮
for task in tasks:
    result = agent.run(task)
    print(f"任务: {task}")
    print(f"结果: {result[:100]}...")
    print("---")

# 检查学习效果
print(f"记忆库大小: {len(agent.memory)}")
print(f"策略数量: {len(agent.policy)}")
```

### 12.5.3 评估与监控

```python
class LearningMetrics:
    """学习指标"""
    
    def __init__(self):
        self.metrics = {
            "success_rate": [],
            "learning_iterations": [],
            "policy_updates": [],
            "memory_size": []
        }
    
    def record(self, success, iterations, policy_updated, memory_size):
        """记录指标"""
        
        self.metrics["success_rate"].append(1 if success else 0)
        self.metrics["learning_iterations"].append(iterations)
        self.metrics["policy_updates"].append(1 if policy_updated else 0)
        self.metrics["memory_size"].append(memory_size)
    
    def get_summary(self):
        """获取摘要"""
        
        return {
            "avg_success_rate": np.mean(self.metrics["success_rate"]),
            "total_learning": sum(self.metrics["learning_iterations"]),
            "policy_updates": sum(self.metrics["policy_updates"]),
            "final_memory_size": self.metrics["memory_size"][-1]
        }
```

## 本章小结

本章介绍了Agent的自主学习与自我进化能力。

**静态vs动态Agent**：静态Agent的能力在训练时固定，无法从经验中学习；动态Agent可以持续从经验中学习和改进。

**经验学习**：包括经验回放、少样本自适应、Voyager风格的技能学习等机制，让Agent能够从实践经历中获取知识。

**自我改进循环**：Generate-Evaluate-Improve模式让Agent能够迭代改进自己的输出；Self-Play让Agent通过与自己对抗学习；Constitutional AI通过规则指导Agent行为。

**知识迁移**：包括大模型到小模型的知识蒸馏、跨任务迁移、多Agent知识共享等技术，实现知识的传递和复用。

**实战系统**：通过一个完整的学习Agent实现，展示如何将各种学习机制整合在一起，实现真正能够从经验中学习和进化的Agent。

## 思考题

1. 如何平衡探索（尝试新方法）和利用（使用已知的有效方法）？
2. 在多Agent系统中，学习到的知识如何有效地在Agent之间共享？
3. 如何防止Agent在学习过程中产生"灾难性遗忘"？

## 实践作业

**基础任务**：实现一个简单的自我改进Agent，能够在任务失败时尝试改进方案。

**进阶任务**：构建一个包含多个专业Agent的学习系统，支持知识共享和跨任务迁移。

## 延伸阅读

1. **[入门]** [Voyager: An Open Agent](https://arxiv.org/abs/2305.16291)
2. **[进阶]** [Constitutional AI: Harmlessness](https://arxiv.org/abs/2212.08073)
3. **[高级]** [Self-Refining Language Models](https://arxiv.org/abs/2305.14167)
