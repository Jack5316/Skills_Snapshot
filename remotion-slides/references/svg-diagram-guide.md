# 内联 SVG 图表制作指南

在 Reveal.js 幻灯片中使用内联 SVG 制作可分步展示的图表。

---

## 为什么用内联 SVG？

| 方案 | 分步动画 | 矢量清晰 | 单文件 | 自定义样式 |
|------|----------|----------|--------|-----------|
| 内联 SVG + fragment | 支持 | 支持 | 支持 | 完全控制 |
| Mermaid | 不支持分步 | 支持 | 支持 | 有限 |
| 外部图片 | 不支持 | 取决于格式 | 需 base64 | 不支持 |

---

## 通用 SVG 骨架

```html
<svg viewBox="0 0 800 500" style="max-width: 100%; height: auto;"
     xmlns="http://www.w3.org/2000/svg">
  <!-- 箭头标记定义（每个 SVG 需要一份） -->
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5"
            markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="currentColor"/>
    </marker>
    <!-- 圆形箭头（双向） -->
    <marker id="dot" viewBox="0 0 10 10" refX="5" refY="5"
            markerWidth="5" markerHeight="5">
      <circle cx="5" cy="5" r="4" fill="currentColor"/>
    </marker>
  </defs>

  <!-- 始终可见的基础层 -->
  <!-- ... -->

  <!-- 分步展示的 fragment 层 -->
  <g class="fragment" data-fragment-index="1">
    <!-- Step 1 的元素 -->
  </g>
  <g class="fragment" data-fragment-index="2">
    <!-- Step 2 的元素 -->
  </g>
</svg>
```

### 关键规则

1. **viewBox 固定**：所有元素坐标在 viewBox 范围内，不超出
2. **`<g>` 包裹**：每个 fragment 步骤用 `<g class="fragment">` 包裹
3. **箭头与目标同组**：箭头/连线必须与其指向的目标节点放在同一个 `<g class="fragment">` 中，否则箭头会指向尚未出现的空白区域
4. **marker 定义**：每个使用箭头的 SVG 必须在 `<defs>` 中定义 marker
5. **id 唯一**：同一页面中多个 SVG 的 marker id 不可重名（加前缀区分）
6. **颜色适配主题**：用 `currentColor` 或主题 CSS 变量
7. **数据完整性**：展示数据集时必须包含所有维度/数据点，不可选择性省略
8. **阈值标注**：展示有已知阈值的数据时，必须画参考线 + 文字标注

---

## 图表类型 1：流程图（Flow Chart）

```html
<svg viewBox="0 0 800 200" style="max-width: 100%; height: auto;">
  <defs>
    <marker id="flow-arrow" viewBox="0 0 10 10" refX="9" refY="5"
            markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#8b949e"/>
    </marker>
  </defs>

  <!-- 节点 1：始终可见 -->
  <rect x="20" y="60" width="140" height="60" rx="8" fill="#4CAF50"/>
  <text x="90" y="95" text-anchor="middle" fill="white" font-size="15">数据采集</text>

  <!-- 连线 1 + 节点 2 -->
  <g class="fragment" data-fragment-index="1">
    <line x1="160" y1="90" x2="220" y2="90" stroke="#8b949e" stroke-width="2"
          marker-end="url(#flow-arrow)"/>
    <rect x="220" y="60" width="140" height="60" rx="8" fill="#2196F3"/>
    <text x="290" y="95" text-anchor="middle" fill="white" font-size="15">数据清洗</text>
  </g>

  <!-- 连线 2 + 节点 3 -->
  <g class="fragment" data-fragment-index="2">
    <line x1="360" y1="90" x2="420" y2="90" stroke="#8b949e" stroke-width="2"
          marker-end="url(#flow-arrow)"/>
    <rect x="420" y="60" width="140" height="60" rx="8" fill="#FF9800"/>
    <text x="490" y="95" text-anchor="middle" fill="white" font-size="15">特征工程</text>
  </g>

  <!-- 连线 3 + 节点 4 -->
  <g class="fragment" data-fragment-index="3">
    <line x1="560" y1="90" x2="620" y2="90" stroke="#8b949e" stroke-width="2"
          marker-end="url(#flow-arrow)"/>
    <rect x="620" y="60" width="140" height="60" rx="8" fill="#E91E63"/>
    <text x="690" y="95" text-anchor="middle" fill="white" font-size="15">模型训练</text>
  </g>
</svg>
```

