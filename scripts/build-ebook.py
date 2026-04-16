#!/usr/bin/env python3
"""
AI Agent 电子书 HTML 生成器
将 merged-book.md 转换为带侧边栏导航、风格切换、图表嵌入的完整 HTML 电子书
"""

import re
import html
import markdown
from pathlib import Path
from diagrams_svg import lookup_diagram, SVG_DEFS

BASE_DIR = Path(__file__).resolve().parent.parent
MD_FILE = BASE_DIR / "merged-book.md"
OUTPUT_FILE = BASE_DIR / "output" / "ai-agent-ebook.html"

# 章节定义
CHAPTERS = [
    ("ch01", "第 1 章", "走进AI Agent的世界", "part1", "理解AI Agent的核心概念，掌握其与传统AI的区别"),
    ("ch02", "第 2 章", "大模型基础", "part1", "深入理解Transformer架构与大模型工作原理"),
    ("ch03", "第 3 章", "Agent核心架构与设计模式", "part2", "掌握ReAct、Plan-Execute等核心架构模式"),
    ("ch04", "第 4 章", "Prompt工程", "part2", "从基础到高级的Prompt设计技术"),
    ("ch05", "第 5 章", "记忆系统", "part2", "构建Agent的短期、长期和工作记忆"),
    ("ch06", "第 6 章", "工具调用", "part2", "实现Agent与外部工具和API的交互"),
    ("ch07", "第 7 章", "RAG技术", "part2", "检索增强生成技术与知识增强"),
    ("ch08", "第 8 章", "模型微调", "part3", "模型微调与定制化训练技术"),
    ("ch09", "第 9 章", "推理优化", "part3", "大模型推理性能优化策略"),
    ("ch10", "第 10 章", "多模态Agent", "part3", "视觉、语音、视频多模态能力整合"),
    ("ch11", "第 11 章", "多Agent系统", "part3", "多Agent协作与通信机制"),
    ("ch12", "第 12 章", "Agent自我进化", "part3", "Agent自主学习与自我改进"),
    ("ch13", "第 13 章", "智能研究助手", "part4", "构建自动化学术研究助手"),
    ("ch14", "第 14 章", "自动化数据分析师", "part4", "构建智能数据分析Agent"),
    ("ch15", "第 15 章", "企业级智能客服", "part4", "构建生产级智能客服系统"),
    ("appendix-prompts", "附录 A", "Prompt模板库", "appendix", "实用的Prompt模板集合"),
    ("appendix-glossary", "附录 B", "术语表", "appendix", "专业术语中英文对照"),
    ("appendix-tools", "附录 C", "工具资源", "appendix", "开发资源与工具推荐"),
    ("appendix-papers", "附录 D", "论文阅读清单", "appendix", "深入学习的必读论文"),
]

# 章节标题到ID的正则匹配
CHAPTER_PATTERNS = [
    (r"^# 第1章", "ch01"),
    (r"^# 第2章", "ch02"),
    (r"^# 第3章", "ch03"),
    (r"^# 第4章", "ch04"),
    (r"^# 第5章", "ch05"),
    (r"^# 第6章", "ch06"),
    (r"^# 第7章", "ch07"),
    (r"^# 第8章", "ch08"),
    (r"^# 第9章", "ch09"),
    (r"^# 第10章", "ch10"),
    (r"^# 第11章", "ch11"),
    (r"^# 第12章", "ch12"),
    (r"^# 第13章", "ch13"),
    (r"^# 第14章", "ch14"),
    (r"^# 第15章", "ch15"),
    (r"^# 附录A", "appendix-prompts"),
    (r"^# 附录B", "appendix-glossary"),
    (r"^# 附录C", "appendix-tools"),
    (r"^# 附录D", "appendix-papers"),
]


def split_chapters(md_text: str) -> dict:
    """将合并的MD文本按章节拆分"""
    lines = md_text.split('\n')
    chapters = {}
    current_id = None
    current_lines = []

    for line in lines:
        matched = False
        for pattern, ch_id in CHAPTER_PATTERNS:
            if re.match(pattern, line):
                # Save previous chapter
                if current_id:
                    chapters[current_id] = '\n'.join(current_lines)
                current_id = ch_id
                current_lines = []
                matched = True
                break

        if not matched and current_id:
            current_lines.append(line)

    # Save last chapter
    if current_id:
        chapters[current_id] = '\n'.join(current_lines)

    return chapters


def md_to_html(md_text: str) -> str:
    """将Markdown文本转换为HTML"""
    # Pre-process: handle some edge cases
    # Remove the chapter-level heading (we'll use our own header)
    lines = md_text.strip().split('\n')
    # Skip the first line if it's the chapter title (we handle it separately)
    if lines and lines[0].startswith('# '):
        lines = lines[1:]
    # Also skip the first > blockquote (chapter objective, handled in header)
    while lines and (lines[0].strip() == '' or lines[0].startswith('>')):
        if lines[0].startswith('>'):
            lines = lines[1:]
            break
        lines = lines[1:]

    md_text = '\n'.join(lines)

    # Pre-process ASCII art blocks before markdown conversion
    md_text, placeholder_map = preprocess_ascii_art(md_text)

    # Convert markdown to HTML
    md_converter = markdown.Markdown(extensions=['tables', 'fenced_code'])
    html_content = md_converter.convert(md_text)

    # Restore ASCII art diagrams
    html_content = restore_diagrams(html_content, placeholder_map)

    # Post-process HTML
    # Wrap tables in responsive container
    html_content = re.sub(
        r'<table>',
        '<div class="table-responsive"><table>',
        html_content
    )
    html_content = re.sub(
        r'</table>',
        '</table></div>',
        html_content
    )

    # Convert blockquotes to callouts
    html_content = re.sub(
        r'<blockquote>\s*<p>(.*?)</p>\s*</blockquote>',
        r'<div class="callout callout-info"><div class="callout-content">\1</div></div>',
        html_content,
        flags=re.DOTALL
    )

    # Add language class to code blocks for highlight.js
    def fix_code_block(match):
        lang = match.group(1) if match.group(1) else ''
        # Map common language names
        lang_map = {
            'Python': 'python', 'python': 'python', 'py': 'python',
            'javascript': 'javascript', 'js': 'javascript',
            'json': 'json', 'yaml': 'yaml', 'yml': 'yaml',
            'bash': 'bash', 'shell': 'bash', 'sh': 'bash',
            'sql': 'sql', 'html': 'html', 'css': 'css',
            'typescript': 'typescript', 'ts': 'typescript',
            'markdown': 'markdown', 'md': 'markdown',
            'text': 'plaintext', 'txt': 'plaintext',
            'toml': 'toml', 'ini': 'ini', 'xml': 'xml',
            'dockerfile': 'dockerfile', 'docker': 'dockerfile',
        }
        lang_class = lang_map.get(lang, lang.lower() if lang else 'plaintext')
        return f'<pre><code class="language-{lang_class}">'

    html_content = re.sub(
        r'<code class="language-(\w+)">',
        lambda m: f'<code class="language-{m.group(1).lower()}">',
        html_content
    )

    # Fix code blocks without language
    html_content = re.sub(
        r'<pre><code>',
        '<pre><code class="language-plaintext">',
        html_content
    )

    return html_content


BOX_CHARS = set('┌┐└┘│─├┤┬┴╔╗╚╝║═╠╣╦╩╬┃╭╮╰╯▼▶◄──→←↑↓↔▲►◀')


def is_ascii_art_block(code_text: str) -> bool:
    """判断代码块是否是ASCII art框图"""
    lines = code_text.strip().split('\n')
    box_lines = sum(1 for line in lines if any(c in line for c in '┌┐└┘│─├┤╔╗╚╝║═▼▶'))
    return box_lines >= 2 and box_lines / max(len(lines), 1) > 0.3


def parse_ascii_diagram(text: str) -> dict:
    """解析ASCII图表，提取标题、节点和连接关系"""
    lines = text.strip().split('\n')

    # Extract title from first bordered row
    title = ""
    nodes = []
    connections = []
    layers = []  # For layered architecture diagrams

    # Detect diagram type
    has_nested_boxes = text.count('┌') > 2
    has_arrows_down = '▼' in text or '↓' in text
    has_arrows_right = '→' in text or '->' in text or '──→' in text
    has_bidirectional = '↔' in text or '◄──►' in text or '←──→' in text

    # Parse title (usually in the first box header — a line with a single text span between outer │)
    for line in lines:
        stripped = line.strip()
        # Title must be in a line with exactly 2 │ (outer borders) and no inner box chars
        pipe_count = stripped.count('│') + stripped.count('┃')
        inner = stripped.strip('│┃║ ')
        if inner and pipe_count == 2 and not any(c in inner for c in '┌┐└┘├┤─═┬┴╔╗╚╝◄►←→↔▼▲'):
            if not title and len(inner) > 2:
                title = inner
                break

    # Extract all box contents (text inside │...│ or between box chars)
    current_layer = []
    for line in lines:
        # Find text inside inner boxes: │  text  │
        inner_matches = re.findall(r'│\s*([^│┌┐└┘├┤]{2,}?)\s*│', line)
        for match in inner_matches:
            clean = match.strip()
            if clean and not any(c in clean for c in '─═┬┴') and clean != title:
                if clean not in [n['label'] for n in nodes]:
                    nodes.append({'label': clean, 'line': line})

        # Detect arrow connections
        if '→' in line or '->' in line or '──→' in line or '←' in line:
            parts = re.split(r'\s*(?:──→|→|->|←──|←)\s*', line.strip().strip('│ '))
            parts = [p.strip() for p in parts if p.strip() and not any(c in p for c in '┌┐└┘')]
            if len(parts) >= 2:
                connections.append(parts)

    # Determine diagram type
    diagram_type = 'flow'  # default
    if has_nested_boxes and len(nodes) > 6:
        diagram_type = 'architecture'
    elif has_bidirectional:
        diagram_type = 'network'
    elif has_arrows_down and not has_arrows_right:
        diagram_type = 'hierarchy'
    elif has_arrows_right and not has_arrows_down:
        diagram_type = 'pipeline'

    return {
        'title': title,
        'nodes': nodes,
        'connections': connections,
        'type': diagram_type,
        'raw': text
    }


