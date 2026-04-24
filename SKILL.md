---
name: html-design-system-generator
description: 当需要从 HTML 生成设计系统规范包时触发。输入丑但功能完整的 HTML，输出 Design Token + Component API + Layout Rules + Prompt Templates，让任何 LLM 都能生成风格一致的新页面。
---

# HTML Design System Generator

## Overview

这个 skill 用于把丑但功能完整的 HTML 提炼成一套可复用、可扩展、可提示给任意 LLM 的设计系统规范包。目标不是直接美化原页面，而是沉淀出稳定的设计语言，让后续新页面生成保持一致风格与结构约束。

## When to Use

**触发短语**：
- `帮我生成设计系统规范`
- `从 HTML 提取设计规范`
- `生成组件 API 文档`
- `创建设计系统`

**输入**：
- 本地 HTML 文件路径
- HTML URL
- 直接粘贴 HTML 内容

**输出**：
- `tokens.md`（设计变量说明）
- `components.yaml`（组件 API 规范）
- `layouts.yaml`（页面布局规则）
- `prompt-template.md`（LLM 生成提示词）

## Workflow

```text
+-------------------+
| 1. 获取 HTML      |
| file / url / raw  |
+---------+---------+
          |
          v
+-------------------+
| 2. 解析 HTML/CSS  |
| DOM + styles      |
+---------+---------+
          |
          v
+-------------------+      +------------------------+
| 3. 提取设计变量   | ---> | tokens.md             |
| color/type/space  |      | Design Tokens         |
+---------+---------+      +------------------------+
          |
          v
+-------------------+      +------------------------+
| 4. 识别组件       | ---> | components.yaml       |
| patterns + states |      | Component API         |
+---------+---------+      +------------------------+
          |
          v
+-------------------+      +------------------------+
| 5. 识别页面类型   | ---> | layouts.yaml          |
| page + composition|      | Layout Rules          |
+---------+---------+      +------------------------+
          |
          v
+-------------------+      +------------------------+
| 6. 生成提示模板   | ---> | prompt-template.md    |
| LLM generation    |      | Prompt Template       |
+---------+---------+      +------------------------+
          |
          v
+-------------------+
| 7. 输出完整规范包 |
| ready for reuse   |
+-------------------+
```

1. 获取 HTML：接收本地文件、URL 或直接粘贴的 HTML 内容。
2. 解析 HTML 和 CSS：读取 DOM 结构、类名、内联样式、样式表与语义层级。
3. 提取设计变量：将颜色、字体、间距、圆角、阴影等硬编码样式抽象为 `tokens.md`。
4. 识别组件：将重复 UI 模式归纳为按钮、卡片、表单项、导航等组件，输出 `components.yaml`。
5. 识别页面类型：从信息架构和组件组合中推断页面模式，输出 `layouts.yaml`。
6. 生成提示词模板：把前三层规范压缩成 LLM 可直接消费的生成说明，输出 `prompt-template.md`。
7. 输出完整规范包：必要时同时保留兼容旧流程的 `tokens.css`、`ui.css` 与 `report.md`。

## 4-Layer Architecture

### Layer 1: Design Tokens (`tokens.md`)

- 设计变量是整套规范的基础层，决定颜色、排版、间距和视觉节奏的统一性。
- 包含内容：颜色、字体、字号、字重、行高、间距、圆角、边框、阴影、层级与常用尺寸。
- 抽取原则：优先从现有样式中归并重复值，再补充语义化命名，避免保留零散硬编码。
- 使用方式：后续页面生成、组件实现和视觉校对都必须优先引用 token，而不是重新发明样式值。
- 推荐输出方式：每个 token 同时包含名称、语义说明、原始值、推荐场景与格式兼容说明。

### Layer 2: Component API (`components.yaml`)

