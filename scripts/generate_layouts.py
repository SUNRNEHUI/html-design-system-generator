#!/usr/bin/env python3
"""
layouts.yaml 生成器
识别页面类型和布局结构，生成布局规则
"""

import re
import sys
from pathlib import Path
from typing import Dict, List


# 页面布局模式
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
    """识别页面类型"""
    scores = {}
    
    for page_type, patterns in LAYOUT_PATTERNS.items():
        score = 0
        for pattern in patterns:
            matches = len(re.findall(pattern, html_content, re.IGNORECASE))
            score += matches
        scores[page_type] = score
    
    # 返回得分最高的类型
    if max(scores.values()) > 0:
        return max(scores, key=scores.get)
    return "GenericPage"


def extract_page_structure(html_content: str) -> List[Dict]:
    """提取页面结构"""
    structure = []
    
    # 查找主要 section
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
            structure.append({
                'name': name,
                'count': len(matches),
                'description': f'{name} 区域'
            })
    
    # 查找通用 div 结构
    if not structure:
        div_pattern = r'<div[^>]*class="([^"]*)"'
        divs = re.findall(div_pattern, html_content)
        common_classes = [d for d in divs if any(x in d.lower() for x in ['container', 'wrapper', 'section', 'row', 'col'])]
        if common_classes:
            structure.append({
                'name': 'containers',
                'count': len(common_classes),
                'description': '容器结构'
            })
    
    return structure


def generate_layouts_yaml(page_type: str, structure: List[Dict]) -> str:
    """生成 layouts.yaml 内容"""
    lines = [
        "# Layouts Specification",
        "# 页面布局规则",
        "",
        "version: 1.0",
        "generated: 2026-04-24",
        "",
        "layouts:",
    ]
    
    # 主页面布局
    lines.append(f"  {page_type}:")
    lines.append(f"    type: {page_type}")
    lines.append(f"    description: 标准{page_type}布局")
    lines.append(f"    structure:")
    
    for item in structure:
        lines.append(f"      - {item['name']}:")
        lines.append(f"          description: {item['description']}")
    
    lines.append("")
    lines.append(f"  # 示例：其他常见页面类型")
    lines.append(f"  # DetailPage:")
    lines.append(f"  #   structure:")
    lines.append(f"  #     - header: 页面标题")
    lines.append(f"  #     - content: 主内容区")
    lines.append(f"  #     - actions: 操作按钮")
    lines.append("")
    
    return "\n".join(lines)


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
    layouts_yaml = generate_layouts_yaml(page_type, structure)
    
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(layouts_yaml, encoding='utf-8')
    
    print(f"Generated: {output_file}")
    print(f"  Page type: {page_type}")
    print(f"  Structure sections: {len(structure)}")


if __name__ == "__main__":
    main()