def is_directory_tree(code_text: str) -> bool:
    """判断是否是目录树结构（不应转换为图表）"""
    lines = code_text.strip().split('\n')
    tree_chars = sum(1 for line in lines if '├──' in line or '└──' in line or '│   ' in line)
    # If most lines are tree-style and first line looks like a directory
    first = lines[0].strip()
    return tree_chars >= 3 and (first.endswith('/') or '.' in first.split('/')[-1] if '/' in first else False)


def parse_grid_diagram(code_text: str) -> dict:
    """解析网格式功能模块图（外层大框包含多个内层小框）"""
    lines = code_text.strip().split('\n')

    title = ''
    # Find title: first text content in the outer box before the separator
    for line in lines:
        stripped = line.strip()
        inner = stripped.strip('│┃║ ')
        if inner and not any(c in inner for c in '┌┐└┘├┤─═┬┴╔╗╚╝'):
            title = inner
            break

    # Parse inner boxes by detecting box-top lines and extracting text from
    # content lines by splitting on │ delimiters.
    box_groups = []     # list of row-groups
    current_items = []  # list of text lists for each box in current row
    num_boxes = 0
    in_box_region = False

    for line in lines:
        stripped = line.strip()

        # Skip title line
        if stripped.strip('│┃║ ') == title:
            continue

        # Inner box top borders: lines with multiple ┌ characters
        inner_tops = stripped.count('┌')
        if inner_tops >= 2:
            # New row of boxes — save previous if any
            if current_items:
                box_groups.append(current_items)
            num_boxes = inner_tops
            current_items = [[] for _ in range(num_boxes)]
            in_box_region = True
            continue

        # Inner box bottom borders
        if in_box_region and stripped.count('└') >= 2:
            in_box_region = False
            continue

        # Content lines inside inner boxes
        if in_box_region and current_items:
            # Split by │ and extract text segments
            # The line looks like: │  │ text │  │ text │  │ text │    │
            # Splitting by │ gives: ['', '  ', ' text ', '  ', ' text ', ...]
            # Inner box texts are at specific positions
            parts = line.split('│')
            # Filter out empty/whitespace parts and find text segments
            texts = []
            for part in parts:
                clean = part.strip()
                if clean and clean != title and not re.match(r'^[─═┌┐└┘├┤\s]+$', clean):
                    texts.append(clean)

            # Assign texts to boxes (they should match num_boxes)
            for j, text in enumerate(texts):
                if j < len(current_items):
                    current_items[j].append(text)

    if current_items:
        box_groups.append(current_items)

    # Convert to rows of (label, sub_label) items
    rows = []
    for group in box_groups:
        row_items = []
        for texts in group:
            if texts:
                label = texts[0]
                sub = texts[1] if len(texts) > 1 else ''
                row_items.append((label, sub))
        if row_items:
            rows.append(row_items)

    return {'title': title, 'rows': rows}


def ascii_to_html_diagram(code_text: str) -> str:
    """将ASCII art代码块转换为HTML/CSS架构图"""

    # 优先查找手工设计的高质量图表
    handcrafted = lookup_diagram(code_text)
    if handcrafted:
        return handcrafted

    # Check if this is a directory tree — render as styled pre
    if is_directory_tree(code_text):
        escaped = html.escape(code_text)
        return f'<div class="arch-diagram"><div class="arch-diagram-title">项目结构</div><pre class="arch-diagram-pre">{escaped}</pre></div>'

    lines = code_text.strip().split('\n')

    # Detect if this is a grid/feature-box diagram (outer box with inner boxes)
    outer_box_top = any(re.match(r'^┌─+┐$', line.strip()) for line in lines)
    has_inner_boxes = sum(1 for line in lines if line.count('┌') >= 2 or line.count('└') >= 2) >= 1
    is_grid = outer_box_top and has_inner_boxes

    if is_grid:
        grid = parse_grid_diagram(code_text)
        title = html.escape(grid['title']) if grid['title'] else ''
        title_html = f'<div class="arch-diagram-title">{title}</div>' if title else ''

        if not grid['rows']:
            escaped = html.escape(code_text)
            return f'<div class="arch-diagram">{title_html}<pre class="arch-diagram-pre">{escaped}</pre></div>'

        colors = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444', '#06b6d4', '#ec4899', '#6366f1']
        rows_html = ''

        for i, row in enumerate(grid['rows']):
            color = colors[i % len(colors)]
            items = ''
            for label, sub in row:
                escaped_label = html.escape(label)
                sub_html = f'<span class="arch-node-sub">{html.escape(sub)}</span>' if sub else ''
                items += f'<div class="arch-node" style="--node-color:{color}">{escaped_label}{sub_html}</div>'
            rows_html += f'<div class="arch-row">{items}</div>'
            if i < len(grid['rows']) - 1:
                rows_html += '<div class="arch-arrow-down"><svg width="24" height="24" viewBox="0 0 24 24"><path d="M12 4v14m0 0l-5-5m5 5l5-5" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg></div>'

        return f'''<div class="arch-diagram">
    {title_html}
    <div class="arch-diagram-body">
        {rows_html}
    </div>
</div>'''

    # Non-grid diagrams: use the original flow-based parsing
    info = parse_ascii_diagram(code_text)
    title = html.escape(info['title']) if info['title'] else ''

    boxes = []
    seen = set()
    arrow_lines = []
    label_lines = []

    for line in lines:
        stripped = line.strip()
        # Skip pure border lines
        if re.match(r'^[┌┐└┘├┤─═┬┴╔╗╚╝║╠╣╦╩╬│┃\s|]+$', stripped):
            continue
        if stripped.strip('│┃║ ') == title.strip():
            continue

        # Extract box labels
        box_matches = re.findall(r'(?:│|┃)\s*([^│┃┌┐└┘├┤]{2,}?)\s*(?:│|┃)', line)
        for m in box_matches:
            clean = m.strip()
            if clean and clean not in seen and not re.match(r'^[-─═┬┴]+$', clean):
                boxes.append(clean)
                seen.add(clean)

        if any(a in stripped for a in ['→', '->', '──→', '←', '↓', '↑', '▼', '▲']):
            arrow_lines.append(stripped)

        clean_line = stripped.strip('│┃║ ')
        if clean_line and not any(c in clean_line for c in '┌┐└┘├┤─═┬┴╔╗╚╝▼▲') and clean_line not in seen:
            if '(' in clean_line or len(clean_line) < 30:
                label_lines.append(clean_line)

    if not boxes and not arrow_lines:
        escaped = html.escape(code_text)
        return f'<div class="arch-diagram"><div class="arch-diagram-title">{title}</div><pre class="arch-diagram-pre">{escaped}</pre></div>'

    # Group boxes into rows
    rows = []
    current_row = []
    prev_had_box = False

    for line in lines:
        line_boxes = re.findall(r'(?:│|┃)\s*([^│┃┌┐└┘├┤\n]{2,}?)\s*(?:│|┃)', line)
        line_boxes = [b.strip() for b in line_boxes if b.strip() and not re.match(r'^[-─═┬┴\s]+$', b.strip())]
        line_boxes = [b for b in line_boxes if b != title.strip()]

        if line_boxes:
            if not prev_had_box and current_row:
                rows.append(current_row)
                current_row = []
            for b in line_boxes:
                if b not in current_row:
                    current_row.append(b)
            prev_had_box = True
        else:
            if prev_had_box and current_row:
                rows.append(current_row)
                current_row = []
            prev_had_box = False

    if current_row:
        rows.append(current_row)

    deduped_rows = []
    seen_items = set()
    for row in rows:
        new_row = [item for item in row if item not in seen_items]
        if new_row:
            deduped_rows.append(new_row)
            seen_items.update(new_row)

    if not deduped_rows:
        escaped = html.escape(code_text)
        return f'<div class="arch-diagram"><div class="arch-diagram-title">{title}</div><pre class="arch-diagram-pre">{escaped}</pre></div>'

    colors = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444', '#06b6d4', '#ec4899', '#6366f1']

    rows_html = ''
    for i, row in enumerate(deduped_rows):
        color = colors[i % len(colors)]
        items = ''
        for item in row:
            escaped_item = html.escape(item)
            parts = escaped_item.split('\\n') if '\\n' in escaped_item else [escaped_item]
            label = parts[0]
            sub = f'<span class="arch-node-sub">{parts[1]}</span>' if len(parts) > 1 else ''
            items += f'<div class="arch-node" style="--node-color:{color}">{label}{sub}</div>'
        rows_html += f'<div class="arch-row">{items}</div>'
        if i < len(deduped_rows) - 1:
            rows_html += '<div class="arch-arrow-down"><svg width="24" height="24" viewBox="0 0 24 24"><path d="M12 4v14m0 0l-5-5m5 5l5-5" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg></div>'

    labels_html = ''
    if label_lines:
        labels_html = '<div class="arch-labels">' + ' '.join(f'<span class="arch-label">{html.escape(l)}</span>' for l in label_lines[:6]) + '</div>'

    title_html = f'<div class="arch-diagram-title">{title}</div>' if title else ''

    return f'''<div class="arch-diagram">
    {title_html}
    <div class="arch-diagram-body">
        {rows_html}
    </div>
    {labels_html}
</div>'''


