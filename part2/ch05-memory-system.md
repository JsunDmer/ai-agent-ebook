# 第5章 记忆系统设计

> 本章目标：理解Agent记忆机制的核心概念，掌握短期记忆、长期记忆、经验记忆的实现方法，能够设计完整的多层次记忆系统

## 5.1 为什么需要记忆

### 5.1.1 人类记忆的启示

人类大脑拥有复杂而高效的记忆系统：

| 记忆类型 | 持续时间 | 容量 | 特点 |
|----------|----------|------|------|
| **感觉记忆** | 毫秒级 | 大 | 原始感官输入 |
| **短期记忆** | 秒-分钟 | 7±2个组块 | 工作记忆 |
| **长期记忆** | 永久 | 无限 | 语义记忆+情景记忆 |

### 5.1.2 Agent为什么需要记忆

与LLM的"无状态"特性相比，Agent需要在多轮交互中保持一致性：

**无状态的问题**：
```
用户: 我的名字是张三
Agent: 好的，张三

用户: 我叫什么？
Agent: 不知道（丢失了之前的上下文）
```

**有状态的优势**：
```
用户: 我的名字是张三
Agent: 好的，张三，我记住了

用户: 我叫什么？
Agent: 你叫张三（记忆系统保留了信息）
```

### 5.1.3 记忆在Agent中的角色

```
┌────────────────────────────────────────────────────┐
│                   Agent Memory                      │
├────────────────────────────────────────────────────┤
│                                                     │
│  ┌─────────────┐    ┌─────────────┐                │
│  │  短期记忆   │ ↔  │  对话历史   │ ← 当前对话    │
│  │(Context)   │    │  用户偏好   │                │
│  └─────────────┘    └─────────────┘                │
│         ↓                  ↓                        │
│  ┌─────────────┐    ┌─────────────┐                │
│  │  长期记忆   │ ↔  │  知识存储   │ ← 跨会话      │
│  │(Knowledge) │    │  经验总结   │                │
│  └─────────────┘    └─────────────┘                │
│                                                     │
└────────────────────────────────────────────────────┘
```

## 5.2 短期记忆

### 5.2.1 Buffer Memory（缓冲区记忆）

最简单的记忆方式，直接保存最近的对话：

```python
class BufferMemory:
    """缓冲区记忆 - 保存最近N条消息"""
    
    def __init__(self, window_size=10):
        self.window_size = window_size
        self.messages = []
    
    def add(self, message):
        """添加消息"""
        self.messages.append(message)
        # 保持窗口大小
        if len(self.messages) > self.window_size:
            self.messages.pop(0)
    
    def get_messages(self):
        """获取所有消息"""
        return self.messages
    
    def get_context(self):
        """构建上下文字符串"""
        return "\n".join([
            f"{m['role']}: {m['content']}" 
            for m in self.messages
        ])
```

### 5.2.2 Summary Memory（摘要记忆）

将历史对话压缩为摘要，减少Token消耗：

```python
from langchain.memory import ConversationSummaryMemory
from langchain.chat_models import ChatOpenAI

llm = ChatOpenAI(model="gpt-4")
memory = ConversationSummaryMemory(
    llm=llm,
    max_token_limit=1000
)

# 添加消息
memory.save_context(
    {"input": "你好，我叫张三"},
    {"output": "你好张三，很高兴认识你"}
)

# 获取记忆
summary = memory.load_memory_variables({})
# {'history': 'Human introduced themselves as Zhang San...'}
```

### 5.2.3 Window Memory（窗口记忆）

只保留最近K个token的记忆，平衡上下文长度和信息量：

```python
class WindowMemory:
    """滑动窗口记忆"""
    
    def __init__(self, max_tokens=2000):
        self.max_tokens = max_tokens
        self.messages = []
    
    def add(self, message):
        """添加消息，自动裁剪"""
        self.messages.append(message)
        self._prune()
    
    def _prune(self):
        """裁剪到token限制"""
        while self.get_token_count() > self.max_tokens:
            # 移除最旧的消息
            self.messages.pop(0)
    
    def get_token_count(self):
        """计算token数量"""
        # 简化计算：字符数/4
        return sum(len(m['content']) // 4 for m in self.messages)
```

