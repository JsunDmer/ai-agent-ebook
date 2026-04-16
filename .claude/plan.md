# 电子书图表重新设计方案

## 现状问题

当前 `build-ebook.py` 中的 `ascii_to_html_diagram()` 函数将 ASCII 框图自动解析为 HTML/CSS，但效果差：
- 节点提取不准确（如把箭头 `←──→` 当作节点）
- 标题识别错误（如把多个 box 内容拼成标题）
- 无法表达连接关系、箭头方向
- 所有图表都用同一种"节点行 + 下箭头"布局，无法区分 flow、hierarchy、network 等类型

## 设计目标

为每个 ASCII 图表手工编写高质量的 **内联 SVG** 图，直接嵌入 HTML 输出。

## 技术方案对比

| 方案 | 优点 | 缺点 |
|------|------|------|
| **Mermaid.js** | 语法简洁，生态好 | 需要加载 JS 库；渲染样式不够精细；中文字体对齐问题；需要运行时渲染 |
| **纯 HTML/CSS** | 无依赖 | 表达力有限，难以画箭头和连线 |
| **内联 SVG** | 无依赖、精确控制、矢量清晰、支持暗色主题 CSS 变量、文件体积小 | 需要手写坐标 |

**推荐：内联 SVG**

理由：
1. 零外部依赖，单文件即可运行
2. 完全矢量，任何缩放都清晰
3. 可以通过 CSS 变量 (`var(--text-primary)` 等) 适配暗色/学术/经典主题
4. 箭头、连线、圆角矩形、渐变都原生支持
5. 构建时静态嵌入，不需要 JS 运行时

## 图表清单与设计 (27 个)

### 分类

**A. 架构层次图 (Architecture Layers)** — 7 个
用垂直堆叠的圆角矩形层 + 箭头连接

| # | 位置 | 标题 | 描述 |
|---|------|------|------|
| 1 | ch02 §2.1.1 | Transformer 架构 | Input → Embedding → Encoder → Decoder → Output |
| 4 | ch05 §5.1.3 | Agent Memory 系统 | 短期记忆/长期记忆 双列布局 |
| 7 | ch10 §10.1.1 | 多模态大模型 VLM | 图像+文本 → 融合 → 解码 |
| 17 | ch13 §13.2.1 | 研究助手整体架构 | 前端→API→核心服务→数据 四层 |
| 21 | ch14 §14.2.1 | 数据分析师整体架构 | 前端→核心服务→安全执行→数据 |
| 25 | ch15 §15.2.1 | 智能客服整体架构 | 接入→网关→核心服务→数据 |
| 26 | ch15 §15.2.3 | 客服高可用设计 | 负载均衡→服务集群→数据层 |

**B. 流程图 (Flow/Pipeline)** — 6 个
用水平排列的节点 + 箭头

| # | 位置 | 标题 | 描述 |
|---|------|------|------|
| 2 | ch02 | Multi-Head Attention | Q,K,V → 投影 → 多头 → 拼接 → 输出 |
| 5 | ch04 §4.2.2 | Few-shot 示例 | 这不是图表，是文本示例，保持 `<pre>` |
| 6 | ch06 §6.4.1 | MCP 架构 | LLM ↔ MCP Server ↔ 工具，下挂 Client |
| 7 | ch07 §7.1.1 | RAG 流程 | Query → 检索 → 知识库 → 生成 |
| 13 | ch11 §11.2.5 | 流水线模式 | Stage1 → Stage2 → Stage3 → Stage4 |
| 14 | ch11 §11.6.2 | 软件开发协作 | PM → Architect → Developer → Tester → Review |

**C. 层次/树形图 (Hierarchy)** — 4 个
用上下级的树状分支

| # | 位置 | 标题 | 描述 |
|---|------|------|------|
| 3 | ch03 §3.1.1 | Agent Loop | 感知 → 思考 → 行动 循环 |
| 9 | ch11 §11.2.1 | 中心化模式 | Coordinator → Agent A/B/C |
| 11 | ch11 §11.2.3 | 层次化模式 | CEO → CTO/CFO/CMO → Dev/Fin/Mkt |
| 12 | ch11 §11.2.4 | 竞争模式 | 任务广播 → Agent A/B/C → 评估器 |

**D. 网络图 (Network)** — 1 个
| # | 位置 | 标题 | 描述 |
|---|------|------|------|
| 10 | ch11 §11.2.2 | 去中心化模式 | Agent A ↔ B ↔ C 共享消息总线 |

