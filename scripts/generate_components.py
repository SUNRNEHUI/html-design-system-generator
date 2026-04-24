#!/usr/bin/env python3
"""
components.yaml 生成器
从输入 HTML 识别组件，生成标准 API 规范
"""

import re
import sys
from pathlib import Path
from typing import Dict, List


# 组件模式定义
COMPONENT_PATTERNS = {
    'Button': [
        r'<button[^>]*>(.*?)</button>',
        r'<a[^>]*class="[^"]*btn[^"]*"[^>]*>(.*?)</a>',
        r'<input[^>]*type="submit"[^>]*>',
        r'<input[^>]*type="button"[^>]*>',
    ],
    'Input': [
        r'<input[^>]*class="[^"]*input[^"]*"[^>]*>',
        r'<input[^>]*(?=type)(?:(?!type).)*type="text"[^>]*>',
    ],
    'Select': [
        r'<select[^>]*class="[^"]*select[^"]*"[^>]*>(.*?)</select>',
    ],
    'Card': [
        r'<div[^>]*class="[^"]*card[^"]*"[^>]*>(.*?)</div>',
    ],
    'Table': [
        r'<table[^>]*class="[^"]*table[^"]*"[^>]*>(.*?)</table>',
    ],
    'Modal': [
        r'<div[^>]*class="[^"]*modal[^"]*"[^>]*>(.*?)</div>',
    ],
    'Badge': [
        r'<span[^>]*class="[^"]*badge[^"]*"[^>]*>(.*?)</span>',
    ],
    'Avatar': [
        r'<img[^>]*class="[^"]*avatar[^"]*"[^>]*>',
        r'<div[^>]*class="[^"]*avatar[^"]*"[^>]*>',
    ],
}


def identify_components(html_content: str) -> Dict[str, List[str]]:
    """识别 HTML 中的组件"""
    components = {}
    
    for component_name, patterns in COMPONENT_PATTERNS.items():
        variants = []
        for pattern in patterns:
            matches = re.findall(pattern, html_content, re.DOTALL | re.IGNORECASE)
            if matches:
                variants.extend(matches[:5])  # 限制数量
        
        if variants:
            components[component_name] = list(set(variants))[:10]
    
    return components


def extract_component_states(html_content: str) -> List[str]:
    """提取组件状态"""
    states = []
    state_indicators = {
        'hover': r':hover|:hover\s*{',
        'active': r':active|:active\s*{',
        'focus': r':focus|:focus\s*{',
        'disabled': r':disabled|\[disabled\]|\[aria-disabled',
        'loading': r'loading|is-loading',
    }
    
    for state, pattern in state_indicators.items():
        if re.search(pattern, html_content, re.IGNORECASE):
            states.append(state)
    
    return states or ['default', 'hover', 'active', 'disabled']


def generate_components_yaml(components: Dict) -> str:
    """生成 components.yaml 内容"""
    lines = [
        "# Components API Specification",
        "# 格式无关的组件规范",
        "",
        "version: 1.0",
        "generated: 2026-04-24",
        "",
        "components:",
    ]
    
    for name, variants in sorted(components.items()):
        lines.append(f"  {name}:")
        lines.append(f"    name: {name}")
        lines.append(f"    description: 组件描述（根据实际使用场景生成）")
        lines.append(f"    category: display  # form | display | navigation | feedback | layout")
        lines.append(f"    variants:")
        lines.append(f"      - default:")
        lines.append(f"          description: 默认样式")
        lines.append(f"          default: true")
        lines.append(f"    states:")
        lines.append(f"      - default")
        lines.append(f"      - hover")
        lines.append(f"      - active")
        lines.append(f"      - disabled")
        lines.append(f"    properties:")
        lines.append(f"      label:")
        lines.append(f"        type: string")
        lines.append(f"        required: false")
        lines.append(f"        description: 组件文本")
        lines.append(f"    accessibility:")
        lines.append(f"      role: generic")
        lines.append(f"")
    
    return "\n".join(lines)


def main():
    input_file = sys.argv[1] if len(sys.argv) > 1 else "examples/input/index.html"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "examples/output/components.yaml"
    
    html_path = Path(input_file)
    if not html_path.exists():
        print(f"Error: {input_file} not found")
        sys.exit(1)
    
    html_content = html_path.read_text(encoding='utf-8')
    components = identify_components(html_content)
    components_yaml = generate_components_yaml(components)
    
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(components_yaml, encoding='utf-8')
    
    print(f"Generated: {output_file}")
    print(f"  Components found: {len(components)}")
    for name in sorted(components.keys()):
        print(f"    - {name}")


if __name__ == "__main__":
    main()
