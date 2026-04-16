# 写作规范

> 本书内容撰写的统一规范，确保全书记载一致

## 章节结构

每章包含以下组成部分：

### 1. 本章目标 (Learning Objectives)
- 列出本章学习完成后应掌握的核心能力
- 使用可量化的描述

### 2. 正文内容
- 使用层级清晰的标题 (H1 → H2 → H3 → H4)
- 重要概念用 **粗体** 标注
- 首次出现的专业术语需提供英文原文

### 3. 本章小结
- 用 3-5 句话概括本章核心知识点
- 与前后章内容建立联系

### 4. 思考题 / 实践作业
- 思考题: 2-3 道开放性问题
- 实践作业: 1-2 个可运行的代码项目

### 5. 延伸阅读
- 推荐 3-5 篇论文/文档/博客
- 标注难度级别 (入门/进阶/高级)

## 代码规范

### 代码块格式
- 必须标注语言类型
- 重要代码添加中文注释
- 保持代码与最新 API 同步

```python
# 示例: 带注释的代码块
def calculate_similarity(query_embedding, doc_embedding):
    """计算查询与文档的余弦相似度"""
    dot_product = np.dot(query_embedding, doc_embedding)
    norm_product = np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
    return dot_product / norm_product
```

### 版本标注
- 标注代码适用的框架版本
- 注明可能过时的 API

## 术语统一

### 首次出现规则
- 首次出现英文术语需提供中文翻译
- 格式: 中文术语 (English Term)

### 术语表示例
- 大语言模型 (Large Language Model, LLM)
- 检索增强生成 (Retrieval-Augmented Generation, RAG)
- 提示工程 (Prompt Engineering)
- Agent (智能体)

### 术语表
全书记载的术语统一记录在 `resources/appendix-glossary.md`

## 图表规范

### 图片格式
- 推荐使用 SVG 或 PNG
- 分辨率: 至少 300 DPI

### 图表编号
- 格式: 图 X.Y 或 表 X.Y
- 例如: 图 3.1, 表 2.2

### 引用方式
- 文中引用: 参见图 3.1
- 图表标题放在下方

## 引用规范

### 论文引用
- 格式: [作者, 年份]
- 例如: [Vaswani et al., 2017]

### 文档引用
- 格式: [文档名称]
- 例如: [OpenAI API Docs]

### 网址引用
- 格式: [网站名称]
- 例如: [LangChain Docs]
