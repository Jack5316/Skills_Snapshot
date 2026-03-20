# 幻灯片模式（Slide Patterns）

10 种幻灯片模式的完整 HTML 代码模板，覆盖常见演示场景。

---

## Fragment 样式速查表

| 类名 | 效果 | 适用场景 |
|------|------|----------|
| `fade-in` | 淡入（默认） | 通用 |
| `fade-out` | 淡出 | 替换内容 |
| `fade-up` | 从下方淡入 | 列表项逐步展示 |
| `fade-down` | 从上方淡入 | 标题/头部元素 |
| `fade-left` | 从右侧滑入 | 右侧内容 |
| `fade-right` | 从左侧滑入 | 左侧内容 |
| `fade-in-then-out` | 淡入后淡出 | r-stack 切换 |
| `fade-in-then-semi-out` | 淡入后半透明 | 逐步聚焦当前项 |
| `grow` | 放大出现 | 强调关键元素 |
| `semi-fade-out` | 半透明淡出 | 弱化已讲内容 |
| `shrink` | 缩小出现 | 收缩效果 |
| `strike` | 删除线 | 否定/纠正 |
| `highlight-red` | 红色高亮 | 警告/错误 |
| `highlight-green` | 绿色高亮 | 正确/推荐 |
| `highlight-blue` | 蓝色高亮 | 重点标注 |
| `highlight-yellow` | 黄色高亮 | 补充说明 |
| `highlight-current-red` | 当前红色（后恢复） | 逐步聚焦 |
| `highlight-current-green` | 当前绿色（后恢复） | 逐步聚焦 |
| `highlight-current-blue` | 当前蓝色（后恢复） | 逐步聚焦 |
| `custom` | 自定义（仅添加 .visible） | 配合自定义 CSS |

---

## 模式 1：title-slide — 封面

```html
<section>
  <h1 class="r-fit-text">演示标题</h1>
  <p class="fragment fade-up" data-fragment-index="1">
    <small>副标题或一句话概要</small>
  </p>
  <p class="fragment fade-up" data-fragment-index="2">
    <small>作者名 · 单位 · 2026-02-12</small>
  </p>
  <aside class="notes">
    开场白：问候观众，简要介绍今天的主题...
  </aside>
</section>
```

**使用场景**：每个演示文稿的第一张。

---

## 模式 2：progressive-reveal — 逐步揭示

```html
<section>
  <h2>核心要点</h2>
  <ul>
    <li class="fragment fade-up" data-fragment-index="1">第一个要点：简要说明</li>
    <li class="fragment fade-up" data-fragment-index="2">第二个要点：简要说明</li>
    <li class="fragment fade-up" data-fragment-index="3">第三个要点：简要说明</li>
  </ul>
  <aside class="notes">
    逐步展示每个要点，讲完一个再展示下一个。
    第一点强调 xxx，第二点说明 yyy...
  </aside>
</section>
```

**使用场景**：最常用模式。列表、要点、论据的逐步展示。

**变体 — fade-in-then-semi-out**（聚焦当前项）：
```html
<ul>
  <li class="fragment fade-in-then-semi-out" data-fragment-index="1">已讲的会变淡</li>
  <li class="fragment fade-in-then-semi-out" data-fragment-index="2">当前讲的高亮</li>
  <li class="fragment fade-in-then-semi-out" data-fragment-index="3">还没讲的不可见</li>
</ul>
```

---

## 模式 3：auto-animate-sequence — 自动变形序列

```html
<!-- 第 1 步：只有一个元素 -->
<section data-auto-animate>
  <h2 data-id="title">系统架构</h2>
  <div data-id="box1" style="background: #4CAF50; padding: 20px; border-radius: 8px; width: 200px; margin: 0 auto;">
    输入层
  </div>
</section>

<!-- 第 2 步：元素移动 + 新元素出现 -->
<section data-auto-animate>
  <h2 data-id="title">系统架构</h2>
  <div style="display: flex; gap: 40px; justify-content: center; align-items: center;">
    <div data-id="box1" style="background: #4CAF50; padding: 20px; border-radius: 8px; width: 200px;">
      输入层
    </div>
    <div style="font-size: 2em;">→</div>
    <div data-id="box2" style="background: #2196F3; padding: 20px; border-radius: 8px; width: 200px;">
      处理层
    </div>
  </div>
</section>

<!-- 第 3 步：完整架构 -->
<section data-auto-animate>
  <h2 data-id="title">系统架构</h2>
  <div style="display: flex; gap: 40px; justify-content: center; align-items: center;">
    <div data-id="box1" style="background: #4CAF50; padding: 20px; border-radius: 8px; width: 200px;">
      输入层
    </div>
    <div style="font-size: 2em;">→</div>
    <div data-id="box2" style="background: #2196F3; padding: 20px; border-radius: 8px; width: 200px;">
      处理层
    </div>
    <div style="font-size: 2em;">→</div>
    <div data-id="box3" style="background: #FF9800; padding: 20px; border-radius: 8px; width: 200px;">
      输出层
    </div>
  </div>
</section>
```

**使用场景**：流程图构建、布局演变、概念深化。
**规则**：相邻 section 都有 `data-auto-animate`，变形元素有匹配的 `data-id`。

---

## 模式 4：diagram-build — 图表构建

```html
<section>
  <h2>数据流转</h2>
  <svg viewBox="0 0 800 400" style="max-width: 100%; height: auto;">
    <defs>
      <marker id="arrowhead" viewBox="0 0 10 10" refX="9" refY="5"
              markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 0 L 10 5 L 0 10 z" fill="currentColor"/>
      </marker>
    </defs>

    <!-- 始终可见：起点 -->
    <rect x="50" y="160" width="140" height="60" rx="8" fill="#4CAF50"/>
    <text x="120" y="195" text-anchor="middle" fill="white" font-size="16">数据源</text>

    <!-- Step 1: 第一条连线 + 处理节点 -->
    <g class="fragment" data-fragment-index="1">
      <line x1="190" y1="190" x2="280" y2="190" stroke="#ccc" stroke-width="2" marker-end="url(#arrowhead)"/>
      <rect x="280" y="160" width="140" height="60" rx="8" fill="#2196F3"/>
      <text x="350" y="195" text-anchor="middle" fill="white" font-size="16">ETL 处理</text>
    </g>

    <!-- Step 2: 第二条连线 + 存储节点 -->
    <g class="fragment" data-fragment-index="2">
      <line x1="420" y1="190" x2="510" y2="190" stroke="#ccc" stroke-width="2" marker-end="url(#arrowhead)"/>
      <rect x="510" y="160" width="140" height="60" rx="8" fill="#FF9800"/>
      <text x="580" y="195" text-anchor="middle" fill="white" font-size="16">数据仓库</text>
    </g>

    <!-- Step 3: 分支 — 两个输出 -->
    <g class="fragment" data-fragment-index="3">
      <line x1="650" y1="175" x2="710" y2="100" stroke="#ccc" stroke-width="2" marker-end="url(#arrowhead)"/>
      <rect x="710" y="70" width="80" height="50" rx="8" fill="#9C27B0"/>
      <text x="750" y="100" text-anchor="middle" fill="white" font-size="14">报表</text>

      <line x1="650" y1="205" x2="710" y2="280" stroke="#ccc" stroke-width="2" marker-end="url(#arrowhead)"/>
      <rect x="710" y="255" width="80" height="50" rx="8" fill="#E91E63"/>
      <text x="750" y="285" text-anchor="middle" fill="white" font-size="14">API</text>
    </g>
  </svg>
  <aside class="notes">
    逐步构建数据流图。先讲数据源，再讲 ETL 处理，然后是数据仓库，最后展示两个输出。
  </aside>
</section>
```

