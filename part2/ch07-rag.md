# 第7章 RAG技术与知识增强

> 本章目标：深入理解RAG基础原理，掌握数据处理、检索优化、生成优化的方法，了解Advanced RAG架构，能够构建生产级的RAG Pipeline

## 7.1 RAG基础

### 7.1.1 什么是RAG

**RAG（Retrieval-Augmented Generation，检索增强生成）**是将检索系统与生成模型结合的技术框架，让模型能够访问外部知识库，生成更准确、更新的回答。

```
┌─────────────────────────────────────────────────────────┐
│                      RAG流程                              │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  用户Query ──→ 检索器 ──→ 知识库 ──→ 相关文档           │
│      │                                                │
│      ↓                                                │
│  生成器 ←── 相关文档 + Query ──→ LLM                    │
│      │                                                │
│      ↓                                                │
│  生成回答                                              │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 7.1.2 为什么需要RAG

| 问题 | 传统LLM | RAG解决方案 |
|------|---------|--------------|
| **知识时效性** | 训练数据有截止日期 | 实时检索最新信息 |
| **幻觉** | 可能生成错误信息 | 基于真实文档生成 |
| **领域知识** | 缺乏特定领域知识 | 接入专业知识库 |
| **成本** | 微调成本高 | 知识库更新成本低 |

### 7.1.3 RAG vs Fine-tuning

| 维度 | RAG | Fine-tuning |
|------|-----|-------------|
| **知识更新** | 实时更新 | 需要重新训练 |
| **成本** | 低（仅检索） | 高（需要GPU） |
| **可解释性** | 高（可追溯来源） | 低（隐含在模型） |
| **适用场景** | 知识密集型 | 任务特定型 |
| **幻觉** | 较低 | 取决于训练质量 |

**选择建议**：
- 需要频繁更新知识 → RAG
- 需要特定风格/格式 → Fine-tuning
- 两者结合 → 最佳效果

## 7.2 数据处理与索引

### 7.2.1 文档加载

```python
from langchain_community.document_loaders import (
    TextLoader,
    PDFLoader,
    WebLoader,
    CSVLoader,
    NotionDirectoryLoader
)

# 文本文件
text_loader = TextLoader("document.txt")
docs = text_loader.load()

# PDF文件
pdf_loader = PDFLoader("document.pdf")
docs = pdf_loader.load()

# 网页
web_loader = WebLoader(["https://example.com/article"])
docs = web_loader.load()

# CSV文件
csv_loader = CSVLoader("data.csv")
docs = csv_loader.load()
```

### 7.2.2 文档分块

```python
from langchain.text_splitter import (
    RecursiveCharacterTextSplitter,
    TokenTextSplitter,
    MarkdownHeaderTextSplitter
)

# 递归字符分块（推荐）
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,        # 块大小
    chunk_overlap=200,      # 块间重叠
    separators=["\n\n", "\n", " ", ""]  # 分隔符优先级
)

docs = text_splitter.split_documents(documents)

# 按Token分块
token_splitter = TokenTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

docs = token_splitter.split_documents(documents)

# Markdown分块（保留结构）
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[
        ("#", "title"),
        ("##", "subtitle"),
        ("###", "section")
    ]
)

docs = markdown_splitter.split_text(markdown_text)
```

### 7.2.3 分块策略选择

| 策略 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| **固定大小** | 简单 | 可能截断语义 | 通用场景 |
| **递归分块** | 智能分割 | 调参复杂 | 最佳实践 |
| **语义分块** | 语义完整 | 计算成本高 | 高精度场景 |
| **Markdown** | 保持结构 | 依赖格式 | 技术文档 |

### 7.2.4 Embedding与向量化

```python
from langchain_community.embeddings import OpenAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings

# OpenAI Embedding（效果好，但收费）
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"  # 或 text-embedding-ada-002
)

# 本地Embedding（开源免费）
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# 生成Embedding
vector = embeddings.embed_query("你好，世界")
print(f"向量维度: {len(vector)}")  # 1536 或 384
```

### 7.2.5 向量数据库

```python
# Chroma（轻量级）
from langchain_community.vectorstores import Chroma

vectorstore = Chroma.from_documents(
    documents=docs,
    embedding=embeddings,
    collection_name="my_collection"
)

# Pinecone（云端）
from langchain_community.vectorstores import Pinecone

vectorstore = Pinecone.from_documents(
    documents=docs,
    embedding=embeddings,
    index_name="my-index"
)

# Weaviate（自托管）
from langchain_community.vectorstores import Weaviate

vectorstore = Weaviate.from_documents(
    documents=docs,
    embedding=embeddings,
    weaviate_url="http://localhost:8080"
)

