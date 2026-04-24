# 任务计划

## 目标

构建一个新 skill：`html-design-system-generator`
- 输入：丑但功能完整的 HTML（来自 PM）
- 输出：Design Token + Component API + Layout Rules + Prompt Templates
- 效果：任何 LLM 读取这些规范后，能生成风格一致的新页面
- 支持格式：HTML+CSS 和 React（用户可选）

## 架构概览

```
Input HTML (丑但功能完整)
        ↓
┌───────────────────────────────────────┐
│  html-design-system-generator Skill    │
│                                       │
│  Layer 1: tokens.md (设计变量说明)    │
│  Layer 2: components.yaml (组件API)   │
│  Layer 3: layouts.yaml (页面布局规则) │
│  Layer 4: prompt-template.md (生成提示)│
└───────────────────────────────────────┘
        ↓
Output: 设计规范包
        ↓
Any LLM → 生成风格一致的新页面
```

## 任务列表

### Phase 1 - 架构设计（并行）

- [x] T1-1: 创建 SKILL.md 主入口 (priority: 1, depends_on: [])
  - **artifacts_expected**: `SKILL.md`
  - **status**: ✅ completed
  - **说明**: 定义 skill 触发条件、工作流、输入输出

- [x] T1-2: 设计 4-layer 架构规范 (priority: 1, depends_on: [])
  - **artifacts_expected**: `references/architecture.md`
  - **status**: ✅ completed
  - **说明**: 详细说明每个 layer 的设计理念、格式、示例

- [x] T1-3: 设计 components.yaml schema (priority: 1, depends_on: [T1-2])
  - **artifacts_expected**: `references/components-schema.md`
  - **status**: ✅ completed
  - **说明**: 组件 API 的标准格式，支持 HTML 和 React 双格式

### Phase 2 - 核心模块实现（并行）

- [x] T2-1: 实现 tokens.md 生成逻辑 (priority: 2, depends_on: [T1-2])
  - **artifacts_expected**: `scripts/generate_tokens.py`, `templates/tokens.md.j2`
  - **status**: ✅ completed
  - **说明**: 从 HTML 提取 CSS 变量，生成人类可读的 tokens.md

- [x] T2-2: 实现 components.yaml 生成逻辑 (priority: 2, depends_on: [T1-3])
  - **artifacts_expected**: `scripts/generate_components.py`, `templates/components.yaml.j2`
  - **status**: ✅ completed
  - **说明**: 识别 HTML 中的组件，生成标准 API 规范

- [x] T2-3: 实现 layouts.yaml 生成逻辑 (priority: 2, depends_on: [T1-2])
  - **artifacts_expected**: `scripts/generate_layouts.py`, `templates/layouts.yaml.j2`
  - **status**: ✅ completed
  - **说明**: 识别页面类型和布局结构，生成布局规则

- [x] T2-4: 实现 prompt-template.md 生成逻辑 (priority: 2, depends_on: [T2-1, T2-2, T2-3])
  - **artifacts_expected**: `scripts/generate_prompts.py`, `templates/prompt-template.md.j2`
  - **status**: ✅ completed
  - **说明**: 组合前三层，生成可执行的 LLM 提示词模板

### Phase 3 - 测试与验证

- [x] T3-1: 准备测试用例 HTML (priority: 3, depends_on: [])
  - **artifacts_expected**: `examples/test-input.html`, `examples/expected-output/`
  - **status**: ✅ completed
  - **说明**: 准备一个典型的 SaaS 页面 HTML 作为测试输入

- [x] T3-2: 端到端测试 (priority: 3, depends_on: [T2-1, T2-2, T2-3, T2-4, T3-1])
  - **artifacts_expected**: `examples/output/`, `examples/test-report.md`
  - **status**: ✅ completed
  - **说明**: 运行完整流程，验证所有输出文件正确生成

- [x] T3-3: 多格式验证 (priority: 3, depends_on: [T3-2])
  - **artifacts_expected**: `examples/html-output/`, `examples/react-output/`
  - **status**: ✅ completed
  - **说明**: 测试 HTML+CSS 和 React 两种输出格式

### Phase 4 - 文档与发布

- [x] T4-1: 编写 README.md (priority: 4, depends_on: [T3-3])
  - **artifacts_expected**: `README.md`
  - **status**: ✅ completed
  - **说明**: 使用说明、示例、工作流

- [x] T4-2: 编写快速开始指南 (priority: 4, depends_on: [T4-1])
  - **artifacts_expected**: `QUICKSTART.md`
  - **status**: ✅ completed
  - **说明**: 3 步快速开始指南

## 配置

- max_parallel: 3
- retry_policy: { max_attempts: 3, backoff: [5s, 25s, 125s] }

## 文件结构

```
html-design-system-generator/
├── SKILL.md                      # Skill 入口
├── README.md                     # 使用说明
├── QUICKSTART.md                 # 快速开始
├── references/
│   ├── architecture.md           # 4-layer 架构规范
│   └── components-schema.md      # components.yaml 格式规范
├── scripts/
│   ├── generate_tokens.py        # 生成 tokens.md
│   ├── generate_components.py     # 生成 components.yaml
│   ├── generate_layouts.py       # 生成 layouts.yaml
│   ├── generate_prompts.py       # 生成 prompt-template.md
│   └── generate_all.py           # 一键生成全部
├── templates/
│   ├── tokens.md.j2              # tokens.md 模板
│   ├── components.yaml.j2        # components.yaml 模板
│   ├── layouts.yaml.j2           # layouts.yaml 模板
│   └── prompt-template.md.j2     # prompt-template.md 模板
├── examples/
│   ├── test-input.html           # 测试输入
│   ├── output/                   # 输出示例
│   │   ├── tokens.md
│   │   ├── components.yaml
│   │   ├── layouts.yaml
│   │   └── prompt-template.md
│   ├── html-output/              # HTML+CSS 输出示例
│   └── react-output/             # React 输出示例
└── .dispatcher/
    ├── SUMMARY/                   # 子 agent 摘要
    └── logs/                     # 执行日志
```

## 关键设计决策

（将在 findings.md 中记录）

---

*Created: 2026-04-24*
*Status: Planning*