**使用场景**：流程图、架构图、数据流图。
**要点**：每个 `<g class="fragment">` 包含一组相关的 SVG 元素。

---

## 模式 5：code-walkthrough — 代码步进

### 5a. 行高亮步进

```html
<section>
  <h2>快速排序实现</h2>
  <pre><code class="language-python" data-line-numbers="1-3|5-8|10-12" data-trim>
def quicksort(arr):
    if len(arr) <= 1:
        return arr

    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]

    return (quicksort(left)
            + middle
            + quicksort(right))
  </code></pre>
  <aside class="notes">
    Step 1: 基线条件。Step 2: 选择 pivot 和分区。Step 3: 递归合并。
  </aside>
</section>
```

### 5b. 代码演进（auto-animate）

```html
<section data-auto-animate>
  <h2 data-id="code-title">版本 1：基础实现</h2>
  <pre data-id="code-block"><code class="language-javascript" data-line-numbers data-trim>
function greet(name) {
  return "Hello, " + name;
}
  </code></pre>
</section>

<section data-auto-animate>
  <h2 data-id="code-title">版本 2：添加验证</h2>
  <pre data-id="code-block"><code class="language-javascript" data-line-numbers data-trim>
function greet(name) {
  if (!name) {
    throw new Error("Name is required");
  }
  return `Hello, ${name}!`;
}
  </code></pre>
</section>
```

**使用场景**：算法讲解、代码重构演示、API 使用教程。

---

## 模式 6：comparison — 对比展示

```html
<section>
  <h2>方案对比</h2>
  <div style="display: flex; gap: 40px;">
    <div class="fragment fade-right" data-fragment-index="1" style="flex: 1;">
      <h3 style="color: #f44336;">方案 A：传统方式</h3>
      <ul>
        <li>手动配置</li>
        <li>部署耗时长</li>
        <li>容易出错</li>
      </ul>
    </div>
    <div class="fragment fade-left" data-fragment-index="2" style="flex: 1;">
      <h3 style="color: #4CAF50;">方案 B：自动化</h3>
      <ul>
        <li>声明式配置</li>
        <li>一键部署</li>
        <li>可重复验证</li>
      </ul>
    </div>
  </div>
  <p class="fragment fade-up" data-fragment-index="3" style="text-align: center; margin-top: 30px;">
    <strong style="color: #4CAF50;">→ 推荐方案 B</strong>
  </p>
  <aside class="notes">
    先展示传统方式的痛点，再展示自动化方案的优势，最后给出推荐。
  </aside>
</section>
```

**使用场景**：技术选型、方案评估、before/after 对比。

---

## 模式 7：math-derivation — 公式推导

```html
<section>
  <h2>交叉熵损失</h2>
  <div class="fragment" data-fragment-index="1">
    <p>信息量定义：</p>
    $$I(x) = -\log P(x)$$
  </div>
  <div class="fragment" data-fragment-index="2">
    <p>熵（期望信息量）：</p>
    $$H(P) = -\sum_{x} P(x) \log P(x)$$
  </div>
  <div class="fragment" data-fragment-index="3">
    <p>交叉熵（用 Q 编码 P 的分布）：</p>
    $$H(P, Q) = -\sum_{x} P(x) \log Q(x)$$
  </div>
  <div class="fragment highlight-blue" data-fragment-index="4">
    <p><strong>分类损失</strong>（P 为 one-hot）：</p>
    $$\mathcal{L} = -\log Q(y_{\text{true}})$$
  </div>
  <aside class="notes">
    从信息论出发推导交叉熵。先讲信息量，再讲熵，然后交叉熵，最后简化为分类损失。
  </aside>
</section>
```

**使用场景**：数学/物理公式推导、算法分析、理论证明。
**依赖**：KaTeX 插件（模板中已配置）。

---

## 模式 8：summary — 总结回顾

```html
<section>
  <h2>总结</h2>
  <ol>
    <li class="fragment fade-up" data-fragment-index="1">
      核心贡献：提出了 XXX 方法
    </li>
    <li class="fragment fade-up" data-fragment-index="2">
      关键发现：性能提升 <span class="fragment highlight-green" data-fragment-index="5">30%</span>
    </li>
    <li class="fragment fade-up" data-fragment-index="3">
      实际价值：应用于 YYY 场景
    </li>
    <li class="fragment fade-up" data-fragment-index="4">
      未来方向：探索 ZZZ 可能性
    </li>
  </ol>
  <aside class="notes">
    总结全文要点。最后强调 30% 的性能提升数字。
  </aside>
</section>
```

**使用场景**：演示结尾、章节总结。

---

## 模式 9：hub-spoke — 中心辐射

```html
<section>
  <h2>微服务架构</h2>
  <svg viewBox="0 0 600 500" style="max-width: 80%; height: auto;">
    <!-- 中心节点（始终可见） -->
    <circle cx="300" cy="250" r="60" fill="#2196F3"/>
    <text x="300" y="245" text-anchor="middle" fill="white" font-size="14">API</text>
    <text x="300" y="265" text-anchor="middle" fill="white" font-size="14">Gateway</text>

    <!-- Spoke 1: 用户服务 -->
    <g class="fragment" data-fragment-index="1">
      <line x1="300" y1="190" x2="300" y2="80" stroke="#ccc" stroke-width="2"/>
      <circle cx="300" cy="60" r="40" fill="#4CAF50"/>
      <text x="300" y="65" text-anchor="middle" fill="white" font-size="12">用户服务</text>
    </g>

    <!-- Spoke 2: 订单服务 -->
    <g class="fragment" data-fragment-index="2">
      <line x1="355" y1="225" x2="470" y2="150" stroke="#ccc" stroke-width="2"/>
      <circle cx="490" cy="135" r="40" fill="#FF9800"/>
      <text x="490" y="140" text-anchor="middle" fill="white" font-size="12">订单服务</text>
    </g>

    <!-- Spoke 3: 支付服务 -->
    <g class="fragment" data-fragment-index="3">
      <line x1="355" y1="275" x2="470" y2="350" stroke="#ccc" stroke-width="2"/>
      <circle cx="490" cy="365" r="40" fill="#E91E63"/>
      <text x="490" y="370" text-anchor="middle" fill="white" font-size="12">支付服务</text>
    </g>

    <!-- Spoke 4: 通知服务 -->
    <g class="fragment" data-fragment-index="4">
      <line x1="245" y1="275" x2="130" y2="350" stroke="#ccc" stroke-width="2"/>
      <circle cx="110" cy="365" r="40" fill="#9C27B0"/>
      <text x="110" y="370" text-anchor="middle" fill="white" font-size="12">通知服务</text>
    </g>
  </svg>
  <aside class="notes">
    以 API Gateway 为中心，逐步展示各微服务模块。
  </aside>
</section>
```

