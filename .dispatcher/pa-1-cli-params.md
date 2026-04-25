# Sub-Agent: PA-1 实现 CLI 参数

## 任务
实现 --format 和 --layers 参数

## 输入
- 项目目录: /Users/sunrenhui/Desktop/html-design-system-generator
- 依赖: P1-1~3 已完成

## 执行步骤

### Step 1: 分析当前 generate_all.py
读取 `scripts/generate_all.py`，理解当前参数解析逻辑

### Step 2: 添加 argparse
在 `scripts/generate_all.py` 中添加：
- `--format`: 支持 html|react|all (默认 all)
- `--layers`: 支持 tokens,components,layouts,prompts (默认全部)
- `--help`: 帮助信息

### Step 3: 修改运行逻辑
根据 --layers 参数选择性运行生成器
根据 --format 参数设置输出格式

### Step 4: 验证
```bash
python3 scripts/generate_all.py --help
python3 scripts/generate_all.py --layers tokens,components examples/input/index.html /tmp/test/
python3 scripts/generate_all.py --format html examples/input/index.html /tmp/test/
```

## 输出文件
- scripts/generate_all.py

## 验收标准
- [ ] --help 显示正确
- [ ] --layers 只生成指定的 layers
- [ ] --format 设置正确的输出格式

## 完成
更新 progress.md + 提交 git
