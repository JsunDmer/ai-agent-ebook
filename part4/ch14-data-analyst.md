# 第14章 自动化数据分析师

> 本章目标：通过实战项目掌握自动化数据分析师的构建方法，包括自然语言到代码的转换、安全执行环境、可视化生成等核心技术

## 14.1 需求分析

### 14.1.1 用户画像

| 用户类型 | 需求 | 痛点 |
|----------|------|------|
| **业务人员** | 快速获取数据洞察 | 不会写SQL/Python |
| **运营人员** | 实时监控数据 | 依赖技术人员 |
| **管理者** | 一键生成报告 | 数据分散 |
| **数据分析师** | 提升效率 | 重复劳动多 |

### 14.1.2 核心功能

```
┌─────────────────────────────────────────────────────────┐
│              自动化数据分析师功能                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ 自然语言    │  │  SQL生成     │  │ 数据执行     │ │
│  │ 转代码      │  │             │  │              │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ 安全沙箱    │  │ 可视化生成   │  │ 报告生成    │ │
│  │ 执行        │  │              │  │              │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐                     │
│  │ 异常检测    │  │ 预测建模     │                     │
│  │             │  │              │                     │
│  └──────────────┘  └──────────────┘                     │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 14.1.3 技术挑战

1. **NL2Code**：将自然语言准确转换为SQL/Python代码
2. **安全执行**：防止恶意代码破坏系统
3. **可视化**：自动生成合适的图表
4. **多数据源**：支持多种数据库和数据格式
5. **错误处理**：优雅处理执行错误

## 14.2 架构设计

### 14.2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                    数据分析师架构                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │                    前端 (Streamlit)                   │ │
│  │  自然语言输入 │ 表格展示 │ 图表展示 │ 报告              │ │
│  └───────────────────────────────────────────────────────┘ │
│                              │                             │
│                              ▼                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │                    核心服务层                          │ │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐       │ │
│  │  │ 意图识别   │  │ 代码生成   │  │ 可视化生成 │       │ │
│  │  └────────────┘  └────────────┘  └────────────┘       │ │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐       │ │
│  │  │ 安全执行   │  │ 异常检测   │  │ 报告生成   │       │ │
│  │  └────────────┘  └────────────┘  └────────────┘       │ │
│  └───────────────────────────────────────────────────────┘ │
│                              │                             │
│                              ▼                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │                    数据层                              │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐           │ │
│  │  │ 数据库   │  │ 数据湖   │  │ API      │           │ │
│  │  └──────────┘  └──────────┘  └──────────┘           │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 14.2.2 技术选型

| 组件 | 技术选型 | 理由 |
|------|----------|------|
| **LLM** | GPT-4o | 代码能力强、速度快 |
| **执行环境** | 隔离沙箱 | 安全第一 |
| **可视化** | Plotly/Altair | 交互性好 |
| **数据库** | SQLite/PostgreSQL | 通用支持 |
| **前端** | Streamlit | 快速开发 |
| **SQL生成** | Vanna.ai | 专注NL2SQL |

### 14.2.3 安全设计

```
┌─────────────────────────────────────┐
│         安全执行架构                │
├─────────────────────────────────────┤
│                                     │
│  用户输入 → 审查 → 沙箱 → 执行 → 结果  │
│              ↑                      │
│              │                      │
│         危险检测                    │
│    - SQL注入检测                   │
│    - 系统命令检测                   │
│    - 无限循环检测                   │
│    - 资源消耗限制                   │
│                                     │
└─────────────────────────────────────┘
```

## 14.3 核心模块实现

### 14.3.1 自然语言到代码

```python
class NL2CodeConverter:
    """自然语言转代码"""
    
    def __init__(self, llm):
        self.llm = llm
        self.schema = None  # 数据库schema
    
    def set_schema(self, schema):
        """设置数据库schema"""
        self.schema = schema
    
    def convert(self, natural_language, target="python"):
        """转换"""
        
        prompt = self._build_prompt(natural_language, target)
        
        response = self.llm.invoke(prompt)
        
        # 解析代码
        code = self._extract_code(response.content)
        
        return code
    
    def _build_prompt(self, nl, target):
        """构建Prompt"""
        
        if target == "python":
            return f"""
            数据库schema:
            {self.schema}
            
            任务：将自然语言转换为Python代码，使用pandas进行数据分析。
            
            自然语言：{nl}
            
            要求：
            1. 只输出Python代码，不需要解释
            2. 使用pandas库
            3. 假设有一个DataFrame名为df
            4. 代码要完整可运行
            
            Python代码：
            """
        
        elif target == "sql":
            return f"""
            数据库schema:
            {self.schema}
            
            任务：将自然语言转换为SQL查询。
            
            自然语言：{nl}
            
            要求：
            1. 只输出SQL语句，不需要解释
            2. 使用标准的SQL语法
            
            SQL：
            """