**使用场景**：微服务架构、概念关系、核心与周边功能。

---

## 模式 10：image-showcase — 全屏图片展示

### 10a. 背景图片 + 文字叠加

```html
<section data-background-image="images/pexels-example.jpg"
         data-background-size="cover"
         data-background-opacity="0.3">
  <h2>实验结果</h2>
  <p class="fragment" data-fragment-index="1">准确率：95.3%</p>
  <p class="fragment" data-fragment-index="2">推理速度：12ms</p>
  <aside class="notes">
    展示实验结果的关键指标。背景是实验环境照片。
  </aside>
</section>
```

### 10b. 图片 + 注解（r-stack 切换）

```html
<section>
  <h2>实验对比</h2>
  <div class="r-stack">
    <img class="fragment fade-in-then-out" data-fragment-index="1"
         src="baseline.png" alt="Baseline" style="max-height: 400px;">
    <img class="fragment fade-in-then-out" data-fragment-index="2"
         src="improved.png" alt="Improved" style="max-height: 400px;">
    <img class="fragment fade-in" data-fragment-index="3"
         src="final.png" alt="Final" style="max-height: 400px;">
  </div>
  <aside class="notes">
    依次展示：基线结果 → 改进后 → 最终版本。
  </aside>
</section>
```

### 10c. 图片文件引用

```html
<section>
  <h2>架构图</h2>
  <img class="r-stretch" src="images/architecture.png" alt="Architecture">
  <aside class="notes">
    图片存储在 images/ 目录，相对路径引用。
  </aside>
</section>
```

**使用场景**：论文实验结果展示、产品截图、现场照片。

---

## Enhanced Patterns (3b1b + Paperclip + Hand-drawn)

---

### 模式 11：math-blackboard — 3b1b 风格数学黑板

3Blue1Brown 标志性的深色背景 + SVG 路径绘入动画，让公式和图形"像粉笔一样画出来"。使用 `pathLength="1"` 配合 CSS `stroke-dashoffset` 实现逐笔绘制效果。

**使用场景**：数学公式推导、几何证明、物理定律可视化。适合需要"观众跟着你的笔迹走"的教学场景。

```html
<section data-background-color="#1a1a2e">
  <style>
    /* 3b1b draw-in animation */
    .s3b1b-draw path,
    .s3b1b-draw line,
    .s3b1b-draw circle,
    .s3b1b-draw ellipse {
      stroke-dasharray: 1;
      stroke-dashoffset: 1;
      fill: none;
      transition: none;
    }
    .s3b1b-draw.visible path,
    .s3b1b-draw.visible line,
    .s3b1b-draw.visible circle,
    .s3b1b-draw.visible ellipse {
      animation: s3b1b-draw-in 1.5s ease forwards;
    }
    @keyframes s3b1b-draw-in {
      to { stroke-dashoffset: 0; }
    }
    /* Glow effect for key elements */
    .s3b1b-glow {
      filter: drop-shadow(0 0 6px rgba(78, 205, 196, 0.6));
    }
    .s3b1b-label {
      fill: #e0e0e0;
      font-family: 'CMU Serif', Georgia, serif;
      font-size: 20px;
    }
    .s3b1b-highlight {
      fill: #4ecdc4;
    }
  </style>

  <h2 style="color: #e0e0e0; font-family: 'CMU Serif', Georgia, serif;">勾股定理的视觉证明</h2>

  <svg viewBox="0 0 700 400" style="max-width: 90%; height: auto;">
    <!-- Grid background -->
    <defs>
      <pattern id="grid3b1b" width="20" height="20" patternUnits="userSpaceOnUse">
        <path d="M 20 0 L 0 0 0 20" fill="none" stroke="rgba(255,255,255,0.05)" stroke-width="0.5"/>
      </pattern>
    </defs>
    <rect width="700" height="400" fill="url(#grid3b1b)"/>

    <!-- Step 1: Draw the right triangle -->
    <g class="fragment custom s3b1b-draw" data-fragment-index="1">
      <path d="M 150 300 L 350 300 L 350 150 Z"
            pathLength="1" stroke="#3498db" stroke-width="2.5"/>
      <text class="s3b1b-label" x="250" y="330">a</text>
      <text class="s3b1b-label" x="365" y="230">b</text>
      <text class="s3b1b-label" x="230" y="215">c</text>
    </g>

    <!-- Step 2: Draw square on side a -->
    <g class="fragment custom s3b1b-draw" data-fragment-index="2">
      <path d="M 150 300 L 350 300 L 350 500 L 150 500 Z"
            pathLength="1" stroke="#e74c3c" stroke-width="2"/>
      <text class="s3b1b-label s3b1b-highlight" x="240" y="410">a²</text>
    </g>

    <!-- Step 3: Draw square on side b -->
    <g class="fragment custom s3b1b-draw" data-fragment-index="3">
      <path d="M 350 150 L 550 150 L 550 300 L 350 300 Z"
            pathLength="1" stroke="#2ecc71" stroke-width="2"/>
      <text class="s3b1b-label s3b1b-highlight" x="440" y="230">b²</text>
    </g>

    <!-- Step 4: Draw square on hypotenuse with glow -->
    <g class="fragment custom s3b1b-draw s3b1b-glow" data-fragment-index="4">
      <path d="M 150 300 L 10 100 L 210 -40 L 350 150 Z"
            pathLength="1" stroke="#4ecdc4" stroke-width="3"/>
      <text class="s3b1b-label s3b1b-highlight" x="140" y="120" font-size="24">c²</text>
    </g>
  </svg>

  <!-- Final formula with glow -->
  <div class="fragment" data-fragment-index="5" style="margin-top: 10px;">
    <span style="color: #4ecdc4; font-size: 1.4em; font-family: 'CMU Serif', Georgia, serif;
                 text-shadow: 0 0 10px rgba(78, 205, 196, 0.5);">
      $$a^2 + b^2 = c^2$$
    </span>
  </div>

  <aside class="notes">
    3b1b 风格：深色背景上逐步画出几何图形。先画三角形，再依次画三个正方形，最后亮出公式。
  </aside>
</section>
```

