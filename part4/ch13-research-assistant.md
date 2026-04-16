# 第13章 智能研究助手

> 本章目标：通过一个完整的实战项目，掌握智能研究助手的构建方法，包括需求分析、架构设计、核心模块实现和完整代码

## 13.1 需求分析

### 13.1.1 用户画像

智能研究助手主要面向以下用户：

| 用户类型 | 需求 | 痛点 |
|----------|------|------|
| **研究人员** | 文献检索、综述 | 手动检索耗时、信息过载 |
| **学生** | 论文写作、资料收集 | 不会整理资料 |
| **产品经理** | 行业研究、竞品分析 | 缺乏系统方法 |
| **投资人** | 行业分析、投资决策 | 信息来源分散 |

### 13.1.2 核心功能

```
┌─────────────────────────────────────────────────────────┐
│              智能研究助手核心功能                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐    │
│  │ 文献   │  │ 内容   │  │ 知识   │  │ 综述   │    │
│  │ 搜索   │  │ 解析   │  │ 图谱   │  │ 生成   │    │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘    │
│                                                         │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐    │
│  │ 问答   │  │ 趋势   │  │ 摘要   │  │ 导出   │    │
│  │ 对话   │  │ 分析   │  │ 生成   │  │ 报告   │    │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘    │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 13.1.3 技术挑战

1. **大规模文献检索**：如何在海量学术资源中快速找到相关内容
2. **文档解析**：PDF、HTML等多种格式的文档解析
3. **知识抽取**：从非结构化文本中提取结构化知识
4. **上下文理解**：理解用户的研究意图
5. **综述生成**：自动生成符合学术规范的综述

## 13.2 架构设计

### 13.2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                    智能研究助手架构                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │                    前端层 (Streamlit)                  │ │
│  │  搜索框 │ 结果展示 │ 知识图谱 │ 报告生成                 │ │
│  └───────────────────────────────────────────────────────┘ │
│                              │                             │
│                              ▼                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │                    API层 (FastAPI)                    │ │
│  │  /search │ /analyze │ /export │ /chat                  │ │
│  └───────────────────────────────────────────────────────┘ │
│                              │                             │
│                              ▼                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │                    核心服务层                          │ │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │ │
│  │  │ 搜索服务    │  │ 分析服务    │  │ 生成服务    │   │ │
│  │  └─────────────┘  └─────────────┘  └─────────────┘   │ │
│  └───────────────────────────────────────────────────────┘ │
│                              │                             │
│                              ▼                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │                    数据层                              │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐           │ │
│  │  │ 文档库   │  │ 向量库   │  │ 知识图谱  │           │ │
│  │  └──────────┘  └──────────┘  └──────────┘           │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 13.2.2 技术选型

| 组件 | 技术选型 | 理由 |
|------|----------|------|
| **LLM** | Claude 3.5 Sonnet | 推理能力强、性价比高 |
| **Embedding** | text-embedding-3-small | OpenAI官方、高质量 |
| **向量数据库** | Chroma | 轻量、易用 |
| **搜索API** | Serper/ Tavily | 学术搜索能力 |
| **文档解析** | PyPDF2/Unstructured | 多种格式支持 |
| **前端** | Streamlit | 快速开发、交互好 |
| **后端** | FastAPI | 高性能、易部署 |

### 13.2.3 数据流

```
用户查询 → 意图识别 → 查询改写 → 搜索 → 结果排序 → 
内容摘要 → 知识图谱 → 对话生成 → 报告导出
```

## 13.3 核心模块实现

### 13.3.1 论文搜索模块

```python
class PaperSearchService:
    """论文搜索服务"""
    
    def __init__(self, config):
        self.serper_client = SerperAPI(config.serper_api_key)
        self.arxiv_client = ArxivAPI()
        self.semantic_scholar = SemanticScholarAPI()
    
    def search(self, query, max_results=10):
        """搜索论文"""
        
        results = []
        
        # 1. 网络搜索
        web_results = self.serper_client.search(
            f"{query} site:arxiv.org OR site:semanticscholar.org",
            num_results=5
        )
        results.extend(web_results)
        
        # 2. ArXiv搜索
        arxiv_results = self.arxiv_client.search(query, max_results=3)
        results.extend(arxiv_results)
        
        # 3. Semantic Scholar
        ss_results = self.semantic_scholar.search(query, max_results=2)
        results.extend(ss_results)
        
        # 4. 去重和排序
        results = self._deduplicate(results)
        results = self._rank(results, query)
        
        return results[:max_results]
    
    def _rank(self, results, query):
        """排序"""
        
        for result in results:
            # 计算相关度得分
            score = self._calculate_relevance(result, query)
            result['score'] = score
        
        return sorted(results, key=lambda x: x['score'], reverse=True)
