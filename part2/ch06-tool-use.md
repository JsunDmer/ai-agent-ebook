# 第6章 工具调用与环境交互

> 本章目标：理解Tool Use的核心机制，掌握常用工具类型的实现方法，深入理解MCP协议，能够构建完整的工具链系统

## 6.1 Tool Use核心机制

### 6.1.1 为什么需要工具

尽管LLM拥有强大的知识储备和推理能力，但存在明显局限：

| 局限 | 说明 | 解决方案 |
|------|------|----------|
| **知识时效性** | 训练数据有截止日期 | 搜索工具 |
| **计算能力** | 无法执行复杂计算 | 代码执行器 |
| **实时信息** | 不了解实时数据 | API调用 |
| **外部操作** | 无法修改外部世界 | 文件操作、发送请求 |

### 6.1.2 Function Calling（函数调用）

**Function Calling**是让LLM调用外部函数的核心机制：

```python
# OpenAI Function Calling示例
from openai import OpenAI
import json

client = OpenAI()

# 定义工具函数
functions = [
    {
        "name": "get_weather",
        "description": "获取指定城市的天气信息",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "城市名称"
                }
            },
            "required": ["city"]
        }
    }
]

# 调用模型
response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "北京天气怎么样？"}],
    tools=[{"type": "function", "function": functions[0]}]
)

# 解析函数调用
tool_call = response.choices[0].message.tool_calls[0]
function_name = tool_call.function.name
arguments = json.loads(tool_call.function.arguments)

print(f"调用函数: {function_name}")
print(f"参数: {arguments}")
```

### 6.1.3 JSON Mode（JSON模式）

部分模型支持直接输出JSON，便于程序解析：

```python
# Claude JSON Mode
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    system="你是一个助手",
    messages=[{"role": "user", "content": "列出三种水果及其颜色"}],
    response_format={"type": "json_object"}
)

# 返回的content是JSON字符串
fruits = json.loads(response.content)
print(fruits)
```

### 6.1.4 Tool Use流程

```
用户输入 → LLM推理 → 判断是否需要工具 → 调用工具 → 获取结果 → 整合响应
```

```python
class ToolUseAgent:
    """Tool Use执行流程"""
    
    def __init__(self, llm, tools):
        self.llm = llm
        self.tools = {t.name: t for t in tools}
    
    def run(self, user_input):
        """执行Tool Use流程"""
        
        # Step 1: 初始推理
        response = self.llm.invoke(
            messages=[{"role": "user", "content": user_input}],
            tools=self.get_tools_description()
        )
        
        message = response.choices[0].message
        
        # Step 2: 检查是否有工具调用
        if not message.tool_calls:
            return message.content
        
        # Step 3: 执行工具调用
        tool_results = []
        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            
            # 调用工具
            result = self.tools[function_name].execute(**arguments)
            tool_results.append({
                "tool": function_name,
                "result": result
            })
        
        # Step 4: 将结果返回给LLM生成最终响应
        final_response = self.llm.invoke(
            messages=[
                {"role": "user", "content": user_input},
                message,
                *self.format_tool_results(tool_results)
            ]
        )
        
        return final_response.choices[0].message.content
```

## 6.2 工具设计原则

### 6.2.1 原子性原则

每个工具应该只做一件事：

| 好的设计 | 不好的设计 |
|----------|------------|
| `search(query)` | `search_and_analyze(query)` |
| `send_email(to, subject, body)` | `handle_customer_request(request)` |
| `execute_code(code)` | `build_and_deploy_project(project)` |

### 6.2.2 确定性原则

工具的输出应该是确定的：

```python
# 不确定性的例子
def get_random_quote():
    """获取随机名言 - 不推荐"""
    quotes = ["...", "..."]
    return random.choice(quotes)  # 每次结果不同

# 确定性的例子
def get_quote_by_index(index):
    """根据索引获取名言 - 推荐"""
    quotes = ["...", "..."]
    return quotes[index]  # 相同输入相同输出
```

### 6.2.3 安全性原则