**要点**：
- `data-background-color="#1a1a2e"` 设置深色背景。
- 所有 SVG 路径使用 `pathLength="1"` + CSS `stroke-dasharray/offset` 实现绘入。
- `fragment custom` 类配合 `.visible` 触发动画。
- 网格背景使用 SVG `<pattern>` 而非图片。
- 辉光效果 `drop-shadow` 用于强调最终结论。

---

### 模式 12：path-trace — 3b1b 风格路径追踪

多步 SVG 路径追踪，用于流程图和神经网络等复杂图形的逐步绘制。每组节点+箭头使用独立的 fragment 索引，实现"先画节点，再画连线"的分步构建效果。

**使用场景**：神经网络结构图、算法流程图、信号流图、电路图的逐步构建讲解。

```html
<section data-background-color="#1a1a2e">
  <style>
    .path-trace path,
    .path-trace line,
    .path-trace circle {
      stroke-dasharray: 1;
      stroke-dashoffset: 1;
      fill: none;
      transition: none;
    }
    .path-trace.visible path,
    .path-trace.visible line,
    .path-trace.visible circle {
      animation: path-draw 1.2s ease forwards;
    }
    @keyframes path-draw {
      to { stroke-dashoffset: 0; }
    }
    .path-trace-fill {
      opacity: 0;
      transition: none;
    }
    .path-trace-fill.visible {
      animation: path-fill-in 0.5s ease 1s forwards;
    }
    @keyframes path-fill-in {
      to { opacity: 1; }
    }
    .path-label {
      fill: #b0b0b0;
      font-family: 'CMU Serif', Georgia, serif;
      font-size: 13px;
      opacity: 0;
      transition: none;
    }
    .path-label.visible {
      animation: path-fill-in 0.4s ease 1.2s forwards;
    }
  </style>

  <h2 style="color: #e0e0e0; font-family: 'CMU Serif', Georgia, serif;">前馈神经网络</h2>

  <svg viewBox="0 0 800 450" style="max-width: 95%; height: auto;">
    <!-- Grid -->
    <defs>
      <pattern id="gridTrace" width="20" height="20" patternUnits="userSpaceOnUse">
        <path d="M 20 0 L 0 0 0 20" fill="none" stroke="rgba(255,255,255,0.04)" stroke-width="0.5"/>
      </pattern>
    </defs>
    <rect width="800" height="450" fill="url(#gridTrace)"/>

    <!-- Step 1: Input layer — draw circles -->
    <g class="fragment custom path-trace" data-fragment-index="1">
      <circle cx="100" cy="120" r="30" pathLength="1" stroke="#3498db" stroke-width="2"/>
      <circle cx="100" cy="225" r="30" pathLength="1" stroke="#3498db" stroke-width="2"/>
      <circle cx="100" cy="330" r="30" pathLength="1" stroke="#3498db" stroke-width="2"/>
    </g>
    <g class="fragment custom path-label" data-fragment-index="1">
      <text x="100" y="410" text-anchor="middle" fill="#3498db" font-size="14">输入层</text>
      <text x="100" y="125" text-anchor="middle">x₁</text>
      <text x="100" y="230" text-anchor="middle">x₂</text>
      <text x="100" y="335" text-anchor="middle">x₃</text>
    </g>

    <!-- Step 2: Connections input → hidden -->
    <g class="fragment custom path-trace" data-fragment-index="2">
      <!-- x1 to hidden -->
      <line x1="130" y1="120" x2="270" y2="110" pathLength="1" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
      <line x1="130" y1="120" x2="270" y2="225" pathLength="1" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
      <line x1="130" y1="120" x2="270" y2="340" pathLength="1" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
      <!-- x2 to hidden -->
      <line x1="130" y1="225" x2="270" y2="110" pathLength="1" stroke="rgba(255,255,255,0.25)" stroke-width="1.5"/>
      <line x1="130" y1="225" x2="270" y2="225" pathLength="1" stroke="rgba(255,255,255,0.25)" stroke-width="1.5"/>
      <line x1="130" y1="225" x2="270" y2="340" pathLength="1" stroke="rgba(255,255,255,0.25)" stroke-width="1.5"/>
      <!-- x3 to hidden -->
      <line x1="130" y1="330" x2="270" y2="110" pathLength="1" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
      <line x1="130" y1="330" x2="270" y2="225" pathLength="1" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
      <line x1="130" y1="330" x2="270" y2="340" pathLength="1" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
    </g>

    <!-- Step 3: Hidden layer 1 -->
    <g class="fragment custom path-trace" data-fragment-index="3">
      <circle cx="300" cy="110" r="30" pathLength="1" stroke="#e74c3c" stroke-width="2"/>
      <circle cx="300" cy="225" r="30" pathLength="1" stroke="#e74c3c" stroke-width="2"/>
      <circle cx="300" cy="340" r="30" pathLength="1" stroke="#e74c3c" stroke-width="2"/>
    </g>
    <g class="fragment custom path-label" data-fragment-index="3">
      <text x="300" y="410" text-anchor="middle" fill="#e74c3c" font-size="14">隐藏层 1</text>
    </g>

    <!-- Step 4: Connections hidden1 → hidden2 -->
    <g class="fragment custom path-trace" data-fragment-index="4">
      <line x1="330" y1="110" x2="470" y2="150" pathLength="1" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>
      <line x1="330" y1="110" x2="470" y2="300" pathLength="1" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>
      <line x1="330" y1="225" x2="470" y2="150" pathLength="1" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>
      <line x1="330" y1="225" x2="470" y2="300" pathLength="1" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>
      <line x1="330" y1="340" x2="470" y2="150" pathLength="1" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>
      <line x1="330" y1="340" x2="470" y2="300" pathLength="1" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>
    </g>

    <!-- Step 5: Hidden layer 2 -->
    <g class="fragment custom path-trace" data-fragment-index="5">
      <circle cx="500" cy="150" r="30" pathLength="1" stroke="#f39c12" stroke-width="2"/>
      <circle cx="500" cy="300" r="30" pathLength="1" stroke="#f39c12" stroke-width="2"/>
    </g>
    <g class="fragment custom path-label" data-fragment-index="5">
      <text x="500" y="410" text-anchor="middle" fill="#f39c12" font-size="14">隐藏层 2</text>
    </g>

    <!-- Step 6: Connection hidden2 → output + output node -->
    <g class="fragment custom path-trace" data-fragment-index="6">
      <line x1="530" y1="150" x2="670" y2="225" pathLength="1" stroke="rgba(255,255,255,0.3)" stroke-width="2"/>
      <line x1="530" y1="300" x2="670" y2="225" pathLength="1" stroke="rgba(255,255,255,0.3)" stroke-width="2"/>
      <circle cx="700" cy="225" r="30" pathLength="1" stroke="#2ecc71" stroke-width="2.5"/>
    </g>
    <g class="fragment custom path-label" data-fragment-index="6">
      <text x="700" y="410" text-anchor="middle" fill="#2ecc71" font-size="14">输出层</text>
      <text x="700" y="230" text-anchor="middle">ŷ</text>
    </g>
  </svg>

  <aside class="notes">
    逐层构建神经网络：先画输入节点，再画连线（权重），然后画隐藏层，重复到输出层。线的粗细和透明度暗示权重大小。
  </aside>
</section>
```

