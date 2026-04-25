# Dispatcher - html-design-system-generator v2 优化

## 子 Agent 注册表

| ID | 阶段 | 名称 | 依赖 | 并行 |
|----|------|------|------|------|
| PA-1 | P2 | 实现 --format/--layers 参数 | P1-1~3 | 可并行 |
| PA-2 | P2 | 合并解析逻辑 (html_parser.py) | P1-2~3 | 可并行 |
| PA-3 | P3 | 集成 Jinja2 模板 | PA-2 | 串行 |
| PA-4 | P4 | 添加单元测试 | PA-3 | 串行 |

## 并行执行矩阵

```
P2:
  PA-1 (CLI 参数) ← 可并行
  PA-2 (html_parser) ← 可并行

P3:
  PA-3 (Jinja2) ← 等待 PA-2

P4:
  PA-4 (测试) ← 等待 PA-3
```

## Task 工具调用方式

```bash
# 创建子 agent
TaskCreate: PA-1, PA-2 (可并行)

# 更新状态
TaskUpdate: PA-1 status=in_progress
TaskUpdate: PA-2 status=in_progress

# 完成
TaskUpdate: PA-1 status=completed
```

## 人工审核节点

- Phase 2 完成后的输出验证
- Phase 3 完成后的模板审查

---

*Created: 2026-04-25*