```python
class SecureTool:
    """安全工具基类"""
    
    def validate_input(self, **kwargs):
        """验证输入"""
        for key, rules in self.input_schema.items():
            value = kwargs.get(key)
            
            # 类型检查
            if not isinstance(value, rules['type']):
                raise ValueError(f"{key} must be {rules['type']}")
            
            # 范围检查
            if 'min' in rules and value < rules['min']:
                raise ValueError(f"{key} must be >= {rules['min']}")
            
            if 'max' in rules and value > rules['max']:
                raise ValueError(f"{key} must be <= {rules['max']}")
            
            # 白名单检查
            if 'enum' in rules and value not in rules['enum']:
                raise ValueError(f"{key} must be one of {rules['enum']}")
    
    def execute(self, **kwargs):
        """执行前验证"""
        self.validate_input(**kwargs)
        return self._execute(**kwargs)
```

## 6.3 常用工具类型实现

### 6.3.1 搜索工具

```python
from langchain.tools import Tool
from langchain_community.utilities import SerpAPIWrapper

class SearchTool:
    """搜索工具"""
    
    def __init__(self, api_key):
        self.search = SerpAPIWrapper serpapi_api_key=api_key)
    
    def as_langchain_tool(self):
        """转换为LangChain工具"""
        return Tool(
            name="search",
            func=self.search.run,
            description="搜索互联网信息。输入是搜索关键词，返回搜索结果。"
        )

# 使用示例
search_tool = SearchTool(api_key="xxx")
tool = search_tool.as_langchain_tool()
result = tool.run("Python 异步编程教程")
```

### 6.3.2 代码执行工具

```python
import subprocess
import tempfile
import uuid

class CodeExecutor:
    """代码执行工具"""
    
    def __init__(self, timeout=30):
        self.timeout = timeout
    
    def execute(self, code, language="python"):
        """执行代码"""
        
        # 语言映射
        cmd_map = {
            "python": "python3",
            "javascript": "node",
            "bash": "bash"
        }
        
        if language not in cmd_map:
            return {"error": f"不支持的语言: {language}"}
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(
            mode='w', 
            suffix=f".{language}",
            delete=False
        ) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            # 执行代码
            result = subprocess.run(
                [cmd_map[language], temp_file],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        
        except subprocess.TimeoutExpired:
            return {"error": "执行超时"}
        
        finally:
            # 清理临时文件
            os.unlink(temp_file)

# 安全沙箱（生产环境推荐使用）
class SandboxExecutor:
    """沙箱代码执行器"""
    
    def __init__(self):
        self.docker_client = docker.from_env()
    
    def execute(self, code, language="python"):
        """在Docker沙箱中执行"""
        
        image = f"code-runner-{language}:latest"
        
        try:
            container = self.docker_client.containers.run(
                image,
                f"echo '{code}' | {language}",
                detach=True,
                mem_limit="256m",
                cpu_period=100000,
                cpu_quota=20000
            )
            
            result = container.wait()
            logs = container.logs().decode('utf-8')
            container.remove()
            
            return {"output": logs, "exit_code": result.StatusCode}
        
        except Exception as e:
            return {"error": str(e)}
```

### 6.3.3 文件处理工具

```python
import os
import json
from pathlib import Path

class FileTool:
    """文件处理工具"""
    
    def __init__(self, base_dir):
        self.base_dir = Path(base_dir).resolve()
    
    def read_file(self, path):
        """读取文件"""
        file_path = self._resolve_path(path)
        
        if not file_path.exists():
            return {"error": "文件不存在"}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return {"content": content, "size": len(content)}
        
        except Exception as e:
            return {"error": str(e)}
    
    def write_file(self, path, content):
        """写入文件"""
        file_path = self._resolve_path(path)
        
        # 确保父目录存在
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return {"success": True, "path": str(file_path)}
        
        except Exception as e:
            return {"error": str(e)}
    
    def list_files(self, path="."):
        """列出文件"""
        dir_path = self._resolve_path(path)
        
        if not dir_path.is_dir():
            return {"error": "不是目录"}
        
        files = []
        for item in dir_path.iterdir():
            files.append({
                "name": item.name,
                "type": "dir" if item.is_dir() else "file",
                "size": item.stat().st_size if item.is_file() else None
            })
        
        return {"files": files}
    
    def _resolve_path(self, path):
        """安全地解析路径，防止路径穿越"""
        resolved = (self.base_dir / path).resolve()
        
        # 检查是否在base_dir内
        if not str(resolved).startswith(str(self.base_dir)):
            raise ValueError("路径穿越尝试")
        
        return resolved
```