**要点**：
- 节点（circle）和连线（line）分开放在不同 fragment 中，实现"先连线再亮节点"或"先节点再连线"。
- 线的 `stroke-width` 和 `opacity` 可以暗示权重大小。
- `path-label` 类延迟出现（CSS animation-delay），比路径绘制稍晚。
- 可以扩展为 RNN/Transformer 等更复杂的网络结构。

---

### 模式 13：data-impact — Paperclip 风格数据冲击

大数字 + 计数动画 + 趋势指示器 + 来源引用。借鉴 Vox/Paperclip 的"数据冲击"风格，用一个巨大的数字震撼观众，配合简洁的上下文解释。使用 CSS `@property` 实现纯 CSS 计数动画。

**使用场景**：关键统计数据展示、研究结论的数字化呈现、"一个数字说明一切"的戏剧化表达。

```html
<section data-background-color="#f5f5f5">
  <style>
    @property --num-impact {
      syntax: "<integer>";
      inherits: false;
      initial-value: 0;
    }
    .data-impact-number {
      --num-impact: 0;
      font-size: 6em;
      font-weight: 900;
      font-family: 'DIN Alternate', 'Arial Black', sans-serif;
      color: #1a1a2e;
      line-height: 1;
      transition: --num-impact 2s ease-out;
      counter-reset: impact var(--num-impact);
    }
    .data-impact-number::after {
      content: counter(impact);
    }
    .data-impact-number.visible {
      --num-impact: 847;
    }
    .data-impact-unit {
      font-size: 2em;
      font-weight: 300;
      color: #666;
      margin-left: 8px;
    }
    .data-impact-trend {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 16px;
      border-radius: 20px;
      font-size: 1.2em;
      font-weight: 600;
    }
    .data-impact-trend.up {
      background: rgba(46, 204, 113, 0.15);
      color: #27ae60;
    }
    .data-impact-trend.down {
      background: rgba(231, 76, 60, 0.15);
      color: #c0392b;
    }
    .data-impact-context {
      color: #555;
      font-size: 1.1em;
      max-width: 600px;
      margin: 0 auto;
      line-height: 1.6;
    }
    .data-impact-source {
      color: #999;
      font-size: 0.75em;
      margin-top: 30px;
      font-style: italic;
    }
  </style>

  <p style="color: #888; font-size: 0.9em; text-transform: uppercase; letter-spacing: 3px; margin-bottom: 5px;">
    全球每年
  </p>

  <!-- Big number with counting animation -->
  <div class="fragment custom data-impact-number" data-fragment-index="1"></div>
  <span class="fragment fade-in data-impact-unit" data-fragment-index="1">万吨</span>

  <p style="color: #1a1a2e; font-size: 1.6em; font-weight: 600; margin-top: 10px;">
    塑料流入海洋
  </p>

  <!-- Trend indicator -->
  <div class="fragment fade-up" data-fragment-index="2" style="margin-top: 20px;">
    <span class="data-impact-trend up">
      <svg width="16" height="16" viewBox="0 0 16 16"><path d="M8 3l6 8H2z" fill="currentColor"/></svg>
      较十年前增长 32%
    </span>
  </div>

  <!-- Context -->
  <p class="fragment fade-up data-impact-context" data-fragment-index="3">
    相当于每分钟一辆垃圾车的塑料倒入大海。按当前速度，到 2050 年海洋中的塑料将超过鱼类总重量。
  </p>

  <!-- Source citation -->
  <p class="fragment fade-in data-impact-source" data-fragment-index="4">
    数据来源：Ellen MacArthur Foundation, 2024 · UNEP Global Plastics Report
  </p>

  <aside class="notes">
    先让数字从 0 滚动到 847，制造冲击。然后展示趋势（在恶化），再给上下文解释这个数字意味着什么。最后附来源增加可信度。
  </aside>
</section>
```

**要点**：
- CSS `@property` 让浏览器能对自定义属性做数值过渡，实现纯 CSS 计数器。
- 修改 `.data-impact-number.visible` 中的 `--num-impact` 值来设置目标数字。
- 趋势指示器 `.up`（绿色上箭头）或 `.down`（红色下箭头）。
- 浅色背景 `#f5f5f5` 让深色数字更醒目（Paperclip 风格）。
- 来源引用放在最底部，小字斜体，增加可信度但不抢风头。

---

### 模式 14：info-comparison — Paperclip 风格数据对比

数据驱动的并排对比，使用动画条形图和指标数字。这是**模式 6（comparison）的数据驱动变体**——模式 6 用文本/列表进行定性对比，本模式用数字条形图进行定量对比。

> **与模式 6 的关系**：模式 6 `comparison` 适合定性对比（文字优缺点）；本模式 `info-comparison` 适合定量对比（数字指标、百分比）。两者可以在同一演示中配合使用。

**使用场景**：技术方案的性能对比、产品指标 PK、实验结果可视化对比。