def preprocess_ascii_art(md_text: str) -> str:
    """在Markdown转HTML之前，将ASCII art代码块替换为HTML占位符"""
    placeholder_map = {}
    counter = [0]

    # Process line by line to properly handle fenced code blocks.
    # A closing fence must have >= backticks as the opening fence.
    lines = md_text.split('\n')
    result_lines = []
    in_fence = False
    fence_len = 0
    fence_lang = ''
    fence_content = []

    for line in lines:
        stripped = line.strip()
        tick_match = re.match(r'^(`{3,})(.*)', stripped)

        if not in_fence and tick_match:
            # Opening fence
            fence_len = len(tick_match.group(1))
            fence_lang = tick_match.group(2).strip()
            fence_content = []
            in_fence = True
            result_lines.append(line)  # keep opening fence for now (will be replaced if ASCII)
            continue

        if in_fence and tick_match and len(tick_match.group(1)) >= fence_len and not tick_match.group(2).strip():
            # Closing fence
            in_fence = False
            content = '\n'.join(fence_content)

            if not fence_lang and is_ascii_art_block(content):
                # Replace the opening fence line + content + closing fence with placeholder
                # Remove the opening fence line we already added
                result_lines.pop()
                placeholder = f'<!-- ARCH_DIAGRAM_{counter[0]} -->'
                placeholder_map[placeholder] = ascii_to_html_diagram(content)
                counter[0] += 1
                result_lines.append(placeholder)
            else:
                # Keep content as-is
                result_lines.extend(fence_content)
                result_lines.append(line)
            continue

        if in_fence:
            fence_content.append(line)
        else:
            result_lines.append(line)

    # If still in fence at EOF, flush remaining content
    if in_fence:
        result_lines.extend(fence_content)

    return '\n'.join(result_lines), placeholder_map


def restore_diagrams(html_content: str, placeholder_map: dict) -> str:
    """将HTML占位符替换回实际的图表HTML"""
    for placeholder, diagram_html in placeholder_map.items():
        # The placeholder might be wrapped in <p> tags by markdown
        html_content = html_content.replace(f'<p>{placeholder}</p>', diagram_html)
        html_content = html_content.replace(placeholder, diagram_html)
    return html_content


def build_chapter_html(ch_id: str, ch_num: str, ch_title: str, ch_part: str, ch_goal: str, ch_content_html: str, prev_ch, next_ch) -> str:
    """构建单个章节的完整HTML"""

    # Navigation buttons
    nav_prev = ""
    nav_next = ""
    if prev_ch:
        nav_prev = f'<a href="#{prev_ch[0]}" class="prev-chapter">&larr; {prev_ch[1]} {prev_ch[2]}</a>'
    if next_ch:
        nav_next = f'<a href="#{next_ch[0]}" class="next-chapter">{next_ch[1]} {next_ch[2]} &rarr;</a>'

    return f'''
        <section id="{ch_id}" class="chapter" data-part="{ch_part}">
            <div class="chapter-header {ch_part}">
                <span class="chapter-number">{ch_num}</span>
                <h2 class="chapter-title">{ch_title}</h2>
                <p class="chapter-goal">{ch_goal}</p>
            </div>
            <div class="chapter-content">
                {ch_content_html}
                <div class="chapter-nav-buttons">
                    {nav_prev}
                    {nav_next}
                </div>
            </div>
        </section>
'''


def generate_sidebar_nav():
    """生成侧边栏导航HTML"""
    parts = {
        "part1": ("第一部分：基础认知篇", []),
        "part2": ("第二部分：核心原理篇", []),
        "part3": ("第三部分：进阶能力篇", []),
        "part4": ("第四部分：实战项目篇", []),
        "appendix": ("附录", []),
    }

    for ch_id, ch_num, ch_title, ch_part, ch_goal in CHAPTERS:
        num_display = ch_num.replace("第 ", "").replace(" 章", "").replace("附录 ", "")
        parts[ch_part][1].append((ch_id, num_display, ch_title))

    nav_html = ""
    for part_id, (part_title, chapters) in parts.items():
        expanded = "true" if part_id == "part1" else "false"
        active_class = " active" if part_id == "part1" else ""
        hidden = "false" if part_id == "part1" else "true"

        items_html = ""
        for ch_id, num, title in chapters:
            items_html += f'''
                    <li><a href="#{ch_id}" class="nav-item" data-chapter="{ch_id}">
                        <span class="nav-item-num">{num}</span>
                        <span class="nav-item-title">{title}</span>
                    </a></li>'''

        nav_html += f'''
            <div class="nav-group" data-part="{part_id}">
                <button class="nav-group-toggle{active_class}" aria-expanded="{expanded}" onclick="toggleNavGroup(this)">
                    <span class="nav-group-icon {part_id}-accent"></span>
                    <span class="nav-group-label">{part_title}</span>
                    <span class="nav-group-arrow">&#9662;</span>
                </button>
                <ul class="nav-group-items" aria-hidden="{hidden}">
                    {items_html}
                </ul>
            </div>'''

    return nav_html


