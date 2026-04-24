#!/usr/bin/env python3
"""
tokens.md 生成器
从输入 HTML 提取 CSS 变量，生成人类可读的 tokens.md
"""

import re
import sys
from pathlib import Path


def extract_css_variables(html_content: str) -> dict:
    """从 HTML 中提取 CSS 变量"""
    tokens = {
        'colors': {},
        'spacing': {},
        'typography': {},
        'borders': {},
        'shadows': {},
        'animations': {},
    }
    
    # 提取 <style> 标签中的 CSS 变量
    style_pattern = r'<style[^>]*>(.*?)</style>'
    styles = re.findall(style_pattern, html_content, re.DOTALL)
    
    for style in styles:
        # 匹配 CSS 变量定义
        var_pattern = r'--([a-zA-Z0-9-]+)\s*:\s*([^;]+);'
        for match in re.finditer(var_pattern, style):
            name, value = match.groups()
            value = value.strip()
            
            # 分类
            if any(color in name.lower() for color in ['color', 'bg', 'border', 'fill', 'stroke']):
                tokens['colors'][f'--{name}'] = value
            elif any(s in name.lower() for s in ['spacing', 'gap', 'margin', 'padding', 'space']):
                tokens['spacing'][f'--{name}'] = value
            elif any(t in name.lower() for t in ['font', 'text', 'line-height', 'letter']):
                tokens['typography'][f'--{name}'] = value
            elif 'radius' in name.lower() or 'border' in name.lower():
                tokens['borders'][f'--{name}'] = value
            elif 'shadow' in name.lower():
                tokens['shadows'][f'--{name}'] = value
            elif 'transition' in name.lower() or 'animation' in name.lower():
                tokens['animations'][f'--{name}'] = value
            else:
                # 默认归入 colors
                tokens['colors'][f'--{name}'] = value
    
    return tokens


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