```html
<section data-background-color="#f5f5f5">
  <style>
    .info-cmp-title {
      color: #1a1a2e;
      font-size: 1.8em;
      font-weight: 700;
      margin-bottom: 30px;
    }
    .info-cmp-container {
      display: flex;
      gap: 60px;
      justify-content: center;
      align-items: flex-start;
    }
    .info-cmp-card {
      flex: 1;
      max-width: 380px;
      text-align: center;
    }
    .info-cmp-card h3 {
      font-size: 1.3em;
      margin-bottom: 20px;
    }
    .info-cmp-metric {
      margin: 12px 0;
      text-align: left;
    }
    .info-cmp-metric-label {
      font-size: 0.85em;
      color: #666;
      margin-bottom: 4px;
    }
    .info-cmp-bar-bg {
      background: #e0e0e0;
      border-radius: 6px;
      height: 28px;
      position: relative;
      overflow: hidden;
    }
    .info-cmp-bar {
      height: 100%;
      border-radius: 6px;
      width: 0%;
      transition: width 1.2s ease-out;
      display: flex;
      align-items: center;
      justify-content: flex-end;
      padding-right: 8px;
      font-size: 0.8em;
      font-weight: 700;
      color: white;
    }
    .info-cmp-bar.visible {
      /* width set via inline style */
    }
    .info-cmp-bar.bar-a { background: linear-gradient(90deg, #e74c3c, #c0392b); }
    .info-cmp-bar.bar-b { background: linear-gradient(90deg, #2ecc71, #27ae60); }
    .info-cmp-verdict {
      margin-top: 30px;
      padding: 12px 24px;
      background: rgba(46, 204, 113, 0.1);
      border-left: 4px solid #2ecc71;
      border-radius: 4px;
      color: #1a1a2e;
      font-size: 1.1em;
      text-align: left;
    }
  </style>

  <div class="info-cmp-title">React vs Vue：性能基准</div>

  <div class="info-cmp-container">
    <!-- Card A -->
    <div class="fragment fade-right info-cmp-card" data-fragment-index="1">
      <h3 style="color: #e74c3c;">React 19</h3>

      <div class="info-cmp-metric">
        <div class="info-cmp-metric-label">首次渲染 (ms)</div>
        <div class="info-cmp-bar-bg">
          <div class="fragment custom info-cmp-bar bar-a" data-fragment-index="3"
               style="--target-width: 72%;">
            142ms
          </div>
        </div>
      </div>

      <div class="info-cmp-metric">
        <div class="info-cmp-metric-label">更新 10k 行 (ms)</div>
        <div class="info-cmp-bar-bg">
          <div class="fragment custom info-cmp-bar bar-a" data-fragment-index="3"
               style="--target-width: 85%;">
            312ms
          </div>
        </div>
      </div>

      <div class="info-cmp-metric">
        <div class="info-cmp-metric-label">Bundle Size (KB)</div>
        <div class="info-cmp-bar-bg">
          <div class="fragment custom info-cmp-bar bar-a" data-fragment-index="3"
               style="--target-width: 65%;">
            42KB
          </div>
        </div>
      </div>
    </div>

    <!-- Card B -->
    <div class="fragment fade-left info-cmp-card" data-fragment-index="2">
      <h3 style="color: #2ecc71;">Vue 3</h3>

      <div class="info-cmp-metric">
        <div class="info-cmp-metric-label">首次渲染 (ms)</div>
        <div class="info-cmp-bar-bg">
          <div class="fragment custom info-cmp-bar bar-b" data-fragment-index="3"
               style="--target-width: 58%;">
            114ms
          </div>
        </div>
      </div>

      <div class="info-cmp-metric">
        <div class="info-cmp-metric-label">更新 10k 行 (ms)</div>
        <div class="info-cmp-bar-bg">
          <div class="fragment custom info-cmp-bar bar-b" data-fragment-index="3"
               style="--target-width: 62%;">
            228ms
          </div>
        </div>
      </div>

      <div class="info-cmp-metric">
        <div class="info-cmp-metric-label">Bundle Size (KB)</div>
        <div class="info-cmp-bar-bg">
          <div class="fragment custom info-cmp-bar bar-b" data-fragment-index="3"
               style="--target-width: 48%;">
            33KB
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Verdict -->
  <div class="fragment fade-up info-cmp-verdict" data-fragment-index="4">
    <strong>结论：</strong>Vue 3 在轻量场景更优，React 19 在复杂交互中生态更完善。选择取决于团队技术栈。
  </div>

  <aside class="notes">
    先展示 React 数据，再展示 Vue 数据，然后条形图同时动画展开，最后给结论。条形图让观众一眼看出差异。
  </aside>
</section>
```

**要点**：
- 条形图使用 `fragment custom` + CSS `width` 过渡实现动画展开。
- 在幻灯片的 `<script>` 或 Reveal 配置中，需要在 `.visible` 时将 `width` 设为 `var(--target-width)`。或者直接在 `.info-cmp-bar.visible` CSS 中硬编码各条的宽度。
- 浅背景 + 鲜明色彩条形图，Paperclip/Vox 数据新闻风格。
- 与**模式 6**互补：6 做定性对比，14 做定量对比。

---

### 模式 15：hand-drawn-diagram — Excalidraw 风格手绘概念图

使用 SVG `feTurbulence` 滤镜让规整图形呈现手绘、粗糙的线条质感。搭配暖白背景和柔和色彩，营造"白板上随手画"的亲切感。

**使用场景**：概念关系图、思维导图、非正式的架构草图、头脑风暴成果展示。

