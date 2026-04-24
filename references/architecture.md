# 4-Layer 架构设计规范

## 概述

这个架构要解决的不是“如何把现有 HTML 原样复刻出来”，而是“如何把现有 HTML 提炼成任何 LLM 都能理解并继续扩展的设计系统规范”。

核心问题有两个：

- 现有 extractor 只提取 CSS，不生成 LLM 可读的规范。
- 需要一个能让任何 LLM 理解并生成风格一致页面的设计系统。

因此，`html-design-system-generator` 采用 4-layer 架构，把原始 HTML 中混杂的视觉信息、组件模式、页面结构和提示上下文拆成四种职责明确的输出。这样做的目标不是替代代码生成器，而是建立一套稳定的中间规范层。

这套中间层必须同时满足四个条件：

- 对人类可读，便于设计师、PM、工程师审阅。
- 对 LLM 可读，便于模型直接消费并生成新页面。
- 对实现无关，不绑定 React、Vue 或纯 HTML。
- 对质量可检验，每层都能单独做 QA。

## 为什么采用 4 层

如果把所有信息压成一个大 prompt，会出现三个问题：

- 信息耦合过高，颜色、组件、布局、输出要求混在一起，难以维护。
- 任何局部错误都会污染整体输出，例如 token 命名错误会直接影响组件和页面生成。
- 无法单独校验和单独复用，例如只想复用按钮 API 或只想复用列表页布局时没有清晰边界。

4-layer 的拆分方式对应了设计系统的自然抽象层级：

1. `Design Tokens` 解决“视觉语言是什么”。
2. `Component API` 解决“有哪些 UI 单元可用”。
3. `Layout Rules` 解决“这些单元如何组成页面”。
4. `Prompt Template` 解决“如何把前三层压缩成 LLM 可执行指令”。

这种设计有两个直接收益：

- 可以按层渐进生成和校验，例如先确认 token，再确认组件，再确认布局。
- 可以按层复用和替换，例如保留 token 和组件，只更换 prompt 模板来适配不同模型。

## 设计原则

1. **分离关注点** - 每个 layer 独立，有明确的职责。
2. **格式无关** - 不绑定特定框架，HTML/React 都支持。
3. **可组合** - 4 层可以单独使用，也可以组合使用。
4. **可验证** - 每层输出都包含 QA 检查项。

补充约束：

- **语义优先**：优先输出“为什么存在”的语义，而不是“当前怎么写”的实现细节。
- **兼容旧流程**：允许同时输出 `tokens.css` 等兼容文件，但兼容文件不是主规范。
- **向下游友好**：字段命名和格式要适合被脚本、模板和 LLM 共同消费。

## Layer 1: Design Tokens

### 目的

定义设计系统的基础变量：颜色、字体、间距、圆角、阴影。

这一层的职责是把 HTML 里的具体样式值，提升为可复用、可解释、可迁移的视觉语言。它回答的是：

- 哪些颜色是品牌色、强调色、状态色？
- 哪些字体、字号、字重构成排版层级？
- 哪些间距、圆角、阴影决定了界面节奏？

如果没有这一层，后续组件和页面生成只能继续复制硬编码值，无法形成统一风格。

### 与 CSS 变量的关系

- `tokens.md` 是人类可读的设计 Token 说明。
- `tokens.css` 是机器可读的 CSS 变量（兼容性）。
- 两者对应，但用途不同。

更具体地说：

- `tokens.md` 用于解释 token 的语义、用途和推荐场景。
- `tokens.css` 用于兼容已有前端流程，方便直接在 HTML/CSS 中引用。
- `tokens.md` 是主文档，`tokens.css` 是派生物，不应反过来让 CSS 变量决定语义。

### 格式规范

```yaml
tokens:
  colors:
    primary:
      value: "#2563eb"
      usage: "主按钮、链接、强调元素"
    success:
      value: "#10b981"
      usage: "成功提示、正向指标"
    danger:
      value: "#dc2626"
      usage: "危险操作、错误提示"
  fonts:
    primary:
      value: "Inter, -apple-system, sans-serif"
      usage: "正文、标题"
    mono:
      value: "JetBrains Mono, monospace"
      usage: "代码、数据"
  spacing:
    base: "8px"
    scale: [4, 8, 12, 16, 24, 32, 48, 64]
  radii:
    sm: "4px"
    md: "8px"
    lg: "12px"
  shadows:
    sm: "0 1px 2px rgba(0,0,0,0.05)"
    md: "0 4px 6px rgba(0,0,0,0.1)"
    lg: "0 10px 15px rgba(0,0,0,0.1)"
```

字段约束：