### 6.3.4 数据库工具

```python
import sqlite3
from typing import Any, List, Dict

class DatabaseTool:
    """数据库工具"""
    
    def __init__(self, db_path):
        self.db_path = db_path
    
    def execute_sql(self, query, params=None):
        """执行SQL查询"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(query, params or ())
            
            if query.strip().upper().startswith("SELECT"):
                results = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                return {
                    "columns": columns,
                    "rows": results
                }
            else:
                conn.commit()
                return {
                    "affected_rows": cursor.rowcount,
                    "last_row_id": cursor.lastrowid
                }
        
        except Exception as e:
            return {"error": str(e)}
        
        finally:
            conn.close()

# SQL注入防护
class SafeDatabaseTool(DatabaseTool):
    """安全数据库工具 - 防止SQL注入"""
    
    def execute_sql(self, query, params=None):
        """只允许安全的SQL操作"""
        
        # 白名单允许的操作
        allowed_starts = ["SELECT", "PRAGMA"]
        query_start = query.strip().upper().split()[0]
        
        if query_start not in allowed_starts:
            return {"error": "不允许的执行操作"}
        
        return super().execute_sql(query, params)
```

### 6.3.5 API调用工具

```python
import requests
from typing import Any, Dict

class APITool:
    """API调用工具"""
    
    def __init__(self, base_url, headers=None, timeout=30):
        self.base_url = base_url.rstrip('/')
        self.headers = headers or {}
        self.timeout = timeout
    
    def request(self, method, endpoint, params=None, json_data=None):
        """通用API请求"""
        
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        try:
            response = requests.request(
                method=method,
                url=url,
                params=params,
                json=json_data,
                headers=self.headers,
                timeout=self.timeout
            )
            
            return {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "body": response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            }
        
        except requests.exceptions.Timeout:
            return {"error": "请求超时"}
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
    
    def get(self, endpoint, params=None):
        """GET请求"""
        return self.request("GET", endpoint, params=params)
    
    def post(self, endpoint, json_data=None):
        """POST请求"""
        return self.request("POST", endpoint, json_data=json_data)
```

### 6.3.6 浏览器工具

```python
from playwright.sync_api import sync_playwright

class BrowserTool:
    """浏览器自动化工具"""
    
    def __init__(self, headless=True):
        self.headless = headless
        self.playwright = None
        self.browser = None
    
    def start(self):
        """启动浏览器"""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        return self
    
    def goto(self, url):
        """导航到URL"""
        if not self.browser:
            self.start()
        
        page = self.browser.new_page()
        page.goto(url)
        return page
    
    def screenshot(self, page, path="screenshot.png"):
        """截图"""
        page.screenshot(path=path)
        return {"saved": path}
    
    def click(self, page, selector):
        """点击元素"""
        page.click(selector)
    
    def input(self, page, selector, text):
        """输入文本"""
        page.fill(selector, text)
    
    def extract(self, page, selector):
        """提取元素内容"""
        return page.locator(selector).all_text_contents()
    
    def close(self):
        """关闭浏览器"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
```

## 6.4 MCP协议详解与实战

### 6.4.1 什么是MCP

**MCP（Model Context Protocol）**是Anthropic推出的开放协议，用于标准化AI应用与外部工具/数据源的连接。

