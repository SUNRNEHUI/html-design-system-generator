#!/usr/bin/env python3
"""
HTML Parser - 统一 HTML 解析模块

一次解析 HTML，多生成器复用结果
"""

import re
from typing import Dict, List, Optional
from pathlib import Path


class HTMLParser:
    """统一的 HTML 解析器"""

    def __init__(self, html_content: str):
        self.html_content = html_content
        self.css_vars: Dict[str, Dict[str, str]] = {}
        self.components: Dict[str, Dict] = {}
        self.page_type: str = ""
        self.structure: List[Dict] = []
        self._parsed = False

    def parse_all(self) -> 'HTMLParser':
        """解析所有内容"""
        self._extract_css_vars()
        self._identify_components()
        self._analyze_layout()
        self._parsed = True
        return self

    def _extract_css_vars(self):
        """提取 CSS 变量"""
        self.css_vars = {
            'colors': {},
            'spacing': {},
            'typography': {},
            'borders': {},
            'shadows': {},
            'animations': {},
        }

        # 1. 提取 <style> 标签中的 CSS 变量
        style_pattern = r'<style[^>]*>(.*?)</style>'
        styles = re.findall(style_pattern, self.html_content, re.DOTALL)
        for style in styles:
            self._extract_vars_from_text(style)

        # 2. 提取内联 style 属性中的 CSS 变量
        inline_style_pattern = r'style="([^"]+)"'
        for match in re.finditer(inline_style_pattern, self.html_content):
            style_content = match.group(1)
            self._extract_vars_from_text(style_content)

    def _extract_vars_from_text(self, text: str):
        """从文本中提取 CSS 变量"""
        var_pattern = r'--([a-zA-Z0-9-]+)\s*:\s*([^;]+);'
        for match in re.finditer(var_pattern, text):
            name, value = match.groups()
            value = value.strip()
            full_name = f'--{name}'

            # 跳过已有变量
            if full_name in self.css_vars['colors'] or full_name in self.css_vars['spacing']:
                continue

            # 分类
            if self._is_color_related(name):
                self.css_vars['colors'][full_name] = value
            elif self._is_spacing_related(name):
                self.css_vars['spacing'][full_name] = value
            elif self._is_typography_related(name):
                self.css_vars['typography'][full_name] = value
            elif self._is_border_related(name):
                self.css_vars['borders'][full_name] = value
            elif self._is_shadow_related(name):
                self.css_vars['shadows'][full_name] = value
            elif self._is_animation_related(name):
                self.css_vars['animations'][full_name] = value
            else:
                self.css_vars['colors'][full_name] = value

    @staticmethod
    def _is_color_related(name: str) -> bool:
        keywords = ['color', 'bg', 'background', 'border-color', 'fill', 'stroke',
                    'text', 'accent', 'caret', 'outline', 'shadow-color']
        return any(kw in name.lower() for kw in keywords)

    @staticmethod
    def _is_spacing_related(name: str) -> bool:
        keywords = ['spacing', 'gap', 'margin', 'padding', 'space', 'inset',
                    'top', 'right', 'bottom', 'left', 'width', 'height']
        return any(kw in name.lower() for kw in keywords)

    @staticmethod
    def _is_typography_related(name: str) -> bool:
        keywords = ['font', 'text', 'line-height', 'letter-spacing', 'word-spacing',
                    'text-shadow', 'text-decoration', 'font-size', 'font-family',
                    'font-weight', 'font-style', 'font-variant']
        return any(kw in name.lower() for kw in keywords)

    @staticmethod
    def _is_border_related(name: str) -> bool:
        keywords = ['radius', 'border-width', 'border-style', 'rounded']
        return any(kw in name.lower() for kw in keywords)

    @staticmethod
    def _is_shadow_related(name: str) -> bool:
        keywords = ['shadow', 'box-shadow', 'drop-shadow']
        return any(kw in name.lower() for kw in keywords)

    @staticmethod
    def _is_animation_related(name: str) -> bool:
        keywords = ['transition', 'animation', 'duration', 'timing', 'easing', 'delay']
        return any(kw in name.lower() for kw in keywords)

    def _identify_components(self):
        """识别组件"""
        # 组件模式定义
        patterns = {
            'Button': [r'<button[^>]*>(.*?)</button>', r'<a[^>]*class="[^"]*btn[^"]*"[^>]*>(.*?)</a>'],
            'Input': [r'<input[^>]*class="[^"]*input[^"]*"[^>]*>', r'<input[^>]*type="text"[^>]*>'],
            'Select': [r'<select[^>]*class="[^"]*select[^"]*"[^>]*>(.*?)</select>'],
            'Card': [r'<div[^>]*class="[^"]*card[^"]*"[^>]*>(.*?)</div>'],
            'Table': [r'<table[^>]*class="[^"]*table[^"]*"[^>]*>(.*?)</table>'],
            'Modal': [r'<div[^>]*class="[^"]*modal[^"]*"[^>]*>(.*?)</div>'],
            'Badge': [r'<span[^>]*class="[^"]*badge[^"]*"[^>]*>(.*?)</span>'],
            'Avatar': [r'<img[^>]*class="[^"]*avatar[^"]*"[^>]*>', r'<div[^>]*class="[^"]*avatar[^"]*"[^>]*>'],
            'Checkbox': [r'<input[^>]*type="checkbox"[^>]*>'],
            'Radio': [r'<input[^>]*type="radio"[^>]*>'],
            'Textarea': [r'<textarea[^>]*>'],
            'Tab': [r'<[^>]*class="[^"]*tab[^"]*"[^>]*>(.*?)</[^>]+>'],
            'Nav': [r'<nav[^>]*>'],
            'Breadcrumb': [r'<[^>]*class="[^"]*breadcrumb[^"]*"[^>]*>(.*?)</[^>]+>'],
            'Dropdown': [r'<[^>]*class="[^"]*dropdown[^"]*"[^>]*>(.*?)</[^>]+>'],
            'Pagination': [r'<[^>]*class="[^"]*pagination[^"]*"[^>]*>(.*?)</[^>]+>'],
            'Alert': [r'<[^>]*class="[^"]*alert[^"]*"[^>]*>(.*?)</[^>]+>'],
        }

        # Variant 关键词映射
        variant_keywords = {
            'primary': ['primary', 'btn-primary', 'bg-primary'],
            'secondary': ['secondary', 'btn-secondary', 'bg-secondary'],
            'success': ['success', 'btn-success', 'green'],
            'danger': ['danger', 'btn-danger', 'red', 'error'],
            'warning': ['warning', 'btn-warning', 'yellow', 'orange'],
            'ghost': ['ghost', 'btn-ghost', 'outline'],
        }

        size_keywords = {
            'sm': ['sm', 'small', 'btn-sm'],
            'md': ['md', 'medium', 'btn'],
            'lg': ['lg', 'large', 'btn-lg'],
        }

        for component_name, component_patterns in patterns.items():
            all_matches = []
            all_variants = set()
            all_sizes = set()

            for pattern in component_patterns:
                matches = re.findall(pattern, self.html_content, re.DOTALL | re.IGNORECASE)
                all_matches.extend(matches[:5])

                # 从匹配中提取 class
                for match in matches:
                    class_match = re.search(r'class="([^"]+)"', str(match))
                    if class_match:
                        classes = class_match.group(1).lower()
                        for variant, keywords in variant_keywords.items():
                            if any(kw in classes for kw in keywords):
                                all_variants.add(variant)
                        for size, keywords in size_keywords.items():
                            if any(kw in classes for kw in keywords):
                                all_sizes.add(size)

            if all_matches:
                self.components[component_name] = {
                    'matches': list(set(all_matches))[:10],
                    'variants': list(all_variants) if all_variants else ['default'],
                    'sizes': list(all_sizes) if all_sizes else ['md'],
                    'category': self._detect_category(component_name),
                }

    @staticmethod
    def _detect_category(component_name: str) -> str:
        """检测组件类别"""
        categories = {
            'form': ['Button', 'Input', 'Select', 'Checkbox', 'Radio', 'Textarea'],
            'display': ['Card', 'Badge', 'Avatar', 'Alert', 'Table'],
            'navigation': ['Nav', 'Tab', 'Breadcrumb', 'Dropdown', 'Pagination'],
        }
        for category, names in categories.items():
            if component_name in names:
                return category
        return 'display'

    def _analyze_layout(self):
        """分析布局"""
        # 页面类型检测
        layout_patterns = {
            'ListPage': [r'<table[^>]*>', r'<tbody[^>]*>'],
            'DetailPage': [r'<h1[^>]*>', r'<h2[^>]*>'],
            'FormPage': [r'<form[^>]*>'],
            'DashboardPage': [r'dashboard', r'grid'],
        }

        scores = {}
        for page_type, patterns in layout_patterns.items():
            score = sum(len(re.findall(p, self.html_content, re.IGNORECASE)) for p in patterns)
            scores[page_type] = score

        if max(scores.values()) > 0:
            self.page_type = max(scores, key=scores.get)
        else:
            self.page_type = "GenericPage"

        # 结构提取
        section_patterns = [
            (r'<header[^>]*>(.*?)</header>', 'header'),
            (r'<nav[^>]*>(.*?)</nav>', 'navigation'),
            (r'<aside[^>]*>(.*?)</aside>', 'sidebar'),
            (r'<main[^>]*>(.*?)</main>', 'content'),
            (r'<footer[^>]*>(.*?)</footer>', 'footer'),
        ]

        for pattern, name in section_patterns:
            matches = re.findall(pattern, self.html_content, re.DOTALL | re.IGNORECASE)
            if matches:
                self.structure.append({
                    'name': name,
                    'count': len(matches),
                    'description': f'{name} 区域'
                })

        # 如果没有找到语义化结构，尝试通用 div
        if not self.structure:
            div_pattern = r'<div[^>]*class="([^"]*)"'
            divs = re.findall(div_pattern, self.html_content)
            common = [d for d in divs if any(x in d.lower() for x in ['container', 'wrapper', 'section'])]
            if common:
                self.structure.append({
                    'name': 'containers',
                    'count': len(common),
                    'description': '容器结构'
                })

    def get_tokens(self) -> Dict[str, Dict[str, str]]:
        """获取 CSS 变量"""
        if not self._parsed:
            self.parse_all()
        return self.css_vars

    def get_components(self) -> Dict[str, Dict]:
        """获取组件"""
        if not self._parsed:
            self.parse_all()
        return self.components

    def get_layout(self) -> tuple:
        """获取布局信息"""
        if not self._parsed:
            self.parse_all()
        return self.page_type, self.structure


def parse_file(path: str) -> HTMLParser:
    """从文件路径解析 HTML"""
    html_path = Path(path)
    if not html_path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    return HTMLParser(html_content).parse_all()


if __name__ == "__main__":
    # 测试
    import sys
    if len(sys.argv) > 1:
        parser = parse_file(sys.argv[1])
        print(f"Page type: {parser.page_type}")
        print(f"Components: {len(parser.components)}")
        print(f"CSS vars: {sum(len(v) for v in parser.css_vars.values())}")
    else:
        print("Usage: python3 html_parser.py <html_file>")