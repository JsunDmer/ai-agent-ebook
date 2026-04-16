"""
手工设计的高质量图表 — HTML/CSS Grid + 内联 SVG
每个图表由 ASCII 图表标题（或唯一关键词）匹配触发
"""

# ──────────────────────────────────────────────────────────
#  公共 SVG defs（箭头 marker），每个页面只需注入一次
# ──────────────────────────────────────────────────────────
SVG_DEFS = '''<svg xmlns="http://www.w3.org/2000/svg" style="position:absolute;width:0;height:0;overflow:hidden">
  <defs>
    <marker id="ah" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
      <polygon points="0 0,10 3.5,0 7" fill="var(--text-muted,#94a3b8)"/>
    </marker>
    <marker id="ah-bi" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0,8 3,0 6" fill="var(--text-muted,#94a3b8)"/>
    </marker>
  </defs>
</svg>'''


def _box(x, y, w, h, label, sub='', color='#3b82f6', rx=8):
    """生成一个圆角矩形节点 SVG 片段"""
    ty = y + h / 2 - (6 if sub else 0)
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="{color}" stroke-width="2"/>',
        f'<text x="{x + w/2}" y="{ty + 5}" text-anchor="middle" '
        f'fill="var(--text-primary,#1c1917)" font-size="13" font-weight="600">{label}</text>',
    ]
    if sub:
        parts.append(
            f'<text x="{x + w/2}" y="{ty + 22}" text-anchor="middle" '
            f'fill="var(--text-muted,#a8a29e)" font-size="11">{sub}</text>'
        )
    return '\n    '.join(parts)


def _arrow(x1, y1, x2, y2, bidirectional=False):
    """生成箭头线 SVG"""
    marker = 'marker-end="url(#ah)"'
    if bidirectional:
        marker = 'marker-start="url(#ah-bi)" marker-end="url(#ah-bi)"'
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="var(--text-muted,#94a3b8)" stroke-width="2" {marker}/>'
    )


def _arrow_path(d):
    """用 path 画弯曲箭头"""
    return (
        f'<path d="{d}" fill="none" '
        f'stroke="var(--text-muted,#94a3b8)" stroke-width="2" marker-end="url(#ah)"/>'
    )


def _text(x, y, label, size=12, color='var(--text-muted,#94a3b8)', anchor='middle', weight='400'):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
        f'fill="{color}" font-size="{size}" font-weight="{weight}">{label}</text>'
    )


def _wrap_svg(viewbox, content, title=''):
    """包裹为完整 arch-diagram"""
    title_html = f'<div class="arch-diagram-title">{title}</div>' if title else ''
    return f'''<div class="arch-diagram">
  {title_html}
  <div class="arch-diagram-body" style="padding:16px 12px">
    <svg viewBox="{viewbox}" xmlns="http://www.w3.org/2000/svg"
         style="width:100%;max-width:800px;display:block;margin:0 auto"
         font-family="var(--font-body,-apple-system,sans-serif)">
      {content}
    </svg>
  </div>
</div>'''


def _wrap_grid(title, grid_html):
    """包裹为 arch-diagram + HTML grid"""
    title_html = f'<div class="arch-diagram-title">{title}</div>' if title else ''
    return f'''<div class="arch-diagram">
  {title_html}
  <div class="arch-diagram-body" style="padding:20px">
    {grid_html}
  </div>
</div>'''


# ═══════════════════════════════════════════════════════════
#  样板 1: Agent Loop — 循环流程图
# ═══════════════════════════════════════════════════════════
def diagram_agent_loop():
    bw, bh = 130, 56  # box width/height
    gap = 50
    y = 50
    nodes = [
        (60, y, '感知', 'Percept', '#3b82f6'),
        (60 + bw + gap, y, '思考', 'Think', '#8b5cf6'),
        (60 + 2*(bw + gap), y, '行动', 'Act', '#10b981'),
    ]
    parts = []
    for x, ny, label, sub, color in nodes:
        parts.append(_box(x, ny, bw, bh, label, sub, color))

    # 正向箭头
    parts.append(_arrow(60 + bw + 4, y + bh/2, 60 + bw + gap - 4, y + bh/2))
    parts.append(_arrow(60 + 2*bw + gap + 4, y + bh/2, 60 + 2*bw + 2*gap - 4, y + bh/2))

    # 反馈回路（底部弯曲）
    loop_y = y + bh + 30
    rx = 60 + bw/2  # 左节点中心
    lx = 60 + 2*(bw + gap) + bw/2  # 右节点中心
    parts.append(
        f'<path d="M{lx},{y + bh} L{lx},{loop_y} L{rx},{loop_y} L{rx},{y + bh}" '
        f'fill="none" stroke="var(--text-muted,#94a3b8)" stroke-width="2" '
        f'stroke-dasharray="6 4" marker-end="url(#ah)"/>'
    )
    parts.append(_text((rx + lx) / 2, loop_y + 18, '环境反馈', 12))

    return _wrap_svg('0 0 640 170', '\n    '.join(parts), 'Agent Loop')


