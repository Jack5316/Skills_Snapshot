# 技术规则与验证清单

> **加载时机**：Phase 2 生成 HTML 时 + Phase 3 验证时必须加载。
> 涵盖：Fragment 规则与逐步揭示、动画效果目录、字体/对比度/溢出安全、SVG 规则、Auto-animate、代码步进、布局辅助类、已知限制、全部验证清单。

---

## Fragment 动画

- 每个需要分步展示的元素添加 `class="fragment"` + `data-fragment-index="N"`
- fragment 索引从 0 或 1 开始，必须连续，不可跳号
- 同一 index 的多个 fragment 同时出现

## ⚠️ 逐步揭示：每次只展示一个变化（必须遵守）

**核心原则**：每次点击只展示**一个概念变化**，让观众有时间消化。不怕步骤多，怕的是一次变化太多让观众跟不上。

**Fragment 数量**：不设上限。一张幻灯片可以有 5-7 个甚至更多 fragment（包括标题 blur-in、列表项逐条、SVG 构建步骤、结论 badge 等所有元素类型）。宁可多点几下翻页器，也不要一次塞太多变化。注意：fragment 数量不等于列表项数量——一张 3 条列表项的幻灯片，加上标题和结论 badge，总 fragment 可达 5-6 个。

| 场景 | ✅ 正确做法 | ❌ 错误做法 |
|------|-----------|-----------|
| 列表 3 条要点 | 每条 `<li>` 一个 fragment，逐条出现 | 3 条同时出现 |
| SVG 图表 4 个节点 | 每个节点一个 fragment，逐步构建 | 所有节点一起出现 |
| 条形图 3 条数据 | 所有 bar 同一 fragment（因为是同一数据集的对比） | 每条 bar 单独点击（过度拆分） |
| 公式 + 解释 | 公式一个 fragment，解释一个 fragment | 公式和解释同时出现 |

**例外**：同一数据集的多条 bar（如 BLEU 分数对比）可以在同一 fragment 内用 `transition-delay` 依次展开，因为它们构成一个完整的对比单元。

```html
<!-- 每个元素一个 fragment，各自的动画类型 -->
<li class="fragment slide-left" data-fragment-index="0">第一要点</li>
<li class="fragment slide-left" data-fragment-index="1">第二要点</li>
<li class="fragment slide-left" data-fragment-index="2">第三要点</li>
```

## 丰富动画效果（继承 Remotion video）

每张幻灯片的入场动画应**多样化**，不能全用 `fade-up`。使用 Reveal.js 自定义 fragment class + CSS transition 实现：

```css
/* 全局慢速过渡（0.8s） */
.reveal .slides section .fragment { transition: all 0.8s ease-out; }

/* 模糊淡入 */
.reveal .fragment.blur-in { filter: blur(12px); transform: scale(1.05); }
.reveal .fragment.blur-in.visible { filter: blur(0); transform: none; }

/* 缩放入场（带弹性） */
.reveal .fragment.scale-in { transform: scale(0.5); transition-timing-function: cubic-bezier(0.34, 1.56, 0.64, 1); }
.reveal .fragment.scale-in.visible { transform: none; }

/* 从左滑入 */
.reveal .fragment.slide-left { transform: translateX(-50px); }
.reveal .fragment.slide-left.visible { transform: none; }

/* 从右滑入 */
.reveal .fragment.slide-right { transform: translateX(50px); }
.reveal .fragment.slide-right.visible { transform: none; }

/* 弹入（带回弹） */
.reveal .fragment.bounce-in { transform: scale(0.3); transition-timing-function: cubic-bezier(0.175, 0.885, 0.32, 1.275); }
.reveal .fragment.bounce-in.visible { transform: none; }
```

**动画分配指南**：

| 元素类型 | 推荐 fragment class | 说明 |
|----------|---------|------|
| 标题 | `blur-in` 或 `scale-in` | 柔和聚焦 |
| 列表项 | `slide-left` 或 `fade-up` | 逐条出现 |
| SVG 图表节点 | `fade-up`（在 `<g>` 上） | 逐步构建 |
| SVG 连线/箭头 | `fade-up` | 跟随目标节点 |
| 数据卡片 | `scale-in` 或 `bounce-in` | 突出强调 |
| Badge 标签 | `bounce-in` | 活泼感 |
| 大数字 | `scale-in` + JS 计数动画 | 数字增长效果 |
| 说明文字 | `fade-up` 或 `slide-right` | 补充信息 |
| 结论/总结 | `bounce-in` | 收尾强调 |