def get_css():
    """返回完整的CSS样式"""
    return '''
        /* ========== CSS Variables - Classic Theme (Default) ========== */
        :root, [data-theme="classic"] {
            --primary: #1a365d;
            --primary-light: #2c5282;
            --primary-dark: #0f2440;
            --accent: #c53030;
            --accent-light: #fc8181;
            --accent-hover: #e53e3e;
            --bg-body: #f5f0e8;
            --bg-surface: #fdfbf7;
            --bg-sidebar: #1a365d;
            --bg-sidebar-hover: #2c5282;
            --bg-code: #faf5ef;
            --bg-callout: #fef3c7;
            --bg-table-header: #1a365d;
            --bg-table-stripe: #f9f5ed;
            --text-primary: #1c1917;
            --text-secondary: #57534e;
            --text-muted: #a8a29e;
            --text-sidebar: #e2e8f0;
            --text-sidebar-active: #ffffff;
            --text-on-primary: #ffffff;
            --text-link: #2b6cb0;
            --border: #e7e5e4;
            --border-light: #f0ede8;
            --border-code: #d4a574;
            --font-body: 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif;
            --font-heading: 'Noto Serif SC', 'Source Han Serif SC', serif;
            --font-code: 'JetBrains Mono', 'Fira Code', 'Menlo', 'Monaco', monospace;
            --content-max-width: 860px;
            --content-padding: 48px;
            --sidebar-width: 300px;
            --line-height: 1.85;
            --font-size-base: 16px;
            --radius: 8px;
            --radius-lg: 16px;
            --shadow: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06);
            --shadow-lg: 0 10px 25px -5px rgba(0,0,0,0.1);
            --transition-fast: 0.15s ease;
            --transition-normal: 0.3s ease;
            --progress-fill: #c53030;
            --progress-bg: #e2e8f0;
        }

        /* ========== Dark Theme ========== */
        [data-theme="dark"] {
            --primary: #63b3ed;
            --primary-light: #90cdf4;
            --primary-dark: #3182ce;
            --accent: #fc8181;
            --accent-light: #fed7d7;
            --accent-hover: #f56565;
            --bg-body: #0f1419;
            --bg-surface: #1a2028;
            --bg-sidebar: #111820;
            --bg-sidebar-hover: #1e2a36;
            --bg-code: #1e2530;
            --bg-callout: #2d2106;
            --bg-table-header: #1e2a36;
            --bg-table-stripe: #151c24;
            --text-primary: #e8eaed;
            --text-secondary: #9ca3af;
            --text-muted: #6b7280;
            --text-sidebar: #9ca3af;
            --text-sidebar-active: #63b3ed;
            --text-on-primary: #0f1419;
            --text-link: #63b3ed;
            --border: #2d3748;
            --border-light: #1e2a36;
            --border-code: #4a6fa5;
            --font-heading: 'Noto Sans SC', -apple-system, sans-serif;
            --shadow: 0 4px 6px -1px rgba(0,0,0,0.3);
            --shadow-lg: 0 10px 25px -5px rgba(0,0,0,0.4);
            --progress-fill: #63b3ed;
            --progress-bg: #2d3748;
        }

        /* ========== Academic Theme ========== */
        [data-theme="academic"] {
            --primary: #333333;
            --primary-light: #555555;
            --primary-dark: #111111;
            --accent: #8b0000;
            --accent-light: #c44545;
            --accent-hover: #a50000;
            --bg-body: #ffffff;
            --bg-surface: #ffffff;
            --bg-sidebar: #f7f5f0;
            --bg-sidebar-hover: #eeebe4;
            --bg-code: #f7f5f0;
            --bg-callout: #f7f5f0;
            --bg-table-header: #e8e4db;
            --bg-table-stripe: #faf8f5;
            --text-primary: #111111;
            --text-secondary: #333333;
            --text-muted: #777777;
            --text-sidebar: #333333;
            --text-sidebar-active: #8b0000;
            --text-on-primary: #ffffff;
            --text-link: #8b0000;
            --border: #cccccc;
            --border-light: #e0e0e0;
            --border-code: #999999;
            --font-body: 'Noto Serif SC', 'Source Han Serif SC', Georgia, serif;
            --font-heading: 'Noto Serif SC', 'Source Han Serif SC', serif;
            --font-code: 'Courier New', monospace;
            --content-max-width: 720px;
            --content-padding: 60px;
            --line-height: 1.65;
            --font-size-base: 15px;
            --radius: 0px;
            --radius-lg: 0px;
            --shadow: none;
            --shadow-lg: none;
            --progress-fill: #8b0000;
            --progress-bg: #e0e0e0;
        }

        /* ========== Minimal Theme ========== */
        [data-theme="minimal"] {
            --primary: #000000;
            --primary-light: #333333;
            --primary-dark: #000000;
            --accent: #555555;
            --accent-light: #888888;
            --accent-hover: #333333;
            --bg-body: #ffffff;
            --bg-surface: #ffffff;
            --bg-sidebar: #fafafa;
            --bg-sidebar-hover: #f0f0f0;
            --bg-code: #f5f5f5;
            --bg-callout: #f9f9f9;
            --bg-table-header: #f0f0f0;
            --bg-table-stripe: #fafafa;
            --text-primary: #111111;
            --text-secondary: #444444;
            --text-muted: #999999;
            --text-sidebar: #555555;
            --text-sidebar-active: #000000;
            --text-on-primary: #ffffff;
            --text-link: #111111;
            --border: #e0e0e0;
            --border-light: #f0f0f0;
            --border-code: #cccccc;
            --font-body: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif;
            --font-heading: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif;
            --font-code: 'SF Mono', 'Menlo', monospace;
            --content-max-width: 680px;
            --content-padding: 40px;
            --line-height: 1.9;
            --font-size-base: 17px;
            --radius: 4px;
            --radius-lg: 4px;
            --shadow: none;
            --shadow-lg: none;
            --progress-fill: #000000;
            --progress-bg: #e0e0e0;
        }

        /* ========== Font Size Overrides ========== */
        [data-font-size="small"]  { --font-size-base: 14px; }
        [data-font-size="medium"] { --font-size-base: 16px; }
        [data-font-size="large"]  { --font-size-base: 18px; }
        [data-font-size="xlarge"] { --font-size-base: 20px; }

        /* ========== Reset ========== */
        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: var(--font-body);
            background: var(--bg-body);
            color: var(--text-primary);
            font-size: var(--font-size-base);
            line-height: var(--line-height);
            transition: background var(--transition-normal), color var(--transition-normal);
        }

        a { color: var(--text-link); text-decoration: none; }
        a:hover { text-decoration: underline; }

        /* ========== Reading Progress Bar ========== */
        .reading-progress-bar {
            position: fixed; top: 0; left: 0; right: 0;
            height: 3px; background: var(--progress-bg);
            z-index: 9999;
        }
        .reading-progress-fill {
            height: 100%; width: 0%;
            background: var(--progress-fill);
            transition: width 0.1s linear;
        }

        /* ========== Sidebar ========== */
        .sidebar {
            position: fixed; left: 0; top: 3px; bottom: 0;
            width: var(--sidebar-width);
            background: var(--bg-sidebar);
            z-index: 1000;
            display: flex; flex-direction: column;
            transition: transform var(--transition-normal);
            overflow: hidden;
        }

        .sidebar-header {
            padding: 24px 20px 16px;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            flex-shrink: 0;
        }
        .sidebar-title {
            font-family: var(--font-heading);
            color: #ffffff; font-size: 1.3rem;
            font-weight: 700; margin-bottom: 2px;
        }
        .sidebar-subtitle {
            color: rgba(255,255,255,0.7); font-size: 0.85rem;
        }
        .sidebar-progress {
            display: flex; align-items: center; gap: 10px;
            margin-top: 12px;
        }
        .sidebar-progress-bar {
            flex: 1; height: 4px; background: rgba(255,255,255,0.15);
            border-radius: 2px; overflow: hidden;
        }
        .sidebar-progress-fill {
            height: 100%; width: 0%;
            background: var(--accent-light, #fc8181);
            transition: width 0.2s;
        }
        .sidebar-progress-text {
            color: rgba(255,255,255,0.6); font-size: 0.75rem;
            min-width: 32px; text-align: right;
        }

        /* Academic/Minimal sidebar overrides */
        [data-theme="academic"] .sidebar,
        [data-theme="minimal"] .sidebar {
            border-right: 1px solid var(--border);
        }
        [data-theme="academic"] .sidebar-title,
        [data-theme="minimal"] .sidebar-title {
            color: var(--text-primary);
        }
        [data-theme="academic"] .sidebar-subtitle,
        [data-theme="minimal"] .sidebar-subtitle {
            color: var(--text-secondary);
        }
        [data-theme="academic"] .sidebar-header,
        [data-theme="minimal"] .sidebar-header {
            border-bottom: 1px solid var(--border);
        }
        [data-theme="academic"] .sidebar-progress-bar,
        [data-theme="minimal"] .sidebar-progress-bar {
            background: var(--border);
        }
        [data-theme="academic"] .sidebar-progress-fill,
        [data-theme="minimal"] .sidebar-progress-fill {
            background: var(--accent);
        }
        [data-theme="academic"] .sidebar-progress-text,
        [data-theme="minimal"] .sidebar-progress-text {
            color: var(--text-muted);
        }

        /* Sidebar Nav */
        .sidebar-nav {
            flex: 1; overflow-y: auto;
            padding: 12px 0;
            scrollbar-width: thin;
            scrollbar-color: rgba(255,255,255,0.2) transparent;
        }
        .sidebar-nav::-webkit-scrollbar { width: 4px; }
        .sidebar-nav::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.2); border-radius: 2px; }

        [data-theme="academic"] .sidebar-nav,
        [data-theme="minimal"] .sidebar-nav {
            scrollbar-color: var(--border) transparent;
        }

        .nav-group { margin-bottom: 4px; }

        .nav-group-toggle {
            width: 100%; display: flex; align-items: center;
            padding: 10px 20px; gap: 10px;
            background: none; border: none; cursor: pointer;
            color: var(--text-sidebar); font-size: 0.8rem;
            font-weight: 600; text-align: left;
            transition: background var(--transition-fast);
            letter-spacing: 0.03em;
        }
        .nav-group-toggle:hover {
            background: var(--bg-sidebar-hover);
        }

        .nav-group-icon {
            width: 6px; height: 6px; border-radius: 50%;
            flex-shrink: 0;
        }
        .part1-accent { background: #4299e1; }
        .part2-accent { background: #48bb78; }
        .part3-accent { background: #ecc94b; }
        .part4-accent { background: #ed64a6; }
        .appendix-accent { background: #a0aec0; }

        .nav-group-label { flex: 1; }
        .nav-group-arrow {
            font-size: 0.7rem; transition: transform var(--transition-fast);
            opacity: 0.5;
        }
        .nav-group-toggle[aria-expanded="true"] .nav-group-arrow {
            transform: rotate(180deg);
        }

        .nav-group-items {
            list-style: none; overflow: hidden;
            max-height: 0; transition: max-height 0.3s ease;
        }
        .nav-group-items[aria-hidden="false"] {
            max-height: 800px;
        }

        .nav-item {
            display: flex; align-items: center; gap: 10px;
            padding: 8px 20px 8px 36px;
            color: var(--text-sidebar); font-size: 0.85rem;
            text-decoration: none;
            transition: all var(--transition-fast);
            border-left: 3px solid transparent;
        }
        .nav-item:hover {
            background: var(--bg-sidebar-hover);
            text-decoration: none;
            color: var(--text-sidebar-active);
        }
        .nav-item.active {
            background: var(--bg-sidebar-hover);
            color: var(--text-sidebar-active);
            border-left-color: var(--accent-light, #fc8181);
            font-weight: 600;
        }

        .nav-item-num {
            min-width: 24px; height: 24px;
            display: flex; align-items: center; justify-content: center;
            font-size: 0.7rem; font-weight: 700;
            background: rgba(255,255,255,0.1);
            border-radius: 6px; flex-shrink: 0;
        }
        .nav-item.active .nav-item-num {
            background: var(--accent-light, #fc8181);
            color: #1a202c;
        }

        [data-theme="academic"] .nav-item-num,
        [data-theme="minimal"] .nav-item-num {
            background: var(--border);
            color: var(--text-secondary);
        }
        [data-theme="academic"] .nav-item.active .nav-item-num,
        [data-theme="minimal"] .nav-item.active .nav-item-num {
            background: var(--accent);
            color: #fff;
        }

        .nav-item-title { flex: 1; line-height: 1.3; }

        /* Sidebar Footer */
        .sidebar-footer {
            padding: 12px 20px;
            border-top: 1px solid rgba(255,255,255,0.1);
            flex-shrink: 0;
        }
        [data-theme="academic"] .sidebar-footer,
        [data-theme="minimal"] .sidebar-footer {
            border-top: 1px solid var(--border);
        }
        .sidebar-settings-btn {
            width: 100%; padding: 8px; background: rgba(255,255,255,0.1);
            border: none; border-radius: var(--radius);
            color: var(--text-sidebar); font-size: 0.85rem;
            cursor: pointer; transition: background var(--transition-fast);
        }
        .sidebar-settings-btn:hover { background: rgba(255,255,255,0.2); }
        [data-theme="academic"] .sidebar-settings-btn,
        [data-theme="minimal"] .sidebar-settings-btn {
            background: var(--border-light);
            color: var(--text-secondary);
        }

        /* ========== Sidebar Overlay (mobile) ========== */
        .sidebar-overlay {
            display: none; position: fixed; inset: 0;
            background: rgba(0,0,0,0.5); z-index: 999;
            backdrop-filter: blur(2px);
        }
        .sidebar-overlay.visible { display: block; }

        /* ========== Main Content ========== */
        .main-content {
            margin-left: var(--sidebar-width);
            min-height: 100vh;
            transition: margin-left var(--transition-normal);
        }

        /* ========== Mobile Toolbar ========== */
        .mobile-toolbar {
            display: none; position: sticky; top: 3px;
            z-index: 100; height: 56px;
            align-items: center; padding: 0 16px;
            background: var(--bg-surface);
            border-bottom: 1px solid var(--border);
            backdrop-filter: blur(10px);
        }
        .hamburger-btn {
            background: none; border: none; cursor: pointer;
            display: flex; flex-direction: column; gap: 5px;
            padding: 8px;
        }
        .hamburger-btn span {
            display: block; width: 22px; height: 2px;
            background: var(--text-primary);
            transition: all var(--transition-fast);
        }
        .mobile-title {
            flex: 1; text-align: center;
            font-weight: 600; font-size: 0.9rem;
            color: var(--text-primary);
        }
        .mobile-search-btn {
            background: none; border: none; cursor: pointer;
            font-size: 1.2rem; padding: 8px;
            color: var(--text-primary);
        }

        /* ========== Cover Section ========== */
        .cover-section {
            position: relative; min-height: 100vh;
            display: flex; align-items: center; justify-content: center;
            overflow: hidden;
        }
        .cover-bg {
            position: absolute; inset: 0;
            background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 30%, #1a365d 50%, #2c5282 70%, #1e40af 100%);
            z-index: 0;
        }
        .cover-bg::before {
            content: ''; position: absolute; inset: 0;
            background-image:
                linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
            background-size: 60px 60px;
        }
        .cover-bg::after {
            content: ''; position: absolute;
            top: 20%; right: 10%;
            width: 400px; height: 400px;
            background: radial-gradient(circle, rgba(99,179,237,0.15) 0%, transparent 70%);
            border-radius: 50%;
        }
        .cover-content {
            position: relative; z-index: 1;
            text-align: center; color: #ffffff;
            max-width: 900px; padding: 60px 24px;
        }
        .cover-badge {
            display: inline-block; padding: 6px 20px;
            border: 1px solid rgba(255,255,255,0.3);
            border-radius: 20px; font-size: 0.85rem;
            letter-spacing: 0.15em; text-transform: uppercase;
            margin-bottom: 24px; color: rgba(255,255,255,0.8);
        }
        .cover-title {
            font-family: var(--font-heading);
            font-size: 4rem; font-weight: 700;
            line-height: 1.2; margin-bottom: 20px;
            letter-spacing: 0.05em;
            text-shadow: 0 4px 20px rgba(0,0,0,0.3);
        }
        .cover-subtitle {
            font-size: 1.3rem; opacity: 0.9;
            margin-bottom: 32px; font-weight: 300;
        }
        .cover-author {
            display: flex; flex-direction: column;
            gap: 8px; margin-bottom: 48px; opacity: 0.85;
        }
        .cover-author-name { font-size: 1.1rem; }
        .cover-version { font-size: 0.9rem; opacity: 0.7; }
        .cover-parts {
            display: grid; grid-template-columns: repeat(2, 1fr);
            gap: 16px; margin-bottom: 48px; text-align: left;
        }
        .cover-part-card {
            display: flex; align-items: center; gap: 16px;
            padding: 16px 20px;
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(255,255,255,0.12);
            border-radius: 12px; backdrop-filter: blur(10px);
            transition: background 0.2s;
        }
        .cover-part-card:hover { background: rgba(255,255,255,0.15); }
        .cover-part-icon {
            width: 48px; height: 48px; border-radius: 12px;
            display: flex; align-items: center; justify-content: center;
            font-weight: 700; font-size: 1.2rem; color: white;
            flex-shrink: 0;
        }
        .cover-part-info h3 {
            font-size: 1rem; font-weight: 600; margin-bottom: 4px;
        }
        .cover-part-info p { font-size: 0.8rem; opacity: 0.7; }
        .cover-cta {
            display: inline-block; padding: 14px 40px;
            background: rgba(255,255,255,0.15);
            border: 1px solid rgba(255,255,255,0.3);
            border-radius: 30px; color: white;
            text-decoration: none; font-size: 1.1rem;
            transition: all 0.3s;
        }
        .cover-cta:hover {
            background: rgba(255,255,255,0.25);
            transform: translateY(-2px);
            text-decoration: none; color: white;
        }

        /* ========== Chapter ========== */
        .chapter {
            max-width: var(--content-max-width);
            margin: 0 auto 60px;
            background: var(--bg-surface);
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow);
            overflow: hidden;
        }
        .chapter-header {
            padding: 40px var(--content-padding);
            color: white; position: relative;
        }
        .chapter-header.part1 { background: linear-gradient(135deg, #1a365d 0%, #2c5282 100%); }
        .chapter-header.part2 { background: linear-gradient(135deg, #276749 0%, #38a169 100%); }
        .chapter-header.part3 { background: linear-gradient(135deg, #744210 0%, #d69e2e 100%); }
        .chapter-header.part4 { background: linear-gradient(135deg, #702459 0%, #b83280 100%); }
        .chapter-header.appendix { background: linear-gradient(135deg, #4a5568 0%, #718096 100%); }

        /* Academic theme: neutral chapter headers */
        [data-theme="academic"] .chapter-header.part1,
        [data-theme="academic"] .chapter-header.part2,
        [data-theme="academic"] .chapter-header.part3,
        [data-theme="academic"] .chapter-header.part4,
        [data-theme="academic"] .chapter-header.appendix {
            background: linear-gradient(135deg, #333 0%, #555 100%);
        }
        [data-theme="minimal"] .chapter-header.part1,
        [data-theme="minimal"] .chapter-header.part2,
        [data-theme="minimal"] .chapter-header.part3,
        [data-theme="minimal"] .chapter-header.part4,
        [data-theme="minimal"] .chapter-header.appendix {
            background: linear-gradient(135deg, #222 0%, #444 100%);
        }

        .chapter-number {
            font-size: 0.85rem; opacity: 0.8;
            text-transform: uppercase; letter-spacing: 0.1em;
        }
        .chapter-title {
            font-family: var(--font-heading);
            font-size: 2rem; font-weight: 700;
            margin: 8px 0;
        }
        .chapter-goal {
            opacity: 0.9; font-size: 1rem;
        }

        /* ========== Chapter Content ========== */
        .chapter-content {
            padding: var(--content-padding);
        }
        .chapter-content h1 {
            font-family: var(--font-heading);
            font-size: 1.8rem; color: var(--primary);
            margin: 40px 0 20px;
            padding-bottom: 10px; border-bottom: 3px solid var(--accent);
        }
        .chapter-content h2 {
            font-family: var(--font-heading);
            font-size: 1.5rem; color: var(--primary);
            margin: 36px 0 16px;
        }
        .chapter-content h3 {
            font-size: 1.2rem; font-weight: 600;
            color: var(--text-primary);
            margin: 28px 0 12px;
        }
        .chapter-content h4 {
            font-size: 1.05rem; font-weight: 600;
            color: var(--text-secondary);
            margin: 20px 0 10px;
        }
        .chapter-content p {
            margin-bottom: 16px; text-align: justify;
        }
        .chapter-content ul, .chapter-content ol {
            margin: 16px 0; padding-left: 28px;
        }
        .chapter-content li { margin-bottom: 8px; }
        .chapter-content strong { color: var(--accent); }
        .chapter-content em { color: var(--text-secondary); }
        .chapter-content hr {
            border: none; height: 1px;
            background: var(--border); margin: 40px 0;
        }

        /* ========== Code Blocks ========== */
        .chapter-content pre {
            background: var(--bg-code);
            border-left: 4px solid var(--border-code);
            border-radius: var(--radius);
            padding: 20px 24px;
            margin: 24px 0;
            overflow-x: auto;
            font-family: var(--font-code);
            font-size: 0.88em;
            line-height: 1.6;
            position: relative;
        }
        .chapter-content code {
            font-family: var(--font-code);
            background: var(--bg-code);
            padding: 2px 6px; border-radius: 4px;
            font-size: 0.88em;
        }
        .chapter-content pre code {
            background: none; padding: 0;
            font-size: 1em;
        }

        /* ========== Tables ========== */
        .table-responsive {
            width: 100%; overflow-x: auto;
            margin: 24px 0; border-radius: var(--radius);
            -webkit-overflow-scrolling: touch;
        }
        .chapter-content table {
            width: 100%; border-collapse: collapse;
            font-size: 0.95rem;
        }
        .chapter-content th {
            background: var(--bg-table-header);
            color: var(--text-on-primary);
            padding: 12px 16px; text-align: left;
            font-weight: 500; white-space: nowrap;
        }
        .chapter-content td {
            padding: 12px 16px;
            border-bottom: 1px solid var(--border);
        }
        .chapter-content tr:nth-child(even) {
            background: var(--bg-table-stripe);
        }
        .chapter-content tr:hover {
            background: var(--bg-code);
        }

        /* Academic: three-line table */
        [data-theme="academic"] .chapter-content table {
            border-top: 2px solid var(--text-primary);
            border-bottom: 1px solid var(--text-primary);
        }
        [data-theme="academic"] .chapter-content th {
            background: transparent; color: var(--text-primary);
            border-bottom: 1px solid var(--text-primary);
            font-weight: 700;
        }
        [data-theme="academic"] .chapter-content td { border-bottom: none; }
        [data-theme="academic"] .chapter-content tr:nth-child(even) { background: transparent; }
        [data-theme="academic"] .chapter-content tr:hover { background: transparent; }

        /* ========== Callouts ========== */
        .callout {
            margin: 24px 0; padding: 16px 20px;
            border-radius: 0 var(--radius) var(--radius) 0;
            display: flex; gap: 12px; align-items: flex-start;
            background: var(--bg-callout);
            border-left: 4px solid var(--accent);
        }
        .callout-content { flex: 1; }
        [data-theme="academic"] .callout {
            border-radius: 0; font-style: italic;
        }

        /* ========== Architecture Diagrams (HTML/CSS) ========== */
        .arch-diagram {
            margin: 28px 0;
            border: 1px solid var(--border);
            border-radius: var(--radius);
            overflow: hidden;
            background: var(--bg-surface);
        }
        .arch-diagram-title {
            padding: 12px 20px;
            font-size: 0.9rem; font-weight: 700;
            color: var(--text-on-primary);
            background: var(--primary);
            text-align: center;
            letter-spacing: 0.03em;
        }
        .arch-diagram-body {
            padding: 24px 20px;
            display: flex; flex-direction: column;
            align-items: center; gap: 0;
        }
        .arch-row {
            display: flex; gap: 12px;
            justify-content: center; flex-wrap: wrap;
            width: 100%;
        }
        .arch-node {
            display: inline-flex; flex-direction: column;
            align-items: center; justify-content: center;
            padding: 10px 18px; min-width: 100px;
            background: var(--bg-code);
            border: 2px solid var(--node-color, var(--primary));
            border-radius: var(--radius);
            font-size: 0.85rem; font-weight: 600;
            color: var(--text-primary);
            text-align: center; line-height: 1.4;
            transition: transform 0.15s, box-shadow 0.15s;
        }
        .arch-node:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }
        .arch-node-sub {
            font-size: 0.75rem; font-weight: 400;
            color: var(--text-muted); margin-top: 2px;
        }
        .arch-arrow-down {
            display: flex; justify-content: center;
            padding: 6px 0; color: var(--text-muted);
        }
        .arch-arrow-down svg { opacity: 0.5; }
        .arch-labels {
            display: flex; gap: 8px; flex-wrap: wrap;
            justify-content: center;
            padding: 12px 20px;
            border-top: 1px solid var(--border);
        }
        .arch-label {
            font-size: 0.75rem; color: var(--text-muted);
            padding: 2px 8px; background: var(--bg-code);
            border-radius: 4px;
        }
        .arch-diagram-pre {
            padding: 16px 20px; margin: 0;
            font-size: 0.8rem; line-height: 1.5;
            overflow-x: auto; border: none;
            background: var(--bg-code);
            color: var(--text-secondary);
        }

        @media (max-width: 640px) {
            .arch-node { min-width: 80px; padding: 8px 12px; font-size: 0.8rem; }
            .arch-row { gap: 8px; }
        }

        /* ========== Chapter Navigation ========== */
        .chapter-nav-buttons {
            display: flex; justify-content: space-between;
            margin-top: 48px; padding-top: 24px;
            border-top: 1px solid var(--border);
            gap: 16px;
        }
        .prev-chapter, .next-chapter {
            padding: 10px 20px; border-radius: var(--radius);
            font-size: 0.9rem; transition: all var(--transition-fast);
            border: 1px solid var(--border);
            color: var(--text-secondary);
            text-decoration: none;
        }
        .prev-chapter:hover, .next-chapter:hover {
            background: var(--primary); color: white;
            border-color: var(--primary); text-decoration: none;
        }
        .next-chapter { margin-left: auto; }

        /* ========== Back to Top ========== */
        .back-to-top {
            position: fixed; bottom: 30px; right: 30px;
            width: 48px; height: 48px;
            background: var(--primary); color: white;
            border: none; border-radius: 50%;
            cursor: pointer; font-size: 1.2rem;
            box-shadow: var(--shadow-lg);
            opacity: 0; pointer-events: none;
            transition: all var(--transition-normal);
            z-index: 100;
        }
        .back-to-top.visible {
            opacity: 1; pointer-events: auto;
        }
        .back-to-top:hover { transform: scale(1.1); }

        /* ========== Settings Panel ========== */
        .settings-panel {
            position: fixed; top: 50%; right: -400px;
            transform: translateY(-50%);
            width: 320px; max-height: 80vh;
            background: var(--bg-surface);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow-lg);
            z-index: 2000;
            transition: right var(--transition-normal);
            overflow-y: auto;
        }
        .settings-panel.visible { right: 20px; }
        .settings-header {
            display: flex; justify-content: space-between;
            align-items: center; padding: 20px 24px;
            border-bottom: 1px solid var(--border);
        }
        .settings-header h3 {
            font-family: var(--font-heading);
            font-size: 1.1rem; color: var(--text-primary);
        }
        .settings-close {
            background: none; border: none;
            font-size: 1.5rem; cursor: pointer;
            color: var(--text-muted);
        }
        .settings-body { padding: 20px 24px; }
        .settings-group { margin-bottom: 24px; }
        .settings-label {
            display: block; font-size: 0.85rem;
            font-weight: 600; color: var(--text-secondary);
            margin-bottom: 12px; text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        /* Theme Switcher */
        .theme-switcher {
            display: grid; grid-template-columns: repeat(2, 1fr);
            gap: 8px;
        }
        .theme-option {
            display: flex; flex-direction: column;
            align-items: center; gap: 8px;
            padding: 12px; border: 2px solid var(--border);
            border-radius: var(--radius);
            background: var(--bg-body); cursor: pointer;
            transition: all var(--transition-fast);
        }
        .theme-option:hover { border-color: var(--primary); }
        .theme-option.active {
            border-color: var(--primary);
            background: var(--bg-code);
        }
        .theme-preview {
            width: 100%; height: 32px; border-radius: 4px;
        }
        .classic-preview { background: linear-gradient(135deg, #1a365d, #f5f0e8); }
        .dark-preview { background: linear-gradient(135deg, #0f1419, #1e2a36); }
        .academic-preview { background: linear-gradient(135deg, #333, #fff); }
        .minimal-preview { background: linear-gradient(135deg, #000, #fff); }
        .theme-name { font-size: 0.8rem; color: var(--text-secondary); }

        /* Font Size Controls */
        .font-size-controls {
            display: flex; gap: 8px;
        }
        .font-size-btn {
            flex: 1; padding: 8px;
            border: 1px solid var(--border);
            border-radius: var(--radius);
            background: var(--bg-body); cursor: pointer;
            font-size: 0.85rem; color: var(--text-secondary);
            transition: all var(--transition-fast);
        }
        .font-size-btn:hover { border-color: var(--primary); }
        .font-size-btn.active {
            background: var(--primary); color: white;
            border-color: var(--primary);
        }

        /* ========== Search Panel ========== */
        .search-panel {
            position: fixed; inset: 0; z-index: 5000;
            background: rgba(0,0,0,0.6);
            backdrop-filter: blur(4px);
            display: none; align-items: flex-start;
            justify-content: center; padding-top: 15vh;
        }
        .search-panel.visible { display: flex; }
        .search-panel-inner {
            width: 600px; max-width: 90vw;
            background: var(--bg-surface);
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow-lg);
            overflow: hidden;
        }
        .search-panel-header {
            display: flex; align-items: center;
            padding: 16px 20px; gap: 12px;
            border-bottom: 1px solid var(--border);
        }
        .search-icon { font-size: 1.2rem; color: var(--text-muted); }
        .search-input {
            flex: 1; background: none; border: none;
            font-size: 1.1rem; color: var(--text-primary);
            outline: none; font-family: var(--font-body);
        }
        .search-close {
            background: none; border: none;
            font-size: 1.3rem; cursor: pointer;
            color: var(--text-muted); padding: 4px;
        }
        .search-results {
            max-height: 50vh; overflow-y: auto;
            padding: 8px 0;
        }
        .search-result-item {
            display: block; padding: 12px 20px;
            border-bottom: 1px solid var(--border-light);
            transition: background var(--transition-fast);
            text-decoration: none; color: var(--text-primary);
            cursor: pointer;
        }
        .search-result-item:hover {
            background: var(--bg-code); text-decoration: none;
        }
        .search-result-chapter {
            font-size: 0.75rem; color: var(--accent);
            font-weight: 600; margin-bottom: 4px;
        }
        .search-result-text {
            font-size: 0.9rem; color: var(--text-secondary);
            line-height: 1.5;
        }
        .search-result-text mark {
            background: rgba(197,48,48,0.2);
            color: var(--accent); padding: 1px 2px;
            border-radius: 2px;
        }
        .search-hint {
            padding: 12px 20px; text-align: center;
            font-size: 0.8rem; color: var(--text-muted);
            border-top: 1px solid var(--border);
        }
        .search-hint kbd {
            background: var(--bg-code); padding: 2px 6px;
            border: 1px solid var(--border); border-radius: 4px;
            font-size: 0.75rem;
        }
        .search-empty {
            padding: 40px 20px; text-align: center;
            color: var(--text-muted); font-size: 0.9rem;
        }

        /* ========== Footer ========== */
        .ebook-footer {
            text-align: center; padding: 60px 20px;
            color: var(--text-muted); font-size: 0.9rem;
            max-width: var(--content-max-width);
            margin: 0 auto;
        }
        .ebook-footer a { color: var(--accent); }

        /* ========== Responsive ========== */
        @media (max-width: 1024px) {
            .sidebar { transform: translateX(-100%); }
            .sidebar.sidebar-open { transform: translateX(0); }
            .main-content { margin-left: 0; }
            .mobile-toolbar { display: flex; }
        }
        @media (max-width: 768px) {
            .cover-title { font-size: 2.5rem; }
            .cover-parts { grid-template-columns: 1fr; }
            .chapter-content { padding: 24px 16px; }
            .chapter-header { padding: 24px 16px; }
            .chapter-title { font-size: 1.5rem; }
            .chapter-nav-buttons { flex-direction: column; }
        }
        @media (max-width: 640px) {
            .cover-title { font-size: 2rem; }
            .cover-subtitle { font-size: 1rem; }
            .settings-panel {
                position: fixed; bottom: 0; left: 0; right: 0;
                top: auto; transform: none;
                width: 100%; border-radius: var(--radius-lg) var(--radius-lg) 0 0;
                max-height: 60vh;
            }
            .settings-panel.visible { right: 0; }
        }

        /* Print */
        @media print {
            .sidebar, .mobile-toolbar, .back-to-top,
            .reading-progress-bar, .settings-panel,
            .search-panel, .sidebar-overlay,
            .chapter-nav-buttons { display: none !important; }
            .main-content { margin-left: 0 !important; }
            .chapter { box-shadow: none !important; break-inside: avoid; }
        }
'''


