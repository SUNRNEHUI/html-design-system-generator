#!/usr/bin/env python3
"""
components.yaml 生成器
从输入 HTML 识别组件，生成标准 API 规范
"""

import re
import sys
from pathlib import Path
from typing import Dict, List, Optional


# 组件模式定义 - 扩展版
COMPONENT_PATTERNS = {
    'Button': [
        r'<button[^>]*>(.*?)</button>',
        r'<a[^>]*class="[^"]*btn[^"]*"[^>]*>(.*?)</a>',
        r'<input[^>]*type="submit"[^>]*>',
        r'<input[^>]*type="button"[^>]*>',
    ],
    'Input': [
        r'<input[^>]*class="[^"]*input[^"]*"[^>]*>',
        r'<input[^>]*(?:type="text"|type="email"|type="password"|type="number")[^>]*>',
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
    'Checkbox': [
        r'<input[^>]*type="checkbox"[^>]*>',
    ],
    'Radio': [
        r'<input[^>]*type="radio"[^>]*>',
    ],
    'Textarea': [
        r'<textarea[^>]*>',
    ],
    'Tab': [
        r'<[^>]*class="[^"]*tab[^"]*"[^>]*>(.*?)</[^>]+>',
    ],
    'Nav': [
        r'<nav[^>]*>',
    ],
    'Breadcrumb': [
        r'<[^>]*class="[^"]*breadcrumb[^"]*"[^>]*>(.*?)</[^>]+>',
    ],
    'Dropdown': [
        r'<[^>]*class="[^"]*dropdown[^"]*"[^>]*>(.*?)</[^>]+>',
    ],
    'Pagination': [
        r'<[^>]*class="[^"]*pagination[^"]*"[^>]*>(.*?)</[^>]+>',
    ],
    'Alert': [
        r'<[^>]*class="[^"]*alert[^"]*"[^>]*>(.*?)</[^>]+>',
    ],
}

# Variant 关键词映射
VARIANT_KEYWORDS = {
    'primary': ['primary', 'btn-primary', 'bg-primary', 'text-primary'],
    'secondary': ['secondary', 'btn-secondary', 'bg-secondary', 'text-secondary'],
    'success': ['success', 'btn-success', 'bg-success', 'text-success', 'green'],
    'danger': ['danger', 'btn-danger', 'bg-danger', 'text-danger', 'red', 'error'],
    'warning': ['warning', 'btn-warning', 'bg-warning', 'text-warning', 'yellow', 'orange'],
    'info': ['info', 'btn-info', 'bg-info', 'text-info', 'blue'],
    'ghost': ['ghost', 'btn-ghost', 'outline'],
    'link': ['link', 'btn-link'],
}

# Size 关键词映射
SIZE_KEYWORDS = {
    'sm': ['sm', 'small', 'btn-sm'],
    'md': ['md', 'medium', 'btn-md', 'btn'],
    'lg': ['lg', 'large', 'btn-lg'],
    'xl': ['xl', 'btn-xl'],
}


def extract_variant_from_classes(classes: str) -> List[str]:
    """从 class 字符串中提取 variant"""
    variants = []
    classes_lower = classes.lower()

    for variant, keywords in VARIANT_KEYWORDS.items():
        if any(kw in classes_lower for kw in keywords):
            if variant not in variants:
                variants.append(variant)

    return variants if variants else ['default']


def extract_size_from_classes(classes: str) -> Optional[str]:
    """从 class 字符串中提取 size"""
    classes_lower = classes.lower()

    for size, keywords in SIZE_KEYWORDS.items():
        if any(kw in classes_lower for kw in keywords):
            return size

    return 'md'  # 默认 size


def extract_props_from_html(html_snippet: str) -> List[Dict]:
    """从 HTML 片段提取属性"""
    props = []

    # 提取 type 属性
    type_match = re.search(r'type="([^"]+)"', html_snippet)
    if type_match:
        props.append({
            'name': 'type',
            'type': 'string',
            'enum': [type_match.group(1)],
            'description': f'输入类型: {type_match.group(1)}'
        })

    # 提取 placeholder
    placeholder_match = re.search(r'placeholder="([^"]+)"', html_snippet)
    if placeholder_match:
        props.append({
            'name': 'placeholder',
            'type': 'string',
            'description': f'占位符: {placeholder_match.group(1)}'
        })

    # 提取 disabled
    if 'disabled' in html_snippet.lower():
        props.append({
            'name': 'disabled',
            'type': 'boolean',
            'default': 'false',
            'description': '禁用状态'
        })

    # 提取 required
    if 'required' in html_snippet.lower():
        props.append({
            'name': 'required',
            'type': 'boolean',
            'default': 'false',
            'description': '必填'
        })

    return props


def identify_components(html_content: str) -> Dict[str, Dict]:
    """识别 HTML 中的组件 - 增强版"""
    components = {}

    for component_name, patterns in COMPONENT_PATTERNS.items():
        all_matches = []
        all_variants = set()
        all_sizes = set()

        for pattern in patterns:
            matches = re.findall(pattern, html_content, re.DOTALL | re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0] if match else ""
                all_matches.append(match)

                # 尝试从匹配中提取 class
                class_match = re.search(r'class="([^"]+)"', match if isinstance(match, str) else html_content)
                if class_match:
                    classes = class_match.group(1)
                    variants = extract_variant_from_classes(classes)
                    size = extract_size_from_classes(classes)
                    all_variants.update(variants)
                    all_sizes.add(size)

        if all_matches:
            # 去重
            unique_matches = list(set(all_matches))[:10]

            components[component_name] = {
                'matches': unique_matches,
                'variants': list(all_variants) if all_variants else ['default'],
                'sizes': list(all_sizes) if all_sizes else ['md'],
                'props': extract_props_from_html(unique_matches[0] if unique_matches else ""),
            }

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


def detect_component_category(component_name: str) -> str:
    """检测组件类别"""
    categories = {
        'form': ['Input', 'Select', 'Checkbox', 'Radio', 'Textarea', 'Button'],
        'display': ['Card', 'Badge', 'Avatar', 'Alert', 'Table'],
        'navigation': ['Nav', 'Tab', 'Breadcrumb', 'Dropdown', 'Pagination'],
        'feedback': ['Modal', 'Alert'],
        'layout': ['Card'],
    }

    for category, names in categories.items():
        if component_name in names:
            return category

    return 'display'


def generate_components_yaml(components: Dict) -> str:
    """生成 components.yaml 内容 - 使用真实数据"""
    lines = [
        "# Components API Specification",
        "# 格式无关的组件规范",
        "",
        "version: 1.0",
        f"generated: {sys.argv[0].split('/')[-1].replace('.py', '')}",
        "",
        "components:",
    ]

    for name, data in sorted(components.items()):
        lines.append(f"  {name}:")
        lines.append(f"    name: {name}")
        lines.append(f"    description: {name} 组件 - 从 HTML 提取")
        lines.append(f"    category: {detect_component_category(name)}")

        # Variants
        variants = data.get('variants', ['default'])
        lines.append(f"    variants:")
        for variant in variants:
            lines.append(f"      - {variant}:")
            lines.append(f"          description: {variant} 样式变体")
            if variant == 'default':
                lines.append(f"          default: true")

        # States
        lines.append(f"    states:")
        for state in ['default', 'hover', 'active', 'disabled']:
            lines.append(f"      - {state}")

        # Sizes (如果有)
        sizes = data.get('sizes', ['md'])
        if sizes:
            lines.append(f"    sizes:")
            for size in sizes:
                lines.append(f"      - {size}")

        # Props (如果有)
        props = data.get('props', [])
        if props:
            lines.append(f"    properties:")
            for prop in props:
                lines.append(f"      {prop['name']}:")
                lines.append(f"        type: {prop.get('type', 'string')}")
                if 'enum' in prop:
                    lines.append(f"        enum: {prop['enum']}")
                if 'default' in prop:
                    lines.append(f"        default: {prop['default']}")
                lines.append(f"        description: {prop.get('description', '')}")
        else:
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
    for name, data in sorted(components.items()):
        variants = data.get('variants', ['default'])
        sizes = data.get('sizes', ['md'])
        print(f"    - {name}: variants={variants}, sizes={sizes}")


if __name__ == "__main__":
    main()