**SVG 内使用 fragment**：SVG `<g>` 元素直接添加 `class="fragment fade-up" data-fragment-index="N"`，每个概念节点一个 fragment。

## Fragment 类型安全规则

| Fragment 类型 | 安全使用场景 | ⚠️ 危险场景 |
|--------------|-------------|-------------|
| `fade-up` / `fade-in` | 任何元素 | 无 |
| `fade-right` / `fade-left` | 任何元素 | 无 |
| `zoom-in` | 短文本、图标、badge | 无 |
| `highlight-blue` / `highlight-red` | 短文本 | 无 |
| **`grow`** | **仅限**短文本（≤10字）、数字、图标 | **❌ 长文本 `<li>`、段落、多行内容** |
| `shrink` | 短文本 | 长文本 |

**⚠️ `grow` 溢出风险**：`grow` 会将元素缩放至 1.2x-1.5x，如果应用于包含多行文字的 `<li>` 或 `<p>`，放大后会超出 slide 可视区域，导致内容溢出到屏幕外。

**安全替代**：需要强调效果时，用 `fade-up` + CSS `font-weight: bold` 或 `highlight-blue` 代替 `grow`。

---

## 最小字体规则（浅色主题尤其重要）

| 元素类型 | 最小 font-size | 说明 |
|----------|---------------|------|
| 正文/列表 | `0.8em` | `0.7em` 以下在投影仪上难以辨认 |
| 副标题/标注 | `0.8em` | 不使用 `0.6em`、`0.7em` |
| 大数字后缀（如 "/21"） | `0.5em` | 不使用 `0.4em` |
| 表格 | `0.78em` | 表格本身就密集，不能再缩小 |
| SVG 文字 | `12px` | `font-size="9"` / `"10"` 太小 |

**⚠️ 常见错误**：为了"不抢主体"而把注释文字缩到 `0.6em`、`0.7em`，结果投影仪上完全看不清。

## Quarto Light 对比度要求（WCAG AA ≥4.5:1）

在白色背景（`#ffffff`）上，所有文字颜色必须满足对比度要求。参照 `references/theme-presets.md` 中的安全色板。

| 用途 | ❌ 不合格 | ✅ 合格替代 | 对比度 |
|------|----------|------------|--------|
| 次要文字 | `#6c757d` (4.6:1 边缘) | `#495057` (7.0:1) | 大幅改善 |
| 警告/黄色 | `#b8860b` (3.7:1 ❌) | `#7a5f00` (5.6:1) | 合格 |
| 成功/绿色 | `#28a745` (3.9:1 ❌) | `#1e7e34` (5.3:1) | 合格 |
| 错误/红色 | `#dc3545` (4.0:1 边缘) | `#c82333` (4.8:1) | 合格 |

**⚠️ 常见错误**：accent 颜色（绿、黄、红）在白底上对比度不足，必须使用加深版本。

---

## 内容防溢出规则（必须遵守）

Reveal.js 的可视区域有限（默认 960x700px），超出部分不会自动缩放，直接被裁切。以下规则防止内容越界。

### 单张幻灯片内容上限

| 内容类型 | 上限 | 超出处理 |
|----------|------|---------|
| 无序列表 `<ul>` 条目 | **3 条**（含 fragment） | 拆分为 2 张幻灯片 |
| 有序列表 `<ol>` 条目 | **3 条** | 拆分或使用 auto-animate 序列 |
| 段落文字 | **2 行**（约 60 中文字） | 精简或拆分 |
| 表格行数 | **4 行**（含表头） | 拆分或只展示关键行 |
| 表格列数 | **4 列** | 拆分为多张或精简列 |
| SVG 图表节点数 | **6 个**（单张可见） | 分步 fragment 展示 |
| 代码块行数 | **12 行** | 用代码步进 `data-line-numbers` 分段 |

**⚠️ 致命错误**：在一张幻灯片上放 4+ 条列表项，配合标题和动画后投影仪上底部内容很可能被裁切。宁可拆分为两页。

### 安全间距

```css
/* 幻灯片内容区必须有安全边距 */
.reveal .slides section {
  padding: 20px 40px;    /* 左右至少 40px */
  box-sizing: border-box;
}

/* SVG 图表留出呼吸空间 */
svg {
  max-width: 90%;        /* 不要占满 100% 宽度 */
  max-height: 70vh;      /* 不超过可视高度 70% */
}
```

### 文字长度安全