def get_js():
    """返回完整的JavaScript"""
    return '''
        // === Theme Management ===
        const ThemeManager = {
            hljsThemes: {
                classic: 'github.min.css',
                dark: 'atom-one-dark.min.css',
                academic: 'xcode.min.css',
                minimal: 'github.min.css'
            },
            set(theme) {
                document.documentElement.setAttribute('data-theme', theme);
                const link = document.getElementById('hljs-theme');
                if (link) {
                    link.href = `https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/${this.hljsThemes[theme]}`;
                }
                localStorage.setItem('ebook-theme', theme);
                document.querySelectorAll('.theme-option').forEach(btn => {
                    btn.classList.toggle('active', btn.dataset.theme === theme);
                });
                setTimeout(() => hljs.highlightAll(), 100);
            },
            init() {
                const saved = localStorage.getItem('ebook-theme') || 'classic';
                this.set(saved);
            }
        };

        // === Font Size Management ===
        const FontSizeManager = {
            set(size) {
                document.documentElement.setAttribute('data-font-size', size);
                localStorage.setItem('ebook-font-size', size);
                document.querySelectorAll('.font-size-btn').forEach(btn => {
                    btn.classList.toggle('active', btn.dataset.size === size);
                });
            },
            init() {
                const saved = localStorage.getItem('ebook-font-size') || 'medium';
                this.set(saved);
            }
        };

        // === Sidebar ===
        function toggleSidebar() {
            const sidebar = document.getElementById('sidebar');
            const overlay = document.getElementById('sidebarOverlay');
            sidebar.classList.toggle('sidebar-open');
            overlay.classList.toggle('visible');
        }

        function toggleNavGroup(btn) {
            const expanded = btn.getAttribute('aria-expanded') === 'true';
            btn.setAttribute('aria-expanded', !expanded);
            btn.classList.toggle('active');
            const items = btn.nextElementSibling;
            items.setAttribute('aria-hidden', expanded);
        }

        // === Settings Panel ===
        function toggleSettings() {
            const panel = document.getElementById('settingsPanel');
            panel.classList.toggle('visible');
        }

        // === Search ===
        function openSearch() {
            const panel = document.getElementById('searchPanel');
            panel.classList.add('visible');
            document.getElementById('searchInput').focus();
        }
        function closeSearch() {
            const panel = document.getElementById('searchPanel');
            panel.classList.remove('visible');
            document.getElementById('searchInput').value = '';
            document.getElementById('searchResults').innerHTML = '';
        }

        let searchTimeout;
        function handleSearch(query) {
            clearTimeout(searchTimeout);
            if (query.length < 2) {
                document.getElementById('searchResults').innerHTML = '';
                return;
            }
            searchTimeout = setTimeout(() => {
                const results = [];
                const chapters = document.querySelectorAll('.chapter');
                chapters.forEach(chapter => {
                    const id = chapter.id;
                    const headerEl = chapter.querySelector('.chapter-title');
                    const chapterName = headerEl ? headerEl.textContent : id;
                    const content = chapter.querySelector('.chapter-content');
                    if (!content) return;

                    const textNodes = [];
                    const walker = document.createTreeWalker(content, NodeFilter.SHOW_TEXT);
                    while (walker.nextNode()) {
                        const text = walker.currentNode.textContent;
                        const idx = text.toLowerCase().indexOf(query.toLowerCase());
                        if (idx !== -1) {
                            const start = Math.max(0, idx - 40);
                            const end = Math.min(text.length, idx + query.length + 40);
                            let snippet = text.substring(start, end);
                            if (start > 0) snippet = '...' + snippet;
                            if (end < text.length) snippet = snippet + '...';
                            const highlighted = snippet.replace(
                                new RegExp(query.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&'), 'gi'),
                                '<mark>$&</mark>'
                            );
                            results.push({ chapterId: id, chapterName, html: highlighted });
                            if (results.length >= 50) return;
                        }
                    }
                });

                const container = document.getElementById('searchResults');
                if (results.length === 0) {
                    container.innerHTML = '<div class="search-empty">No results found</div>';
                } else {
                    container.innerHTML = results.map(r => `
                        <div class="search-result-item" onclick="navigateToResult('${r.chapterId}')">
                            <div class="search-result-chapter">${r.chapterName}</div>
                            <div class="search-result-text">${r.html}</div>
                        </div>
                    `).join('');
                }
            }, 300);
        }

        function navigateToResult(chapterId) {
            closeSearch();
            const el = document.getElementById(chapterId);
            if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }

        // === Progress ===
        function updateProgress() {
            const scrollTop = document.documentElement.scrollTop;
            const scrollHeight = document.documentElement.scrollHeight - window.innerHeight;
            const progress = scrollHeight > 0 ? (scrollTop / scrollHeight) * 100 : 0;
            const fill = document.getElementById('progressFill');
            const sidebarFill = document.getElementById('sidebarProgressFill');
            const sidebarText = document.getElementById('sidebarProgressText');
            if (fill) fill.style.width = progress + '%';
            if (sidebarFill) sidebarFill.style.width = progress + '%';
            if (sidebarText) sidebarText.textContent = Math.round(progress) + '%';
        }

        // === Chapter Tracking ===
        function setupChapterObserver() {
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const chapterId = entry.target.id;
                        document.querySelectorAll('.nav-item').forEach(item => {
                            item.classList.remove('active');
                        });
                        const activeItem = document.querySelector(`.nav-item[data-chapter="${chapterId}"]`);
                        if (activeItem) {
                            activeItem.classList.add('active');
                            const group = activeItem.closest('.nav-group');
                            if (group) {
                                const toggle = group.querySelector('.nav-group-toggle');
                                if (toggle && toggle.getAttribute('aria-expanded') === 'false') {
                                    toggleNavGroup(toggle);
                                }
                            }
                            // Scroll nav item into view
                            activeItem.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
                        }
                    }
                });
            }, { threshold: 0.15, rootMargin: '-80px 0px -60% 0px' });

            document.querySelectorAll('.chapter').forEach(ch => observer.observe(ch));
        }

        // === Back to Top ===
        function setupBackToTop() {
            const btn = document.getElementById('backToTop');
            window.addEventListener('scroll', () => {
                btn.classList.toggle('visible', window.scrollY > 500);
            });
            btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
        }

        // === Keyboard Shortcuts ===
        function setupKeyboard() {
            document.addEventListener('keydown', (e) => {
                if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

                if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                    e.preventDefault();
                    openSearch();
                }
                if (e.key === 'Escape') {
                    closeSearch();
                    document.getElementById('settingsPanel').classList.remove('visible');
                }
                if (e.key === 't') window.scrollTo({ top: 0, behavior: 'smooth' });
            });
        }

        // === Smooth Scroll for Anchor Links ===
        function setupSmoothScroll() {
            document.querySelectorAll('a[href^="#"]').forEach(anchor => {
                anchor.addEventListener('click', function(e) {
                    e.preventDefault();
                    const target = document.querySelector(this.getAttribute('href'));
                    if (target) {
                        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                        // Close sidebar on mobile
                        if (window.innerWidth <= 1024) {
                            const sidebar = document.getElementById('sidebar');
                            const overlay = document.getElementById('sidebarOverlay');
                            sidebar.classList.remove('sidebar-open');
                            overlay.classList.remove('visible');
                        }
                    }
                });
            });
        }

        // === Init ===
        document.addEventListener('DOMContentLoaded', () => {
            ThemeManager.init();
            FontSizeManager.init();
            setupChapterObserver();
            setupBackToTop();
            setupKeyboard();
            setupSmoothScroll();
            window.addEventListener('scroll', () => requestAnimationFrame(updateProgress));
            hljs.highlightAll();

            // Theme buttons
            document.querySelectorAll('.theme-option').forEach(btn => {
                btn.addEventListener('click', () => ThemeManager.set(btn.dataset.theme));
            });
            // Font size buttons
            document.querySelectorAll('.font-size-btn').forEach(btn => {
                btn.addEventListener('click', () => FontSizeManager.set(btn.dataset.size));
            });
            // Settings toggle
            document.getElementById('settingsToggle').addEventListener('click', toggleSettings);
            document.getElementById('settingsClose').addEventListener('click', toggleSettings);
            // Sidebar
            document.getElementById('hamburgerBtn')?.addEventListener('click', toggleSidebar);
            document.getElementById('sidebarOverlay').addEventListener('click', toggleSidebar);
            // Search
            document.getElementById('mobileSearchBtn')?.addEventListener('click', openSearch);
            document.getElementById('searchClose').addEventListener('click', closeSearch);
            document.getElementById('searchInput').addEventListener('input', (e) => handleSearch(e.target.value));
            document.getElementById('searchPanel').addEventListener('click', (e) => {
                if (e.target === document.getElementById('searchPanel')) closeSearch();
            });
        });
'''