```html
<section data-background-color="#fffef9">
  <style>
    .hand-drawn-text {
      font-family: 'Segoe Print', 'Comic Sans MS', 'Caveat', cursive;
      fill: #333;
    }
  </style>

  <h2 style="font-family: 'Segoe Print', 'Comic Sans MS', cursive; color: #333;">
    敏捷开发核心概念
  </h2>

  <svg viewBox="0 0 800 500" style="max-width: 90%; height: auto;">
    <defs>
      <!-- Hand-drawn filter: adds wobbly distortion -->
      <filter id="handdrawn" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="turbulence" baseFrequency="0.02" numOctaves="3" seed="2" result="noise"/>
        <feDisplacementMap in="SourceGraphic" in2="noise" scale="2.5" xChannelSelector="R" yChannelSelector="G"/>
      </filter>
    </defs>

    <!-- Central concept -->
    <g class="fragment" data-fragment-index="1">
      <ellipse cx="400" cy="250" rx="100" ry="55" fill="#ffeaa7" stroke="#333" stroke-width="2.5"
               filter="url(#handdrawn)"/>
      <text class="hand-drawn-text" x="400" y="245" text-anchor="middle" font-size="20" font-weight="bold">敏捷</text>
      <text class="hand-drawn-text" x="400" y="270" text-anchor="middle" font-size="16">Agile</text>
    </g>

    <!-- Branch 1: Scrum -->
    <g class="fragment" data-fragment-index="2">
      <line x1="330" y1="210" x2="180" y2="110" stroke="#333" stroke-width="2" filter="url(#handdrawn)"/>
      <rect x="90" y="65" width="160" height="70" rx="12" fill="#74b9ff" stroke="#333" stroke-width="2"
            filter="url(#handdrawn)"/>
      <text class="hand-drawn-text" x="170" y="100" text-anchor="middle" font-size="18" font-weight="bold">Scrum</text>
      <text class="hand-drawn-text" x="170" y="120" text-anchor="middle" font-size="13">Sprint 迭代</text>
    </g>

    <!-- Branch 2: Kanban -->
    <g class="fragment" data-fragment-index="3">
      <line x1="470" y1="210" x2="620" y2="110" stroke="#333" stroke-width="2" filter="url(#handdrawn)"/>
      <rect x="540" y="65" width="160" height="70" rx="12" fill="#a29bfe" stroke="#333" stroke-width="2"
            filter="url(#handdrawn)"/>
      <text class="hand-drawn-text" x="620" y="100" text-anchor="middle" font-size="18" font-weight="bold">Kanban</text>
      <text class="hand-drawn-text" x="620" y="120" text-anchor="middle" font-size="13">流式看板</text>
    </g>

    <!-- Branch 3: XP -->
    <g class="fragment" data-fragment-index="4">
      <line x1="330" y1="290" x2="180" y2="390" stroke="#333" stroke-width="2" filter="url(#handdrawn)"/>
      <rect x="80" y="365" width="180" height="70" rx="12" fill="#55efc4" stroke="#333" stroke-width="2"
            filter="url(#handdrawn)"/>
      <text class="hand-drawn-text" x="170" y="400" text-anchor="middle" font-size="18" font-weight="bold">XP</text>
      <text class="hand-drawn-text" x="170" y="420" text-anchor="middle" font-size="13">结对编程 · TDD</text>
    </g>

    <!-- Branch 4: Lean -->
    <g class="fragment" data-fragment-index="5">
      <line x1="470" y1="290" x2="620" y2="390" stroke="#333" stroke-width="2" filter="url(#handdrawn)"/>
      <rect x="540" y="365" width="160" height="70" rx="12" fill="#fd79a8" stroke="#333" stroke-width="2"
            filter="url(#handdrawn)"/>
      <text class="hand-drawn-text" x="620" y="400" text-anchor="middle" font-size="18" font-weight="bold">Lean</text>
      <text class="hand-drawn-text" x="620" y="420" text-anchor="middle" font-size="13">消除浪费</text>
    </g>
  </svg>

  <aside class="notes">
    手绘风格让概念图看起来更亲切，像是在白板上随手画的。先展示核心概念，再逐步延伸到各个分支方法论。
  </aside>
</section>
```

**要点**：
- `feTurbulence` + `feDisplacementMap` 组合产生手绘抖动效果。
- `baseFrequency` 控制抖动频率（越小越自然），`scale` 控制位移程度（2-3 为宜）。
- 背景 `#fffef9`（暖白）+ 手写体字体 + 柔和色彩 = Excalidraw 质感。
- `filter="url(#handdrawn)"` 应用在形状元素上，文字不加滤镜以保持可读性。
- 每个分支是一个 fragment，逐步展开概念图。

---

### 模式 16：annotation-reveal — Excalidraw 风格手绘标注

在已有内容上"画"出手绘风格的圈画、下划线、高亮标注。使用 SVG 椭圆/路径 + `pathLength="1"` 实现标注的绘入动画，仿佛有人拿着笔在幻灯片上圈重点。

**使用场景**：代码审查标注、文本重点圈画、错误标记与纠正、考试题目评注。

```html
<section data-background-color="#fffef9">
  <style>
    /* Hand-drawn annotation draw-in */
    .anno-draw ellipse,
    .anno-draw path,
    .anno-draw line {
      stroke-dasharray: 1;
      stroke-dashoffset: 1;
      fill: none;
      transition: none;
    }
    .anno-draw.visible ellipse,
    .anno-draw.visible path,
    .anno-draw.visible line {
      animation: anno-draw-in 0.8s ease forwards;
    }
    @keyframes anno-draw-in {
      to { stroke-dashoffset: 0; }
    }

    .anno-text {
      font-family: 'Segoe Print', 'Comic Sans MS', 'Caveat', cursive;
      opacity: 0;
      transition: none;
    }
    .anno-text.visible {
      animation: anno-text-in 0.4s ease 0.7s forwards;
    }
    @keyframes anno-text-in {
      to { opacity: 1; }
    }
  </style>

  <h2 style="font-family: 'Segoe Print', 'Comic Sans MS', cursive; color: #333;">
    关键发现
  </h2>

  <div style="position: relative; max-width: 700px; margin: 0 auto; text-align: left;
              font-size: 1.1em; line-height: 2; color: #333;">

    <p>
      实验表明，<span style="position: relative; display: inline;">
        预训练模型的规模
        <!-- Annotation 1: Circle around key phrase -->
        <svg class="fragment custom anno-draw" data-fragment-index="1"
             viewBox="0 0 200 50" preserveAspectRatio="none"
             style="position: absolute; top: -8px; left: -10px; width: calc(100% + 20px); height: calc(100% + 16px); pointer-events: none;">
          <defs>
            <filter id="annoFilter1" x="-5%" y="-5%" width="110%" height="110%">
              <feTurbulence type="turbulence" baseFrequency="0.03" numOctaves="2" seed="5"/>
              <feDisplacementMap in="SourceGraphic" in2="result" scale="1.5" xChannelSelector="R" yChannelSelector="G"/>
            </filter>
          </defs>
          <ellipse cx="100" cy="25" rx="96" ry="22"
                   pathLength="1" stroke="#e74c3c" stroke-width="2.5" stroke-linecap="round"
                   filter="url(#annoFilter1)"/>
        </svg>
      </span>
      与下游任务性能呈对数关系。
    </p>

    <p style="margin-top: 15px;">
      当参数量突破 <strong>100 亿</strong>
      <!-- Annotation 2: Underline -->
      <svg class="fragment custom anno-draw" data-fragment-index="2"
           viewBox="0 0 100 15" preserveAspectRatio="none"
           style="position: absolute; left: 0; bottom: -2px; width: 80px; height: 12px; pointer-events: none;">
        <path d="M 5 8 Q 25 3, 50 9 Q 75 15, 95 6"
              pathLength="1" stroke="#e67e22" stroke-width="3" stroke-linecap="round"
              fill="none"/>
      </svg>
      时，出现涌现能力（Emergent Abilities）。
    </p>

    <p style="margin-top: 15px;">
      小模型在这些任务上的表现接近随机。
      <!-- Annotation 3: Strikethrough / cross-out -->
      <svg class="fragment custom anno-draw" data-fragment-index="3"
           viewBox="0 0 400 30" preserveAspectRatio="none"
           style="position: absolute; top: 50%; left: 0; width: 100%; height: 30px; transform: translateY(-50%); pointer-events: none;">
        <line x1="5" y1="15" x2="395" y2="15"
              pathLength="1" stroke="#e74c3c" stroke-width="2.5" stroke-linecap="round"/>
      </svg>
    </p>

    <!-- Annotation 4: Margin note (hand-drawn arrow + text) -->
    <svg class="fragment custom anno-draw" data-fragment-index="4"
         viewBox="0 0 150 80"
         style="position: absolute; right: -170px; top: 10px; width: 150px; height: 80px;">
      <path d="M 5 60 Q 30 10, 70 15 Q 110 20, 130 5"
            pathLength="1" stroke="#3498db" stroke-width="2" stroke-linecap="round"
            fill="none" marker-end="url(#annoArrow)"/>
      <defs>
        <marker id="annoArrow" viewBox="0 0 10 10" refX="9" refY="5"
                markerWidth="5" markerHeight="5" orient="auto-start-reverse">
          <path d="M 0 0 L 10 5 L 0 10 z" fill="#3498db"/>
        </marker>
      </defs>
    </svg>
    <span class="fragment custom anno-text" data-fragment-index="4"
          style="position: absolute; right: -180px; top: -15px;
                 font-family: 'Segoe Print', 'Comic Sans MS', cursive;
                 color: #3498db; font-size: 0.85em; white-space: nowrap;">
      Scaling Law!
    </span>
  </div>

  <aside class="notes">
    像老师批改作业一样：先圈出关键词，再划重点数字，然后划掉不成立的说法，最后在旁边写批注。每个标注动画"画入"，增强临场感。
  </aside>
</section>
```