| 元素 | 最大字符数 | 超出处理 |
|------|-----------|---------|
| 幻灯片标题 `<h2>` | **20 中文字 / 40 英文字** | 精简或拆为主标题+副标题 |
| 列表项 `<li>` | **30 中文字 / 60 英文字** | 拆为子列表或多条 |
| SVG 节点内文字 | **8 中文字 / 16 英文字** | 缩写或用副标题补充 |
| 表格单元格 | **15 中文字 / 30 英文字** | 缩写或增加列宽 |

### 大数字显示规则

回形针 `data-impact` 模式中的大数字必须控制显示尺寸：

| 数字位数 | 最大 font-size | 卡片最小宽度 | 格式化 |
|----------|---------------|-------------|--------|
| 1-3 位 | `4em` | `200px` | 直接显示 |
| 4-5 位 | `3em` | `300px` | 加千分号（如 1,234） |
| 6+ 位 | `2.5em` | `380px` | 加千分号 + 缩写（如 173K+）或单独拼接后缀 |

**⚠️ 致命错误**：6 位数字用 `font-size: 4em` 直接显示，必然溢出容器。必须缩小字号或拆分数字+后缀。

**推荐方案**：大数字 + 单位后缀分开排版，数字用大号等宽字体，后缀用较小字号。

### SVG 标注定位规则（手绘 annotation-reveal）

**禁止**：在 HTML 文本上方覆盖 `position: absolute` 的 SVG 椭圆做圈画。原因：Reveal.js 布局引擎的坐标与绝对定位 SVG 不对齐，圈画位置必然偏移。

**推荐替代**：
1. **CSS 伪元素下划线/高亮**：用 `::after` 或 `border-bottom` 做标注，位置跟随文字流
2. **CSS outline/box-shadow 圈画**：用 `box-shadow: 0 0 0 3px #e74c3c` 在 `<span>` 上做圈画效果
3. **纯 SVG 幻灯片**：整张幻灯片内容用 SVG 绘制（包括文字），标注在同一坐标系下精确定位

### 嵌套深度限制

- 列表嵌套：最多 **2 层**（`<ul><li><ul><li>` 即止）
- 更深层嵌套 → 拆为独立幻灯片或用 SVG 图表替代

### Grid/Flex 布局溢出防护

使用 `grid-2`、`grid-3` 布局时：
- 每个格子内容不超过 **3 条列表项 + 1 个标题**
- 3 列布局总内容量 = 单列 × 0.5（因为列宽只有原来 1/3）
- 如果内容过多，降级为 2 列或单列

---

## SVG 彩色节点内文字颜色（必须遵守）

SVG 图表中，**彩色 `<rect>` / `<circle>` 内部的 `<text>` 必须始终使用白色或浅色 fill**，不受整体主题色板影响。

| 文字层级 | fill 值 | 说明 |
|----------|---------|------|
| 节点标题 | `fill="white"` + `font-weight="bold"` | 如"阶段 1"、"输入层" |
| 节点描述 | `fill="rgba(255,255,255,0.9)"` | 如"治疗性问答"、"RLHF/对齐" |
| 节点副标题 | `fill="rgba(255,255,255,0.75)"` | 如"(开放式对话)"、模型名称列表 |

**⚠️ 致命错误**：对整个 SVG 统一使用深色文字（如 `fill="#555555"`）。彩色底块上的深色文字几乎不可见。这是**投影仪上最常见的可读性事故**。

**判断规则**：如果 `<text>` 的视觉位置落在某个彩色 `<rect>`/`<circle>` 的范围内 → 用白色系 fill。如果落在幻灯片白色背景上 → 用深色 fill（`#222222` / `#495057`）。

---

## Auto-Animate 配对规则

- 相邻 `<section>` 都必须有 `data-auto-animate` 属性
- 需要变形的元素必须有匹配的 `data-id`
- 每张 slide 选择 fragment **或** auto-animate 作为主要动画，不交叉使用
- auto-animate 支持的 CSS 属性：position, size, color, background-color, opacity, margin, padding, font-size, border-radius 等

### Auto-Animate 微调属性

- `data-auto-animate-easing="ease"` — CSS easing 函数
- `data-auto-animate-duration="1.0"` — 动画时长（秒）
- `data-auto-animate-delay="0"` — 延迟（秒）
- `data-auto-animate-id` — 分组独立的动画链
- `data-auto-animate-restart` — 断开动画链

---

## 代码步进语法