def build_html():
    """构建完整的HTML电子书"""
    print("Reading merged-book.md...")
    md_text = MD_FILE.read_text(encoding='utf-8')

    print("Splitting chapters...")
    chapter_contents = split_chapters(md_text)

    print(f"Found {len(chapter_contents)} chapters: {list(chapter_contents.keys())}")

    # Convert each chapter
    chapters_html = ""
    for i, (ch_id, ch_num, ch_title, ch_part, ch_goal) in enumerate(CHAPTERS):
        print(f"  Processing {ch_id}: {ch_title}...")

        md_content = chapter_contents.get(ch_id, "")
        if not md_content:
            print(f"    WARNING: No content found for {ch_id}")
            html_content = f"<p>Content for {ch_title} will be added soon.</p>"
        else:
            html_content = md_to_html(md_content)

        prev_ch = CHAPTERS[i-1][:3] if i > 0 else None
        next_ch = CHAPTERS[i+1][:3] if i < len(CHAPTERS) - 1 else None

        chapters_html += build_chapter_html(
            ch_id, ch_num, ch_title, ch_part, ch_goal,
            html_content, prev_ch, next_ch
        )

    # Build sidebar
    sidebar_nav = generate_sidebar_nav()

    # Assemble full HTML
    full_html = f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="classic" data-font-size="medium">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Agent 从入门到实战</title>
    <meta name="description" content="从理论到实践，带你全面掌握AI Agent开发">
    <meta name="author" content="Max">

    <!-- Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&family=Noto+Sans+SC:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">

    <!-- Highlight.js -->
    <link rel="stylesheet" id="hljs-theme" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/python.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/javascript.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/json.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/yaml.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/bash.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/sql.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/xml.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/dockerfile.min.js"></script>

    <style>
{get_css()}
    </style>