**变体**：垂直流程图 — 改用 y 轴排列，`line` 的 y1/y2 交换。

---

## 图表类型 2：层级图（Hierarchy / Layer Diagram）

```html
<svg viewBox="0 0 600 400" style="max-width: 80%; height: auto;">
  <!-- 底层（始终可见） -->
  <rect x="50" y="300" width="500" height="60" rx="8" fill="#607D8B"/>
  <text x="300" y="335" text-anchor="middle" fill="white" font-size="16">基础设施层</text>

  <!-- 中间层 -->
  <g class="fragment" data-fragment-index="1">
    <rect x="50" y="220" width="500" height="60" rx="8" fill="#2196F3"/>
    <text x="300" y="255" text-anchor="middle" fill="white" font-size="16">服务层</text>
  </g>

  <!-- 上层 -->
  <g class="fragment" data-fragment-index="2">
    <rect x="50" y="140" width="500" height="60" rx="8" fill="#4CAF50"/>
    <text x="300" y="175" text-anchor="middle" fill="white" font-size="16">业务逻辑层</text>
  </g>

  <!-- 顶层 -->
  <g class="fragment" data-fragment-index="3">
    <rect x="50" y="60" width="500" height="60" rx="8" fill="#FF9800"/>
    <text x="300" y="95" text-anchor="middle" fill="white" font-size="16">表示层</text>
  </g>

  <!-- 连接线 -->
  <g class="fragment" data-fragment-index="4">
    <line x1="300" y1="300" x2="300" y2="280" stroke="#aaa" stroke-width="1" stroke-dasharray="5,5"/>
    <line x1="300" y1="220" x2="300" y2="200" stroke="#aaa" stroke-width="1" stroke-dasharray="5,5"/>
    <line x1="300" y1="140" x2="300" y2="120" stroke="#aaa" stroke-width="1" stroke-dasharray="5,5"/>
  </g>
</svg>
```

---

## 图表类型 3：时间线（Timeline）

```html
<svg viewBox="0 0 800 200" style="max-width: 100%; height: auto;">
  <!-- 时间轴主线（始终可见） -->
  <line x1="50" y1="100" x2="750" y2="100" stroke="#555" stroke-width="3"/>

  <!-- 时间点 1 -->
  <g class="fragment" data-fragment-index="1">
    <circle cx="150" cy="100" r="8" fill="#4CAF50"/>
    <text x="150" y="80" text-anchor="middle" fill="currentColor" font-size="14" font-weight="bold">2020</text>
    <text x="150" y="130" text-anchor="middle" fill="currentColor" font-size="12">项目启动</text>
  </g>

  <!-- 时间点 2 -->
  <g class="fragment" data-fragment-index="2">
    <circle cx="350" cy="100" r="8" fill="#2196F3"/>
    <text x="350" y="80" text-anchor="middle" fill="currentColor" font-size="14" font-weight="bold">2022</text>
    <text x="350" y="130" text-anchor="middle" fill="currentColor" font-size="12">原型完成</text>
  </g>

  <!-- 时间点 3 -->
  <g class="fragment" data-fragment-index="3">
    <circle cx="550" cy="100" r="8" fill="#FF9800"/>
    <text x="550" y="80" text-anchor="middle" fill="currentColor" font-size="14" font-weight="bold">2024</text>
    <text x="550" y="130" text-anchor="middle" fill="currentColor" font-size="12">正式发布</text>
  </g>

  <!-- 时间点 4（当前/未来） -->
  <g class="fragment" data-fragment-index="4">
    <circle cx="700" cy="100" r="8" fill="#E91E63" stroke="#E91E63" stroke-width="3" fill-opacity="0.3"/>
    <text x="700" y="80" text-anchor="middle" fill="currentColor" font-size="14" font-weight="bold">2026</text>
    <text x="700" y="130" text-anchor="middle" fill="currentColor" font-size="12">下一代</text>
  </g>
</svg>
```