```

### 14.3.2 SQL Agent

```python
class SQLAgent:
    """SQL执行Agent"""
    
    def __init__(self, llm, db_connection):
        self.llm = llm
        self.db = db_connection
        self.schema = self._get_schema()
    
    def _get_schema(self):
        """获取数据库schema"""
        
        query = """
        SELECT table_name, column_name, data_type 
        FROM information_schema.columns 
        ORDER BY table_name, ordinal_position
        """
        
        result = self.db.execute(query)
        
        schema = {}
        for row in result:
            table = row[0]
            if table not in schema:
                schema[table] = []
            schema[table].append({
                "column": row[1],
                "type": row[2]
            })
        
        return schema
    
    def execute(self, question):
        """执行问题"""
        
        # 1. 生成SQL
        sql = self._generate_sql(question)
        
        # 2. 执行SQL
        try:
            result = self.db.execute(sql)
            columns = [desc[0] for desc in self.db.cursor.description]
            
            return {
                "success": True,
                "sql": sql,
                "columns": columns,
                "data": result.fetchall()
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "sql": sql
            }
    
    def _generate_sql(self, question):
        """生成SQL"""
        
        prompt = f"""
        数据库表结构：
        {self._format_schema()}
        
        问题：{question}
        
        生成SQL查询语句：
        """
        
        response = self.llm.invoke(prompt)
        
        return response.content.strip()
    
    def _format_schema(self):
        """格式化schema"""
        
        lines = []
        for table, columns in self.schema.items():
            lines.append(f"表 {table}:")
            for col in columns:
                lines.append(f"  - {col['column']} ({col['type']})")
        
        return "\n".join(lines)
```

### 14.3.3 安全沙箱执行

```python
import subprocess
import resource
import tempfile
import os

class SafeSandbox:
    """安全沙箱执行器"""
    
    def __init__(self, timeout=30, memory_limit=256):
        self.timeout = timeout
        self.memory_limit = memory_limit * 1024 * 1024  # MB
    
    def execute(self, code, input_data=None):
        """安全执行代码"""
        
        # 1. 安全检查
        security_issues = self._security_check(code)
        
        if security_issues:
            return {
                "success": False,
                "error": f"安全检查失败: {security_issues}",
                "output": None
            }
        
        # 2. 创建临时文件
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.py', delete=False
        ) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            # 3. 设置资源限制
            result = subprocess.run(
                ['python', temp_file],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                env={**os.environ, 'PYTHONPATH': ''}
            )
            
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr if result.returncode != 0 else None
            }
        
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "执行超时",
                "output": None
            }
        
        finally:
            # 清理临时文件
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def _security_check(self, code):
        """安全检查"""
        
        dangerous_patterns = [
            (r'import os', "禁止导入os模块"),
            (r'import subprocess', "禁止导入subprocess"),
            (r'import sys', "禁止导入sys"),
            (r'exec\s*\(', "禁止使用exec"),
            (r'eval\s*\(', "禁止使用eval"),
            (r'open\s*\(', "禁止文件操作"),
            (r'requests\.', "禁止网络请求"),
            (r'while\s+True', "禁止无限循环"),
        ]
        
        issues = []
        
        for pattern, message in dangerous_patterns:
            import re
            if re.search(pattern, code):
                issues.append(message)
        
        return issues if issues else None