```
┌─────────────────────────────────────────────────────┐
│                  MCP架构                             │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────┐      ┌──────────┐      ┌──────────┐  │
│  │  LLM/    │ ←──→ │   MCP    │ ←──→ │  工具/   │  │
│  │  Agent   │      │  Server  │      │  数据源  │  │
│  └──────────┘      └──────────┘      └──────────┘  │
│                        ↑                            │
│                        │                            │
│              ┌───────┴───────┐                     │
│              │  MCP Client   │                     │
│              └───────────────┘                     │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 6.4.2 MCP核心概念

| 概念 | 说明 |
|------|------|
| **MCP Server** | 提供工具和资源的服务端 |
| **MCP Client** | 连接到Server的客户端 |
| **Tools** | 可被调用的函数 |
| **Resources** | 可读取的数据 |
| **Prompts** | 可复用的提示模板 |

### 6.4.3 MCP Server实现

```python
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
import asyncio

# 创建MCP Server
app = Server("my-agent-server")

# 定义工具
@app.list_tools()
async def list_tools() -> list[Tool]:
    """列出可用工具"""
    return [
        Tool(
            name="calculate",
            description="计算数学表达式",
            inputSchema={
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式"
                    }
                },
                "required": ["expression"]
            }
        ),
        Tool(
            name="get_current_time",
            description="获取当前时间",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """调用工具"""
    
    if name == "calculate":
        expression = arguments["expression"]
        try:
            result = eval(expression, {"__builtins__": {}}, {})
            return [TextContent(type="text", text=str(result))]
        except Exception as e:
            return [TextContent(type="text", text=f"计算错误: {e}")]
    
    elif name == "get_current_time":
        from datetime import datetime
        return [TextContent(type="text", text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))]
    
    else:
        return [TextContent(type="text", text=f"未知工具: {name}")]

# 启动Server
async def main():
    async with stdio_server() as server:
        await server.run(
            app,
            server.create_initialization_options()
        )

asyncio.run(main())
```

### 6.4.4 MCP Client使用

```python
from mcp.client import Client
from mcp.client.stdio import StdioClient

async def main():
    # 连接MCP Server
    async with StdioClient("./mcp_server.py") as client:
        
        # 获取可用工具
        tools = await client.list_tools()
        print(f"可用工具: {[t.name for t in tools]}")
        
        # 调用工具
        result = await client.call_tool("calculate", {"expression": "2 + 2 * 3"})
        print(f"计算结果: {result[0].text}")

asyncio.run(main())
```

## 6.5 工具链编排与工作流

### 6.5.1 顺序执行

```python
class SequentialToolChain:
    """顺序工具链"""
    
    def __init__(self, tools):
        self.tools = {t.name: t for t in tools}
    
    def execute(self, plan):
        """顺序执行"""
        results = []
        
        for step in plan:
            tool_name = step['tool']
            params = step['params']
            
            tool = self.tools.get(tool_name)
            if not tool:
                results.append({"error": f"工具不存在: {tool_name}"})
                continue
            
            result = tool.execute(**params)
            results.append(result)
            
            # 检查是否失败
            if isinstance(result, dict) and 'error' in result:
                break
        
        return results
```

### 6.5.2 并行执行

```python
import asyncio

class ParallelToolChain:
    """并行工具链"""
    
    def __init__(self, tools):
        self.tools = {t.name: t for t in tools}
    
    async def execute(self, plan):
        """并行执行"""
        
        async def run_tool(tool_name, params):
            tool = self.tools.get(tool_name)
            if not tool:
                return {"error": f"工具不存在: {tool_name}"}
            return await tool.execute_async(**params)
        
        # 创建任务
        tasks = [
            run_tool(step['tool'], step['params'])
            for step in plan
        ]
        
        # 并行执行
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return results
```

### 6.5.3 条件分支

```python
class ConditionalToolChain:
    """条件分支工具链"""
    
    def __init__(self, tools):
        self.tools = {t.name: t for t in tools}
    
    def execute(self, plan):
        """条件执行"""
        results = []
        
        for step in plan:
            # 检查条件
            condition = step.get('condition')
            if condition and not self._evaluate_condition(condition, results):
                continue  # 跳过
            
            # 执行工具
            tool_name = step['tool']
            params = step['params']
            
            tool = self.tools.get(tool_name)
            result = tool.execute(**params)
            results.append(result)
        
        return results
    
    def _evaluate_condition(self, condition, results):
        """评估条件"""
        # 简化的条件评估
        # 实际可以根据前一个结果判断
        return True