- `value` 保留原始或规范化后的值，便于映射到 CSS、Tailwind token 或 design token 平台。
- `usage` 必须是人类可读说明，告诉 LLM 和审阅者“什么时候该用这个 token”。
- `spacing.scale` 应尽量保留节奏关系，而不是只罗列散点值。
- token 名称优先使用语义名，例如 `primary`、`danger`、`surface`，避免 `blue-500` 这类仅描述颜色外观的名字成为唯一主名。

### 生成逻辑

1. 从 HTML 的 `:root { }` 块提取 CSS 变量。
2. 识别硬编码的颜色值（`#333`、`rgb(0,0,0)` 等）。
3. 归类到对应的 token 类型。
4. 生成人类可读的使用说明。

推荐补充逻辑：

5. 对近似值做归并，例如 `#2563eb` 和 `rgb(37,99,235)` 视为同一 token。
6. 对高频值优先命名，对低频值标记为候选或长尾 token。
7. 保留来源线索，便于后续追溯某个 token 是从按钮、卡片还是表单中提取出来的。

### QA 检查项

- 是否仍存在大量高频硬编码颜色未被收敛为 token。
- 是否至少覆盖主色、文本色、背景色、边框色、状态色。
- 是否能从 `tokens.md` 反推出 `tokens.css`，且语义不丢失。
- 是否存在明显重复 token，例如 `primary-blue` 和 `brand-primary` 实际值完全相同。

## Layer 2: Component API

### 目的

定义组件的标准化接口，让 LLM 知道有哪些组件可用、如何使用。

这一层不是为了直接输出 React 组件源码，而是为了输出“组件契约”。它回答的是：

- 这个设计系统里有哪些稳定组件？
- 每个组件有哪些变体和状态？
- 页面生成时应该如何正确调用这些组件？

### 核心设计

- **格式无关** - 不写 React/HTML 代码，只写规范。
- **变体驱动** - 每个组件有明确的变体列表。
- **示例辅助** - 提供使用示例，但不绑定框架。

补充说明：

- 组件 API 的核心不是 DOM 结构复制，而是把重复模式抽象成稳定单元。
- 组件的 `props` 代表输入接口，不代表必须映射到某个具体前端框架。
- 示例存在的价值是降低 LLM 歧义，而不是定义唯一实现方式。

### 格式规范

```yaml
components:
  Button:
    name: 按钮
    description: "用于触发操作的交互元素"
    variants:
      - name: primary
        description: "主要操作，如提交、保存"
        visual: "蓝色背景，白色文字"
      - name: secondary
        description: "次要操作，如取消、返回"
        visual: "透明背景，蓝色边框"
      - name: ghost
        description: "辅助操作，如查看详情"
        visual: "透明背景，无边框"
      - name: danger
        description: "危险操作，如删除"
        visual: "红色背景，白色文字"
    props:
      - name: variant
        type: string
        default: primary
      - name: size
        type: enum[sm, md, lg]
        default: md
      - name: disabled
        type: boolean
        default: false
      - name: loading
        type: boolean
        default: false
    examples:
      - "<Button variant='primary'>提交</Button>"
      - "<Button variant='danger' loading>删除中...</Button>"
  Input:
    name: 输入框
    description: "用于文本输入的交互元素"
    variants:
      - name: text
        description: "单行文本输入"
      - name: password
        description: "密码输入（隐藏内容）"
      - name: email
        description: "邮箱输入（带验证）"
```

字段约束：

- `name` 用中文表达业务语义，提升跨角色可读性。
- `description` 用一句话定义组件职责，避免泛泛描述。
- `variants` 必须表达视觉或行为上的稳定差异，不要把一次性文案差异误当成变体。
- `props` 必须是稳定接口，不要把某个 HTML 节点层级或 CSS class 暴露成 prop。
- `examples` 用来提示调用方式，可使用伪 JSX，也可使用接近 HTML 的中性格式。

### 生成逻辑

1. 识别 HTML 中重复出现的结构模式，例如“图标 + 文案 + 按钮”或“标题 + 描述 + 操作区”。
2. 根据语义角色命名组件，而不是直接沿用类名。
3. 从视觉差异和交互差异中抽取变体。
4. 从可变输入中抽取 `props`、状态和约束。
5. 生成最小示例，降低后续 LLM 的实现歧义。

推荐补充逻辑：

6. 对无法稳定命名的结构标记为 `Section`、`Panel`、`Toolbar` 这类中性组件，而不是强行过度语义化。
7. 如果同类组件同时存在多个外观但职责相同，优先收敛到变体，而不是拆成多个重复组件。
8. 如果某个模式只出现一次但承担关键页面骨架角色，也可保留为页面级组件，例如 `PageHeader`。

### QA 检查项

- 组件是否覆盖页面中的主要交互和信息单元。
- 同一组件的不同外观是否被正确归为 `variants`，而不是错误拆分。
- `props` 是否足够抽象，能同时映射到 HTML 和 React。
- 示例是否能帮助 LLM 正确调用组件，而不是引入实现细节锁定。

