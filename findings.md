# 决策记录 - v2 优化

## 2026-04-25 - Review 发现的问题

### P1-1: generate_prompts.py 硬编码问题

**问题**: generate_prompt_template() 接收 tokens_content 等参数但完全未使用

**决策**: 修改函数实际解析 tokens.md/components.yaml/layouts.yaml 内容

**实现**:
```python
def generate_prompt_template(tokens_content, components_content, layouts_content):
    # 1. 从 tokens_content 提取 CSS 变量
    # 2. 从 components_content 提取组件规范
    # 3. 从 layouts_content 提取布局规则
```

---

### P1-2: 组件识别过于简单

**问题**: COMPONENT_PATTERNS 只匹配 tag，未分析 class 属性

**决策**: 扩展正则表达式，分析 class 提取 variant、size、category

**实现**:
```python
# 分析 class="btn btn-primary btn-sm"
# variant = primary, size = sm, category = form
```

---

### P2-3: 重复解析 HTML

**问题**: 每个生成器独立运行，重新解析 HTML

**决策**: 创建 html_parser.py，统一解析入口

**实现**:
```python
class HTMLParser:
    def __init__(self, html_content):
        self.css_vars = self.extract_css_vars()
        self.components = self.identify_components()
        self.layout = self.analyze_layout()
```

---

## Review 总结

| 问题 | 严重度 | 修复优先级 |
|------|--------|-----------|
| generate_prompts.py 未用真实数据 | Critical | P0 |
| 组件识别无 variant/size 分析 | High | P0 |
| CSS 变量提取不完整 | High | P1 |
| --format/--layers 未实现 | Medium | P1 |
| 重复解析 HTML | Medium | P1 |
| Jinja2 模板未使用 | Low | P2 |
| 无测试覆盖 | Low | P3 |

---

*Last updated: 2026-04-25*