# ═══════════════════════════════════════════════════════════
#  样板 2: 层次化多Agent — 树形图
# ═══════════════════════════════════════════════════════════
def diagram_hierarchy_agents():
    bw, bh = 110, 50
    sw, sh = 90, 44  # small box

    parts = []
    # CEO
    cx = 350
    parts.append(_box(cx - bw/2, 10, bw, bh, 'CEO Agent', '战略决策', '#ef4444'))

    # C-Level
    c_labels = [('CTO Agent', '技术', '#3b82f6'), ('CFO Agent', '财务', '#10b981'), ('CMO Agent', '营销', '#f59e0b')]
    c_y = 100
    c_positions = []
    for i, (label, sub, color) in enumerate(c_labels):
        x = 120 + i * 230 - bw/2
        parts.append(_box(x, c_y, bw, bh, label, sub, color))
        c_positions.append(x + bw/2)

    # CEO → C-Level 箭头
    for cpx in c_positions:
        parts.append(_arrow(cx, 10 + bh, cpx, c_y))

    # Worker Level
    w_labels = [('Dev Agent', '#60a5fa'), ('Fin Agent', '#34d399'), ('Mkt Agent', '#fbbf24')]
    w_y = 190
    for i, (label, color) in enumerate(w_labels):
        x = c_positions[i] - sw/2
        parts.append(_box(x, w_y, sw, sh, label, '', color))
        parts.append(_arrow(c_positions[i], c_y + bh, c_positions[i], w_y))

    return _wrap_svg('0 0 700 250', '\n    '.join(parts), '层次化多Agent协作')


# ═══════════════════════════════════════════════════════════
#  样板 3: 去中心化多Agent — 网络图
# ═══════════════════════════════════════════════════════════
def diagram_decentralized_agents():
    bw, bh = 100, 50
    y = 30
    gap = 80
    positions = []

    parts = []
    agents = [('Agent A', '#3b82f6'), ('Agent B', '#8b5cf6'), ('Agent C', '#10b981')]
    for i, (label, color) in enumerate(agents):
        x = 80 + i * (bw + gap)
        parts.append(_box(x, y, bw, bh, label, '', color))
        positions.append((x + bw/2, y + bh/2))

    # 双向箭头 A ↔ B, B ↔ C
    parts.append(_arrow(positions[0][0] + bw/2 + 4, positions[0][1],
                         positions[1][0] - bw/2 - 4, positions[1][1], bidirectional=True))
    parts.append(_arrow(positions[1][0] + bw/2 + 4, positions[1][1],
                         positions[2][0] - bw/2 - 4, positions[2][1], bidirectional=True))

    # 共享消息总线（底部横条）
    bus_y = y + bh + 35
    bus_x1 = positions[0][0]
    bus_x2 = positions[2][0]
    parts.append(
        f'<rect x="{bus_x1 - 10}" y="{bus_y}" width="{bus_x2 - bus_x1 + 20}" height="30" rx="6" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="var(--border,#e7e5e4)" stroke-width="1.5"/>'
    )
    parts.append(_text((bus_x1 + bus_x2) / 2, bus_y + 19, '共享消息总线', 12,
                        'var(--text-secondary,#57534e)', weight='600'))

    # 竖线连接
    for px, _ in positions:
        parts.append(
            f'<line x1="{px}" y1="{y + bh}" x2="{px}" y2="{bus_y}" '
            f'stroke="var(--text-muted,#94a3b8)" stroke-width="1.5" stroke-dasharray="4 3"/>'
        )

    return _wrap_svg('0 0 620 150', '\n    '.join(parts), '去中心化多Agent协作')


# ═══════════════════════════════════════════════════════════
#  样板 4: 智能研究助手核心功能 — HTML/CSS Grid
# ═══════════════════════════════════════════════════════════
def diagram_research_features():
    colors = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b',
              '#ef4444', '#06b6d4', '#ec4899', '#6366f1']
    features = [
        ('文献搜索', '多源学术检索'),
        ('内容解析', 'PDF/HTML 解析'),
        ('知识图谱', '实体关系抽取'),
        ('综述生成', '自动综述写作'),
        ('问答对话', '多轮学术问答'),
        ('趋势分析', '领域热点追踪'),
        ('摘要生成', '论文自动摘要'),
        ('导出报告', '多格式导出'),
    ]
    cards = []
    for i, (name, desc) in enumerate(features):
        c = colors[i % len(colors)]
        cards.append(
            f'<div style="background:var(--bg-code,#f8f9fa);border:2px solid {c};'
            f'border-radius:var(--radius,8px);padding:14px 12px;text-align:center;'
            f'transition:transform .15s,box-shadow .15s" '
            f'onmouseover="this.style.transform=\'translateY(-2px)\';this.style.boxShadow=\'0 4px 12px rgba(0,0,0,.1)\'" '
            f'onmouseout="this.style.transform=\'none\';this.style.boxShadow=\'none\'">'
            f'<div style="font-size:.9rem;font-weight:700;color:{c};margin-bottom:4px">{name}</div>'
            f'<div style="font-size:.78rem;color:var(--text-muted,#a8a29e)">{desc}</div>'
            f'</div>'
        )
    grid_html = (
        '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px">'
        + ''.join(cards)
        + '</div>'
    )
    return _wrap_grid('智能研究助手核心功能', grid_html)