- 组件 API 是规范的中间层，负责把页面中的视觉片段转成稳定、可组合的界面单元。
- 核心要求是格式无关设计，既能映射到 HTML 结构，也能映射到 React 组件与 `props`。
- 包含内容：组件名、用途、结构槽位、变体、属性、状态、约束、示例输入与示例输出。
- 抽取原则：优先识别重复模式和语义角色，而不是机械依赖某个类名或某个 DOM 层级。
- 输出结果应能回答三个问题：这个组件叫什么、有哪些变体、调用它时必须提供什么参数。

### Layer 3: Layout Rules (`layouts.yaml`)

- 页面布局规则是规范的编排层，定义页面级结构应该如何组织组件与信息密度。
- 包含内容：页面类型、区域划分、组件组合、栅格或流式布局规则、主次信息层级、响应式约束。
- 支持类型：`ListPage`、`DetailPage`、`FormPage`、`DashboardPage`、`SettingsPage`、`EmptyStatePage` 等。
- 抽取原则：关注页面任务目标和结构模式，例如“列表 + 筛选 + 分页”或“详情头图 + 属性区 + 操作区”。
- 使用方式：当 LLM 需要生成新页面时，先选页面类型，再按布局规则组装组件，而不是直接自由拼接。

### Layer 4: Prompt Template (`prompt-template.md`)

- 提示词模板是规范的消费层，负责把前 3 层压缩成 LLM 可以稳定执行的生成协议。
- 包含内容：设计规范摘要、组件调用规则、布局选择规则、输出格式要求、质量约束与 QA 清单。
- 生成模板时应明确告诉模型哪些 token 必须复用、哪些组件名必须保留、页面结构如何落盘。
- 模板应同时覆盖 HTML+CSS 与 React 两种目标格式，避免提示词只对单一实现方式有效。
- 最终目标是让任意 LLM 在不接触原始 HTML 的情况下，也能生成风格一致的新页面。

## 支持的输出格式

| 格式 | 说明 |
|------|------|
| HTML+CSS | 纯 HTML，内联 CSS 变量 |
| React | React 组件 + props |

## 使用示例

### 示例 1：基本用法

```bash
# Command line
python3 scripts/generate_all.py /path/to/input.html /path/to/output/

# Claude Code
帮我从这个 HTML 生成设计系统规范：~/Desktop/page.html
```

### 示例 2：指定输出格式

```bash
# Generate React output
python3 scripts/generate_all.py --format react /path/to/input.html /path/to/output/
```

### 示例 3：生成部分规范

```bash
# Generate only tokens.md and components.yaml
python3 scripts/generate_all.py --layers tokens,components /path/to/input.html
```

## 输出文件结构

```text
output/
├── tokens.md              # 设计变量说明
├── components.yaml        # 组件 API 规范
├── layouts.yaml           # 页面布局规则
├── prompt-template.md     # LLM 生成提示词
├── tokens.css             # CSS 变量（兼容旧版）
├── ui.css                 # 组件样式（兼容旧版）
└── report.md              # 处理报告
```

## 与 html-design-system-extractor 的区别

| Skill | 功能 | 输出 |
|-------|------|------|
| html-design-system-extractor | 提取现有设计系统 | CSS 类名、React 组件 |
| html-design-system-generator | 生成 LLM 可读规范 | tokens.md、components.yaml 等 |

## 最佳实践

1. **标准化命名**：使用语义化、跨框架的命名，不把组件名和 token 名绑定到具体类名或文件名。
2. **格式无关**：规范本身只描述设计意图与 API，不把实现细节写死在某一种前端技术栈里。
3. **分层输出**：支持按 layer 单独生成，便于先校准 token，再补充组件与布局规则。
4. **可验证**：每份输出都应包含可检查项，确保后续 LLM 生成结果能被人工或脚本审阅。

## 质量检查清单

生成规范后，验证：
- [ ] `tokens.md` 包含所有颜色、字体、间距变量
- [ ] `components.yaml` 覆盖所有识别的组件
- [ ] `layouts.yaml` 包含常见页面类型
- [ ] `prompt-template.md` 包含完整的生成指令

---

*HTML Design System Generator v1.0 | 2026-04-24*