---

## 图表类型 4：对比图（Comparison Diagram）

```html
<svg viewBox="0 0 700 350" style="max-width: 90%; height: auto;">
  <!-- 标题 -->
  <text x="175" y="30" text-anchor="middle" fill="#f44336" font-size="18" font-weight="bold">传统方式</text>
  <text x="525" y="30" text-anchor="middle" fill="#4CAF50" font-size="18" font-weight="bold">新方案</text>

  <!-- 分隔线 -->
  <line x1="350" y1="10" x2="350" y2="340" stroke="#555" stroke-width="1" stroke-dasharray="8,4"/>

  <!-- 左侧：传统方式 -->
  <g class="fragment" data-fragment-index="1">
    <rect x="30" y="50" width="290" height="50" rx="6" fill="#ffcdd2"/>
    <text x="175" y="80" text-anchor="middle" fill="#c62828" font-size="14">手动部署 (2小时)</text>

    <rect x="30" y="120" width="290" height="50" rx="6" fill="#ffcdd2"/>
    <text x="175" y="150" text-anchor="middle" fill="#c62828" font-size="14">手动测试 (4小时)</text>

    <rect x="30" y="190" width="290" height="50" rx="6" fill="#ffcdd2"/>
    <text x="175" y="220" text-anchor="middle" fill="#c62828" font-size="14">人工监控</text>

    <!-- 总计 -->
    <rect x="80" y="270" width="190" height="40" rx="6" fill="#f44336"/>
    <text x="175" y="295" text-anchor="middle" fill="white" font-size="14" font-weight="bold">总计: 6+ 小时</text>
  </g>

  <!-- 右侧：新方案 -->
  <g class="fragment" data-fragment-index="2">
    <rect x="380" y="50" width="290" height="50" rx="6" fill="#c8e6c9"/>
    <text x="525" y="80" text-anchor="middle" fill="#2e7d32" font-size="14">CI/CD 自动部署 (5分钟)</text>

    <rect x="380" y="120" width="290" height="50" rx="6" fill="#c8e6c9"/>
    <text x="525" y="150" text-anchor="middle" fill="#2e7d32" font-size="14">自动化测试 (10分钟)</text>

    <rect x="380" y="190" width="290" height="50" rx="6" fill="#c8e6c9"/>
    <text x="525" y="220" text-anchor="middle" fill="#2e7d32" font-size="14">自动告警监控</text>

    <!-- 总计 -->
    <rect x="430" y="270" width="190" height="40" rx="6" fill="#4CAF50"/>
    <text x="525" y="295" text-anchor="middle" fill="white" font-size="14" font-weight="bold">总计: 15 分钟</text>
  </g>

  <!-- 结论箭头 -->
  <g class="fragment" data-fragment-index="3">
    <text x="350" y="340" text-anchor="middle" fill="currentColor" font-size="16" font-weight="bold">
      效率提升 24x
    </text>
  </g>
</svg>
```

---

## 图表类型 5：架构图（Architecture Diagram）