```html
<!-- 3 步高亮 -->
<pre><code data-line-numbers="1-2|4-6|8-12" data-trim>
  // code here
</code></pre>

<!-- 代码演进（跨 slide auto-animate） -->
<section data-auto-animate>
  <pre data-id="code"><code data-line-numbers data-trim>
    const x = 1;
  </code></pre>
</section>
<section data-auto-animate>
  <pre data-id="code"><code data-line-numbers data-trim>
    const x = 1;
    const y = 2;
    console.log(x + y);
  </code></pre>
</section>
```

---

## SVG 图表 Fragment 动画

```html
<svg viewBox="0 0 800 500">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5"
            markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#fff"/>
    </marker>
  </defs>

  <!-- 始终可见的基础层 -->
  <rect data-id="box1" x="10" y="10" width="150" height="60" rx="8" fill="#4CAF50"/>
  <text x="85" y="45" text-anchor="middle" fill="white">输入</text>

  <!-- Step 1: 连接箭头 + 目标节点必须在同一 fragment -->
  <g class="fragment" data-fragment-index="1">
    <line x1="160" y1="40" x2="250" y2="40" stroke="#fff" stroke-width="2" marker-end="url(#arrow)"/>
    <rect data-id="box2" x="250" y="10" width="150" height="60" rx="8" fill="#2196F3"/>
    <text x="325" y="45" text-anchor="middle" fill="white">处理</text>
  </g>
</svg>
```

### SVG 图表必须遵守的规则

1. **箭头与目标同组**：箭头/连线必须与其目标节点放在同一个 `<g class="fragment">` 中，否则箭头会指向尚未出现的元素
2. **数值声明必须溯源**：SVG 中出现的任何数字（如 "24+ scales"）必须回到原文核实，不可凭直觉推断（如 TRSI-24 中的 24 是量表名称而非量表数量）
3. **数据可视化必须完整**：展示数据集时必须包含所有数据点（如 Big Five 五个维度必须全部画出，不可只画 3 个）
4. **阈值/基准线**：展示临床/实验数据时，如果存在已知阈值或基准值，必须画出参考线（如 `<line>` + 标注文字）
5. **彩色节点内文字必须用白色**：`<rect fill="#colorX">` 内部的 `<text>` 必须 `fill="white"` 或 `rgba(255,255,255,0.9)`，**绝不能**用深色 fill（详见上方「SVG 彩色节点内文字颜色」一节）

---

## 图片显示规则（必须遵守）

**所有 `<img>` 必须保持原始宽高比**，禁止拉伸变形。

```html
<!-- ✅ 正确：保持原始比例 -->
<img src="images/photo.jpg" style="max-height: 420px; max-width: 90%; width: auto; height: auto; object-fit: contain; border-radius: 8px;">

<!-- ❌ 错误：r-stretch 会拉伸填满剩余空间，破坏比例 -->
<img src="images/photo.jpg" class="r-stretch" style="max-height: 420px;">
```

| 属性 | 必须 | 说明 |
|------|------|------|
| `object-fit: contain` | ✅ | 保持原始宽高比 |
| `max-height` | ✅ | 限制最大高度（420px 适合大图，340px 适合图文并排） |
| `max-width: 90%` | ✅ | 留出两侧呼吸空间 |
| `width: auto; height: auto` | ✅ | 让浏览器按比例计算尺寸 |

**禁止**：对文章原图使用 `class="r-stretch"`。`r-stretch` 仅适用于装饰性元素或已知宽高比的 SVG。

---

## SVG 文字清晰度规则（必须遵守）

**`<text>` 元素禁止应用 feTurbulence / feDisplacementMap 滤镜**。手绘风格滤镜仅应用于装饰元素（`<rect>`、`<circle>`、`<line>`、`<path>`），文字必须保持清晰锐利。

```html
<!-- ✅ 正确：文字无 filter，装饰有 filter -->
<circle cx="72" cy="58" r="16" fill="#FEE2E2" filter="url(#handdrawn)"/>
<text x="72" y="63" font-size="14" fill="#DC2626">红</text>
<text x="100" y="60" font-size="14" font-weight="600" fill="#1E293B">人类主导</text>

<!-- ❌ 错误：文字应用了 handdrawn filter 导致字形扭曲 -->
<text x="100" y="60" font-size="14" fill="#1E293B" filter="url(#handdrawn-subtle)">人类主导</text>
```

**原理**：feTurbulence 位移滤镜会扭曲笔画，在投影仪上造成文字模糊/不专业的视觉效果。手绘风格通过装饰元素传达即可，文字始终保持清晰。