## Layer 3: Layout Rules

### 目的

定义常见页面类型的标准结构，让 LLM 知道如何组合组件。

这一层解决的不是“页面长什么样”，而是“页面应该如何组织”。它回答的是：

- 这是列表页、详情页还是表单页？
- 这些页面通常由哪些区域组成？
- 哪些组件可以放在一起，哪些位置是必需的？

### 核心设计

- **页面类型抽象** - 不绑定具体页面内容。
- **组件组合规则** - 定义哪些组件可以放一起。
- **响应式提示** - 包含简单的响应式建议。

补充说明：

- 布局规则比组件更高一层，关注的是页面任务流和区域关系。
- 布局不应写死具体业务文案，否则复用价值会迅速下降。
- 响应式建议不用过度实现细节化，但要明确桌面端和移动端的大方向。

### 格式规范

```yaml
layouts:
  ListPage:
    name: 列表页面
    description: "展示多条数据的页面"
    structure:
      - component: PageHeader
        description: "页面标题、操作按钮"
        required: true
      - component: FilterBar
        description: "筛选条件"
        required: false
      - component: DataTable | DataGrid
        description: "数据列表"
        required: true
      - component: Pagination
        description: "分页控件"
        required: false
    tokens: inherit
  DetailPage:
    name: 详情页面
    description: "展示单条数据的详细信息"
    structure:
      - component: PageHeader
        description: "页面标题、返回按钮"
        required: true
      - component: Content
        description: "主内容区"
        required: true
      - component: Sidebar
        description: "侧边信息"
        required: false
    tokens: inherit
  FormPage:
    name: 表单页面
    description: "用户输入数据的页面"
    structure:
      - component: PageHeader
        description: "页面标题"
        required: true
      - component: FormBody
        description: "表单内容"
        required: true
      - component: FormFooter
        description: "提交/取消按钮"
        required: true
    tokens: inherit
```

字段约束：

- `structure` 是页面骨架，顺序有意义，应体现信息流。
- `required` 用来区分页面最低可成立结构与可选增强结构。
- `tokens: inherit` 表示默认继承 Layer 1 的视觉规则，不在布局层重复声明颜色和字体。
- `component` 应引用 Layer 2 中已有组件名，避免布局层重新发明组件。

### 生成逻辑

1. 从 DOM 信息架构识别页面主任务，例如浏览列表、编辑表单、查看详情。
2. 将页面分解为稳定区域，例如 Header、Body、Sidebar、Footer。
3. 用组件 API 中的组件填充结构槽位。
4. 补充响应式建议，例如桌面双栏在移动端折叠为单栏。
5. 输出布局约束，说明哪些组件可选、哪些必须存在。

推荐补充逻辑：

6. 如果页面同时具备多种特征，优先按主任务定义页面类型，次要模式可写进 `description` 或扩展结构中。
7. 如果页面无法明确归类，允许输出 `GenericPage`，但应说明其最小骨架。
8. 对常见区域关系给出文本规则，例如“危险操作放在页尾或独立区域，避免与主提交按钮并列”。

### QA 检查项

- 页面类型是否符合页面主任务，而不是只看视觉排版。
- 布局结构是否能覆盖页面主要区域，不遗漏关键操作区。
- 布局中引用的组件是否都来自 `components.yaml`。
- 响应式建议是否足够明确，能指导 LLM 做合理降级。

## Layer 4: Prompt Template

### 目的

生成可执行的 LLM 提示词，让用户直接复制使用。

前三层定义的是规范，这一层定义的是“如何把规范交给模型”。它回答的是：

- 给模型哪些上下文最关键？
- 怎样约束模型输出格式和实现范围？
- 怎样明确告诉模型必须继承哪些设计规则？

### 核心设计

- **完整指令** - 包含所有必要的上下文。
- **格式要求** - 明确输出格式要求。
- **示例辅助** - 提供参考示例。

补充说明：

- Prompt Template 不是随意拼接的说明文字，而是设计系统的执行协议。
- 它必须让不同模型在能力差异下仍有较高概率生成风格一致的结果。
- 它必须尽量减少“自由发挥空间”，尤其在 token、组件命名和页面结构上。

### 格式规范

```yaml
prompt_template:
  header: |
    请根据以下设计规范生成页面。
    
  design_tokens: |
    ### Design Tokens
    - 主色：{primary_color}
    - 强调色：{accent_color}
    - 危险色：{danger_color}
    - 主字体：{primary_font}
    - 基础间距：{base_spacing}
    - 圆角：{radius}

  available_components: |
    ### 可用组件
    {components_list}

  layout_rules: |
    ### 页面类型
    {layouts_list}

  output_format: |
    ### 输出要求
    - 语言：{language}
    - 格式：{format}
    - 使用 CSS 变量继承 design tokens

  footer: |
    ### 注意事项
    - 所有颜色必须使用 design tokens 中的变量
    - 组件必须使用 components.yaml 中的定义
    - 布局必须遵循 layouts.yaml 中的规则
```