# ═══════════════════════════════════════════════════════════
#  5: Transformer 架构 — 纵向层次图
# ═══════════════════════════════════════════════════════════
def diagram_transformer():
    bw, bh = 160, 44
    cx = 300  # center x
    gap = 20
    layers = [
        ('Input', '输入序列', '#6366f1'),
        ('Embedding + Position', '词嵌入 + 位置编码', '#3b82f6'),
        ('Encoder', 'Multi-Head Attention + FFN', '#8b5cf6'),
        ('Decoder', 'Masked Attention + Cross Attn', '#a855f7'),
        ('Linear + Softmax', '输出概率分布', '#10b981'),
    ]
    parts = []
    for i, (label, sub, color) in enumerate(layers):
        y = 10 + i * (bh + gap)
        parts.append(_box(cx - bw/2, y, bw, bh, label, sub, color))
        if i > 0:
            parts.append(_arrow(cx, y - gap + 2, cx, y - 2))
    total_h = 10 + len(layers) * (bh + gap)
    return _wrap_svg(f'0 0 600 {total_h}', '\n    '.join(parts), 'Transformer 架构')


# ═══════════════════════════════════════════════════════════
#  6: Tree-of-Thoughts — 分支探索图
# ═══════════════════════════════════════════════════════════
def diagram_tot():
    bw, bh = 100, 40
    sw, sh = 80, 36
    parts = []
    # Root: 问题
    parts.append(_box(250 - bw/2, 10, bw, bh, '问题', '', '#6366f1'))
    # Branch A, B
    branches = [('路径 A', '#3b82f6', 140), ('路径 B', '#10b981', 360)]
    for label, color, x in branches:
        parts.append(_box(x - sw/2, 80, sw, sh, label, '', color))
        parts.append(_arrow(250, 10 + bh, x, 80))
    # Sub-branches A1, A2
    subs_a = [('A1', 80), ('A2', 200)]
    for label, x in subs_a:
        parts.append(_box(x - 36, 148, 72, sh, label, '', '#60a5fa'))
        parts.append(_arrow(140, 80 + sh, x, 148))
    # Sub-branches B1, B2
    subs_b = [('B1', 320), ('B2', 400)]
    for label, x in subs_b:
        parts.append(_box(x - 36, 148, 72, sh, label, '', '#34d399'))
        parts.append(_arrow(360, 80 + sh, x, 148))
    # Evaluator
    parts.append(_box(250 - 60, 218, 120, bh, '选择最佳', '', '#f59e0b'))
    for x in [80, 200, 320, 400]:
        parts.append(
            f'<line x1="{x}" y1="{148 + sh}" x2="250" y2="218" '
            f'stroke="var(--text-muted,#94a3b8)" stroke-width="1.5" stroke-dasharray="4 3"/>'
        )
    return _wrap_svg('0 0 500 270', '\n    '.join(parts), 'Tree-of-Thoughts 推理')


# ═══════════════════════════════════════════════════════════
#  7: Agent Memory 系统 — 双列结构
# ═══════════════════════════════════════════════════════════
def diagram_agent_memory():
    parts = []
    bw, bh = 130, 50
    # 标题横条
    parts.append(
        f'<rect x="60" y="10" width="480" height="36" rx="6" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#6366f1" stroke-width="2"/>'
    )
    parts.append(_text(300, 34, 'Agent Memory 系统', 14, 'var(--text-primary,#1c1917)', weight='700'))

    # 短期记忆列
    parts.append(_box(80, 70, bw, bh, '短期记忆', 'Context Window', '#3b82f6'))
    parts.append(_box(80, 140, bw, bh, '对话历史', '用户偏好', '#60a5fa'))
    parts.append(_arrow(80 + bw/2, 70 + bh, 80 + bw/2, 140))
    parts.append(_text(80 + bw/2, 210, '← 当前对话', 11))

    # 长期记忆列
    parts.append(_box(390, 70, bw, bh, '长期记忆', 'Knowledge Store', '#10b981'))
    parts.append(_box(390, 140, bw, bh, '知识存储', '经验总结', '#34d399'))
    parts.append(_arrow(390 + bw/2, 70 + bh, 390 + bw/2, 140))
    parts.append(_text(390 + bw/2, 210, '← 跨会话', 11))

    # 双向连接
    parts.append(_arrow(80 + bw + 4, 95, 390 - 4, 95, bidirectional=True))
    parts.append(_arrow(80 + bw + 4, 165, 390 - 4, 165, bidirectional=True))

    return _wrap_svg('0 0 600 230', '\n    '.join(parts), 'Agent Memory 系统')


# ═══════════════════════════════════════════════════════════
#  8: MCP 架构 — 三方通信
# ═══════════════════════════════════════════════════════════
def diagram_mcp():
    bw, bh = 120, 50
    parts = []
    nodes = [
        (60, 40, 'LLM / Agent', '', '#3b82f6'),
        (240, 40, 'MCP Server', '', '#8b5cf6'),
        (420, 40, '工具 / 数据源', '', '#10b981'),
    ]
    for x, y, label, sub, color in nodes:
        parts.append(_box(x, y, bw, bh, label, sub, color))
    # 双向箭头
    parts.append(_arrow(60 + bw + 4, 65, 240 - 4, 65, bidirectional=True))
    parts.append(_arrow(240 + bw + 4, 65, 420 - 4, 65, bidirectional=True))
    # MCP Client (下方)
    parts.append(_box(240, 130, bw, bh, 'MCP Client', '', '#f59e0b'))
    parts.append(_arrow(300, 40 + bh, 300, 130))
    return _wrap_svg('0 0 600 200', '\n    '.join(parts), 'MCP 架构')