**E. 功能网格 (Feature Grid)** — 3 个
用网格排列的卡片

| # | 位置 | 标题 | 描述 |
|---|------|------|------|
| 16 | ch13 §13.1.2 | 研究助手核心功能 | 4×2 网格：文献搜索、内容解析... |
| 20 | ch14 §14.1.2 | 数据分析师核心功能 | 3×3 网格 |
| 24 | ch15 §15.1.2 | 客服核心功能 | 3×3 网格 |

**F. 信息层级 (Info Box)** — 1 个
| # | 位置 | 标题 | 描述 |
|---|------|------|------|
| 15 | ch12 §12.1.3 | Agent 学习层次 | L1-L4 层级列表 |

**G. 树形分支 (Branch)** — 1 个
| # | 位置 | 标题 | 描述 |
|---|------|------|------|
| 4b | ch03 §3.5.2 | Tree-of-Thoughts | 问题 → 路径A/B 分支 → 选择最佳 |

**H. 安全架构** — 1 个
| # | 位置 | 标题 | 描述 |
|---|------|------|------|
| 22 | ch14 §14.2.3 | 安全执行架构 | 沙箱隔离层次 |

**I. 目录树 (Dir Tree)** — 3 个 → 保持 `<pre>` 格式
| # | 位置 | 项目 |
|---|------|------|
| 19 | ch13 | research-assistant/ |
| 23 | ch14 | data-analyst/ |
| 27 | ch15 | customer-service/ |

**J. 非图表内容** — 2 个 → 保持原样 `<pre>`
| # | 位置 | 内容 |
|---|------|------|
| 2 | ch02 | Multi-Head Attention 文字说明 |
| 5 | ch04 | Few-shot 示例文本 |

## 实施方案

### 修改 `build-ebook.py`

1. **删除** `parse_ascii_diagram()` 和 `ascii_to_html_diagram()` 自动转换逻辑
2. **新建** `diagrams_svg.py` 模块，包含一个字典 `SVG_DIAGRAMS`，key 为图表标识符（基于标题），value 为手写的内联 SVG 字符串
3. 在 `preprocess_ascii_art()` 中，匹配到 ASCII 图表后通过标题查找对应的 SVG，找不到的保持 `<pre>` fallback
4. SVG 使用 CSS 变量适配主题色

### SVG 设计规范

- 宽度：统一 `width="100%" viewBox="0 0 800 xxx"`，高度根据内容调整
- 字体：`font-family: var(--font-body)` 继承正文字体
- 颜色：使用 `var(--primary)`, `var(--text-primary)`, `var(--bg-surface)` 等 CSS 变量
- 节点：圆角矩形 `rx="8"`, 内部文字居中
- 箭头：使用 `<marker>` 定义箭头，`<line>` 或 `<path>` 绘制
- 间距：节点间距 40-60px，层间距 60-80px
- 响应式：SVG 自动缩放
- 外层包裹：`<div class="arch-diagram"><div class="arch-diagram-title">标题</div>SVG</div>`

### SVG 图表模板示例

```html
<div class="arch-diagram">
  <div class="arch-diagram-title">Agent Loop</div>
  <svg viewBox="0 0 800 300" xmlns="http://www.w3.org/2000/svg" style="width:100%;display:block">
    <defs>
      <marker id="arrow" markerWidth="10" markerHeight="7" refX="10" refY="3.5" orient="auto">
        <polygon points="0 0, 10 3.5, 0 7" fill="var(--text-muted)"/>
      </marker>
    </defs>
    <!-- 节点 -->
    <rect x="100" y="120" width="140" height="60" rx="8"
          fill="var(--bg-code)" stroke="#3b82f6" stroke-width="2"/>
    <text x="170" y="145" text-anchor="middle" fill="var(--text-primary)"
          font-size="14" font-weight="600">感知</text>
    <text x="170" y="165" text-anchor="middle" fill="var(--text-muted)"
          font-size="11">Percept</text>
    <!-- 箭头 -->
    <line x1="240" y1="150" x2="300" y2="150"
          stroke="var(--text-muted)" stroke-width="2" marker-end="url(#arrow)"/>
    ...
  </svg>
</div>
```

## 优先级与工作量

1. **Phase 1**: 核心图表 (1-14) — 出现频率最高的章节图表
2. **Phase 2**: 项目实战图表 (15-27) — 实战篇的架构和功能图

预计每个 SVG 约 30-50 行，总计约 24 个图表需要手写。
