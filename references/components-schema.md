# Components Schema - 组件 API 规范

> 定义格式无关的组件规范，让任何 LLM 都能生成风格一致的组件实现

## 1. 设计原则

### 1.1 格式无关 (Format-Agnostic)

```yaml
# ❌ 错误：写死实现
Button:
  html: |
    <button class="btn btn-primary">Click</button>
  react: |
    <button className="btn btn-primary">Click</button>

# ✅ 正确：只写规范
Button:
  name: 按钮
  variants: [primary, secondary, ghost, danger]
```

**为什么？**
- 不同 LLM（Claude/GPT/Gemini）有不同的实现风格
- 给规范不给代码 = 每个 LLM 都能用自己的方式实现
- 只要结果符合规范 = 风格一致

### 1.2 结构分层

```
components.yaml
├── global: 全局配置 (spacing, typography, colors)
├── component-type-1:
│   ├── component-a: 组件规范
│   └── component-b: 组件规范
└── component-type-2:
    └── ...
```

---

## 2. Global 配置

```yaml
_global:
  spacing-unit: 4px          # 基础间距单位
  border-radius: 4px         # 默认圆角
  transition-duration: 150ms # 过渡动画时长
  
  colors:
    primary: var(--color-primary)
    secondary: var(--color-secondary)
    danger: var(--color-danger)
    background: var(--color-bg)
    text: var(--color-text)
    border: var(--color-border)
  
  typography:
    font-family: system-ui, -apple-system, sans-serif
    font-size-sm: 12px
    font-size-base: 14px
    font-size-lg: 16px
    font-size-xl: 20px
    line-height-tight: 1.2
    line-height-normal: 1.5
```

---

## 3. 组件规范模板

### 3.1 基础模板

```yaml
ComponentName:
  # 元信息
  name: 显示名称
  description: 组件用途说明
  category: form | display | navigation | feedback | layout
  
  # 变体 (variants)
  variants:
    - variant-name:
        description: 变体说明
        default: true  # 是否为默认变体
  
  # 状态 (states)
  states:
    - default
    - hover
    - active
    - focus
    - disabled
    - loading
    - error
  
  # 属性 (properties)
  properties:
    prop-name:
      type: string | number | boolean | enum | node
      required: true | false
      default: default-value
      description: 属性说明
      options: [option1, option2]  # 如果是 enum 类型
  
  # 子元素 (children)
  children:
    - name: slot-name
      description: 插槽说明
      required: false
      multiple: false  # 是否允许多个
  
  # 事件 (events)
  events:
    - name: onClick
      description: 点击事件
      payload: event-object
    - name: onChange
      description: 变更事件
      payload: { value: any }
  
  # 无障碍 (accessibility)
  accessibility:
    role: ARIA role
    aria-attributes: {}
    keyboard-navigation:
      - key: Tab
        action: 聚焦组件
      - key: Enter
        action: 触发操作
  
  # 样式约束 (style constraints)
  styles:
    sizing: [sm, md, lg] | [xs, s, m, l, xl, 2xl]
    colors: [primary, secondary, ghost, danger] | custom-list
    icons: [left, right, only, none]
```

### 3.2 完整示例

```yaml
Button:
  name: 按钮
  description: 用于触发操作的交互元素
  category: form
  
  variants:
    - primary:
        description: 主要操作按钮
        default: true
    - secondary:
        description: 次要操作按钮
    - ghost:
        description: 幽灵按钮（透明背景）
    - danger:
        description: 危险操作按钮
  
  states:
    - default
    - hover
    - active
    - focus
    - disabled
    - loading
  
  properties:
    label:
      type: string
      required: true
      description: 按钮文本
    icon:
      type: enum
      required: false
      default: none
      options: [left, right, only, none]
      description: 图标位置
    size:
      type: enum
      required: false
      default: md
      options: [sm, md, lg]
      description: 按钮尺寸
    block:
      type: boolean
      required: false
      default: false
      description: 是否独占一行
  
  events:
    - name: onClick
      description: 点击事件
      payload: MouseEvent
    - name: onSubmit
      description: 表单提交事件
      payload: FormEvent
  
  accessibility:
    role: button
    aria-disabled: 自动从 disabled 状态生成
    aria-busy: 自动从 loading 状态生成
    keyboard-navigation:
      - key: Enter
        action: 触发点击
      - key: Space
        action: 触发点击
  
  styles:
    sizing: [sm, md, lg]
    colors: [primary, secondary, ghost, danger]
```