# ═══════════════════════════════════════════════════════════
#  9: RAG 流程 — 检索增强生成
# ═══════════════════════════════════════════════════════════
def diagram_rag():
    bw, bh = 110, 50
    parts = []
    # 上排: Query → 检索器 → 知识库
    parts.append(_box(40, 30, bw, bh, '用户 Query', '', '#3b82f6'))
    parts.append(_box(200, 30, bw, bh, '检索器', 'Retriever', '#8b5cf6'))
    parts.append(_box(360, 30, bw, bh, '知识库', 'Vector DB', '#6366f1'))
    parts.append(_arrow(40 + bw + 4, 55, 200 - 4, 55))
    parts.append(_arrow(200 + bw + 4, 55, 360 - 4, 55))
    # 下排: 相关文档 + Query → LLM → 生成回答
    parts.append(_box(200, 120, bw, bh, 'LLM 生成器', '', '#10b981'))
    parts.append(_box(360, 120, bw, bh, '生成回答', '', '#f59e0b'))
    # 知识库 → 相关文档 → LLM
    parts.append(_arrow(360 + bw/2, 30 + bh, 360 + bw/2, 120))
    parts.append(_text(360 + bw/2 + 50, 95, '相关文档', 11))
    # Query → LLM
    parts.append(_arrow_path(f'M{40 + bw/2},{30 + bh} L{40 + bw/2},95 L{200},95 L{200},{120}'))
    # LLM → 回答
    parts.append(_arrow(200 + bw + 4, 145, 360 - 4, 145))
    return _wrap_svg('0 0 540 190', '\n    '.join(parts), 'RAG 检索增强生成流程')


# ═══════════════════════════════════════════════════════════
#  10: VLM 多模态架构 — 融合流程
# ═══════════════════════════════════════════════════════════
def diagram_vlm():
    bw, bh = 120, 44
    parts = []
    # 图像路径
    parts.append(_box(30, 20, bw, bh, '图像输入', '', '#ef4444'))
    parts.append(_box(200, 20, bw, bh, '视觉 Encoder', '', '#f59e0b'))
    parts.append(_arrow(30 + bw + 4, 42, 200 - 4, 42))
    # 文本路径
    parts.append(_box(30, 90, bw, bh, '文本输入', '', '#3b82f6'))
    parts.append(_box(200, 90, bw, bh, '语言 Embedding', '', '#8b5cf6'))
    parts.append(_arrow(30 + bw + 4, 112, 200 - 4, 112))
    # 融合
    parts.append(_box(370, 55, 100, bh, '融合层', '', '#6366f1'))
    parts.append(_arrow(200 + bw + 4, 42, 370 - 4, 55 + bh/2))
    parts.append(_arrow(200 + bw + 4, 112, 370 - 4, 55 + bh/2))
    # 输出
    parts.append(_box(520, 55, 100, bh, 'LLM 解码', '', '#10b981'))
    parts.append(_arrow(370 + 100 + 4, 55 + bh/2, 520 - 4, 55 + bh/2))
    return _wrap_svg('0 0 660 150', '\n    '.join(parts), '多模态大模型 VLM 架构')


# ═══════════════════════════════════════════════════════════
#  11: 中心化多Agent — 协调器模式
# ═══════════════════════════════════════════════════════════
def diagram_centralized_agents():
    bw, bh = 120, 50
    sw, sh = 90, 44
    parts = []
    # Coordinator
    cx = 300
    parts.append(_box(cx - bw/2, 10, bw, bh, '协调器', 'Coordinator', '#ef4444'))
    # Agents
    agents = [('Agent A', '#3b82f6', 100), ('Agent B', '#10b981', 300), ('Agent C', '#f59e0b', 500)]
    for label, color, x in agents:
        parts.append(_box(x - sw/2, 100, sw, sh, label, '', color))
        parts.append(_arrow(cx, 10 + bh, x, 100))
    return _wrap_svg('0 0 600 160', '\n    '.join(parts), '中心化多Agent协作')


# ═══════════════════════════════════════════════════════════
#  12: 竞争模式 — 广播 + 评估
# ═══════════════════════════════════════════════════════════
def diagram_competitive_agents():
    bw, bh = 120, 46
    sw, sh = 90, 42
    parts = []
    cx = 300
    # 任务广播
    parts.append(_box(cx - bw/2, 10, bw, bh, '任务广播', '', '#6366f1'))
    # Agents
    agents = [('Agent A', '#3b82f6', 100), ('Agent B', '#10b981', 300), ('Agent C', '#f59e0b', 500)]
    for label, color, x in agents:
        parts.append(_box(x - sw/2, 90, sw, sh, label, '', color))
        parts.append(_arrow(cx, 10 + bh, x, 90))
    # 评估器
    parts.append(_box(cx - bw/2, 170, bw, bh, '评估器', 'Evaluator', '#ef4444'))
    for _, _, x in agents:
        parts.append(_arrow(x, 90 + sh, cx, 170))
    return _wrap_svg('0 0 600 230', '\n    '.join(parts), '竞争模式多Agent协作')


# ═══════════════════════════════════════════════════════════
#  13: 流水线模式 — 顺序流
# ═══════════════════════════════════════════════════════════
def diagram_pipeline_agents():
    bw, bh = 100, 50
    gap = 40
    parts = []
    stages = [
        ('Stage 1', '数据采集', '#3b82f6'),
        ('Stage 2', '数据清洗', '#8b5cf6'),
        ('Stage 3', '分析处理', '#10b981'),
        ('Stage 4', '结果输出', '#f59e0b'),
    ]
    for i, (label, sub, color) in enumerate(stages):
        x = 40 + i * (bw + gap)
        parts.append(_box(x, 30, bw, bh, label, sub, color))
        if i > 0:
            parts.append(_arrow(x - gap + 4, 55, x - 4, 55))
    total_w = 40 + len(stages) * (bw + gap)
    return _wrap_svg(f'0 0 {total_w} 110', '\n    '.join(parts), '流水线模式')