# Milvus（大规模）
from langchain_community.vectorstores import Milvus

vectorstore = Milvus.from_documents(
    documents=docs,
    embedding=embeddings,
    connection_args={"host": "localhost", "port": "19530"}
)
```

### 7.2.6 完整索引流程

```python
def build_vector_index(file_path, chunk_size=1000):
    """构建向量索引的完整流程"""
    
    # 1. 加载文档
    if file_path.endswith('.pdf'):
        loader = PDFLoader(file_path)
    elif file_path.endswith('.txt'):
        loader = TextLoader(file_path)
    else:
        raise ValueError(f"不支持的文件类型: {file_path}")
    
    documents = loader.load()
    
    # 2. 分块
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=200
    )
    chunks = text_splitter.split_documents(documents)
    
    # 3. 向量化
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    
    # 4. 存入向量数据库
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="docs"
    )
    
    return vectorstore

# 使用
index = build_vector_index("document.pdf")
```

## 7.3 检索优化

### 7.3.1 查询改写

```python
class QueryRewriter:
    """查询改写 - 优化用户查询"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def rewrite(self, query):
        """改写查询"""
        prompt = f"""
        将以下查询改写为更易于检索的形式：
        原始查询: {query}
        
        要求：
        1. 保持原意
        2. 使用更精确的关键词
        3. 可以添加相关概念
        
        改写后：
        """
        
        response = self.llm.invoke(prompt)
        return response.content.strip()

# 同义词扩展
class SynonymExpansion:
    """同义词扩展"""
    
    def __init__(self, synonyms_dict):
        self.synonyms = synonyms_dict
    
    def expand(self, query):
        """扩展查询"""
        words = query.lower().split()
        expanded = set(words)
        
        for word in words:
            if word in self.synonyms:
                expanded.update(self.synonyms[word])
        
        return " ".join(expanded)
```

### 7.3.2 重排序

```python
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import CrossEncoderReranker
from langchain_community.cross_encoders import HuggingFaceCrossEncoder

# Cross-Encoder重排序（更精确但慢）
cross_encoder = HuggingFaceCrossEncoder(
    model_name="BAAI/bge-reranker-base"
)

compressor = CrossEncoderReranker(
    model=cross_encoder,
    top_k=5
)

compression_retriever = ContextualCompressionRetriever(
    base_retriever=base_retriever,
    document_compressor=compressor
)

# 使用
results = compression_retriever.invoke("你的查询")
```

### 7.3.3 元数据过滤

```python
# 添加元数据
from datetime import datetime

for i, doc in enumerate(documents):
    doc.metadata = {
        "source": "公司文档",
        "date": "2024-01-15",
        "type": "技术规范",
        "version": "1.0"
    }

# 元数据过滤
results = vectorstore.similarity_search(
    query="查询内容",
    filter={
        "$and": [
            {"type": {"$eq": "技术规范"}},
            {"date": {"$gte": "2024-01-01"}}
        ]
    }
)

# 时间衰减过滤
def time_weighted_search(query, days_threshold=30):
    """时间加权搜索"""
    from datetime import datetime, timedelta
    
    threshold = (datetime.now() - timedelta(days=days_threshold)).isoformat()
    
    results = vectorstore.similarity_search(
        query=query,
        filter={"date": {"$gte": threshold}}
    )
    
    return results
```

### 7.3.4 混合检索

```python
from langchain.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever

# 关键词检索
bm25_retriever = BM25Retriever.from_documents(documents)

# 向量检索
vector_retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

# 混合检索
ensemble_retriever = EnsembleRetriever(
    retrievers=[bm25_retriever, vector_retriever],
    weights=[0.5, 0.5]  # 权重
)

# 使用
results = ensemble_retriever.invoke("查询内容")
```

## 7.4 生成优化

### 7.4.1 Context组装

```python
def build_context(documents, max_length=3000):
    """构建上下文"""
    context_parts = []
    current_length = 0
    
    for doc in documents:
        doc_text = doc.page_content
        doc_len = len(doc_text)
        
        if current_length + doc_len > max_length:
            break
        
        # 添加来源标注
        source = doc.metadata.get('source', '未知来源')
        part = f"[来源: {source}]\n{doc_text}"
        
        context_parts.append(part)
        current_length += doc_len
    
    return "\n\n".join(context_parts)
```

### 7.4.2 引用来源

```python
class CitationGenerator:
    """引用生成器"""
    
    def generate(self, response, source_docs):
        """生成带引用的响应"""
        
        # 提取关键信息与来源映射
        citations = []
        
        for i, doc in enumerate(source_docs):
            source = doc.metadata.get('source', f'文档{i+1}')
            citations.append(f"[{i+1}] {source}")
        
        # 添加引用说明
        citation_note = "\n\n---\n参考来源:\n" + "\n".join(citations)
        
        return response + citation_note
```

### 7.4.3 拒答机制

```python
class SafeGenerator:
    """安全生成器 - 拒答无法回答的问题"""
    
    def __init__(self, llm, retriever, threshold=0.5):
        self.llm = llm
        self.retriever = retriever
        self.threshold = threshold
    
    def generate(self, query):
        """生成响应"""
        
        # 检索相关文档
        docs = self.retriever.get_relevant_documents(query)
        
        # 检查相关度
        if not docs or docs[0].metadata.get('score', 1.0) < self.threshold:
            return {
                "answer": "抱歉，我无法基于已知信息回答这个问题。",
                "sources": [],
                "answered": False
            }
        
        # 生成响应
        context = "\n\n".join([d.page_content for d in docs])
        
        prompt = f"""
        基于以下参考信息回答问题。如果信息不足以回答，请说明无法回答。
        
        参考信息:
        {context}
        
        问题: {query}
        
        回答:
        """
        
        answer = self.llm.invoke(prompt)
        
        return {
            "answer": answer.content,
            "sources": [d.metadata for d in docs],
            "answered": True
        }
```

## 7.5 高级RAG架构

### 7.5.1 Self-RAG

**Self-RAG**通过让模型自我评估是否需要检索来优化RAG效果：

```python
class SelfRAG:
    """Self-RAG实现"""
    
    def __init__(self, llm, retriever):
        self.llm = llm
        self.retriever = retriever
    
    def is_need_retrieval(self, query):
        """判断是否需要检索"""
        
        prompt = f"""
        判断以下问题是否需要检索外部知识来回答：
        
        问题: {query}
        
        回答"需要检索"或"不需要检索"：
        """
        
        response = self.llm.invoke(prompt)
        return "需要检索" in response.content
    
    def rag_gen(self, query):
        """RAG生成流程"""
        
        # 决策：是否需要检索
        if not self.is_need_retrieval(query):
            # 直接生成
            return self.llm.invoke(query).content
        
        # 检索
        docs = self.retriever.get_relevant_documents(query)
        
        # 判断每个文档是否相关
        relevant_docs = []
        for doc in docs:
            if self.is_relevant(query, doc):
                relevant_docs.append(doc)
        
        if not relevant_docs:
            return "无法找到相关信息"
        
        # 生成
        context = "\n\n".join([d.page_content for d in relevant_docs])
        prompt = f"基于以下信息回答：\n\n{context}\n\n问题：{query}"
        
        return self.llm.invoke(prompt).content
```

### 7.5.2 CRAG（Corrective RAG）

**CRAG**在生成后进行纠正：

```python
class CRAG:
    """纠正型RAG"""
    
    def __init__(self, llm, retriever):
        self.llm = llm
        self.retriever = retriever
    
    def correct(self, query, initial_response):
        """纠正生成内容"""
        
        # 验证生成内容
        prompt = f"""
        验证以下回答是否与检索到的信息一致：
        
        问题: {query}
        回答: {initial_response}
        
        如果回答中的信息与事实不符，指出具体问题：
        """
        
        correction = self.llm.invoke(prompt)
        
        # 如果需要修正，重新生成
        if "修正" in correction.content:
            # 重新检索更精确的信息
            # ...
            pass
        
        return correction.content
```

### 7.5.3 Agentic RAG

**Agentic RAG**使用Agent动态决定检索策略：

```python
from langchain.agents import AgentType, initialize_agent
from langchain.tools import Tool

class AgenticRAG:
    """Agent化RAG"""
    
    def __init__(self, llm, vectorstore):
        self.llm = llm
        self.vectorstore = vectorstore
        
        # 定义工具
        self.tools = [
            Tool(
                name="search_knowledge",
                func=self.vectorstore.similarity_search,
                description="搜索知识库"
            ),
            Tool(
                name="web_search",
                func=self.web_search,
                description="网页搜索"
            ),
            Tool(
                name="calculate",
                func=self.calculate,
                description="数学计算"
            )
        ]
        
        # 创建Agent
        self.agent = initialize_agent(
            self.tools,
            self.llm,
            AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True
        )
    
    def run(self, query):
        """运行Agentic RAG"""
        return self.agent.run(query)
```

### 7.5.4 Graph RAG

**Graph RAG**使用知识图谱增强检索：

```python
from langchain_community.graphs import Neo4jGraph
from langchain_community.graph_stores import Neo4jVector

class GraphRAG:
    """图增强RAG"""
    
    def __init__(self, llm, graph: Neo4jGraph):
        self.llm = llm
        self.graph = graph
    
    def extract_entities(self, query):
        """提取查询中的实体"""
        
        prompt = f"""
        从以下问题中提取关键实体：
        问题: {query}
        
        以JSON格式输出实体列表：
        """
        
        response = self.llm.invoke(prompt)
        return json.loads(response.content)
    
    def get_graph_context(self, entities):
        """获取图谱上下文"""
        
        context_parts = []
        
        for entity in entities:
            # 查询相关实体和关系
            cypher = f"""
            MATCH (e)-[r]-(related)
            WHERE e.name = '{entity}'
            RETURN e, r, related
            """
            
            results = self.graph.query(cypher)
            
            for record in results:
                context_parts.append(
                    f"{record['e']['name']} - {record['r'].type} -> {record['related']['name']}"
                )
        
        return "\n".join(context_parts)
    
    def generate(self, query):
        """图增强生成"""
        
        # 1. 提取实体
        entities = self.extract_entities(query)
        
        # 2. 获取图谱上下文
        graph_context = self.get_graph_context(entities)
        
        # 3. 获取向量检索结果
        vector_results = self.vectorstore.similarity_search(query)
        
        # 4. 合并上下文
        combined_context = f"""
        知识图谱信息:
        {graph_context}
        
        文档信息:
        {" ".join([d.page_content for d in vector_results])}
        """
        
        # 5. 生成回答
        prompt = f"基于以下信息回答：\n\n{combined_context}\n\n问题：{query}"
        
        return self.llm.invoke(prompt).content
```

## 7.6 RAG评估体系

### 7.6.1 RAGAS

```python
# RAGAS评估指标
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall
)

# 准备评估数据
eval_data = {
    "question": ["问题1", "问题2"],
    "answer": ["回答1", "回答2"],
    "contexts": [["上下文1"], ["上下文2"]],
    "ground_truth": ["标准答案1", "标准答案2"]
}

# 评估
results = evaluate(
    eval_data,
    metrics=[faithfulness, answer_relevancy, context_precision, context_recall]
)

print(results)
```

### 7.6.2 DeepEval

```python
from deepeval import evaluate
from deepeval.metrics import (
    AnswerCorrectnessMetric,
    ContextualRelevanceMetric,
    FaithfulnessMetric
)

# 定义测试用例
test_case = {
    "input": "什么是RAG?",
    "actual_output": "RAG是检索增强生成...",
    "expected_output": "RAG即Retrieval-Augmented Generation...",
    "context": ["RAG是一种..."]
}

# 评估
metric = AnswerCorrectnessMetric()
result = metric.measure(test_case)

print(f"得分: {result.score}")
print(f"原因: {result.reason}")
```

### 7.6.3 LLM-as-Judge

```python
class LLMJudge:
    """LLM作为评估者"""
    
    def __init__(self, judge_llm):
        self.judge_llm = judge_llm
    
    def evaluate(self, question, answer, context, criteria):
        """评估回答质量"""
        
        prompt = f"""
        你是一个专业的评估专家。请根据以下标准评估回答质量。
        
        问题: {question}
        回答: {answer}
        上下文: {context}
        
        评估标准: {criteria}
        
        请给出：
        1. 评分（1-10分）
        2. 评估理由
        3. 改进建议
        """
        
        response = self.judge_llm.invoke(prompt)
        return response.content
```

### 7.6.4 评估指标对比

| 指标 | 说明 | 评估内容 |
|------|------|----------|
| **Faithfulness** | 忠诚度 | 回答是否基于提供的上下文 |
| **Answer Relevancy** | 答案相关性 | 回答与问题的相关程度 |
| **Context Precision** | 上下文精确度 | 检索内容的精确程度 |
| **Context Recall** | 上下文召回率 | 相关信息被检索的比例 |

## 7.7 RAG Pipeline工程化实战

### 7.7.1 完整Pipeline实现

```python
class RAGPipeline:
    """生产级RAG Pipeline"""
    
    def __init__(self, config):
        # 初始化组件
        self.llm = self._init_llm(config.llm_config)
        self.embedding = self._init_embedding(config.embedding_config)
        self.vectorstore = self._init_vectorstore(config.vectorstore_config)
        self.retriever = self._init_retriever(config.retriever_config)
        
        # 初始化优化器
        self.query_rewriter = QueryRewriter(self.llm)
        self.citation_generator = CitationGenerator()
        self.safe_generator = SafeGenerator(self.llm, self.retriever)
    
    def query(self, user_query):
        """处理用户查询"""
        
        # Step 1: 查询改写
        rewritten_query = self.query_rewriter.rewrite(user_query)
        
        # Step 2: 检索
        docs = self.retriever.invoke(rewritten_query)
        
        # Step 3: 上下文组装
        context = build_context(docs, max_length=3000)
        
        # Step 4: 生成
        prompt = f"""
        基于以下参考信息回答用户问题。要求：
        1. 只基于给定的信息回答
        2. 如果信息不足，说明无法回答
        3. 添加适当的引用
        
        参考信息:
        {context}
        
        用户问题: {user_query}
        
        回答:
        """
        
        response = self.llm.invoke(prompt)
        
        # Step 5: 后处理
        result = self.citation_generator.generate(response.content, docs)
        
        return result
    
    def add_documents(self, file_path):
        """添加文档到知识库"""
        
        # 加载
        loader = self._get_loader(file_path)
        documents = loader.load()
        
        # 分块
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = splitter.split_documents(documents)
        
        # 索引
        self.vectorstore.add_documents(chunks)
        
        return {"status": "success", "chunks": len(chunks)}
```

### 7.7.2 配置管理

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class RAGConfig:
    """RAG配置"""
    
    # LLM配置
    llm_provider: str = "openai"
    llm_model: str = "gpt-4"
    llm_temperature: float = 0.0
    
    # Embedding配置
    embedding_model: str = "text-embedding-3-small"
    embedding_provider: str = "openai"
    
    # 向量数据库配置
    vectorstore_type: str = "chroma"
    vectorstore_path: str = "./data/chroma"
    
    # 检索配置
    top_k: int = 5
    similarity_threshold: float = 0.7
    
    # 分块配置
    chunk_size: int = 1000
    chunk_overlap: int = 200

# 使用
config = RAGConfig(
    llm_model="gpt-4",
    vectorstore_type="chroma"
)

pipeline = RAGPipeline(config)
```

### 7.7.3 监控与优化

```python
from prometheus_client import Counter, Histogram, Gauge

# 监控指标
query_count = Counter('rag_queries_total', 'Total queries')
query_latency = Histogram('rag_query_latency_seconds', 'Query latency')
retrieval_count = Counter('rag_retrieved_docs_total', 'Retrieved documents')
answer_success = Gauge('rag_answer_success', 'Answer success rate')

class MonitoredRAGPipeline(RAGPipeline):
    """带监控的RAG Pipeline"""
    
    def query(self, user_query):
        query_count.inc()
        
        start_time = time.time()
        
        try:
            result = super().query(user_query)
            answer_success.inc()
            return result
        
        finally:
            latency = time.time() - start_time
            query_latency.observe(latency)
```

## 本章小结

本章深入介绍了RAG技术与知识增强的完整知识体系。

**RAG基础**：RAG是将检索与生成结合的技术框架，相比传统LLM可以解决知识时效性、幻觉、领域知识等问题。RAG与Fine-tuning各有适用场景。

**数据处理与索引**：包括文档加载、多种分块策略、Embedding向量化、向量数据库选择。每一步都需要根据实际场景进行优化。

**检索优化**：查询改写、重排序、元数据过滤、混合检索等多种技术可以显著提升检索质量。

**生成优化**：Context组装、引用生成、拒答机制确保生成内容的质量和可追溯性。

**高级RAG架构**：Self-RAG、CRAG、Agentic RAG、Graph RAG代表RAG技术的最新发展，提供了更智能的检索和生成能力。

**评估体系**：RAGAS、DeepEval、LLM-as-Judge提供了全面的评估指标，用于衡量RAG系统的效果。

## 思考题

1. RAG系统中最影响效果的是哪个环节？应该如何优化？
2. 如何判断当前RAG系统是否需要引入更高级的架构（如Graph RAG）？
3. 在实际生产环境中，如何平衡检索质量、响应速度和成本？

## 实践作业

**基础任务**：使用LangChain实现一个完整的RAG Pipeline，能够加载PDF、创建向量索引、进行相似性检索并生成回答。

**进阶任务**：实现一个带有查询改写、重排序、引用生成的生产级RAG系统，并在实际数据集上评估效果。

## 延伸阅读

1. **[入门]** [LangChain RAG Tutorial](https://python.langchain.com/docs/tutorials/rag/)
2. **[进阶]** [Retrieval-Augmented Generation for LLMs](https://arxiv.org/abs/2205.00445)
3. **[高级]** [Advanced RAG Techniques](https://arxiv.org/abs/2401.05856)