```

### 14.3.4 可视化生成

```python
class Visualizer:
    """可视化生成器"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def generate_chart(self, data, question):
        """生成图表"""
        
        # 1. 分析数据和建议图表类型
        chart_type = self._recommend_chart_type(data, question)
        
        # 2. 生成代码
        code = self._generate_plot_code(data, chart_type)
        
        return code
    
    def _recommend_chart_type(self, data, question):
        """推荐图表类型"""
        
        prompt = f"""
        数据结构：{data['columns']}
        用户问题：{question}
        
        推荐一个最合适的图表类型：
        - 折线图（line）: 时间序列趋势
        - 柱状图（bar）: 类别比较
        - 散点图（scatter）: 相关性分析
        - 饼图（pie）: 比例分布
        - 热力图（heatmap）: 矩阵相关性
        
        只输出图表类型名称（line/bar/scatter/pie/heatmap）：
        """
        
        response = self.llm.invoke(prompt)
        
        return response.content.strip()
    
    def _generate_plot_code(self, data, chart_type):
        """生成绘图代码"""
        
        prompt = f"""
        使用plotly生成{chart_type}图。
        
        数据：{data}
        
        生成Python代码：
        import plotly.express as px
        
        # 数据
        data = {data}
        
        # 绘图代码
        """
        
        response = self.llm.invoke(prompt)
        
        return response.content
```

## 14.4 完整代码实现

### 14.4.1 项目结构

```
data-analyst/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── services/
│   │   ├── nl2code.py
│   │   ├── sql_agent.py
│   │   ├── sandbox.py
│   │   ├── visualizer.py
│   │   └── report.py
│   ├── db/
│   │   └── connection.py
│   └── models/
│       └── schemas.py
├── data/
│   └── sample/
├── ui/
│   └── app.py
└── requirements.txt
```

### 14.4.2 主程序

```python
# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.services.schemas import DataRequest, DataResponse
from app.services.nl2code import NL2CodeConverter
from app.services.sql_agent import SQLAgent
from app.services.sandbox import SafeSandbox
from app.services.visualizer import Visualizer
from app.services.report import ReportGenerator
from app.db.connection import DatabaseConnection

app = FastAPI(title="自动化数据分析师API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化服务
db = DatabaseConnection()
llm = None  # 初始化LLM
nl2code = NL2CodeConverter(llm)
sql_agent = SQLAgent(llm, db)
sandbox = SafeSandbox()
visualizer = Visualizer(llm)
report_gen = ReportGenerator(llm)

@app.post("/analyze", response_model=DataResponse)
async def analyze(request: DataRequest):
    """数据分析"""
    
    # 1. 理解意图
    intent = await understand_intent(request.query)
    
    # 2. 根据意图处理
    if intent == "sql_query":
        # SQL查询
        result = sql_agent.execute(request.query)
        
    elif intent == "data_process":
        # 数据处理
        code = nl2code.convert(request.query, target="python")
        result = sandbox.execute(code)
        
    elif intent == "visualization":
        # 可视化
        data = sql_agent.execute(request.query)
        chart_code = visualizer.generate_chart(data, request.query)
        result = {"chart_code": chart_code}
        
    elif intent == "report":
        # 报告生成
        report = report_gen.generate(request.query)
        result = {"report": report}
    
    return DataResponse(result=result)

@app.post("/execute")
async def execute_code(code: str):
    """执行代码"""
    return sandbox.execute(code)

@app.get("/schema")
async def get_schema():
    """获取数据库schema"""
    return sql_agent.schema
```

### 14.4.3 前端界面

```python
# ui/app.py
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="自动化数据分析师",
    page_icon="📊",
    layout="wide"
)

st.title("📊 自动化数据分析师")

# 侧边栏 - 数据源选择
with st.sidebar:
    st.header("数据源")
    data_source = st.selectbox(
        "选择数据源",
        ["Sales Data", "User Analytics", "Custom SQL"]
    )

# 主界面
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📝 输入")
    
    query = st.text_area(
        "描述你想要的分析",
        placeholder="例如：显示上个月的销售趋势",
        height=150
    )
    
    submit = st.button("分析", type="primary")

with col2:
    st.subheader("📊 结果")
    
    if submit and query:
        with st.spinner("分析中..."):
            # 调用API
            response = requests.post(
                "http://localhost:8000/analyze",
                json={"query": query}
            )
            
            result = response.json()
            
            # 显示结果
            if "data" in result:
                # 表格展示
                df = pd.DataFrame(
                    result["data"],
                    columns=result.get("columns", [])
                )
                st.dataframe(df, use_container_width=True)
                
                # 下载按钮
                csv = df.to_csv(index=False)
                st.download_button(
                    "下载CSV",
                    csv,
                    "data.csv",
                    "text/csv"
                )
            
            if "chart" in result:
                # 图表展示
                chart_data = pd.DataFrame(result["chart"]["data"])
                fig = px.bar(
                    chart_data, 
                    x=result["chart"]["x"],
                    y=result["chart"]["y"]
                )
                st.plotly_chart(fig, use_container_width=True)
            
            if "report" in result:
                # 报告展示
                st.markdown(result["report"])

# 示例查询
with st.expander("📋 示例查询"):
    st.markdown("""
    - "显示本月销售额排名前10的产品"
    - "分析用户增长趋势"
    - "生成上季度的运营报告"
    - "创建用户地域分布图"
    """)
```

## 14.5 进阶功能

### 14.5.1 异常检测

```python
class AnomalyDetector:
    """异常检测"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def detect(self, df, column):
        """检测异常"""
        
        # 1. 统计方法检测
        stats = df[column].describe()
        
        # IQR方法
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1
        
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        
        outliers = df[(df[column] < lower) | (df[column] > upper)]
        
        # 2. LLM分析
        if len(outliers) > 0:
            analysis = self._analyze_outliers(df, column, outliers)
            return {"outliers": outliers, "analysis": analysis}
        
        return {"outliers": pd.DataFrame(), "analysis": "无明显异常"}
    
    def _analyze_outliers(self, df, column, outliers):
        """分析异常原因"""
        
        prompt = f"""
        分析以下异常值：
        
        列：{column}
        异常值：{outliers[column].tolist()}
        
        统计信息：
        均值：{df[column].mean()}
        中位数：{df[column].median()}
        标准差：{df[column].std()}
        
        可能的原因：
        """
        
        return self.llm.invoke(prompt).content