# ═══════════════════════════════════════════════════════════
#  14: 软件开发团队协作 — 流程 + Code Review
# ═══════════════════════════════════════════════════════════
def diagram_dev_collaboration():
    bw, bh = 110, 50
    gap = 30
    parts = []
    roles = [
        ('PM', '需求分析', '#3b82f6'),
        ('Architect', '架构设计', '#8b5cf6'),
        ('Developer', '代码实现', '#10b981'),
        ('Tester', '测试验证', '#f59e0b'),
    ]
    for i, (label, sub, color) in enumerate(roles):
        x = 30 + i * (bw + gap)
        parts.append(_box(x, 20, bw, bh, label, sub, color))
        if i > 0:
            parts.append(_arrow(x - gap + 4, 45, x - 4, 45))
    # 反馈横条
    total_w = 30 + len(roles) * (bw + gap) - gap
    bar_y = 100
    parts.append(
        f'<rect x="30" y="{bar_y}" width="{total_w - 30}" height="30" rx="6" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#ef4444" stroke-width="2"/>'
    )
    parts.append(_text((30 + total_w) / 2, bar_y + 19, 'Code Review & 反馈', 12,
                        '#ef4444', weight='600'))
    # 竖线
    for i in range(len(roles)):
        x = 30 + i * (bw + gap) + bw / 2
        parts.append(
            f'<line x1="{x}" y1="{20 + bh}" x2="{x}" y2="{bar_y}" '
            f'stroke="var(--text-muted,#94a3b8)" stroke-width="1.5" stroke-dasharray="4 3"/>'
        )
    return _wrap_svg(f'0 0 {total_w + 30} 150', '\n    '.join(parts), '软件开发团队协作流程')


# ═══════════════════════════════════════════════════════════
#  15: Agent 学习层次 — L1-L4 层级
# ═══════════════════════════════════════════════════════════
def diagram_learning_levels():
    levels = [
        ('L4', '元学习', 'Learn to Learn — 学习如何学习，快速适应新任务', '#ef4444'),
        ('L3', '持续学习', 'Continuous — 边做边学，不遗忘旧技能', '#f59e0b'),
        ('L2', '经验学习', 'Experience — 从成功/失败中学习，积累经验', '#3b82f6'),
        ('L1', '零样本泛化', 'Zero-shot — 泛化到新任务，基础能力', '#10b981'),
    ]
    cards = []
    for level, name, desc, color in levels:
        cards.append(
            f'<div style="display:flex;align-items:center;gap:14px;background:var(--bg-code,#f8f9fa);'
            f'border-left:4px solid {color};border-radius:0 var(--radius,8px) var(--radius,8px) 0;'
            f'padding:12px 16px;margin-bottom:8px">'
            f'<span style="font-size:1.1rem;font-weight:800;color:{color};min-width:32px">{level}</span>'
            f'<div>'
            f'<div style="font-size:.9rem;font-weight:700;color:var(--text-primary,#1c1917)">{name}</div>'
            f'<div style="font-size:.78rem;color:var(--text-muted,#a8a29e);margin-top:2px">{desc}</div>'
            f'</div>'
            f'</div>'
        )
    grid_html = ''.join(cards)
    return _wrap_grid('Agent 学习层次', grid_html)


# ═══════════════════════════════════════════════════════════
#  16: 研究助手整体架构 — 四层分层
# ═══════════════════════════════════════════════════════════
def diagram_research_arch():
    parts = []
    w, lh = 500, 44
    gap = 16
    cx = 280

    layers = [
        ('前端层 (Streamlit)', '搜索框 | 结果展示 | 知识图谱 | 报告生成', '#3b82f6'),
        ('API 层 (FastAPI)', '/search | /analyze | /export | /chat', '#8b5cf6'),
    ]
    y = 10
    for label, sub, color in layers:
        parts.append(
            f'<rect x="{cx - w/2}" y="{y}" width="{w}" height="{lh}" rx="8" '
            f'fill="var(--bg-code,#f8f9fa)" stroke="{color}" stroke-width="2"/>'
        )
        parts.append(_text(cx, y + 18, label, 13, 'var(--text-primary,#1c1917)', weight='600'))
        parts.append(_text(cx, y + 34, sub, 11))
        y += lh + gap
        if y < 200:
            parts.append(_arrow(cx, y - gap + 2, cx, y - 2))

    # 核心服务层 — 3 个小框
    core_y = y
    parts.append(
        f'<rect x="{cx - w/2}" y="{core_y}" width="{w}" height="70" rx="8" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#10b981" stroke-width="2"/>'
    )
    parts.append(_text(cx, core_y + 16, '核心服务层', 13, 'var(--text-primary,#1c1917)', weight='600'))
    parts.append(_arrow(cx, core_y - gap + 2, cx, core_y - 2))
    services = ['搜索服务', '分析服务', '生成服务']
    sw = 120
    for i, s in enumerate(services):
        sx = cx - (len(services) * sw + (len(services)-1)*16)/2 + i * (sw + 16)
        parts.append(_box(sx, core_y + 28, sw, 32, s, '', '#34d399'))
    y = core_y + 70 + gap

    # 数据层
    parts.append(_arrow(cx, y - gap + 2, cx, y - 2))
    parts.append(
        f'<rect x="{cx - w/2}" y="{y}" width="{w}" height="70" rx="8" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#f59e0b" stroke-width="2"/>'
    )
    parts.append(_text(cx, y + 16, '数据层', 13, 'var(--text-primary,#1c1917)', weight='600'))
    data_items = ['文档库', '向量库', '知识图谱']
    for i, s in enumerate(data_items):
        sx = cx - (len(data_items) * sw + (len(data_items)-1)*16)/2 + i * (sw + 16)
        parts.append(_box(sx, y + 28, sw, 32, s, '', '#fbbf24'))
    total_h = y + 70 + 10
    return _wrap_svg(f'0 0 600 {total_h}', '\n    '.join(parts), '智能研究助手架构')