### 5.2.4 短期记忆对比

| 类型 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| **Buffer** | 简单直接 | Token消耗大 | 短对话 |
| **Summary** | 压缩信息 | 可能丢失细节 | 长对话 |
| **Window** | 精确控制 | 可能截断话题 | 资源受限场景 |

## 5.3 长期记忆

### 5.3.1 向量记忆（Vector Memory）

使用向量数据库存储记忆，通过语义检索：

```python
from langchain.vectorstores import Chroma
from langchain.embeddings import OpenAIEmbeddings

class VectorMemory:
    """向量记忆系统"""
    
    def __init__(self, collection_name="memory"):
        self.embeddings = OpenAIEmbeddings()
        self.vectorstore = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings
        )
        self.memory_id = "user_memory"
    
    def add(self, content, metadata=None):
        """添加记忆"""
        self.vectorstore.add_texts(
            texts=[content],
            metadatas=[metadata or {}],
            ids=[self.memory_id]
        )
    
    def search(self, query, top_k=3):
        """语义检索"""
        return self.vectorstore.similarity_search(
            query=query,
            k=top_k
        )
    
    def delete(self):
        """删除记忆"""
        self.vectorstore.delete_collection()
```

### 5.3.2 知识图谱记忆

使用知识图谱存储结构化关系：

```python
from py2neo import Graph

class KnowledgeGraphMemory:
    """知识图谱记忆"""
    
    def __init__(self, uri, user, password):
        self.graph = Graph(uri, auth=(user, password))
    
    def add_entity(self, name, entity_type, properties):
        """添加实体"""
        self.graph.nodes.create(
            name=name,
            type=entity_type,
            **properties
        )
    
    def add_relation(self, from_entity, to_entity, relation_type):
        """添加关系"""
        self.graph.relationships.create(
            relation_type,
            from_entity,
            to_entity
        )
    
    def query(self, cypher):
        """查询"""
        return self.graph.run(cypher).data()
    
    def search_by_relation(self, entity, relation_type):
        """按关系检索"""
        query = f"""
        MATCH (a)-[:{relation_type}]->(b)
        WHERE a.name = '{entity}'
        RETURN b
        """
        return self.query(query)
```

### 5.3.3 关系型记忆

使用传统数据库存储结构化信息：

```python
import sqlite3

class RelationalMemory:
    """关系型记忆"""
    
    def __init__(self, db_path="memory.db"):
        self.conn = sqlite3.connect(db_path)
        self._init_tables()
    
    def _init_tables(self):
        """初始化表"""
        cursor = self.conn.cursor()
        
        # 用户信息表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                user_id TEXT PRIMARY KEY,
                name TEXT,
                preferences TEXT,
                created_at TIMESTAMP
            )
        """)
        
        # 对话历史表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                message TEXT,
                response TEXT,
                timestamp TIMESTAMP
            )
        """)
        
        self.conn.commit()
    
    def save_user_info(self, user_id, name, preferences):
        """保存用户信息"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO user_profile 
            VALUES (?, ?, ?, datetime('now'))
        """, (user_id, name, preferences))
        self.conn.commit()
```

### 5.3.4 长期记忆对比

| 类型 | 优点 | 适用场景 | 缺点 |
|------|------|----------|------|
| **向量记忆** | 语义检索、扩展性强 | 非结构化信息 | 需要向量数据库 |
| **知识图谱** | 关系明确、可推理 | 结构化知识 | 实现复杂 |
| **关系型** | 查询灵活、事务支持 | 用户信息、状态 | 需要schema设计 |

## 5.4 经验与反思记忆

### 5.4.1 经验记忆