**要点**：
- 标注层使用 `position: absolute` + `pointer-events: none` 覆盖在文字上方。
- 椭圆圈画：`<ellipse>` + `pathLength="1"` 实现绘入。
- 波浪下划线：`<path>` 用贝塞尔曲线模拟手绘下划线。
- 划删线：`<line>` 横穿文字表示否定。
- 旁注箭头：`<path>` + `marker-end` 指向旁边的文字批注。
- `feTurbulence` 滤镜可选——加上更像手绘，不加则更干净。

---

## 模式 17：article-section — 文章段落保真（v1.8 新增）

文章模式专用。忠实呈现文章原文段落，配合原文图片。保留作者的表达方式，仅做适度精简。与 progressive-reveal 的区别：不要求提炼为 3 条要点，允许保留较长的文字段落（通过演讲者备注承载完整原文）。

**使用场景**：文章模式中，原文段落内容较丰富但不适合强行提炼为要点列表时。

### 17a. 纯文字段落

```html
<section>
  <h2 class="fragment blur-in" data-fragment-index="0">章节标题</h2>
  <p class="fragment fade-up" data-fragment-index="1"
     style="text-align: left; max-width: 700px; margin: 0 auto; line-height: 1.8; font-size: 1em;">
    保留原文核心表达的精炼段落。控制在 2 行以内（约 60 中文字）。
    如原文更长，将核心观点提取到此处，完整原文放演讲者备注。
  </p>
  <p class="fragment fade-up" data-fragment-index="2"
     style="text-align: center; margin-top: 20px; color: #495057; font-size: 0.85em;">
    — 补充说明或出处
  </p>
  <aside class="notes">
    这里放置原文的完整段落，供演讲者参考。
    演讲者可以根据这些内容自由发挥，不必逐字念幻灯片上的精炼版本。
  </aside>
</section>
```

### 17b. 图文并排（保留原文图片）

```html
<section>
  <h2 class="fragment blur-in" data-fragment-index="0">章节标题</h2>
  <div style="display: flex; align-items: center; gap: 30px; max-width: 850px; margin: 0 auto;">
    <div class="fragment fade-right" data-fragment-index="1" style="flex: 1;">
      <p style="text-align: left; line-height: 1.8; font-size: 0.95em;">
        原文段落的精炼表达，保留作者的关键措辞和比喻。
      </p>
    </div>
    <div class="fragment fade-left" data-fragment-index="2" style="flex: 0 0 40%;">
      <img src="images/article-img-01.jpg"
           style="border-radius: 8px; max-width: 100%; box-shadow: 0 4px 12px rgba(0,0,0,0.1);"
           alt="原文配图描述" />
      <p style="font-size: 0.75em; color: #888; text-align: center; margin-top: 8px;">
        图片说明（如原文有）
      </p>
    </div>
  </div>
  <aside class="notes">
    完整原文段落 + 图片上下文说明。
  </aside>
</section>
```

### 17c. 引用 + 作者评论

```html
<section>
  <h2 class="fragment blur-in" data-fragment-index="0">章节标题</h2>
  <blockquote class="fragment scale-in" data-fragment-index="1"
              style="max-width: 650px; margin: 20px auto; font-size: 1.05em; border-left: 4px solid #2a76dd;">
    <p>"原文中的引用或金句，保持原始措辞不变。"</p>
    <footer style="font-size: 0.8em; color: #666;">— 引用来源</footer>
  </blockquote>
  <p class="fragment fade-up" data-fragment-index="2"
     style="max-width: 650px; margin: 15px auto 0; text-align: left; color: #495057; font-size: 0.9em;">
    作者对这段引用的评论或分析（保留原文表达）。
  </p>
  <aside class="notes">
    完整上下文和讲解要点。
  </aside>
</section>
```

**要点**：
- 允许段落文字比 progressive-reveal 更长（但仍需控制在 2 行以内）
- 完整原文放 `<aside class="notes">` 而非幻灯片正文
- 图文并排时图片占比 ≤40%，文字占比 ≥60%
- 保留原文的引用、比喻、举例——不替换为自己的表达

---

## 模式组合指南

| 演示场景 | 推荐模式组合 |
|----------|-------------|
| 论文汇报 | title → progressive-reveal(背景) → diagram-build(方法) → math-derivation(理论) → image-showcase(结果) → comparison(对比) → summary |
| 技术分享 | title → progressive-reveal(问题) → auto-animate-sequence(架构) → code-walkthrough(实现) → hub-spoke(系统全貌) → summary |
| 教学课件 | title → progressive-reveal(大纲) → auto-animate-sequence(概念构建) → math-derivation(推导) → code-walkthrough(实现) → summary |
| 方案汇报 | title → progressive-reveal(现状) → comparison(方案对比) → diagram-build(推荐方案) → progressive-reveal(计划) → summary |
| 科学教育 | title → data-impact(震撼数据) → progressive-reveal(核心概念) → math-blackboard(公式推导) → path-trace(网络/流程) → hand-drawn-diagram(概念关系) → annotation-reveal(重点标注) → comparison(方案对比) → summary |
| **文章演讲** | title → article-section(§1) → **hand-drawn-diagram**(概念关系) → progressive-reveal(§2) → **data-impact**(关键数字) → image-showcase(原图) → **diagram-build**(流程/架构 SVG) → article-section(§3) → **annotation-reveal**(圈画重点) → summary（按原文顺序，穿插增强视觉元素，禁止连续 5 张纯文字） |