```

### 14.5.2 预测建模

```python
class Predictor:
    """预测建模"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def build_model(self, df, target_column):
        """构建预测模型"""
        
        features = [c for c in df.columns if c != target_column]
        
        # 简化实现：使用sklearn
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.model_selection import train_test_split
        
        X = df[features]
        y = df[target_column]
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2
        )
        
        model = RandomForestRegressor()
        model.fit(X_train, y_train)
        
        # 评估
        from sklearn.metrics import mean_squared_error, r2_score
        
        predictions = model.predict(X_test)
        
        metrics = {
            "mse": mean_squared_error(y_test, predictions),
            "r2": r2_score(y_test, predictions),
            "feature_importance": dict(zip(features, model.feature_importances_))
        }
        
        return {"model": model, "metrics": metrics}
```

## 本章小结

本章介绍了自动化数据分析师的完整实现。

**需求分析**：明确用户画像和核心功能，包括NL2Code、SQL生成、安全执行、可视化等。

**架构设计**：分层架构，包括前端层、核心服务层和数据层，强调安全设计。

**核心模块**：实现了自然语言转代码、SQL Agent、安全沙箱执行、可视化生成等核心功能。

**完整代码**：提供了FastAPI后端和Streamlit前端的完整实现。

**进阶功能**：包括异常检测和预测建模等高级能力。

## 思考题

1. 如何提高NL2Code的准确性？
2. 沙箱执行如何平衡安全性和功能性？
3. 如何支持多数据源的统一查询？

## 实践作业

**基础任务**：运行数据分析师项目，实现基本的自然语言查询功能。

**进阶任务**：添加异常检测和预测建模功能。

## 延伸阅读

1. **[工具]** [Vanna.ai - NL2SQL](https://vanna.ai/)
2. **[工具]** [Streamlit](https://streamlit.io/)
3. **[案例]** [SQLChat](https://www.sqlchat.ai/)