---

## 4. 常用组件清单

### 4.1 Form 组件

```yaml
# Input 输入框
Input:
  name: 输入框
  category: form
  variants:
    - text:
        default: true
    - password
    - number
    - email
    - search
  states: [default, focus, error, disabled, readonly]
  properties:
    placeholder: { type: string }
    value: { type: string }
    type: { type: enum, options: [text, password, ...] }
    size: { type: enum, options: [sm, md, lg] }
    prefix: { type: node }
    suffix: { type: node }

# Textarea 多行文本
Textarea:
  name: 多行文本框
  category: form
  states: [default, focus, error, disabled]
  properties:
    rows: { type: number, default: 3 }
    resize: { type: enum, options: [none, vertical, both] }

# Select 选择器
Select:
  name: 选择器
  category: form
  states: [default, open, disabled]
  properties:
    options: { type: array, required: true }
    placeholder: { type: string }
    searchable: { type: boolean, default: false }
    multiple: { type: boolean, default: false }

# Checkbox 复选框
Checkbox:
  name: 复选框
  category: form
  states: [unchecked, checked, indeterminate, disabled]
  properties:
    checked: { type: boolean }
    label: { type: string }
    indeterminate: { type: boolean }

# Radio 单选框
Radio:
  name: 单选框
  category: form
  states: [unselected, selected, disabled]
  properties:
    checked: { type: boolean }
    label: { type: string }
    name: { type: string }  # 用于分组

# Switch 开关
Switch:
  name: 开关
  category: form
  states: [off, on, disabled]
  properties:
    checked: { type: boolean }
    size: { type: enum, options: [sm, md, lg] }
```

### 4.2 Display 组件

```yaml
# Badge 徽章
Badge:
  name: 徽章
  category: display
  variants:
    - solid
    - outline
    - dot
  properties:
    content: { type: string }
    color: { type: enum, options: [primary, success, warning, danger, gray] }
    size: { type: enum, options: [sm, md, lg] }

# Tag 标签
Tag:
  name: 标签
  category: display
  properties:
    label: { type: string, required: true }
    closable: { type: boolean, default: false }
    color: { type: enum, options: [primary, success, warning, danger, gray] }

# Avatar 头像
Avatar:
  name: 头像
  category: display
  properties:
    src: { type: string }
    name: { type: string }
    size: { type: enum, options: [xs, sm, md, lg, xl] }
    shape: { type: enum, options: [circle, square, rounded] }

# Card 卡片
Card:
  name: 卡片
  category: display
  children:
    - name: header
      description: 卡片头部
      required: false
    - name: body
      description: 卡片主体
      required: true
    - name: footer
      description: 卡片底部
      required: false
  properties:
    hoverable: { type: boolean, default: false }
    bordered: { type: boolean, default: true }
    padding: { type: enum, options: [none, sm, md, lg] }

# Table 表格
Table:
  name: 表格
  category: display
  properties:
    columns: { type: array, required: true }
    data: { type: array, required: true }
    bordered: { type: boolean }
    striped: { type: boolean }
    hoverable: { type: boolean }
    pagination: { type: boolean }
```

### 4.3 Navigation 组件

