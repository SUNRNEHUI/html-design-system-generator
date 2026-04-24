#!/usr/bin/env python3
"""
prompt-template.md 生成器
组合前三层，生成可执行的 LLM 提示词模板
"""

import re
import sys
from pathlib import Path
from typing import Dict, List


def parse_tokens_md(content: str) -> Dict:
    """解析 tokens.md 内容，提取 CSS 变量"""
    tokens = {
        'colors': [],
        'spacing': [],
        'typography': [],
        'borders': [],
        'shadows': [],
        'animations': [],
    }

    current_section = None
    for line in content.split('\n'):
        # 检测 section header
        if line.startswith('## '):
            section_name = line.replace('## ', '').strip()
            section_map = {
                '颜色': 'colors',
                '间距': 'spacing',
                '字体': 'typography',
                '边框': 'borders',
                '阴影': 'shadows',
                '动画': 'animations',
            }
            current_section = section_map.get(section_name)
        elif current_section and '- **' in line:
            # 提取 token: --color-primary: `#3b82f6`
            match = re.search(r'\*\*(--[^:]+)\*\*:\s*`([^`]+)`', line)
            if match:
                tokens[current_section].append((match.group(1), match.group(2)))

    return tokens


def parse_components_yaml(content: str) -> List[Dict]:
    """解析 components.yaml 内容"""
    components = []
    current_component = None

    for line in content.split('\n'):
        stripped = line.lstrip()
        indent = len(line) - len(stripped)

        if indent == 2 and ':' in line:
            # 组件名行
            match = re.match(r'(\w+):', stripped)
            if match and match.group(1) not in ['version', 'generated', 'components']:
                current_component = match.group(1)
                components.append({
                    'name': current_component,
                    'category': '',
                    'variants': [],
                    'sizes': [],
                })
        elif current_component:
            if 'category:' in line:
                match = re.search(r'category:\s*(\w+)', line)
                if match:
                    components[-1]['category'] = match.group(1)
            elif 'variant' in line and '-' in line:
                match = re.search(r'^\s*-\s*(\w+)', stripped)
                if match:
                    components[-1]['variants'].append(match.group(1))
            elif 'size' in line and '-' in line:
                match = re.search(r'^\s*-\s*(\w+)', stripped)
                if match:
                    components[-1]['sizes'].append(match.group(1))

    return components


def parse_layouts_yaml(content: str) -> Dict:
    """解析 layouts.yaml 内容"""
    layouts = {}
    current_layout = None

    for line in content.split('\n'):
        stripped = line.lstrip()
        indent = len(line) - len(stripped)

        if indent == 2 and ':' in line:
            # Layout 类型行
            match = re.match(r'(\w+):', stripped)
            if match and match.group(1) not in ['version', 'generated', 'layouts']:
                current_layout = match.group(1)
                layouts[current_layout] = {'structure': []}
        elif current_layout and indent == 4 and stripped.startswith('- '):
            # Structure 项
            match = re.match(r'-\s*(\w+)', stripped)
            if match:
                layouts[current_layout]['structure'].append(match.group(1))

    return layouts


def format_tokens_for_prompt(tokens: Dict) -> str:
    """将 tokens 格式化为 prompt 中的 CSS 代码"""
    lines = []

    # 颜色
    if tokens.get('colors'):
        lines.append("# 颜色系统")
        for name, value in tokens['colors'][:10]:  # 限制数量
            lines.append(f"{name}: {value};")
        lines.append("")

    # 间距
    if tokens.get('spacing'):
        lines.append("# 间距系统")
        for name, value in tokens['spacing'][:10]:
            lines.append(f"{name}: {value};")
        lines.append("")

    # 字体
    if tokens.get('typography'):
        lines.append("# 字体系统")
        for name, value in tokens['typography'][:10]:
            lines.append(f"{name}: {value};")
        lines.append("")

    return '\n'.join(lines)


