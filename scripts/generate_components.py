#!/usr/bin/env python3
"""
components.yaml 生成器 - 使用 Jinja2 模板
从输入 HTML 识别组件，生成标准 API 规范
"""

import re
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from jinja2 import Environment, FileSystemLoader, select_autoescape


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

SIZE_KEYWORDS = {
    'sm': ['sm', 'small', 'btn-sm'],
    'md': ['md', 'medium', 'btn-md', 'btn'],
    'lg': ['lg', 'large', 'btn-lg'],
    'xl': ['xl', 'btn-xl'],
}


def extract_variant_from_classes(classes: str) -> list:
    variants = []
    classes_lower = classes.lower()
    for variant, keywords in VARIANT_KEYWORDS.items():
        if any(kw in classes_lower for kw in keywords):
            if variant not in variants:
                variants.append(variant)
    return variants if variants else ['default']


def extract_size_from_classes(classes: str) -> str:
    classes_lower = classes.lower()
    for size, keywords in SIZE_KEYWORDS.items():
        if any(kw in classes_lower for kw in keywords):
            return size
    return 'md'


def extract_props_from_html(html_snippet: str) -> list:
    props = []
    type_match = re.search(r'type="([^"]+)"', html_snippet)
    if type_match:
        props.append({
            'name': 'type',
            'type': 'string',
            'enum': [type_match.group(1)],
            'description': f'输入类型: {type_match.group(1)}'
        })
    placeholder_match = re.search(r'placeholder="([^"]+)"', html_snippet)
    if placeholder_match:
        props.append({
            'name': 'placeholder',
            'type': 'string',
            'description': f'占位符: {placeholder_match.group(1)}'
        })
    if 'disabled' in html_snippet.lower():
        props.append({'name': 'disabled', 'type': 'boolean', 'default': 'false', 'description': '禁用状态'})
    if 'required' in html_snippet.lower():
        props.append({'name': 'required', 'type': 'boolean', 'default': 'false', 'description': '必填'})
    return props


def identify_components(html_content: str) -> Dict:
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
                class_match = re.search(r'class="([^"]+)"', match if isinstance(match, str) else html_content)
                if class_match:
                    classes = class_match.group(1)
                    all_variants.update(extract_variant_from_classes(classes))
                    all_sizes.add(extract_size_from_classes(classes))
        if all_matches:
            unique_matches = list(set(all_matches))[:10]
            components[component_name] = {
                'matches': unique_matches,
                'variants': list(all_variants) if all_variants else ['default'],
                'sizes': list(all_sizes) if all_sizes else ['md'],
                'props': extract_props_from_html(unique_matches[0] if unique_matches else ""),
            }
    return components


def detect_component_category(component_name: str) -> str:
    categories = {
        'form': ['Input', 'Select', 'Checkbox', 'Radio', 'Textarea', 'Button'],
        'display': ['Card', 'Badge', 'Avatar', 'Alert', 'Table'],
        'navigation': ['Nav', 'Tab', 'Breadcrumb', 'Dropdown', 'Pagination'],
    }
    for category, names in categories.items():
        if component_name in names:
            return category
    return 'display'


def extract_component_states(html_content: str) -> list:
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


def build_components_for_template(components: Dict) -> list:
    """将组件数据转换为模板需要的格式"""
    result = []
    for name, data in sorted(components.items()):
        variants = data.get('variants', ['default'])
        sizes = data.get('sizes', ['md'])
        props = data.get('props', [])

        result.append({
            'name': name,
            'description': f'{name} 组件 - 从 HTML 提取',
            'category': detect_component_category(name),
            'variants': [{'name': v, 'description': f'{v} 样式变体', 'default': v == 'default'} for v in variants],
            'states': ['default', 'hover', 'active', 'disabled'],
            'sizes': [{'name': s} for s in sizes],
            'properties': {p['name']: {'type': p.get('type', 'string'), 'required': 'false', 'description': p.get('description', '')} for p in props} if props else {'label': {'type': 'string', 'required': 'false', 'description': '组件文本'}},
            'accessibility': {'role': 'generic'},
        })
    return result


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
    output_file = sys.argv[2] if len(sys.argv) > 2 else "examples/output/components.yaml"

    html_path = Path(input_file)
    if not html_path.exists():
        print(f"Error: {input_file} not found")
        sys.exit(1)

    html_content = html_path.read_text(encoding='utf-8')
    components = identify_components(html_content)
    components_for_template = build_components_for_template(components)

    # 使用 Jinja2 模板渲染
    context = {
        'components': components_for_template,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }
    output = render_template('components.yaml.j2', context)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output, encoding='utf-8')

    print(f"Generated: {output_file}")
    print(f"  Components found: {len(components)}")
    for name, data in sorted(components.items()):
        print(f"    - {name}: variants={data.get('variants', ['default'])}, sizes={data.get('sizes', ['md'])}")


if __name__ == "__main__":
    main()