# ═══════════════════════════════════════════════════════════
#  17: 数据分析师核心功能 — 3×3 网格 (含最后一行2个)
# ═══════════════════════════════════════════════════════════
def diagram_analyst_features():
    colors = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b',
              '#ef4444', '#06b6d4', '#ec4899', '#6366f1']
    features = [
        ('自然语言转代码', 'NL2Code'),
        ('SQL 生成', '自然语言→SQL'),
        ('数据执行', '安全沙箱执行'),
        ('安全沙箱', '隔离运行环境'),
        ('可视化生成', '图表自动生成'),
        ('报告生成', '分析报告输出'),
        ('异常检测', '数据异常识别'),
        ('预测建模', '趋势预测分析'),
    ]
    cards = []
    for i, (name, desc) in enumerate(features):
        c = colors[i % len(colors)]
        cards.append(
            f'<div style="background:var(--bg-code,#f8f9fa);border:2px solid {c};'
            f'border-radius:var(--radius,8px);padding:14px 12px;text-align:center;'
            f'transition:transform .15s,box-shadow .15s" '
            f'onmouseover="this.style.transform=\'translateY(-2px)\';this.style.boxShadow=\'0 4px 12px rgba(0,0,0,.1)\'" '
            f'onmouseout="this.style.transform=\'none\';this.style.boxShadow=\'none\'">'
            f'<div style="font-size:.9rem;font-weight:700;color:{c};margin-bottom:4px">{name}</div>'
            f'<div style="font-size:.78rem;color:var(--text-muted,#a8a29e)">{desc}</div>'
            f'</div>'
        )
    grid_html = (
        '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px">'
        + ''.join(cards)
        + '</div>'
    )
    return _wrap_grid('自动化数据分析师功能', grid_html)


# ═══════════════════════════════════════════════════════════
#  18: 数据分析师整体架构 — 三层
# ═══════════════════════════════════════════════════════════
def diagram_analyst_arch():
    parts = []
    w, lh = 500, 44
    gap = 16
    cx = 280

    # 前端层
    y = 10
    parts.append(
        f'<rect x="{cx - w/2}" y="{y}" width="{w}" height="{lh}" rx="8" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#3b82f6" stroke-width="2"/>'
    )
    parts.append(_text(cx, y + 18, '前端 (Streamlit)', 13, 'var(--text-primary,#1c1917)', weight='600'))
    parts.append(_text(cx, y + 34, '自然语言输入 | 表格展示 | 图表展示 | 报告', 11))

    # 核心服务层
    core_y = y + lh + gap
    parts.append(_arrow(cx, core_y - gap + 2, cx, core_y - 2))
    parts.append(
        f'<rect x="{cx - w/2}" y="{core_y}" width="{w}" height="90" rx="8" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#8b5cf6" stroke-width="2"/>'
    )
    parts.append(_text(cx, core_y + 16, '核心服务层', 13, 'var(--text-primary,#1c1917)', weight='600'))
    services_1 = ['意图识别', '代码生成', '可视化生成']
    services_2 = ['安全执行', '异常检测', '报告生成']
    sw = 120
    for i, s in enumerate(services_1):
        sx = cx - (3 * sw + 2*16)/2 + i * (sw + 16)
        parts.append(_box(sx, core_y + 26, sw, 26, s, '', '#a78bfa'))
    for i, s in enumerate(services_2):
        sx = cx - (3 * sw + 2*16)/2 + i * (sw + 16)
        parts.append(_box(sx, core_y + 58, sw, 26, s, '', '#a78bfa'))

    # 数据层
    data_y = core_y + 90 + gap
    parts.append(_arrow(cx, data_y - gap + 2, cx, data_y - 2))
    parts.append(
        f'<rect x="{cx - w/2}" y="{data_y}" width="{w}" height="56" rx="8" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#10b981" stroke-width="2"/>'
    )
    parts.append(_text(cx, data_y + 16, '数据层', 13, 'var(--text-primary,#1c1917)', weight='600'))
    data_items = ['数据库', '数据湖', 'API']
    for i, s in enumerate(data_items):
        sx = cx - (3 * sw + 2*16)/2 + i * (sw + 16)
        parts.append(_box(sx, data_y + 24, sw, 26, s, '', '#34d399'))

    total_h = data_y + 56 + 10
    return _wrap_svg(f'0 0 600 {total_h}', '\n    '.join(parts), '数据分析师架构')