```html
<svg viewBox="0 0 800 500" style="max-width: 100%; height: auto;">
  <defs>
    <marker id="arch-arrow" viewBox="0 0 10 10" refX="9" refY="5"
            markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#8b949e"/>
    </marker>
  </defs>

  <!-- 用户层（始终可见） -->
  <rect x="300" y="20" width="200" height="50" rx="25" fill="#42A5F5" opacity="0.9"/>
  <text x="400" y="50" text-anchor="middle" fill="white" font-size="15">用户 / 客户端</text>

  <!-- 负载均衡 -->
  <g class="fragment" data-fragment-index="1">
    <line x1="400" y1="70" x2="400" y2="110" stroke="#8b949e" stroke-width="2"
          marker-end="url(#arch-arrow)"/>
    <rect x="300" y="110" width="200" height="50" rx="8" fill="#26A69A"/>
    <text x="400" y="140" text-anchor="middle" fill="white" font-size="15">负载均衡器</text>
  </g>

  <!-- 服务集群 -->
  <g class="fragment" data-fragment-index="2">
    <!-- 连线 -->
    <line x1="350" y1="160" x2="150" y2="220" stroke="#8b949e" stroke-width="2"
          marker-end="url(#arch-arrow)"/>
    <line x1="400" y1="160" x2="400" y2="220" stroke="#8b949e" stroke-width="2"
          marker-end="url(#arch-arrow)"/>
    <line x1="450" y1="160" x2="650" y2="220" stroke="#8b949e" stroke-width="2"
          marker-end="url(#arch-arrow)"/>

    <!-- 服务实例 -->
    <rect x="70" y="220" width="160" height="50" rx="8" fill="#AB47BC"/>
    <text x="150" y="250" text-anchor="middle" fill="white" font-size="14">服务 A</text>

    <rect x="320" y="220" width="160" height="50" rx="8" fill="#AB47BC"/>
    <text x="400" y="250" text-anchor="middle" fill="white" font-size="14">服务 B</text>

    <rect x="570" y="220" width="160" height="50" rx="8" fill="#AB47BC"/>
    <text x="650" y="250" text-anchor="middle" fill="white" font-size="14">服务 C</text>
  </g>

  <!-- 数据层 -->
  <g class="fragment" data-fragment-index="3">
    <!-- 连线 -->
    <line x1="150" y1="270" x2="250" y2="350" stroke="#8b949e" stroke-width="2"
          marker-end="url(#arch-arrow)"/>
    <line x1="400" y1="270" x2="400" y2="350" stroke="#8b949e" stroke-width="2"
          marker-end="url(#arch-arrow)"/>
    <line x1="650" y1="270" x2="550" y2="350" stroke="#8b949e" stroke-width="2"
          marker-end="url(#arch-arrow)"/>

    <!-- 数据库 -->
    <ellipse cx="250" cy="370" rx="80" ry="30" fill="#FF7043"/>
    <text x="250" y="375" text-anchor="middle" fill="white" font-size="14">PostgreSQL</text>

    <ellipse cx="400" cy="370" rx="80" ry="30" fill="#FF7043"/>
    <text x="400" y="375" text-anchor="middle" fill="white" font-size="14">Redis</text>

    <ellipse cx="550" cy="370" rx="80" ry="30" fill="#FF7043"/>
    <text x="550" y="375" text-anchor="middle" fill="white" font-size="14">S3</text>
  </g>

  <!-- 监控层 -->
  <g class="fragment" data-fragment-index="4">
    <rect x="250" y="430" width="300" height="40" rx="8" fill="#78909C" stroke="#90A4AE" stroke-width="1" stroke-dasharray="5,3"/>
    <text x="400" y="455" text-anchor="middle" fill="white" font-size="14">Prometheus + Grafana 监控</text>
  </g>
</svg>
```

---

## Fragment 动画技巧

### 1. 同时出现多个元素

同一个 `data-fragment-index` 让多个 `<g>` 同时出现：

```html
<g class="fragment" data-fragment-index="1"><!-- 节点 A --></g>
<g class="fragment" data-fragment-index="1"><!-- 节点 B --></g>
<!-- A 和 B 同时出现 -->
```

### 2. 高亮已有元素

用覆盖层实现高亮：

```html
<!-- 基础元素（始终可见） -->
<rect x="100" y="100" width="200" height="60" rx="8" fill="#333"/>

<!-- 高亮框（fragment） -->
<rect class="fragment" data-fragment-index="2"
      x="96" y="96" width="208" height="68" rx="12"
      fill="none" stroke="#FFD700" stroke-width="4"/>
```

### 3. 删除线 / 叉号

```html
<!-- 叉号 -->
<g class="fragment" data-fragment-index="3">
  <line x1="100" y1="100" x2="300" y2="160" stroke="#f44336" stroke-width="4"/>
  <line x1="300" y1="100" x2="100" y2="160" stroke="#f44336" stroke-width="4"/>
</g>
```

### 4. 注解标签