字段约束：

- `header` 用于建立任务上下文，告诉模型它要做的是“生成符合规范的新页面”。
- `design_tokens` 应只保留关键 token 摘要，避免把整份 token 文档原封不动塞进 prompt。
- `available_components` 和 `layout_rules` 要输出可复制的摘要，而不是过长原文。
- `output_format` 必须说明目标技术形式，例如 `HTML+CSS` 或 `React`。
- `footer` 负责给出硬约束和 QA 指令，避免模型忽略规范。

### 生成逻辑

1. 汇总 Layer 1 的关键 token。
2. 汇总 Layer 2 的可用组件与核心变体。
3. 汇总 Layer 3 的页面类型和结构规则。
4. 根据目标输出格式注入额外约束。
5. 生成可直接复制到 LLM 的完整提示模板。

推荐补充逻辑：

6. 区分“必须遵守”和“可参考”两类提示，降低模型误读。
7. 控制 prompt 长度，优先保留高价值约束，避免上下文噪声。
8. 在结尾追加自检要求，例如“输出前确认没有引入未定义组件”。

### QA 检查项

- Prompt 是否能在不提供原始 HTML 的情况下独立工作。
- Prompt 是否明确要求复用 token、组件和布局规则。
- Prompt 是否区分输出格式，避免 HTML 和 React 指令混淆。
- Prompt 是否包含可执行的自检要求，而不是只有风格描述。

## 4 层之间的关系

```text
Input HTML
    ↓
┌─────────────────────────────────────┐
│  Layer 1: Design Tokens             │
│  tokens.md + tokens.css             │
│  ↓                                  │
│  Layer 2: Component API             │
│  components.yaml                    │
│  ↓                                  │
│  Layer 3: Layout Rules              │
│  layouts.yaml                       │
│  ↓                                  │
│  Layer 4: Prompt Template           │
│  prompt-template.md                 │
└─────────────────────────────────────┘
    ↓
Output: 完整的设计规范包
```

层间依赖规则：

- Layer 2 可以引用 Layer 1 的 token 语义，但不应重复定义原始样式值。
- Layer 3 必须引用 Layer 2 的组件名，不应跳过组件层直接写 HTML 结构。
- Layer 4 只能消费前三层的摘要，不应重新发明一套独立术语。
- 任一层发现上游信息不足时，应回溯修正上游，而不是在本层硬补实现细节。

## 与现有 extractor 的对比

| 维度 | html-design-system-extractor | html-design-system-generator |
|------|-----------------------------|------------------------------|
| 输入 | 任意 HTML | 任意 HTML |
| 输出 | CSS 类名、React 组件 | LLM 可读的规范文档 |
| 用途 | 开发者使用 | 设计师、PM、LLM 使用 |
| 格式 | 代码 | YAML/Markdown |
| 可验证性 | 低 | 高 |
| 跨模型兼容 | 低 | 高 |

本质区别：

- extractor 关注“把已有页面拆成代码资产”，generator 关注“把已有页面提炼成设计规范资产”。
- extractor 更像代码迁移或重构工具，generator 更像设计系统抽象器。
- extractor 的输出通常依赖原始实现上下文，generator 的输出目标是脱离原始实现后仍可被任何 LLM 消费。

因此，两者不是简单替代关系，而是服务不同下游：

- 当目标是继续开发当前代码库时，extractor 更直接。
- 当目标是让不同模型、不同角色、不同技术栈都能复用设计语言时，generator 更合适。

## 输出包建议

推荐把 4-layer 结果组织为如下规范包：

```text
output/
├── tokens.md
├── tokens.css
├── components.yaml
├── layouts.yaml
└── prompt-template.md
```

说明：

- `tokens.md` 是设计语言主文档。
- `tokens.css` 是兼容层，不是主规范。
- `components.yaml` 和 `layouts.yaml` 共同定义“能生成什么页面”。
- `prompt-template.md` 负责把前述规范转成 LLM 可执行入口。

## 实施建议

为了让这套架构真正落地，生成器实现应遵循以下顺序：

1. 先做值归并，再做语义命名，避免 token 命名建立在噪声数据上。
2. 先做组件聚类，再做 prop/variant 推断，避免把偶发差异当成 API。
3. 先识别页面主任务，再做布局抽象，避免把视觉排版误当页面类型。
4. 最后再拼 prompt，避免在 prompt 层修复上游结构问题。

这也是为什么 4-layer 既是输出结构，也是生成顺序。

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0 | 2026-04-24 | 初始版本 |

---

*4-Layer Architecture v1.0 | 2026-04-24*