```yaml
# Tabs 标签页
Tabs:
  name: 标签页
  category: navigation
  properties:
    tabs: { type: array, required: true }
    active: { type: string }
    variant: { type: enum, options: [line, pill, enclosed] }
    placement: { type: enum, options: [top, bottom, left, right] }

# Menu 菜单
Menu:
  name: 菜单
  category: navigation
  properties:
    items: { type: array, required: true }
    mode: { type: enum, options: [vertical, horizontal, inline] }

# Breadcrumb 面包屑
Breadcrumb:
  name: 面包屑
  category: navigation
  properties:
    items: { type: array, required: true }
    separator: { type: string }

# Pagination 分页
Pagination:
  name: 分页
  category: navigation
  properties:
    total: { type: number }
    page: { type: number }
    pageSize: { type: number }
    pageSizes: { type: array }
```

### 4.4 Feedback 组件

```yaml
# Alert 警告提示
Alert:
  name: 警告提示
  category: feedback
  variants: [info, success, warning, error]
  properties:
    type: { type: enum, required: true }
    title: { type: string }
    message: { type: string }
    closable: { type: boolean, default: false }
    showIcon: { type: boolean, default: true }

# Modal 对话框
Modal:
  name: 对话框
  category: feedback
  properties:
    title: { type: string }
    content: { type: node }
    footer: { type: node }
    width: { type: string }
    closable: { type: boolean, default: true }
    maskClosable: { type: boolean, default: true }

# Drawer 抽屉
Drawer:
  name: 抽屉
  category: feedback
  properties:
    title: { type: string }
    content: { type: node }
    placement: { type: enum, options: [top, right, bottom, left], default: right }
    width: { type: string }

# Toast 消息提示
Toast:
  name: 消息提示
  category: feedback
  variants: [info, success, warning, error, loading]
  properties:
    type: { type: enum }
    message: { type: string }
    duration: { type: number, default: 3000 }
```

### 4.5 Layout 组件

```yaml
# Container 容器
Container:
  name: 容器
  category: layout
  properties:
    maxWidth: { type: string }
    padding: { type: string }
    centered: { type: boolean, default: false }

# Stack 堆叠布局
Stack:
  name: 堆叠布局
  category: layout
  properties:
    direction: { type: enum, options: [row, column], default: column }
    gap: { type: string }
    align: { type: enum, options: [start, center, end, stretch] }
    justify: { type: enum, options: [start, center, end, between, around] }

# Grid 网格布局
Grid:
  name: 网格布局
  category: layout
  properties:
    columns: { type: number, default: 12 }
    gap: { type: string }
    responsive: { type: object }

# Divider 分割线
Divider:
  name: 分割线
  category: layout
  properties:
    direction: { type: enum, options: [horizontal, vertical] }
    dashed: { type: boolean }
    withText: { type: boolean }
```

---

## 5. 格式映射参考

### 5.1 HTML 格式

```html
<!-- Button 示例 -->
<button class="btn btn-primary btn-md" type="button">
  <span class="btn-icon btn-icon-left">...</span>
  <span class="btn-label">按钮文本</span>
</button>

<!-- Input 示例 -->
<div class="input-wrapper input-md">
  <input 
    class="input" 
    type="text" 
    placeholder="请输入"
  />
</div>
```

### 5.2 React 格式

```tsx
// Button 示例
interface ButtonProps {
  label: string;
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  icon?: 'left' | 'right' | 'only' | 'none';
  onClick?: (e: MouseEvent) => void;
}

// Input 示例
interface InputProps {
  placeholder?: string;
  value?: string;
  type?: 'text' | 'password' | 'email' | 'number';
  size?: 'sm' | 'md' | 'lg';
  prefix?: ReactNode;
  suffix?: ReactNode;
  onChange?: (value: string) => void;
}
```

---

## 6. 验证规则

### 6.1 必填字段检查

```python
required_fields = ['name', 'category', 'states']
optional_fields = ['variants', 'properties', 'events', 'accessibility', 'styles']

def validate_component_schema(component_name, schema):
    for field in required_fields:
        if field not in schema:
            raise ValueError(f"Component '{component_name}' missing required field: {field}")
```

### 6.2 引用完整性检查

- 所有引用的组件必须在 `components.yaml` 中定义
- 循环依赖检测
- 属性类型一致性验证

---

*Last updated: 2026-04-24*
*Version: 1.0*
