# Sub-Agent: PA-2 合并解析逻辑

## 任务
创建 html_parser.py，统一 HTML 解析逻辑

## 输入
- 项目目录: /Users/sunrenhui/Desktop/html-design-system-generator
- 依赖: P1-2 (组件识别), P1-3 (CSS 提取)

## 执行步骤

### Step 1: 创建 html_parser.py
创建 `scripts/html_parser.py`，包含：
```python
class HTMLParser:
    def __init__(self, html_content: str):
        self.html_content = html_content
        self.css_vars = {}
        self.components = {}
        self.page_type = ""
        self.structure = []

    def parse_all(self):
        """解析所有内容"""
        self._extract_css_vars()
        self._identify_components()
        self._analyze_layout()

    def _extract_css_vars(self):
        """提取 CSS 变量"""
        # 从 generate_tokens.py 移植

    def _identify_components(self):
        """识别组件"""
        # 从 generate_components.py 移植

    def _analyze_layout(self):
        """分析布局"""
        # 从 generate_layouts.py 移植
```

### Step 2: 修改 generate_*.py 使用 html_parser
修改各生成器使用统一的 HTMLParser

### Step 3: 验证
```bash
python3 scripts/generate_all.py examples/input/index.html /tmp/test/
# 验证输出与之前一致
```

## 输出文件
- scripts/html_parser.py
- 修改后的 scripts/generate_*.py

## 验收标准
- [ ] html_parser.py 存在且可导入
- [ ] 输出与之前一致
- [ ] 无重复解析 HTML

## 完成
更新 progress.md + 提交 git