---

## Annotation 圈画定位规则（必须遵守）

手绘圈画（annotation-reveal）的 SVG 必须使用 **inline 定位包裹目标文字**，禁止用 `position: absolute` 在文本上方覆盖。

```html
<!-- ✅ 正确：inline 包裹，SVG 跟随文字位置 -->
<span style="position: relative; display: inline-block;">
  <strong style="color: #DC2626;">负债</strong>
  <svg class="fragment custom handdrawn-circle-mark"
       style="position: absolute; top: -8px; left: -12px; width: calc(100% + 24px); height: calc(100% + 16px); pointer-events: none; overflow: visible;">
    <ellipse cx="50%" cy="50%" rx="48%" ry="45%" pathLength="1"/>
  </svg>
</span>

<!-- ❌ 错误：absolute 定位依赖坐标猜测，Reveal.js 布局变化后必然偏移 -->
<div style="position: relative;">
  <p>大规模信息囤积是<strong>负债</strong></p>
  <svg style="position: absolute; top: -5px; right: 100px; width: 120px;">
    <ellipse cx="60" cy="30" rx="55" ry="26"/>
  </svg>
</div>
```

**核心原则**：圈画 SVG 作为目标文字的子元素，用 `calc(100% + padding)` 自适应尺寸，确保在任何屏幕分辨率下都准确圈到目标。

---

## CSS 定位安全规则（必须遵守）

**`position: absolute` 禁止用于任何内容元素**。Reveal.js 有自己的布局引擎（缩放、居中、分辨率适配），绝对定位元素的坐标在不同窗口尺寸下行为不可预测。

| 元素类型 | ❌ 绝对定位 | ✅ 正常文档流 |
|----------|-----------|-------------|
| 来源标注 | `position: absolute; bottom: 20px` | `margin-top: 1.2em`（作为内容区最后一个 fragment） |
| 圈画注释 | section 级 absolute SVG | inline `<span>` 包裹 + `position: relative` |
| 脚注 | `position: absolute; bottom: 20px; left: 40px` | `.footnote` 类可保留（唯一例外，因其位置固定且不与内容竞争） |
| 配图说明 | absolute 悬浮在图片上 | 正常流排在图片下方 |

**根因**：`position: absolute` 会脱离文档流，当上方内容高度变化（不同分辨率、fragment 展开）时，absolute 元素不会自动避让，必然导致重叠。

**唯一例外**：`.footnote` 类（固定在幻灯片左下角的版权/页码信息），因为其位置与主内容区不重叠。

---

## Reveal.js 布局辅助类

- `r-fit-text`：文字自动缩放填满可用空间（适合封面大标题、强调数字）
- `r-stretch`：**仅限装饰性元素**。⚠️ 禁止用于文章原图（会破坏宽高比）
- `r-stack`：元素堆叠（配合 fragment 做切换效果）

---

## 已知限制（v1.5）

1. **数学公式需联网**：KaTeX 仍从 CDN 加载，含公式的幻灯片需联网展示
2. **字体可能降级**：Google Fonts 仍从 CDN 加载，断网时降级为系统字体
3. **SVG 路径变形不支持**：auto-animate 只能变形位置/大小/CSS，不能变形 SVG path
3. **Mermaid 不支持分步**：如需分步图表，必须用内联 SVG + fragment
4. **auto-animate 与 fragment 不可交叉**：同一张 slide 上 fragment 先执行完，再触发到下一张 slide 的 auto-animate
5. **feTurbulence 性能限制**：手绘 SVG 滤镜在低端设备上可能卡顿，建议 `numOctaves ≤ 3`、`scale ≤ 6`，且全篇手绘风格幻灯片不超过 3 张。将滤镜应用于单个 SVG 元素而非整张幻灯片
6. **CSS @property 兼容性**：回形针数字计数动画依赖 CSS `@property`（94.57% 浏览器支持），Safari 16 以下不支持。已提供 JS fallback 方案（见 `enhanced-animations.md`）
7. **背景过渡不支持 per-slide 设置**：Reveal.js Issue #2066，不要在单个 section 上使用 `data-background-transition="fade"`，使用全局 `backgroundTransition: 'fade'` 即可

---

## 验证清单

生成 HTML 后，**自动执行**以下检查（不等用户反馈）：

