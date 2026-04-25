#!/usr/bin/env python3
"""
layouts.yaml 生成器 - 使用 Jinja2 模板
识别页面类型和布局结构，生成布局规则
"""

import re
import sys
from pathlib import Path
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape


LAYOUT_PATTERNS = {
    'ListPage': [
        r'<table[^>]*>',
        r'<tbody[^>]*>',
        r'<tr[^>]*>',
        r'<table[^>]*class="[^"]*data-table[^"]*"',
    ],
    'DetailPage': [
        r'<h1[^>]*>',
        r'<h2[^>]*>',
        r'<detail[^>]*>',
        r'class="[^"]*detail[^"]*"',
    ],
    'FormPage': [
        r'<form[^>]*>',
        r'<input[^>]*>',
        r'<textarea[^>]*>',
        r'class="[^"]*form[^"]*"',
    ],
    'DashboardPage': [
        r'dashboard',
        r'grid',
        r'class="[^"]*card[^"]*".*class="[^"]*chart[^"]*"',
    ],
}


def identify_page_type(html_content: str) -> str:
    scores = {}
    for page_type, patterns in LAYOUT_PATTERNS.items():
        score = sum(len(re.findall(p, html_content, re.IGNORECASE)) for p in patterns)
        scores[page_type] = score
    return max(scores, key=scores.get) if max(scores.values()) > 0 else "GenericPage"


def extract_page_structure(html_content: str) -> list:
    structure = []
    section_patterns = [
        (r'<header[^>]*>(.*?)</header>', 'header'),
        (r'<nav[^>]*>(.*?)</nav>', 'navigation'),
        (r'<aside[^>]*>(.*?)</aside>', 'sidebar'),
        (r'<main[^>]*>(.*?)</main>', 'content'),
        (r'<footer[^>]*>(.*?)</footer>', 'footer'),
    ]
    for pattern, name in section_patterns:
        matches = re.findall(pattern, html_content, re.DOTALL | re.IGNORECASE)
        if matches:
            structure.append({'name': name, 'count': len(matches), 'description': f'{name} 区域'})

    if not structure:
        div_pattern = r'<div[^>]*class="([^"]*)"'
        divs = re.findall(div_pattern, html_content)
        common = [d for d in divs if any(x in d.lower() for x in ['container', 'wrapper', 'section', 'row', 'col'])]
        if common:
            structure.append({'name': 'containers', 'count': len(common), 'description': '容器结构'})
    return structure


def build_layouts_for_template(page_type: str, structure: list) -> dict:
    """将布局数据转换为模板需要的格式"""
    layouts = {
        page_type: {
            'type': page_type,
            'description': f'标准{page_type}布局',
            'structure': [{'name': s['name'], 'description': s['description']} for s in structure]
        }
    }
    return layouts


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
    output_file = sys.argv[2] if len(sys.argv) > 2 else "examples/output/layouts.yaml"

    html_path = Path(input_file)
    if not html_path.exists():
        print(f"Error: {input_file} not found")
        sys.exit(1)

    html_content = html_path.read_text(encoding='utf-8')
    page_type = identify_page_type(html_content)
    structure = extract_page_structure(html_content)
    layouts = build_layouts_for_template(page_type, structure)

    # 使用 Jinja2 模板渲染
    context = {
        'layouts': layouts,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }
    output = render_template('layouts.yaml.j2', context)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output, encoding='utf-8')

    print(f"Generated: {output_file}")
    print(f"  Page type: {page_type}")
    print(f"  Structure sections: {len(structure)}")


if __name__ == "__main__":
    main()