```html
<g class="fragment" data-fragment-index="2">
  <!-- 连线 -->
  <line x1="400" y1="200" x2="500" y2="100" stroke="#FFD700" stroke-width="1" stroke-dasharray="4,4"/>
  <!-- 标签背景 -->
  <rect x="500" y="80" width="120" height="30" rx="4" fill="#FFD700"/>
  <!-- 标签文字 -->
  <text x="560" y="100" text-anchor="middle" fill="#333" font-size="12" font-weight="bold">关键步骤!</text>
</g>
```

---

## Premium Design System v2.0

> **此节定义 Quarto Light 主题下 SVG 图表的现代设计规范。所有新图表必须遵循此规范。**

### 通用 `<defs>` 组件库

每个 SVG 图表必须在 `<defs>` 中包含以下基础组件：

```html
<defs>
  <!-- 分层投影（卡片/节点通用） -->
  <filter id="card-shadow" x="-15%" y="-10%" width="135%" height="135%">
    <feDropShadow dx="0" dy="1" stdDeviation="2" flood-color="#4F46E5" flood-opacity="0.06"/>
    <feDropShadow dx="0" dy="4" stdDeviation="8" flood-color="#4F46E5" flood-opacity="0.06"/>
    <feDropShadow dx="0" dy="8" stdDeviation="16" flood-color="#4F46E5" flood-opacity="0.04"/>
  </filter>

  <!-- 卡片背景渐变（白→极浅灰） -->
  <linearGradient id="card-bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#FFFFFF"/>
    <stop offset="100%" stop-color="#F8FAFC"/>
  </linearGradient>

  <!-- 精致箭头标记 -->
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5"
          markerWidth="5" markerHeight="5" orient="auto-start-reverse" fill="#94A3B8">
    <path d="M 0 0 L 10 5 L 0 10 z"/>
  </marker>
</defs>
```

**投影规则**：
- `dx` 始终为 0（顶部光源）
- `flood-opacity` 范围 0.04-0.08（极淡，禁止 > 0.2）
- `flood-color` 使用主色系深色（如 `#4F46E5`），禁止纯黑
- filter 区域必须扩展（`x="-15%"` 等），否则投影被裁剪

### 节点样式 A：卡片式（流程图/层级图/架构图推荐）

白底卡片 + 彩色左侧条 + 投影，类似 Linear/Stripe 风格：

```html
<g filter="url(#card-shadow)">
  <rect x="50" y="40" width="240" height="90" rx="10" fill="url(#card-bg)"/>
  <rect x="50" y="40" width="4" height="90" rx="2" fill="#4F46E5"/>
  <circle cx="78" cy="70" r="14" fill="#EEF2FF"/>
  <text x="78" y="74" text-anchor="middle" font-size="12" font-weight="600" fill="#4F46E5">1</text>
  <text x="102" y="70" font-size="14" font-weight="600" fill="#1E293B">节点标题</text>
  <text x="102" y="88" font-size="11" fill="#64748B">说明文字</text>
</g>
```

### 节点样式 B：渐变圆形（Hub-spoke/关系图推荐）

同色系线性渐变 + 同色系投影：

```html
<defs>
  <linearGradient id="node-primary" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#818CF8"/>
    <stop offset="100%" stop-color="#4F46E5"/>
  </linearGradient>
  <filter id="circle-glow" x="-25%" y="-20%" width="150%" height="150%">
    <feDropShadow dx="0" dy="3" stdDeviation="8" flood-color="#4F46E5" flood-opacity="0.18"/>
  </filter>
</defs>
<circle cx="400" cy="225" r="55" fill="url(#node-primary)" filter="url(#circle-glow)"/>
<text x="400" y="220" text-anchor="middle" fill="white" font-size="14" font-weight="600">标题</text>
<text x="400" y="240" text-anchor="middle" fill="rgba(255,255,255,0.8)" font-size="11">副文字</text>
```

**渐变规则**：
- 方向垂直（top→bottom，模拟顶部光源）
- 2 个 stop，同色系明度差 10-15%（如 Indigo 400 → Indigo 600）
- 禁止跨色系渐变（如蓝→红）