# ═══════════════════════════════════════════════════════════
#  19: 安全执行架构 — 流程 + 检测
# ═══════════════════════════════════════════════════════════
def diagram_security_arch():
    bw, bh = 90, 44
    parts = []
    # 主流程
    steps = [
        ('用户输入', '#3b82f6', 20),
        ('代码审查', '#8b5cf6', 140),
        ('沙箱执行', '#f59e0b', 260),
        ('执行结果', '#10b981', 380),
    ]
    y = 30
    for label, color, x in steps:
        parts.append(_box(x, y, bw, bh, label, '', color))
    for i in range(len(steps) - 1):
        parts.append(_arrow(steps[i][2] + bw + 4, y + bh/2, steps[i+1][2] - 4, y + bh/2))

    # 危险检测（下方挂在审查上）
    det_y = y + bh + 30
    parts.append(_box(100, det_y, 160, bh + 20, '', '', '#ef4444'))
    parts.append(_text(180, det_y + 14, '危险检测', 12, '#ef4444', weight='600'))
    checks = ['SQL 注入检测', '系统命令检测', '无限循环检测', '资源消耗限制']
    for i, c in enumerate(checks):
        parts.append(_text(180, det_y + 30 + i * 14, c, 10, 'var(--text-muted,#94a3b8)'))
    # 连线
    parts.append(_arrow(180, y + bh, 180, det_y))

    total_h = det_y + bh + 30
    return _wrap_svg(f'0 0 520 {total_h}', '\n    '.join(parts), '安全执行架构')


# ═══════════════════════════════════════════════════════════
#  20: 客服核心功能 — 3×3 网格
# ═══════════════════════════════════════════════════════════
def diagram_cs_features():
    colors = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b',
              '#ef4444', '#06b6d4', '#ec4899', '#6366f1', '#14b8a6']
    features = [
        ('多轮对话', '对话管理'),
        ('RAG 知识库', '知识检索'),
        ('工单管理', '自动创建'),
        ('人机协同', '智能路由'),
        ('多语言支持', '翻译'),
        ('情感分析', '情绪识别'),
        ('意图识别', '分类'),
        ('对话摘要', '自动总结'),
        ('数据分析', '报表'),
    ]
    cards = []
    for i, (name, desc) in enumerate(features):
        c = colors[i % len(colors)]
        cards.append(
            f'<div style="background:var(--bg-code,#f8f9fa);border:2px solid {c};'
            f'border-radius:var(--radius,8px);padding:14px 12px;text-align:center;'
            f'transition:transform .15s,box-shadow .15s" '
            f'onmouseover="this.style.transform=\'translateY(-2px)\';this.style.boxShadow=\'0 4px 12px rgba(0,0,0,.1)\'" '
            f'onmouseout="this.style.transform=\'none\';this.style.boxShadow=\'none\'">'
            f'<div style="font-size:.9rem;font-weight:700;color:{c};margin-bottom:4px">{name}</div>'
            f'<div style="font-size:.78rem;color:var(--text-muted,#a8a29e)">{desc}</div>'
            f'</div>'
        )
    grid_html = (
        '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px">'
        + ''.join(cards)
        + '</div>'
    )
    return _wrap_grid('企业级智能客服核心功能', grid_html)


# ═══════════════════════════════════════════════════════════
#  21: 客服整体架构 — 四层
# ═══════════════════════════════════════════════════════════
def diagram_cs_arch():
    parts = []
    w = 520
    cx = 290
    gap = 16

    # 接入层
    y = 10
    parts.append(
        f'<rect x="{cx - w/2}" y="{y}" width="{w}" height="44" rx="8" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#3b82f6" stroke-width="2"/>'
    )
    parts.append(_text(cx, y + 18, '接入层', 13, 'var(--text-primary,#1c1917)', weight='600'))
    parts.append(_text(cx, y + 34, 'Web Chat | App | 微信 | WhatsApp | 电话 API', 11))

    # 网关层
    gw_y = y + 44 + gap
    parts.append(_arrow(cx, gw_y - gap + 2, cx, gw_y - 2))
    parts.append(
        f'<rect x="{cx - w/2}" y="{gw_y}" width="{w}" height="44" rx="8" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#8b5cf6" stroke-width="2"/>'
    )
    parts.append(_text(cx, gw_y + 18, '网关层 (API Gateway)', 13, 'var(--text-primary,#1c1917)', weight='600'))
    parts.append(_text(cx, gw_y + 34, '限流 | 鉴权 | 路由 | 日志 | 监控', 11))

    # 核心服务层
    core_y = gw_y + 44 + gap
    parts.append(_arrow(cx, core_y - gap + 2, cx, core_y - 2))
    parts.append(
        f'<rect x="{cx - w/2}" y="{core_y}" width="{w}" height="90" rx="8" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#10b981" stroke-width="2"/>'
    )
    parts.append(_text(cx, core_y + 16, '核心服务层', 13, 'var(--text-primary,#1c1917)', weight='600'))
    sw = 130
    svc_1 = ['对话管理服务', '意图识别服务', 'RAG 服务']
    svc_2 = ['工单服务', '人机协同服务', '分析服务']
    for i, s in enumerate(svc_1):
        sx = cx - (3 * sw + 2*16)/2 + i * (sw + 16)
        parts.append(_box(sx, core_y + 26, sw, 26, s, '', '#34d399'))
    for i, s in enumerate(svc_2):
        sx = cx - (3 * sw + 2*16)/2 + i * (sw + 16)
        parts.append(_box(sx, core_y + 58, sw, 26, s, '', '#34d399'))

    # 数据层
    data_y = core_y + 90 + gap
    parts.append(_arrow(cx, data_y - gap + 2, cx, data_y - 2))
    parts.append(
        f'<rect x="{cx - w/2}" y="{data_y}" width="{w}" height="56" rx="8" '
        f'fill="var(--bg-code,#f8f9fa)" stroke="#f59e0b" stroke-width="2"/>'
    )
    parts.append(_text(cx, data_y + 16, '数据层', 13, 'var(--text-primary,#1c1917)', weight='600'))
    data_items = ['对话存储', '知识库', '工单库', '分析存储']
    dsw = 100
    for i, s in enumerate(data_items):
        sx = cx - (4 * dsw + 3*12)/2 + i * (dsw + 12)
        parts.append(_box(sx, data_y + 24, dsw, 26, s, '', '#fbbf24'))

    total_h = data_y + 56 + 10
    return _wrap_svg(f'0 0 620 {total_h}', '\n    '.join(parts), '企业级智能客服架构')


