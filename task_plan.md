# 任务计划 - html-design-system-generator v2 优化

## 目标

优化 html-design-system-generator skill，修复 review 发现的问题

## 任务列表

### Phase 1 - 核心修复（P0）✅

- [x] P1-1: 修复 generate_prompts.py 使用真实数据 (priority: P0, depends_on: [])
  - **artifacts_expected**: `scripts/generate_prompts.py`
  - **说明**: 解析 tokens.yaml/components.yaml/layouts.yaml 内容，而非硬编码

- [x] P1-2: 增强组件识别逻辑 (priority: P0, depends_on: [])
  - **artifacts_expected**: `scripts/generate_components.py`
  - **说明**: 分析 variant、size、category、props，从 HTML 提取真实数据

- [x] P1-3: 增强 CSS 变量提取 (priority: P1, depends_on: [])
  - **artifacts_expected**: `scripts/generate_tokens.py`
  - **说明**: 支持 inline style、内联 CSS 变量、语义化 token 命名

### Phase 2 - 参数与接口（P1）

- [ ] P2-1: 实现 --format 参数 (priority: P1, depends_on: [P1-1])
  - **artifacts_expected**: `scripts/generate_all.py`
  - **说明**: 支持 --format html|react|all

- [ ] P2-2: 实现 --layers 参数 (priority: P1, depends_on: [P1-1])
  - **artifacts_expected**: `scripts/generate_all.py`
  - **说明**: 支持 --layers tokens,components,layouts,prompts

- [ ] P2-3: 合并解析逻辑 (priority: P1, depends_on: [P1-2, P1-3])
  - **artifacts_expected**: `scripts/html_parser.py`
  - **说明**: 一次解析 HTML，多生成器复用结果

### Phase 3 - 模板集成（P2）

- [ ] P3-1: 集成 Jinja2 模板 (priority: P2, depends_on: [P2-3])
  - **artifacts_expected**: `scripts/generate_*.py` + `templates/*.j2`
  - **说明**: 使用模板生成输出，替代字符串拼接

### Phase 4 - 测试覆盖（P3）

- [ ] P4-1: 添加单元测试 (priority: P3, depends_on: [P3-1])
  - **artifacts_expected**: `tests/test_*.py`
  - **说明**: 测试 tokens 提取、组件识别、布局分析

## 配置

- max_parallel: 2
- retry_policy: { max_attempts: 3, backoff: [5s, 25s, 125s] }

## 关键设计决策

1. **P1-1 修复方案**: parse_prompt_template() 从 tokens.md 等文件读取内容，替换硬编码
2. **P1-2 修复方案**: 扩展 COMPONENT_PATTERNS，分析 class 属性提取 variant
3. **P2-3 合并方案**: 创建 html_parser.py，统一解析逻辑

---

*Created: 2026-04-25*
*Status: Planning*