### 连接线：贝塞尔曲线

```html
<!-- 水平连接 -->
<path d="M 290,85 C 320,85 320,85 350,85"
      fill="none" stroke="#CBD5E1" stroke-width="1.5"
      stroke-linecap="round" marker-end="url(#arrow)"/>

<!-- S 曲线（不同高度节点间） -->
<path d="M 150,200 C 275,200 275,100 400,100"
      fill="none" stroke="#CBD5E1" stroke-width="1.5"
      stroke-linecap="round" marker-end="url(#arrow)"/>
```

| 属性 | 规则 |
|------|------|
| `stroke-width` | 1.5（不超过 2） |
| `stroke-linecap` | `round`（必须） |
| 颜色 | `#CBD5E1` 或 `#94A3B8` |
| 箭头 | `markerWidth="5"`（小巧） |
| 虚线 | 仅用于可选连接：`stroke-dasharray="6 4"` |

### 文字层级

| 元素 | font-size | font-weight | fill |
|------|-----------|-------------|------|
| 卡片主标题 | 13-15 | 600 | `#1E293B` |
| 卡片说明 | 11-12 | 400 | `#64748B` |
| Badge/标签 | 10-11 | 500 | 主色 |
| 连接线标签 | 10 | 400 | `#94A3B8` |
| 圆形节点内文字 | 13-15 | 600 | `white` |
| 圆形节点副文字 | 10-12 | 400 | `rgba(255,255,255,0.8)` |

---

## 色彩系统 v2.0

> **核心原则**：单个 SVG 最多 2 种色系 + 灰色系。**禁止彩虹配色**。

### Quarto Light 主色板

| 角色 | 色值 | Hex | 用途 |
|------|------|-----|------|
| Primary | Indigo 600 | `#4F46E5` | 核心/主节点 |
| Primary light | Indigo 400 | `#818CF8` | 渐变亮端 |
| Primary tint | Indigo 50 | `#EEF2FF` | 图标背景/badge |
| Accent | Cyan 600 | `#0891B2` | 辅助/次要节点 |
| Accent tint | Cyan 50 | `#ECFEFF` | 辅助背景 |
| Success | Emerald 600 | `#059669` | 正向/完成 |
| Warning | Amber 600 | `#D97706` | 注意/进行中 |
| Danger | Red 600 | `#DC2626` | 负向/重要 |
| Text primary | Slate 800 | `#1E293B` | 主标题 |
| Text secondary | Slate 500 | `#64748B` | 副文字 |
| Connector | Slate 300 | `#CBD5E1` | 连接线 |
| Card bg | — | `#FFFFFF → #F8FAFC` | 卡片渐变 |

### 单张图表配色策略

| 图表类型 | 推荐配色 |
|----------|---------|
| 流程图（pipeline） | Primary 单色系，阶段越后越深 |
| Hub-spoke | 中心 Primary，外围 Primary + Accent 交替 |
| 对比图 | Success vs Danger（二分法） |
| 层级图 | Primary 一种色系，明度从浅到深 |
| 概念关系 | Primary + Accent，关系线用 Slate |

### 3b1b 暗色主题色板（不变）

| 语义 | 色值 | 用途 |
|------|------|------|
| 正面 | `#58C4DD` | 主线索 |
| 负面 | `#FF6B6B` | 错误 |
| 高亮 | `#FFFF00` | 焦点 |
| 成功 | `#83C167` | 结果 |
| 公式 | `#fcd34d` | 公式文字 |
| 中性 | `#888888` | 背景 |

### 禁止

- 每个节点用不同色系（红+绿+蓝+紫+橙 = ❌ 彩虹配色）
- 纯实色 `fill="#2a76dd"` 无投影无渐变（PPT 2010 风格 = ❌）
- 高饱和霓虹色（`#00FF00` `#FF00FF`）
- `opacity < 0.3` 的填充（投影仪不可见）

---

## 常见问题

### SVG 在某些主题下不可见？

检查文字和连线颜色是否与背景冲突。使用 `currentColor` 自适应：