</head>
<body>

    <!-- SVG Defs for arrow markers -->
    {SVG_DEFS}

    <!-- Reading Progress Bar -->
    <div class="reading-progress-bar">
        <div class="reading-progress-fill" id="progressFill"></div>
    </div>

    <!-- Sidebar -->
    <aside class="sidebar" id="sidebar">
        <div class="sidebar-header">
            <h2 class="sidebar-title">AI Agent</h2>
            <p class="sidebar-subtitle">从入门到实战</p>
            <div class="sidebar-progress">
                <div class="sidebar-progress-bar">
                    <div class="sidebar-progress-fill" id="sidebarProgressFill"></div>
                </div>
                <span class="sidebar-progress-text" id="sidebarProgressText">0%</span>
            </div>
        </div>
        <nav class="sidebar-nav" id="sidebarNav">
            {sidebar_nav}
        </nav>
        <div class="sidebar-footer">
            <button class="sidebar-settings-btn" id="settingsToggle">&#9881; 阅读设置</button>
        </div>
    </aside>

    <!-- Sidebar Overlay -->
    <div class="sidebar-overlay" id="sidebarOverlay"></div>

    <!-- Main Content -->
    <main class="main-content" id="mainContent">

        <!-- Mobile Toolbar -->
        <header class="mobile-toolbar" id="mobileToolbar">
            <button class="hamburger-btn" id="hamburgerBtn" aria-label="打开导航">
                <span></span><span></span><span></span>
            </button>
            <span class="mobile-title">AI Agent 从入门到实战</span>
            <button class="mobile-search-btn" id="mobileSearchBtn" aria-label="搜索">&#x1F50D;</button>
        </header>

        <!-- Cover -->
        <section id="cover" class="cover-section">
            <div class="cover-bg"></div>
            <div class="cover-content">
                <div class="cover-badge">AI Agent Development Guide</div>
                <h1 class="cover-title">AI Agent<br>从入门到实战</h1>
                <p class="cover-subtitle">从理论到实践，带你全面掌握AI Agent开发</p>
                <div class="cover-author">
                    <span class="cover-author-name">Max 著</span>
                    <span class="cover-version">v1.0.0 | 15章 + 4附录 | 约15万字</span>
                </div>
                <div class="cover-parts">
                    <div class="cover-part-card">
                        <div class="cover-part-icon" style="background:linear-gradient(135deg,#1a365d,#2c5282)">I</div>
                        <div class="cover-part-info">
                            <h3>基础认知篇</h3>
                            <p>第1-2章 | Agent概念与大模型基础</p>
                        </div>
                    </div>
                    <div class="cover-part-card">
                        <div class="cover-part-icon" style="background:linear-gradient(135deg,#276749,#38a169)">II</div>
                        <div class="cover-part-info">
                            <h3>核心原理篇</h3>
                            <p>第3-7章 | 架构/Prompt/记忆/工具/RAG</p>
                        </div>
                    </div>
                    <div class="cover-part-card">
                        <div class="cover-part-icon" style="background:linear-gradient(135deg,#744210,#d69e2e)">III</div>
                        <div class="cover-part-info">
                            <h3>进阶能力篇</h3>
                            <p>第8-12章 | 微调/推理/多模态/多Agent/进化</p>
                        </div>
                    </div>
                    <div class="cover-part-card">
                        <div class="cover-part-icon" style="background:linear-gradient(135deg,#702459,#b83280)">IV</div>
                        <div class="cover-part-info">
                            <h3>实战项目篇</h3>
                            <p>第13-15章 | 研究助手/数据分析/企业客服</p>
                        </div>
                    </div>
                </div>
                <a href="#ch01" class="cover-cta">开始阅读 &#8595;</a>
            </div>
        </section>

        <!-- Chapters -->
        {chapters_html}

        <!-- Footer -->
        <footer class="ebook-footer">
            <p><strong>《AI Agent 从入门到实战》</strong></p>
            <p>作者：Max | 版本：1.0.0</p>
            <p style="margin-top:16px">
                <a href="#cover">返回封面</a>
            </p>
        </footer>
    </main>

    <!-- Back to Top -->
    <button class="back-to-top" id="backToTop" aria-label="返回顶部">&#8593;</button>

    <!-- Settings Panel -->
    <div class="settings-panel" id="settingsPanel">
        <div class="settings-header">
            <h3>阅读设置</h3>
            <button class="settings-close" id="settingsClose">&times;</button>
        </div>
        <div class="settings-body">
            <div class="settings-group">
                <label class="settings-label">阅读风格</label>
                <div class="theme-switcher">
                    <button class="theme-option active" data-theme="classic" title="经典模式">
                        <span class="theme-preview classic-preview"></span>
                        <span class="theme-name">经典</span>
                    </button>
                    <button class="theme-option" data-theme="dark" title="暗夜模式">
                        <span class="theme-preview dark-preview"></span>
                        <span class="theme-name">暗夜</span>
                    </button>
                    <button class="theme-option" data-theme="academic" title="学术模式">
                        <span class="theme-preview academic-preview"></span>
                        <span class="theme-name">学术</span>
                    </button>
                    <button class="theme-option" data-theme="minimal" title="极简模式">
                        <span class="theme-preview minimal-preview"></span>
                        <span class="theme-name">极简</span>
                    </button>
                </div>
            </div>
            <div class="settings-group">
                <label class="settings-label">字体大小</label>
                <div class="font-size-controls">
                    <button class="font-size-btn" data-size="small">A-</button>
                    <button class="font-size-btn active" data-size="medium">A</button>
                    <button class="font-size-btn" data-size="large">A+</button>
                    <button class="font-size-btn" data-size="xlarge">A++</button>
                </div>
            </div>
        </div>
    </div>

    <!-- Search Panel -->
    <div class="search-panel" id="searchPanel">
        <div class="search-panel-inner">
            <div class="search-panel-header">
                <span class="search-icon">&#x1F50D;</span>
                <input type="text" id="searchInput" class="search-input" placeholder="搜索全书内容...">
                <button class="search-close" id="searchClose">&times;</button>
            </div>
            <div class="search-results" id="searchResults"></div>
            <div class="search-hint">
                <kbd>Ctrl</kbd> + <kbd>K</kbd> 打开搜索 | <kbd>Esc</kbd> 关闭
            </div>
        </div>
    </div>

    <script>
{get_js()}
    </script>
</body>
</html>'''

    # Write output
    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    OUTPUT_FILE.write_text(full_html, encoding='utf-8')
    print(f"\nDone! Output: {OUTPUT_FILE}")
    print(f"File size: {OUTPUT_FILE.stat().st_size / 1024 / 1024:.1f} MB")


if __name__ == '__main__':
    build_html()