### 功能验证（提示用户在浏览器中逐项确认）
- [ ] 按方向键：fragment 和 slide 切换正常
- [ ] 按 S 键：演讲者视图显示备注和计时
- [ ] 按 O 键：概览视图正常显示所有幻灯片
- [ ] 按 F 键：全屏模式正常
- [ ] URL 加 `?print-pdf` 后可导出 PDF
- [ ] 所有 auto-animate 过渡平滑
- [ ] 所有 SVG 图表 fragment 顺序正确
- [ ] 代码高亮步进正确

### 双版本交付验证（v2.3 修订，离线优先）

**离线版本**（Phase 2 直接产出，tar.gz 打包优先发送）：
- [ ] `grep -c 'https://' index.html` 结果为 **0**（零外部依赖）
- [ ] `dist/` 目录包含 Reveal.js 核心文件（reset.css、reveal.css、reveal.js、theme/white.css）
- [ ] `plugin/` 目录包含实际使用的插件（至少 notes/notes.js）
- [ ] `fonts/` 目录包含 fonts.css + 所有 woff2 字体文件，fonts.css 中 url() 使用本地文件名
- [ ] `images/` 目录包含所有图片，index.html 中图片路径为 `images/<name>.<ext>`
- [ ] 离线验证：断开网络，双击 index.html，Reveal.js 框架正常加载、字体正确、图片显示
- [ ] 打包验证：tar.gz 解压到新目录后，双击 index.html 仍正常

**CDN 版本**（Phase 4 从离线版做减法派生，Cloudflare 部署用）：
- [ ] `grep -c 'images/' cdn-index.html` 结果为 **0**（所有本地图片路径已替换为 R2 URL）
- [ ] `index.html` 中 Reveal.js 指向 `https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/...`
- [ ] 字体指向 `https://fonts.googleapis.com/...`
- [ ] 部署到 Cloudflare 后在线访问正常

### 内容准确性（生成时自动检查）
- [ ] SVG 中的数字/名称与源材料一致（不可凭推断）
- [ ] 数据可视化包含所有数据点（不遗漏维度）
- [ ] 有阈值/基准的数据图表标注了参考线
- [ ] **语言一致性**：抽查 5 个以上幻灯片的标题和正文，确认全部为目标语言（默认中文），无遗漏的英文内容
- [ ] **技术参数时效性**：涉及模型版本、方法论时，标注信息来源时间，提醒演讲者核实最新情况
- [ ] **引用准确性**：演示中引用的论文/数据须与源材料一致，页码/章节号须核对

### 视觉质量（生成时自动检查）
- [ ] 相邻幻灯片无连续相同视觉模式
- [ ] SVG 箭头/连线与目标节点在同一 fragment 组中

### 增强动画验证（v1.5 新增，使用增强风格时检查）
- [ ] 增强 CSS 已注入 `{{ENHANCED_CSS}}` 位置（仅包含实际使用的风格）
- [ ] SVG `<defs>` 已注入 `{{SVG_DEFS}}` 位置（如使用手绘风格）
- [ ] 3b1b 暗色幻灯片：`data-background-color="#1a1a2e"` + 文字颜色使用暗色合约（`#e5e7eb`、`white`）
- [ ] 回形针幻灯片：`data-background-color="#f5f5f5"` + 数据来源标注完整
- [ ] 手绘幻灯片：`feTurbulence` `numOctaves ≤ 3`，手绘风格幻灯片 ≤ 3 张
- [ ] 增强 CSS 类使用命名空间前缀（`.s3b1b-*`、`.paperclip-*`、`.handdrawn-*`）
- [ ] `fragment custom` 类搭配正确的 CSS（`.visible` 触发动画）
- [ ] 风格混搭规则：3b1b 与手绘不相邻，暗色幻灯片间隔 ≥ 2 张 Quarto Light
- [ ] `@property` 计数动画有 JS fallback（回形针 data-impact 模式）
- [ ] 全局不使用 `data-background-transition`（Reveal.js Issue #2066）

### CSS 定位安全（生成时自动检查）
- [ ] 内容元素（来源标注、图说、注释文字）不使用 `position: absolute`（`.footnote` 例外）
- [ ] 圈画 SVG 使用 inline `<span>` 包裹，不使用 section 级 absolute 定位
- [ ] `<style>` 中 `.paperclip-citation` 无 `position: absolute`（使用 `margin-top` 正常流）

### 代码卫生（生成时自动检查）
- [ ] `<style>` 中无未使用的 CSS class
- [ ] `Reveal.initialize()` 中无未使用的插件
- [ ] `{{ENHANCED_JS}}` 仅在使用回形针计数动画时注入