```html
<text fill="currentColor">自动跟随主题颜色</text>
<line stroke="currentColor" opacity="0.5">半透明连线</line>
```

### SVG 超出 slide 边界？

确保 `viewBox` 的宽高比与 `style` 的约束匹配。添加 `overflow: hidden`：

```html
<svg viewBox="0 0 800 500" style="max-width: 100%; height: auto; overflow: hidden;">
```

### 多个 SVG 的 marker id 冲突？

给每个 SVG 的 marker 加前缀：

```html
<!-- SVG 1 -->
<marker id="flow1-arrow" ...>
<line marker-end="url(#flow1-arrow)" .../>

<!-- SVG 2 -->
<marker id="flow2-arrow" ...>
<line marker-end="url(#flow2-arrow)" .../>
```

---

## 设计约束（v1.6 新增，来源：smart-illustrator 方法论）

制作 SVG 图表时，遵循以下视觉设计约束以提升专业品质。

### 1. 75/25 法则（适用于手绘风格幻灯片）

画面整体 **75% 几何扁平元素 + ≤25% 手绘点缀**：

| 主体（75%） | 点缀（≤25%） |
|------------|-------------|
| 圆角矩形、椭圆、直线箭头 | 手绘圈画、波浪下划线、涂鸦箭头 |
| 规整的文字标签 | 短标注（≤3 个词） |
| 均匀的颜色填充 | 手绘高亮（半透明色块） |

**手绘点缀数量上限**：每张 SVG ≤8 个手绘元素，面积 ≤ 画面 15%。

### 2. 留白规则

**可视区域留白 ≥40%**。SVG 图表常见的失误是塞满所有空间。

```
✅ 正确：viewBox="0 0 800 500"，实际内容占 480×300 居中
❌ 错误：viewBox="0 0 800 500"，节点铺满整个 800×500
```

**实操**：
- 内容区域左右各留 ≥10% 的空白
- 节点之间间距 ≥ 节点宽度的 50%
- 上下留 ≥15% 空白给标题和底部呼吸

### 3. 禁忌符号清单

以下元素是 AI 绘图和技术图表中最常见的"陈词滥调"，**禁止在 SVG 中使用**：

| 禁忌 | 替代方案 |
|------|---------|
| 机器人/人形 AI | 用抽象几何图形或图标表示 |
| 大脑图形 | 用网络/节点图表示智能 |
| 电路板纹理 | 用简洁的连线和节点 |
| 火箭 | 用上升箭头或渐变色条 |
| 霓虹渐变色 | 用纯色或 2 色渐变（如 `#2196F3` → `#1565C0`） |
| 发光粒子效果 | 用 `opacity` 渐变或 `box-shadow` |
| 齿轮图标 | 用流程箭头表示"处理" |

### 4. 文字克制原则

SVG 图表中的文字应**只做标签**，不做解释：

| ✅ 正确 | ❌ 错误 |
|---------|---------|
| `数据清洗` | `对原始数据进行清洗和预处理` |
| `3.2M` | `总共 3,200,000 条记录` |
| `BERT` | `BERT 预训练语言模型` |

**规则**：
- 节点内文字 ≤8 中文字 / 16 英文字（已有规则）
- 标注/注解 ≤12 中文字
- 需要详细解释 → 放在幻灯片正文或演讲者备注中，不放在 SVG 里

### 5. 色彩克制

单张 SVG 图表使用 **≤2 色系 + 灰色系**。详见上方「色彩系统 v2.0」。

**快速参考**：从 Primary（Indigo）+ Accent（Cyan）中选，用 tint 变体区分层级。禁止彩虹配色。

### 6. 单一焦点

每张 SVG 图表只表达**一个核心概念**：

| ✅ 一张图 = 一个概念 | ❌ 一张图塞多个概念 |
|---------------------|-------------------|
| 数据处理流程图 | 数据流程 + 部署架构 + 监控体系 |
| A vs B 对比 | A vs B vs C vs D 全方位对比 |
| 3 层架构 | 架构 + API 列表 + 性能数据 |

**超出单一焦点 → 拆分为多张幻灯片**，每张用独立 SVG。