存储Agent的成功/失败经验，供后续参考：

```python
class ExperienceMemory:
    """经验记忆 - 存储成功/失败经验"""
    
    def __init__(self, vectorstore):
        self.vectorstore = vectorstore
    
    def add_experience(self, task, approach, result, success):
        """添加经验"""
        content = f"""
        任务: {task}
        方法: {approach}
        结果: {result}
        成功: {success}
        """
        
        metadata = {
            "task_type": self.categorize(task),
            "success": success,
            "result": result[:100]  # 截断
        }
        
        self.vectorstore.add_texts(
            texts=[content],
            metadatas=[metadata]
        )
    
    def search_experience(self, task, limit=5):
        """搜索相关经验"""
        return self.vectorstore.similarity_search(
            query=task,
            k=limit
        )
```

### 5.4.2 反思记忆

定期对经验进行总结和反思：

```python
class ReflectionMemory:
    """反思记忆"""
    
    def __init__(self, llm, experience_memory):
        self.llm = llm
        self.experience_memory = experience_memory
    
    def reflect(self, time_period="daily"):
        """生成反思"""
        # 获取近期经验
        experiences = self.experience_memory.get_recent(time_period)
        
        # 生成反思
        prompt = f"""
        基于以下经验，进行反思总结：
        {experiences}
        
        请分析：
        1. 成功的模式是什么？
        2. 失败的常见原因？
        3. 可以改进的地方？
        """
        
        reflection = self.llm.invoke(prompt)
        
        # 保存反思结果
        self.experience_memory.add_reflection(reflection)
        
        return reflection
```

## 5.5 记忆检索优化

### 5.5.1 相关性检索

基础相似度检索：

```python
def relevance_retrieval(query, memory, top_k=5):
    """相关性检索"""
    results = memory.search(query, top_k)
    
    # 过滤低相关性结果
    filtered = [r for r in results if r.score > 0.7]
    return filtered
```

### 5.5.2 时效性加权

考虑信息的时间新鲜度：

```python
import time
from datetime import datetime

class TimeWeightedMemory:
    """时间加权记忆"""
    
    def __init__(self, vectorstore, decay_rate=0.01):
        self.vectorstore = vectorstore
        self.decay_rate = decay_rate
    
    def search(self, query, top_k=5):
        """时间加权搜索"""
        results = self.vectorstore.similarity_search_with_score(
            query, k=top_k*2
        )
        
        # 计算时间衰减权重
        weighted_results = []
        for doc, score in results:
            # 获取时间戳
            timestamp = doc.metadata.get('timestamp', time.time())
            age_days = (time.time() - timestamp) / 86400
            
            # 指数衰减
            weight = math.exp(-self.decay_rate * age_days)
            adjusted_score = score * weight
            
            weighted_results.append((doc, adjusted_score))
        
        # 排序并返回top_k
        weighted_results.sort(key=lambda x: x[1], reverse=True)
        return [r[0] for r in weighted_results[:top_k]]
```

### 5.5.3 重要性加权

根据信息重要性调整权重：

```python
class ImportanceWeightedMemory:
    """重要性加权记忆"""
    
    def __init__(self, llm, vectorstore):
        self.llm = llm
        self.vectorstore = vectorstore
    
    def calculate_importance(self, content):
        """计算重要性"""
        prompt = f"""
        评估以下信息的重要性（1-10分）：
        {content}
        
        只输出数字：
        """
        
        result = self.llm.invoke(prompt).strip()
        try:
            return int(result)
        except:
            return 5  # 默认值
    
    def search(self, query, top_k=5):
        """重要性加权搜索"""
        results = self.vectorstore.similarity_search(query, k=top_k*2)
        
        # 重新排序
        scored = []
        for doc in results:
            importance = self.calculate_importance(doc.page_content)
            similarity = doc.metadata.get('similarity', 1.0)
            # 综合评分 = 相似度 × 重要性
            score = similarity * (1 + importance / 10)
            scored.append((doc, score))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        return [r[0] for r in scored[:top_k]]
```

