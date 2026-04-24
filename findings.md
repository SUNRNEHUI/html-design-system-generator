# 决策记录

## 关键决策

### 2026-04-24 - 项目启动

#### 1. 项目名称
- **决策**: `html-design-system-generator`
- **原因**: 强调"生成"能力，区别于 `html-design-system-extractor`（提取）
- **影响**: 用户能清楚区分两个 skill 的用途

#### 2. 输出格式选择
- **决策**: 同时支持 HTML+CSS 和 React
- **原因**: 用户选择 C，表示两种格式都需要
- **实现**: components.yaml 使用格式无关的 schema，具体实现由模板控制

#### 3. 4-layer 架构
- **Layer 1**: tokens.md - 设计变量说明
- **Layer 2**: components.yaml - 组件 API 规范
- **Layer 3**: layouts.yaml - 页面布局规则
- **Layer 4**: prompt-template.md - LLM 生成提示词
- **原因**: 分离关注点，每个 layer 可独立演进

#### 4. 使用 Jinja2 模板
- **决策**: 使用 Jinja2 模板生成所有输出文件
- **原因**: 模板可复用，支持多格式（HTML/React），易于维护
- **替代方案**: 直接字符串拼接（不可维护）

---

## 架构决策

### components.yaml 设计原则

```yaml
# 格式无关设计
Button:
  name: 按钮
  variants: [primary, secondary, ghost, danger]
  # 不写 React/HTML 代码，只写规范
  # 让 LLM 自己决定怎么实现
```

**为什么这样设计？**
- 不同 LLM（Claude/GPT/Gemini）有不同的实现风格
- 给规范不给代码 = 每个 LLM 都能用自己的方式实现
- 只要结果符合规范 = 风格一致

### layouts.yaml 设计原则

```yaml
ListPage:
  structure:
    - Header: 标题 + 操作按钮
    - FilterBar: 筛选条件
    - DataTable: 数据列表
    - Pagination: 分页
```

**为什么这样设计？**
- 抽象到组件级别，不绑定具体实现
- LLM 可以用任何方式实现，只要包含这些组件

---

---

## 2026-04-24 - Phase 2 & 3 实现经验

### 5. 实现语言选择
- **决策**: 使用 Python 3 编写生成脚本
- **原因**: 简单易用，正则表达式处理 HTML/CSS 友好
- **依赖**: 仅使用标准库，无需安装额外包

### 6. 测试验证
- **测试用例**: examples/input/index.html (SaaS 用户管理页面)
- **验证结果**:
  - Components: 6 个 (Avatar, Badge, Button, Card, Input, Table)
  - Tokens: 11 colors, 5 spacing, 6 typography
  - Page Type: ListPage
- **结论**: 脚本能够正确识别常见组件和设计变量

### 7. 文件输出格式
- **tokens.md**: Markdown 格式，便于人类阅读
- **components.yaml**: YAML 格式，便于 LLM 解析
- **layouts.yaml**: YAML 格式，便于 LLM 解析
- **prompt-template.md**: Markdown 格式，LLM 对话友好

---

*Last updated: 2026-04-24*
