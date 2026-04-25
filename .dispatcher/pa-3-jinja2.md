# Sub-Agent: PA-3 集成 Jinja2 模板

## 任务
将输出生成集成到 Jinja2 模板

## 输入
- 项目目录: /Users/sunrenhui/Desktop/html-design-system-generator
- 依赖: PA-2 (html_parser)

## 执行步骤

### Step 1: 安装 Jinja2 (如需要)
检查 Python 环境，确认 Jinja2 可用

### Step 2: 修改 generate_tokens.py
使用 `templates/tokens.md.j2` 模板生成

### Step 3: 修改 generate_components.py
使用 `templates/components.yaml.j2` 模板生成

### Step 4: 修改 generate_layouts.py
使用 `templates/layouts.yaml.j2` 模板生成

### Step 5: 验证
```bash
python3 scripts/generate_all.py examples/input/index.html /tmp/test/
# 对比输出与之前
```

## 输出文件
- 修改后的 scripts/generate_*.py

## 验收标准
- [ ] Jinja2 模板被使用
- [ ] 输出与之前一致
- [ ] 模板易于维护

## 完成
更新 progress.md + 提交 git
