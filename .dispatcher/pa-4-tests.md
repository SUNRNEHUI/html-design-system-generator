# Sub-Agent: PA-4 添加单元测试

## 任务
添加单元测试覆盖

## 输入
- 项目目录: /Users/sunrenhui/Desktop/html-design-system-generator
- 依赖: PA-3 (Jinja2)

## 执行步骤

### Step 1: 创建 tests/ 目录
```bash
mkdir -p tests/
```

### Step 2: 添加 test_tokens.py
测试 CSS 变量提取：
- test_extract_colors
- test_extract_spacing
- test_extract_typography
- test_inline_styles

### Step 3: 添加 test_components.py
测试组件识别：
- test_identify_button
- test_identify_input
- test_extract_variants

### Step 4: 添加 test_layouts.py
测试布局分析：
- test_identify_list_page
- test_identify_form_page

### Step 5: 运行测试
```bash
python3 -m pytest tests/ -v
```

## 输出文件
- tests/test_tokens.py
- tests/test_components.py
- tests/test_layouts.py
- tests/__init__.py

## 验收标准
- [ ] 所有测试通过
- [ ] 覆盖率 > 70%

## 完成
更新 progress.md + 提交 git