```

### 13.3.2 文档解析模块

```python
class DocumentParser:
    """文档解析服务"""
    
    def __init__(self):
        self.pdf_parser = PDFParser()
        self.html_parser = HTMLParser()
        self.markdown_parser = MarkdownParser()
    
    def parse(self, file_path):
        """解析文档"""
        
        if file_path.endswith('.pdf'):
            return self.pdf_parser.parse(file_path)
        elif file_path.endswith('.html'):
            return self.html_parser.parse(file_path)
        elif file_path.endswith('.md'):
            return self.markdown_parser.parse(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_path}")
    
    def extract_metadata(self, doc):
        """提取元数据"""
        
        return {
            "title": doc.metadata.get("title", "未知"),
            "authors": doc.metadata.get("authors", []),
            "abstract": doc.metadata.get("abstract", ""),
            "date": doc.metadata.get("date", ""),
            "keywords": doc.metadata.get("keywords", [])
        }

class PDFParser:
    """PDF解析器"""
    
    def parse(self, file_path):
        """解析PDF"""
        
        import PyPDF2
        
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            
            # 提取元数据
            metadata = reader.metadata
            
            return Document(
                content=text,
                metadata={
                    "title": metadata.get("/Title", ""),
                    "authors": metadata.get("/Author", ""),
                }
            )
```

### 13.3.3 知识图谱模块

```python
class KnowledgeGraphService:
    """知识图谱服务"""
    
    def __init__(self, llm, neo4j_config=None):
        self.llm = llm
        self.graph = None
        
        if neo4j_config:
            self.graph = Neo4jGraph(**neo4j_config)
    
    def extract_entities(self, text):
        """提取实体"""
        
        prompt = f"""
        从以下文本中提取实体和关系：
        
        {text}
        
        以JSON格式输出：
        {{
            "entities": [{{"name": "实体名", "type": "类型"}}],
            "relations": [{{"from": "实体A", "to": "实体B", "relation": "关系"}}]
        }}
        """
        
        result = self.llm.invoke(prompt)
        
        return json.loads(result.content)
    
    def build_graph(self, documents):
        """构建知识图谱"""
        
        for doc in documents:
            # 提取实体
            entities = self.extract_entities(doc.content)
            
            # 存入图数据库
            if self.graph:
                for entity in entities['entities']:
                    self.graph.create_node(
                        name=entity['name'],
                        type=entity['type']
                    )
                
                for relation in entities['relations']:
                    self.graph.create_relationship(
                        from_node=relation['from'],
                        to_node=relation['to'],
                        relation=relation['relation']
                    )
    
    def query(self, entity):
        """查询图谱"""
        
        if self.graph:
            query = f"""
            MATCH (e)-[r]-(related)
            WHERE e.name = '{entity}'
            RETURN e, r, related
            """
            return self.graph.run(query).data()
        
        return []
```

### 13.3.4 问答与综述模块

```python
class ResearchQAService:
    """研究问答服务"""
    
    def __init__(self, llm, retriever):
        self.llm = llm
        self.retriever = retriever
    
    def answer(self, question, context_docs):
        """回答问题"""
        
        # 构建上下文
        context = "\n\n".join([
            f"来源: {doc.get('title', '未知')}\n{doc.get('abstract', '')}"
            for doc in context_docs
        ])
        
        prompt = f"""
        基于以下参考资料，回答用户的问题。
        如实回答，不要编造信息。如果信息不足，说明无法回答。
        
        参考资料:
        {context}
        
        问题: {question}
        
        回答:
        """
        
        result = self.llm.invoke(prompt)
        
        return {
            "answer": result.content,
            "sources": [doc.get('url', '') for doc in context_docs]
        }


