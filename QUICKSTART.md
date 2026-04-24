# 快速开始指南

3 步将 PM 的 HTML 原型转换为 LLM 可用的设计规范。

## Step 1: 准备 HTML

确保 HTML 包含完整的 CSS 变量定义：

```html
<style>
  :root {
    --color-primary: #3b82f6;
    --color-bg: #f8fafc;
    --spacing-md: 16px;
    /* ... */
  }
</style>
```

## Step 2: 运行生成器

```bash
# 进入项目目录
cd html-design-system-generator

# 运行一键生成
python3 scripts/generate_all.py <your-html-file.html> output/
```

## Step 3: 使用设计规范

生成的文件在 `output/` 目录：

| 文件 | 用途 |
|------|------|
| `tokens.md` | 设计变量参考 |
| `components.yaml` | 组件 API |
| `layouts.yaml` | 页面布局 |
| `prompt-template.md` | LLM 提示词模板 |

### 让 LLM 生成新页面

复制 `prompt-template.md` 的内容到新对话，输入需求：

```
请生成一个产品详情页面，包含：
- 产品图片
- 价格和库存
- 加入购物车按钮
```

## 示例

查看 `examples/input/index.html` 了解标准输入格式。

运行测试：
```bash
python3 scripts/generate_all.py examples/input/index.html examples/output/
```

---

有问题？查看 [README.md](README.md) 获取更多帮助。