# ═══════════════════════════════════════════════════════════
#  22: 高可用架构设计
# ═══════════════════════════════════════════════════════════
def diagram_ha_arch():
    parts = []
    cx = 280
    bw, bh = 160, 44
    # Load Balancer
    parts.append(_box(cx - bw/2, 10, bw, bh, 'Load Balancer', '多节点', '#ef4444'))
    # API Pods
    pod_y = 80
    pods = [('API Pod 1', 140), ('API Pod 2', 300), ('...', 430)]
    for label, x in pods:
        w = 100 if label != '...' else 50
        parts.append(_box(x - w/2, pod_y, w, 40, label, '', '#3b82f6'))
    parts.append(_arrow(cx, 10 + bh, 140, pod_y))
    parts.append(_arrow(cx, 10 + bh, 300, pod_y))
    parts.append(_arrow(cx, 10 + bh, 430, pod_y))
    parts.append(_text(480, pod_y + 24, '水平扩展', 11, '#3b82f6'))

    # Shared State
    state_y = pod_y + 40 + 30
    parts.append(_box(cx - 90, state_y, 180, bh, 'Shared State', 'Redis 集群', '#10b981'))
    for _, x in pods[:2]:
        parts.append(
            f'<line x1="{x}" y1="{pod_y + 40}" x2="{cx}" y2="{state_y}" '
            f'stroke="var(--text-muted,#94a3b8)" stroke-width="1.5" stroke-dasharray="4 3"/>'
        )

    total_h = state_y + bh + 10
    return _wrap_svg(f'0 0 560 {total_h}', '\n    '.join(parts), '高可用架构设计')


# ═══════════════════════════════════════════════════════════
#  注册表：ASCII 图表标题关键词 → 生成函数
# ═══════════════════════════════════════════════════════════
DIAGRAM_REGISTRY = {
    # ch03: Agent Loop
    'Agent Loop': diagram_agent_loop,
    '感知-思考-行动循环': diagram_agent_loop,
    # ch02: Transformer
    'Transformer': diagram_transformer,
    # ch03: Tree-of-Thoughts
    '路径A': diagram_tot,
    '选择最佳路径': diagram_tot,
    # ch05: Agent Memory
    'Agent Memory': diagram_agent_memory,
    '短期记忆': diagram_agent_memory,
    # ch06: MCP
    'MCP架构': diagram_mcp,
    'MCP Server': diagram_mcp,
    # ch07: RAG
    'RAG流程': diagram_rag,
    '检索器': diagram_rag,
    # ch10: VLM
    '多模态大模型架构': diagram_vlm,
    '视觉Encoder': diagram_vlm,
    # ch11: 中心化
    'Coordinator': diagram_centralized_agents,
    '协调器': diagram_centralized_agents,
    # ch11: 层次化
    'CEO Agent': diagram_hierarchy_agents,
    '层次化模式': diagram_hierarchy_agents,
    # ch11: 去中心化
    '去中心化模式': diagram_decentralized_agents,
    '共享消息总线': diagram_decentralized_agents,
    # ch11: 竞争
    '任务广播': diagram_competitive_agents,
    'Evaluator': diagram_competitive_agents,
    # ch11: 流水线
    'Stage': diagram_pipeline_agents,
    # ch11: 软件开发协作
    'Architect': diagram_dev_collaboration,
    'Code Review': diagram_dev_collaboration,
    # ch12: Agent 学习层次
    'Agent学习层次': diagram_learning_levels,
    '零样本泛化': diagram_learning_levels,
    # ch13: 研究助手功能
    '智能研究助手核心功能': diagram_research_features,
    # ch13: 研究助手架构
    '智能研究助手架构': diagram_research_arch,
    # ch14: 数据分析师功能
    '自动化数据分析师功能': diagram_analyst_features,
    '自动化数据分析师': diagram_analyst_features,
    # ch14: 数据分析师架构
    '数据分析师架构': diagram_analyst_arch,
    # ch14: 安全执行
    '安全执行架构': diagram_security_arch,
    '危险检测': diagram_security_arch,
    # ch15: 客服功能
    '企业级智能客服核心功能': diagram_cs_features,
    # ch15: 客服架构
    '企业级智能客服架构': diagram_cs_arch,
    # ch15: 高可用
    '高可用架构设计': diagram_ha_arch,
    'Load Balancer': diagram_ha_arch,
}


def lookup_diagram(ascii_text: str):
    """根据 ASCII 图表文本内容查找匹配的手工图表。
    返回 HTML 字符串，或 None 表示无匹配（应 fallback）。
    """
    for keyword, fn in DIAGRAM_REGISTRY.items():
        if keyword in ascii_text:
            return fn()
    return None