```

## 6.6 实战：通用工具包Agent

### 6.6.1 完整实现

```python
class ToolAgent:
    """通用工具Agent"""
    
    def __init__(self, llm):
        self.llm = llm
        self.tools = []
        self.tool_map = {}
    
    def add_tool(self, tool):
        """添加工具"""
        self.tools.append(tool)
        self.tool_map[tool.name] = tool
    
    def get_tools_schema(self):
        """获取工具schema"""
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema
                }
            }
            for tool in self.tools
        ]
    
    def run(self, task):
        """运行Agent"""
        
        # 1. 初始调用 - 决定使用哪个工具
        messages = [{"role": "user", "content": task}]
        
        response = self.llm.chat.completions.create(
            model="gpt-4",
            messages=messages,
            tools=self.get_tools_schema()
        )
        
        message = response.choices[0].message
        
        # 2. 检查工具调用
        while message.tool_calls:
            # 执行所有工具调用
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)
                
                tool = self.tool_map.get(tool_name)
                if tool:
                    result = tool.execute(**args)
                else:
                    result = {"error": f"工具不存在: {tool_name}"}
                
                # 将结果添加到消息
                messages.append({
                    "role": "assistant",
                    "tool_calls": [tool_call]
                })
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result)
                })
            
            # 3. 获取下一个响应
            response = self.llm.chat.completions.create(
                model="gpt-4",
                messages=messages,
                tools=self.get_tools_schema()
            )
            
            message = response.choices[0].message
        
        return message.content
```

### 6.6.2 使用示例

```python
# 初始化
llm = ChatOpenAI(model="gpt-4")
agent = ToolAgent(llm)

# 添加工具
agent.add_tool(SearchTool(api_key="xxx").as_langchain_tool())
agent.add_tool(CodeExecutor().as_langchain_tool())
agent.add_tool(FileTool(base_dir="/data").as_langchain_tool())

# 运行任务
result = agent.run("搜索最新的AI新闻，然后保存到一个文件")
print(result)
```

## 本章小结

本章详细介绍了Agent工具调用与环境交互的核心技术。

**Tool Use核心机制**：包括Function Calling和JSON Mode，让LLM能够调用外部函数并获取结构化输出。

**工具设计原则**：原子性（一个工具只做一件事）、确定性（相同输入相同输出）、安全性（输入验证和权限控制）。

**常用工具类型**：搜索、代码执行、文件处理、数据库、API调用、浏览器自动化，每种工具都有完整的实现示例。

**MCP协议**：Anthropic推出的开放协议，标准化AI应用与外部工具的连接，支持Tools、Resources、Prompts等核心概念。

**工具链编排**：支持顺序执行、并行执行、条件分支，可以灵活组合各种工具完成复杂任务。

## 思考题

1. 为什么工具的"原子性"很重要？如果一个工具做了多件事会有什么后果？
2. 在实际应用中，如何平衡工具的灵活性和安全性？
3. MCP协议相比直接API调用的优势是什么？适合什么场景？

## 实践作业

**基础任务**：使用LangChain的Tool功能，实现一个支持搜索和计算的工具Agent。

**进阶任务**：实现一个MCP Server，提供文件操作和API调用能力，并编写Client连接使用。

## 延伸阅读

1. **[入门]** [LangChain Tools](https://python.langchain.com/docs/modules/agents/tools/)
2. **[进阶]** [OpenAI Function Calling](https://platform.openai.com/docs/guides/function-calling)
3. **[高级]** [MCP Protocol Specification](https://spec.modelcontextprotocol.io/)