## 5.6 实战：多层次记忆系统完整实现

### 5.6.1 系统架构

```python
class MultiLevelMemory:
    """多层次记忆系统"""
    
    def __init__(self, config):
        # 短期记忆
        self.short_term = WindowMemory(
            max_tokens=config.short_term_tokens
        )
        
        # 长期记忆（向量数据库）
        self.long_term = VectorMemory(
            collection_name=config.collection
        )
        
        # 经验记忆
        self.experience = ExperienceMemory(
            vectorstore=self.long_term.vectorstore
        )
        
        # 当前用户信息
        self.user_profile = {}
    
    def add_message(self, role, content):
        """添加对话消息"""
        self.short_term.add({
            "role": role,
            "content": content
        })
        
        # 更新用户画像
        if role == "user":
            self._update_user_profile(content)
    
    def search(self, query):
        """综合搜索"""
        # 1. 搜索短期记忆
        recent = self.short_term.get_messages()
        recent_context = [m for m in recent if query.lower() in m['content'].lower()]
        
        # 2. 搜索长期记忆
        long_term_results = self.long_term.search(query)
        
        # 3. 搜索经验
        experiences = self.experience.search_experience(query)
        
        return {
            "recent": recent_context,
            "long_term": long_term_results,
            "experiences": experiences,
            "user_profile": self.user_profile
        }
```

### 5.6.2 完整使用示例

```python
# 初始化
config = MemoryConfig(
    short_term_tokens=2000,
    collection="agent_memory"
)
memory = MultiLevelMemory(config)

# 模拟对话
conversations = [
    ("user", "我是一名Python开发者"),
    ("assistant", "好的，我记住了你是Python开发者"),
    ("user", "我喜欢机器学习"),
    ("assistant", "机器学习是个很有趣的领域"),
    ("user", "我最近在做什么项目？"),
]

for role, content in conversations:
    memory.add_message(role, content)

# 搜索记忆
query = "我的专业背景是什么？"
results = memory.search(query)

print("=== 搜索结果 ===")
print(f"用户画像: {results['user_profile']}")
print(f"相关经验: {results['experiences']}")
```

## 本章小结

本章介绍了Agent记忆系统的设计与实现。

**为什么需要记忆**：与LLM的无状态特性相比，Agent需要在多轮交互中保持一致性，提供个性化服务。

**短期记忆**：包括缓冲区记忆、摘要记忆和窗口记忆，用于保存当前对话的上下文信息。需要在信息完整性和Token消耗之间取得平衡。

**长期记忆**：包括向量记忆、知识图谱和关系型记忆，用于跨会话存储知识和用户信息。向量记忆适合非结构化信息，知识图谱适合结构化关系。

**经验与反思记忆**：让Agent从成功和失败经验中学习，不断改进。

**记忆检索优化**：需要综合考虑相关性、时效性和重要性。

最后，通过一个完整的多层次记忆系统实现，将各种记忆类型整合在一起，为Agent提供完整的记忆能力。

## 思考题

1. 如何判断短期记忆应该保存多少内容？有哪些因素需要考虑？
2. 长期记忆中的向量检索和关系型检索分别适合什么场景？能否结合使用？
3. 经验记忆如何帮助Agent避免重复犯错？反思机制的实现有哪些挑战？

## 实践作业

**基础任务**：使用LangChain的Memory模块实现一个对话机器人，支持保存和检索对话历史。

**进阶任务**：实现一个多层次记忆系统，整合短期记忆、长期向量记忆和用户画像，支持综合检索。

## 延伸阅读

1. **[入门]** [LangChain Memory](https://python.langchain.com/docs/modules/memory/)
2. **[进阶]** [MemGPT: Memory for Agents](https://arxiv.org/abs/2312.09729)
3. **[高级]** [Recall: A Memory System for LLMs](https://arxiv.org/abs/2308.08493)