class SurveyGenerator:
    """综述生成服务"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def generate(self, topic, papers):
        """生成综述"""
        
        # 1. 按主题分组
        themes = self._group_by_theme(papers)
        
        # 2. 生成各部分
        sections = []
        
        for theme, theme_papers in themes.items():
            section = self._generate_section(theme, theme_papers)
            sections.append(section)
        
        # 3. 生成摘要
        abstract = self._generate_abstract(topic, sections)
        
        # 4. 组装综述
        survey = f"""
        # {topic} 研究综述
        
        ## 摘要
        {abstract}
        
        {"".join(sections)}
        
        ## 参考文献
        {self._generate_references(papers)}
        """
        
        return survey
    
    def _generate_section(self, theme, papers):
        """生成章节"""
        
        prompt = f"""
        撰写关于"{theme}"的研究综述。
        
        涉及的论文：
        {chr(10).join([f"- {p['title']}" for p in papers])}
        
        要求：
        1. 介绍该主题的研究背景
        2. 总结主要方法和进展
        3. 指出当前挑战和未来方向
        """
        
        result = self.llm.invoke(prompt)
        
        return f"## {theme}\n\n{result.content}\n\n"
```

## 13.4 完整代码实现

### 13.4.1 项目结构

```
research-assistant/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI应用
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py    # API路由
│   ├── services/
│   │   ├── __init__.py
│   │   ├── search.py    # 搜索服务
│   │   ├── parser.py    # 解析服务
│   │   ├── kg.py        # 知识图谱
│   │   ├── qa.py        # 问答服务
│   │   └── survey.py    # 综述生成
│   └── models/
│       └── schemas.py   # 数据模型
├── ui/
│   └── app.py           # Streamlit前端
├── data/
│   └── documents/       # 文档存储
├── requirements.txt
└── config.yaml
```

### 13.4.2 主程序

```python
# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import routes
from config import Config

app = FastAPI(
    title="智能研究助手API",
    description="AI-powered research assistant",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(routes.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "智能研究助手 API", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### 13.4.3 API路由

```python
# app/api/routes.py
from fastapi import APIRouter, HTTPException, UploadFile, File
from app.services.search import PaperSearchService
from app.services.parser import DocumentParser
from app.services.kg import KnowledgeGraphService
from app.services.qa import ResearchQAService
from app.services.survey import SurveyGenerator
from app.models.schemas import (
    SearchRequest, SearchResponse,
    QARequest, QAResponse,
    SurveyRequest, SurveyResponse,
    UploadResponse
)
from config import Config

router = APIRouter()

# 初始化服务
search_service = PaperSearchService(Config())
parser = DocumentParser()
kg_service = KnowledgeGraphService(Config.llm)
qa_service = ResearchQAService(Config.llm, None)
survey_generator = SurveyGenerator(Config.llm)

@router.post("/search", response_model=SearchResponse)
async def search_papers(request: SearchRequest):
    """搜索论文"""
    
    results = search_service.search(
        query=request.query,
        max_results=request.max_results
    )
    
    return SearchResponse(results=results)

@router.post("/qa", response_model=QAResponse)
async def ask_question(request: QARequest):
    """问答"""
    
    # 检索相关文档
    context_docs = search_service.search(request.question, max_results=5)
    
    # 回答问题
    result = qa_service.answer(request.question, context_docs)
    
    return QAResponse(**result)

@router.post("/survey", response_model=SurveyResponse)
async def generate_survey(request: SurveyRequest):
    """生成综述"""
    
    # 搜索相关论文
    papers = search_service.search(request.topic, max_results=20)
    
    # 生成综述
    survey = survey_generator.generate(request.topic, papers)
    
    return SurveyResponse(survey=survey)

@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """上传文档"""
    
    # 保存文件
    content = await file.read()
    file_path = f"data/documents/{file.filename}"
    
    with open(file_path, 'wb') as f:
        f.write(content)
    
    # 解析
    doc = parser.parse(file_path)
    
    # 存入知识图谱
    kg_service.build_graph([doc])
    
    return UploadResponse(
        success=True,
        file_path=file_path,
        metadata=doc.metadata
    )
```

### 13.4.4 前端界面

```python
# ui/app.py
import streamlit as st
import requests

API_BASE = "http://localhost:8000/api/v1"

st.set_page_config(
    page_title="智能研究助手",
    page_icon="🔬",
    layout="wide"
)

st.title("🔬 智能研究助手")

# 侧边栏
with st.sidebar:
    st.header("功能")
    mode = st.radio(
        "选择功能",
        ["文献搜索", "问答", "生成综述", "知识图谱"]
    )

# 搜索模式
if mode == "文献搜索":
    st.header("📚 文献搜索")
    
    query = st.text_input("输入搜索关键词", placeholder="例如: LLM RAG")
    max_results = st.slider("结果数量", 5, 20, 10)
    
    if st.button("搜索"):
        with st.spinner("搜索中..."):
            response = requests.post(
                f"{API_BASE}/search",
                json={"query": query, "max_results": max_results}
            )
            
            if response.status_code == 200:
                results = response.json()["results"]
                
                for i, paper in enumerate(results):
                    with st.expander(f"{i+1}. {paper.get('title', '未知')}"):
                        st.markdown(f"**摘要**: {paper.get('abstract', '无')}")
                        st.markdown(f"**来源**: {paper.get('source', '未知')}")
                        if paper.get('url'):
                            st.markdown(f"[查看原文]({paper['url']})")

# 问答模式
elif mode == "问答":
    st.header("💬 问答")
    
    question = st.text_area("输入问题", placeholder="关于这个领域，你想知道什么？")
    
    if st.button("提问"):
        with st.spinner("思考中..."):
            response = requests.post(
                f"{API_BASE}/qa",
                json={"question": question}
            )
            
            if response.status_code == 200:
                result = response.json()
                
                st.markdown("### 回答")
                st.markdown(result["answer"])
                
                st.markdown("### 参考来源")
                for source in result.get("sources", []):
                    st.markdown(f"- {source}")

# 综述模式
elif mode == "生成综述":
    st.header("📝 生成综述")
    
    topic = st.text_input("输入研究主题", placeholder="例如: 大语言模型研究进展")
    
    if st.button("生成"):
        with st.spinner("生成中，这可能需要几分钟..."):
            response = requests.post(
                f"{API_BASE}/survey",
                json={"topic": topic}
            )
            
            if response.status_code == 200:
                result = response.json()
                
                st.markdown("### 综述")
                st.markdown(result["survey"])
                
                # 下载按钮
                st.download_button(
                    "下载综述",
                    result["survey"],
                    file_name=f"{topic}_综述.md",
                    mime="text/markdown"
                )

# 知识图谱模式
elif mode == "知识图谱":
    st.header("🕸️ 知识图谱")
    
    entity = st.text_input("输入实体名称", placeholder="例如: GPT-4")
    
    if st.button("查询"):
        st.info("知识图谱功能需要配置Neo4j")
```

## 13.5 测试与优化

### 13.5.1 功能测试

```python
# tests/test_search.py
import pytest
from app.services.search import PaperSearchService

def test_search_returns_results():
    """测试搜索返回结果"""
    
    service = PaperSearchService(config)
    results = service.search("machine learning", max_results=5)
    
    assert len(results) > 0
    assert all('title' in r for r in results)

def test_search_deduplication():
    """测试去重"""
    
    service = PaperSearchService(config)
    results = service.search("deep learning")
    
    # 检查是否有重复
    titles = [r['title'] for r in results]
    assert len(titles) == len(set(titles))
```

### 13.5.2 性能优化

1. **搜索缓存**：相同查询缓存结果
2. **异步处理**：并行调用多个搜索源
3. **流式输出**：生成式内容流式返回
4. **增量加载**：大文档分页加载

## 本章小结

本章通过智能研究助手项目，展示了从需求分析到完整实现的完整流程。

**需求分析**：明确用户画像、核心功能和技术挑战。

**架构设计**：采用分层架构，包括前端层、API层、核心服务层和数据层。

**核心模块**：实现了论文搜索、文档解析、知识图谱、问答与综述生成等核心功能。

**完整代码**：提供了FastAPI后端和Streamlit前端的完整实现。

**测试优化**：包括功能测试和性能优化策略。

## 思考题

1. 如何提高搜索结果的相关性和准确性？
2. 知识图谱如何与RAG结合使用？
3. 如何处理大规模文献的综述生成？

## 实践作业

**基础任务**：运行智能研究助手项目，实现基本的搜索和问答功能。

**进阶任务**：添加知识图谱功能，使用Neo4j存储和查询实体关系。

## 延伸阅读

1. **[工具]** [Semantic Scholar API](https://www.semanticscholar.org/api-docs/)
2. **[工具]** [ArXiv API](https://arxiv.org/help/api)
3. **[参考]** [ResearchGPT](https://github.com/yukaked/ResearchGPT)
