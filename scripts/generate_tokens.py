#!/usr/bin/env python3
"""
tokens.md 生成器 - 使用 Jinja2 模板
从输入 HTML 提取 CSS 变量，生成人类可读的 tokens.md
"""

import re
import sys
from pathlib import Path
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape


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

    return tokens


def _extract_vars_from_text(text: str, tokens: dict):
    """从文本中提取 CSS 变量"""
    var_pattern = r'--([a-zA-Z0-9-]+)\s*:\s*([^;]+);'
    for match in re.finditer(var_pattern, text):
        name, value = match.groups()
        value = value.strip()
        full_name = f'--{name}'

        if full_name in tokens['colors'] or full_name in tokens['spacing']:
            continue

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
            tokens['colors'][full_name] = value


def _is_color_related(name: str) -> bool:
    return any(kw in name.lower() for kw in ['color', 'bg', 'background', 'border-color', 'fill', 'stroke'])


def _is_spacing_related(name: str) -> bool:
    return any(kw in name.lower() for kw in ['spacing', 'gap', 'margin', 'padding', 'space', 'width', 'height'])


def _is_typography_related(name: str) -> bool:
    return any(kw in name.lower() for kw in ['font', 'text', 'line-height', 'letter', 'font-size'])


def _is_border_related(name: str) -> bool:
    return any(kw in name.lower() for kw in ['radius', 'border-width', 'rounded'])


def _is_shadow_related(name: str) -> bool:
    return any(kw in name.lower() for kw in ['shadow', 'box-shadow'])


def _is_animation_related(name: str) -> bool:
    return any(kw in name.lower() for kw in ['transition', 'animation', 'duration', 'timing'])


def render_template(template_name: str, context: dict) -> str:
    """渲染 Jinja2 模板"""
    script_dir = Path(__file__).parent
    templates_dir = script_dir.parent / 'templates'

    env = Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(['html', 'xml'])
    )

    template = env.get_template(template_name)
    return template.render(**context)


def main():
    input_file = sys.argv[1] if len(sys.argv) > 1 else "examples/input/index.html"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "examples/output/tokens.md"

    html_path = Path(input_file)
    if not html_path.exists():
        print(f"Error: {input_file} not found")
        sys.exit(1)

    html_content = html_path.read_text(encoding='utf-8')
    tokens = extract_css_variables(html_content)

    # 使用 Jinja2 模板渲染
    context = {
        'tokens': tokens,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }
    output = render_template('tokens.md.j2', context)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output, encoding='utf-8')

    print(f"Generated: {output_file}")
    print(f"  Colors: {len(tokens['colors'])}")
    print(f"  Spacing: {len(tokens['spacing'])}")
    print(f"  Typography: {len(tokens['typography'])}")


if __name__ == "__main__":
    main()