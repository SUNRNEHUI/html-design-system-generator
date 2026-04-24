#!/usr/bin/env python3
"""
tokens.md 生成器
从输入 HTML 提取 CSS 变量，生成人类可读的 tokens.md
"""

import re
import sys
from pathlib import Path


def extract_css_variables(html_content: str) -> dict:
    """从 HTML 中提取 CSS 变量 - 增强版"""
    tokens = {
        'colors': {},
        'spacing': {},
        'typography': {},
        'borders': {},
        'shadows': {},
        'animations': {},
    }

    # 1. 提取 <style> 标签中的 CSS 变量
    style_pattern = r'<style[^>]*>(.*?)</style>'
    styles = re.findall(style_pattern, html_content, re.DOTALL)
    _extract_vars_from_text('\n'.join(styles), tokens)

    # 2. 提取内联 style 属性中的 CSS 变量
    inline_style_pattern = r'style="([^"]+)"'
    for match in re.finditer(inline_style_pattern, html_content):
        style_content = match.group(1)
        _extract_vars_from_text(style_content, tokens)

    # 3. 提取 <link> 标签引用的 CSS 文件中的变量（如果有内联内容）
    # 注意: 这里只能处理内联的 @import，不能处理外部文件

    return tokens


def _extract_vars_from_text(text: str, tokens: dict):
    """从文本中提取 CSS 变量"""
    # 匹配 CSS 变量定义: --var-name: value;
    var_pattern = r'--([a-zA-Z0-9-]+)\s*:\s*([^;]+);'
    for match in re.finditer(var_pattern, text):
        name, value = match.groups()
        value = value.strip()

        # 跳过已有变量
        full_name = f'--{name}'
        if full_name in tokens['colors'] or full_name in tokens['spacing']:
            continue

        # 分类
        if _is_color_related(name):
            tokens['colors'][full_name] = value
        elif _is_spacing_related(name):
            tokens['spacing'][full_name] = value
        elif _is_typography_related(name):
            tokens['typography'][full_name] = value
        elif _is_border_related(name):
            tokens['borders'][full_name] = value
        elif _is_shadow_related(name):
            tokens['shadows'][full_name] = value
        elif _is_animation_related(name):
            tokens['animations'][full_name] = value
        else:
            # 默认归入 colors
            tokens['colors'][full_name] = value


def _is_color_related(name: str) -> bool:
    """判断是否为颜色相关变量"""
    color_keywords = [
        'color', 'bg', 'background', 'border-color', 'fill', 'stroke',
        'text', 'accent', 'caret', 'outline', 'shadow-color'
    ]
    name_lower = name.lower()
    return any(kw in name_lower for kw in color_keywords)


def _is_spacing_related(name: str) -> bool:
    """判断是否为间距相关变量"""
    spacing_keywords = [
        'spacing', 'gap', 'margin', 'padding', 'space', 'inset',
        'top', 'right', 'bottom', 'left', 'width', 'height',
        'gap-x', 'gap-y', 'p-', 'm-', 'gap-'
    ]
    name_lower = name.lower()
    return any(kw in name_lower for kw in spacing_keywords)


def _is_typography_related(name: str) -> bool:
    """判断是否为排版相关变量"""
    typography_keywords = [
        'font', 'text', 'line-height', 'letter-spacing', 'word-spacing',
        'text-shadow', 'text-decoration', 'font-size', 'font-family',
        'font-weight', 'font-style', 'font-variant'
    ]
    name_lower = name.lower()
    return any(kw in name_lower for kw in typography_keywords)


def _is_border_related(name: str) -> bool:
    """判断是否为边框相关变量"""
    border_keywords = ['radius', 'border-width', 'border-style', 'rounded']
    name_lower = name.lower()
    return any(kw in name_lower for kw in border_keywords)


def _is_shadow_related(name: str) -> bool:
    """判断是否为阴影相关变量"""
    shadow_keywords = ['shadow', 'box-shadow', 'drop-shadow']
    name_lower = name.lower()
    return any(kw in name_lower for kw in shadow_keywords)


def _is_animation_related(name: str) -> bool:
    """判断是否为动画相关变量"""
    animation_keywords = ['transition', 'animation', 'duration', 'timing', 'easing', 'delay']
    name_lower = name.lower()
    return any(kw in name_lower for kw in animation_keywords)


def generate_tokens_md(tokens: dict) -> str:
    """生成 tokens.md 内容"""
    lines = [
        "# Design Tokens",
        "",
        "> 从参考 HTML 提取的视觉设计变量",
        "",
        "## 颜色",
        ""
    ]
    
    for token, value in tokens.get('colors', {}).items():
        lines.append(f"- **{token}**: `{value}`")
    
    lines.extend(["", "## 间距", ""])
    for token, value in tokens.get('spacing', {}).items():
        lines.append(f"- **{token}**: `{value}`")
    
    lines.extend(["", "## 字体", ""])
    for token, value in tokens.get('typography', {}).items():
        lines.append(f"- **{token}**: `{value}`")
    
    lines.extend(["", "## 边框", ""])
    for token, value in tokens.get('borders', {}).items():
        lines.append(f"- **{token}**: `{value}`")
    
    lines.extend(["", "## 阴影", ""])
    for token, value in tokens.get('shadows', {}).items():
        lines.append(f"- **{token}**: `{value}`")
    
    lines.extend(["", "## 动画", ""])
    for token, value in tokens.get('animations', {}).items():
        lines.append(f"- **{token}**: `{value}`")
    
    return "\n".join(lines)


def main():
    input_file = sys.argv[1] if len(sys.argv) > 1 else "examples/input/index.html"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "examples/output/tokens.md"
    
    html_path = Path(input_file)
    if not html_path.exists():
        print(f"Error: {input_file} not found")
        sys.exit(1)
    
    html_content = html_path.read_text(encoding='utf-8')
    tokens = extract_css_variables(html_content)
    tokens_md = generate_tokens_md(tokens)
    
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(tokens_md, encoding='utf-8')
    
    print(f"Generated: {output_file}")
    print(f"  Colors: {len(tokens['colors'])}")
    print(f"  Spacing: {len(tokens['spacing'])}")
    print(f"  Typography: {len(tokens['typography'])}")


if __name__ == "__main__":
    main()