def format_components_for_prompt(components: List[Dict]) -> str:
    """将 components 格式化为 prompt 中的 YAML"""
    if not components:
        return "# No components defined"

    lines = []
    for comp in components:
        lines.append(f"# {comp['name']}")
        if comp.get('category'):
            lines.append(f"# Category: {comp['category']}")
        if comp.get('variants'):
            lines.append(f"- variants: [{', '.join(comp['variants'])}]")
        if comp.get('sizes'):
            lines.append(f"- sizes: [{', '.join(comp['sizes'])}]")
        lines.append(f"- category: {comp.get('category', 'display')}")
        lines.append("")

    return '\n'.join(lines)


def format_layouts_for_prompt(layouts: Dict) -> str:
    """将 layouts 格式化为 prompt 中的 YAML"""
    if not layouts:
        return "# No layouts defined"

    lines = []
    for name, data in layouts.items():
        lines.append(f"# {name}")
        lines.append("structure:")
        for item in data.get('structure', [])[:10]:
            lines.append(f"  - {item}")
        lines.append("")

    return '\n'.join(lines)


def generate_prompt_template(tokens_content: str, components_content: str, layouts_content: str) -> str:
    """生成 prompt 模板 - 使用真实数据"""

    # 解析真实内容
    tokens = parse_tokens_md(tokens_content)
    components = parse_components_yaml(components_content)
    layouts = parse_layouts_yaml(layouts_content)

    # 格式化为 prompt 内容
    tokens_section = format_tokens_for_prompt(tokens)
    components_section = format_components_for_prompt(components)
    layouts_section = format_layouts_for_prompt(layouts)

    # 如果没有解析到数据，使用 fallback
    if not tokens_section.strip():
        tokens_section = "# 请从 tokens.md 读取设计变量"
    if not components_section.strip():
        components_section = "# 请从 components.yaml 读取组件规范"
    if not layouts_section.strip():
        layouts_section = "# 请从 layouts.yaml 读取布局规则"

    lines = [
        "# Prompt Template for LLM Page Generation",
        "",
        "> 使用此模板，任何 LLM 都能生成风格一致的新页面",
        "",
        "## 使用方法",
        "",
        "1. 将以下模板复制到新的对话中",
        "2. 将 `{{INPUT}}` 替换为你的页面需求",
        "3. 参考 Design Tokens、Components、Layouts 生成页面",
        "",
        "---\n",
        "",
        "## 系统提示词",
        "",
        "你是一个专业的 UI 开发者。请根据以下设计规范生成页面代码。\n",
        "### Design Tokens",
        "",
        "```css",
        tokens_section,
        "```\n",
        "### Components",
        "",
        "请使用以下组件规范：\n",
        "```yaml",
        components_section,
        "```\n",
        "### Layout Patterns",
        "",
        "```yaml",
        layouts_section,
        "```\n",
        "---\n",
        "",
        "## 用户输入",
        "",
        "请生成一个页面，具备以下特征：\n",
        "```",
        "{{INPUT}}",
        "```\n",
        "---\n",
        "",
        "## 输出要求",
        "",
        "1. **代码质量**: 语义化 HTML + CSS 类名",
        "2. **风格一致**: 使用 tokens.md 中定义的设计变量",
        "3. **组件复用**: 使用 components.yaml 定义的组件",
        "4. **响应式**: 适配桌面和移动端",
        "5. **可访问**: 符合 WCAG 2.1 AA 标准",
        "",
        "---\n",
        f"*Generated by html-design-system-generator | {Path('.').resolve().parent.name}*",
    ]

    return "\n".join(lines)


def main():
    input_dir = sys.argv[1] if len(sys.argv) > 1 else "examples/output"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "examples/output/prompt-template.md"

    tokens_content = read_file(Path(input_dir) / "tokens.md")
    components_content = read_file(Path(input_dir) / "components.yaml")
    layouts_content = read_file(Path(input_dir) / "layouts.yaml")

    template = generate_prompt_template(tokens_content, components_content, layouts_content)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(template, encoding='utf-8')

    print(f"Generated: {output_file}")


def read_file(path: Path) -> str:
    """读取文件内容"""
    if path.exists():
        return path.read_text(encoding='utf-8')
    return ""


if __name__ == "__main__":
    main()
