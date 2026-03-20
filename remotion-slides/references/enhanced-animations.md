# 增强动画技术指南

> 本文档定义 remotion-slides 中三种增强视觉风格的 CSS/SVG 实现。
> 所有技术均为纯 CSS/SVG，无需额外 JS 库。

---

## 风格概览

| 风格 | 代号 | 背景色 | 适用场景 | CSS 类前缀 |
|------|------|--------|---------|-----------|
| 3b1b 数学 | `s3b1b` | `#1a1a2e` (深蓝黑) | 公式推导、路径追踪、几何概念 | `.s3b1b-*` |
| 回形针数据 | `paperclip` | `#f5f5f5` (浅灰) | 数据冲击、对比图表、拟物卡片 | `.paperclip-*` |
| 手绘白板 | `handdrawn` | `#fffef9` (暖白) | 概念草图、注释标记、非正式图表 | `.handdrawn-*` |

**命名空间规则**：所有增强动画 CSS 类必须使用上述前缀，避免与 Quarto Light 默认类冲突。

---

## 一、3b1b 数学风格

### 1.1 暗色背景 Section

```html
<section data-background-color="#1a1a2e">
  <!-- Reveal.js 自动添加 has-dark-background class -->
  <!-- 文字颜色由 CSS 自动切换 -->
</section>
```

### 1.2 SVG 路径逐笔绘制（核心动画）

**原理**：`pathLength="1"` 将路径长度归一化为 1，配合 `stroke-dashoffset` 从 1 → 0 实现绘制动画。

**CSS 定义**：

```css
/* 路径绘制基础动画 */
@keyframes s3b1b-drawIn {
  from { stroke-dashoffset: 1; }
  to   { stroke-dashoffset: 0; }
}

/* 初始状态：隐藏 */
.fragment.custom.s3b1b-draw {
  fill: none;
  stroke-width: 3;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  opacity: 1 !important;
  visibility: visible !important;
}

/* 可见时：播放绘制动画 */
.fragment.custom.s3b1b-draw.visible {
  animation: s3b1b-drawIn 1.8s cubic-bezier(0.65, 0, 0.35, 1) forwards;
}
```

**HTML 用法**：

```html
<svg viewBox="0 0 800 400">
  <!-- 路径 1：第一步绘制 -->
  <path class="fragment custom s3b1b-draw"
        data-fragment-index="0"
        pathLength="1"
        d="M 50 200 C 150 50, 250 50, 350 200"
        stroke="#58C4DD" />

  <!-- 路径 2：第二步绘制 -->
  <path class="fragment custom s3b1b-draw"
        data-fragment-index="1"
        pathLength="1"
        d="M 350 200 C 450 350, 550 350, 650 200"
        stroke="#FF6B6B" />
</svg>
```

### 1.3 自动交错绘制（单次触发多路径）

当一个 fragment 步骤需要同时绘制多条路径（有延迟交错）时：

```css
.fragment.custom.s3b1b-draw-stagger.visible .s3b1b-path {
  animation: s3b1b-drawIn 1.5s cubic-bezier(0.65, 0, 0.35, 1) forwards;
  animation-delay: calc(var(--draw-order) * 1.5s);
}

.s3b1b-path {
  fill: none;
  stroke-width: 3;
  stroke-linecap: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
}
```

```html
<g class="fragment custom s3b1b-draw-stagger" data-fragment-index="0">
  <path class="s3b1b-path" style="--draw-order: 0" pathLength="1" stroke="#58C4DD" d="..." />
  <path class="s3b1b-path" style="--draw-order: 1" pathLength="1" stroke="#FF6B6B" d="..." />
  <path class="s3b1b-path" style="--draw-order: 2" pathLength="1" stroke="#83C167" d="..." />
</g>
```

### 1.4 发光效果

```css
/* 静态发光 */
.s3b1b-glow {
  filter: drop-shadow(0 0 8px var(--glow-color, rgba(88, 196, 221, 0.6)));
}

/* 脉冲发光动画 */
@keyframes s3b1b-glowPulse {
  0%, 100% { filter: drop-shadow(0 0 4px var(--glow-color, rgba(88, 196, 221, 0.4))); }
  50%      { filter: drop-shadow(0 0 16px var(--glow-color, rgba(88, 196, 221, 0.8))); }
}

.s3b1b-glow-pulse {
  animation: s3b1b-glowPulse 2s ease-in-out infinite;
}
```

### 1.5 网格背景（用于数学幻灯片）

```html
<!-- 在暗色 section 内添加 -->
<svg class="s3b1b-grid" viewBox="0 0 960 700"
     style="position:absolute;top:0;left:0;width:100%;height:100%;opacity:0.08;pointer-events:none;">
  <defs>
    <pattern id="s3b1b-grid-pattern" width="60" height="60" patternUnits="userSpaceOnUse">
      <path d="M 60 0 L 0 0 0 60" fill="none" stroke="rgba(255,255,255,0.3)" stroke-width="0.5"/>
    </pattern>
  </defs>
  <rect width="100%" height="100%" fill="url(#s3b1b-grid-pattern)"/>
</svg>
```

### 1.6 语义色彩系统

| 语义 | 色值 | CSS 变量 | 用途 |
|------|------|---------|------|
| 正面/正确 | `#58C4DD` | `--s3b1b-blue` | 主线索、正确路径 |
| 负面/错误 | `#FF6B6B` | `--s3b1b-red` | 错误、需避免 |
| 高亮/焦点 | `#FFFF00` | `--s3b1b-yellow` | 当前关注点 |
| 成功/结果 | `#83C167` | `--s3b1b-green` | 最终结果 |
| 中性/已知 | `#888888` | `--s3b1b-gray` | 背景信息 |
| 公式高亮 | `#fcd34d` | `--s3b1b-formula` | 公式文字 |

### 1.7 聚光灯效果

```css
/* 聚光灯遮罩（配合 fragment 使用） */
.s3b1b-spotlight {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: radial-gradient(
    circle at var(--spot-x, 50%) var(--spot-y, 50%),
    transparent 100px,
    rgba(0, 0, 0, 0.7) 200px
  );
  pointer-events: none;
  z-index: 10;
}
```

---

## 二、回形针数据风格

### 2.1 数据冲击数字（纯 CSS 计数动画）

**使用 CSS `@property` 实现，94.57% 浏览器支持，无需 JS。**

```css
@property --paperclip-counter {
  syntax: '<integer>';
  initial-value: 0;
  inherits: false;
}

.paperclip-number {
  font-size: 4em;
  font-weight: 900;
  font-family: 'SF Mono', 'Monaco', 'Consolas', monospace;
  --paperclip-counter: 0;
  counter-reset: pc var(--paperclip-counter);
  transition: --paperclip-counter 2s ease-out;
}

.paperclip-number::after {
  content: counter(pc);
}

.paperclip-number[data-suffix]::after {
  content: counter(pc) attr(data-suffix);
}

/* Fragment 可见时触发计数 */
.fragment.visible .paperclip-number { /* 在 HTML 中用 style 设置目标值 */ }
```

**HTML 用法**（需要在生成时为每个目标值生成对应 CSS 规则）：

```html
<div class="fragment" data-fragment-index="0">
  <div class="paperclip-number" data-target="73" data-suffix="%"></div>
  <div class="paperclip-label">Students Affected</div>
</div>

<style>
  .fragment.visible .paperclip-number[data-target="73"] { --paperclip-counter: 73; }
</style>
```

### 2.2 对比条形图

```css
.paperclip-bar-track {
  height: 36px;
  background: #eee;
  border-radius: 4px;
  overflow: hidden;
}

.paperclip-bar-fill {
  height: 100%;
  border-radius: 4px;
  width: 0%;
  transition: width 1.2s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  display: flex;
  align-items: center;
  padding-left: 12px;
  color: white;
  font-size: 0.7em;
  font-weight: 700;
}

/* Fragment 触发：在生成时为每个值生成 CSS 规则 */
/* .fragment.visible .paperclip-bar-fill[data-width="85"] { width: 85%; } */
```

### 2.3 拟物化卡片

```css
/* 文件卡片 */
.paperclip-doc-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
  text-align: left;
  max-width: 420px;
}

.paperclip-doc-card .card-header {
  height: 36px;
  background: #eceff1;
  border-bottom: 1px solid #cfd8dc;
  display: flex;
  align-items: center;
  padding-left: 16px;
  gap: 8px;
}

.paperclip-doc-card .card-header .dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #b0bec5;
}

.paperclip-doc-card .card-body {
  padding: 20px;
}

/* 收据/票据卡片 */
.paperclip-receipt {
  background: #fff;
  border-radius: 8px;
  padding: 24px 20px;
  max-width: 380px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  text-align: left;
  position: relative;
}

/* 锯齿边缘 */
.paperclip-receipt::before {
  content: '';
  position: absolute;
  top: -6px; left: 0; right: 0;
  height: 6px;
  background: radial-gradient(circle at 6px -3px, transparent 6px, #fff 6px);
  background-size: 12px 6px;
}

.paperclip-receipt::after {
  content: '';
  position: absolute;
  bottom: -6px; left: 0; right: 0;
  height: 6px;
  background: radial-gradient(circle at 6px 9px, transparent 6px, #fff 6px);
  background-size: 12px 6px;
}

.paperclip-receipt .receipt-row {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 0.8em;
  color: #444;
  border-bottom: 1px dashed #e0e0e0;
}

.paperclip-receipt .receipt-total {
  border-top: 2px solid #222;
  margin-top: 8px;
  padding-top: 8px;
  font-weight: 900;
  display: flex;
  justify-content: space-between;
}
```

### 2.4 来源标注

**⚠️ 禁止使用 `position: absolute` 定位来源标注**。绝对定位会脱离文档流，当上方内容较多时必然与引用文字重叠。

来源标注必须使用**正常文档流**，作为内容区最后一个元素自然排列：

```css
/* ✅ 正确：正常文档流，跟随内容 */
.paperclip-citation {
  text-align: center;
  font-size: 0.42em;
  color: #999;
  font-style: italic;
  line-height: 1.4;
  margin-top: 1.2em;
}

.paperclip-citation::before {
  content: '';
  display: block;
  width: 60px;
  height: 1px;
  background: #ddd;
  margin: 0 auto 8px;
}

/* 暗色背景下的来源标注 */
section.has-dark-background .paperclip-citation {
  color: rgba(255, 255, 255, 0.45);
}

section.has-dark-background .paperclip-citation::before {
  background: rgba(255, 255, 255, 0.2);
}
```

**HTML 用法**：来源标注放在内容容器 `<div>` 内部的最后一个 fragment，而非 `<section>` 的直接子元素：

```html
<div class="text-center">
  <!-- 大数字、标签、趋势等 fragment ... -->

  <!-- 来源标注：作为最后一个 fragment，在文档流中 -->
  <div class="fragment fade-up paperclip-citation" data-fragment-index="N">
    数据来源：XXX
  </div>
</div>
```

### 2.5 渐变强调卡片

```css
.paperclip-accent-card {
  background: linear-gradient(135deg, #2563eb 0%, #6f42c1 100%);
  border-radius: 16px;
  padding: 32px 28px;
  max-width: 360px;
  color: white;
  box-shadow: 0 4px 24px rgba(37, 99, 235, 0.3);
}

.paperclip-accent-card .card-eyebrow {
  font-size: 0.6em;
  text-transform: uppercase;
  letter-spacing: 3px;
  opacity: 0.8;
}

.paperclip-accent-card .card-number {
  font-size: 3.2em;
  font-weight: 900;
  line-height: 1;
  margin: 8px 0;
}
```

---

## 三、手绘白板风格

### 3.1 SVG feTurbulence 手绘滤镜

**定义在 HTML `<body>` 顶部的隐藏 SVG 中（通过模板注入）：**

```html
<!-- SVG 滤镜定义（放在 <body> 开头，不可见） -->
<svg style="position:absolute;width:0;height:0;" aria-hidden="true">
  <defs>
    <!-- 微妙手绘效果（文字、小元素） -->
    <filter id="handdrawn-subtle" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="turbulence" baseFrequency="0.04" numOctaves="2" seed="42" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="3" xChannelSelector="R" yChannelSelector="G"/>
    </filter>

    <!-- 标准手绘效果（形状、边框） -->
    <filter id="handdrawn" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="turbulence" baseFrequency="0.04" numOctaves="2" seed="42" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="4" xChannelSelector="R" yChannelSelector="G"/>
    </filter>

    <!-- 强手绘效果（大形状、强调） -->
    <filter id="handdrawn-strong" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="turbulence" baseFrequency="0.035" numOctaves="3" seed="7" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="6" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
  </defs>
</svg>
```

**参数说明**：

| 参数 | subtle | 标准 | strong |
|------|--------|------|--------|
| `baseFrequency` | 0.04 | 0.04 | 0.035 |
| `numOctaves` | 2 | 2 | 3 |
| `scale` | 3 | 4 | 6 |
| 适用 | 文字、小图标 | 框、圆、线 | 大色块、强调 |

**性能注意**：`numOctaves` 不超过 3，`scale` 不超过 6。滤镜应用于单个 SVG 元素而非整张幻灯片。

### 3.2 手绘 SVG 图表

```html
<svg viewBox="0 0 800 400" style="overflow:visible;">
  <!-- 手绘矩形 -->
  <rect x="50" y="80" width="200" height="120" rx="3"
        fill="#e8f4f8" stroke="#2c3e50" stroke-width="2.5"
        filter="url(#handdrawn)" />

  <!-- 手绘文字 -->
  <text x="150" y="145" text-anchor="middle"
        font-size="20" fill="#2c3e50"
        filter="url(#handdrawn-subtle)">概念 A</text>

  <!-- 手绘连接线 -->
  <line x1="250" y1="140" x2="350" y2="140"
        stroke="#e74c3c" stroke-width="2.5"
        filter="url(#handdrawn)" />

  <!-- 手绘圆 -->
  <circle cx="450" cy="140" r="70"
          fill="#ffeaa7" stroke="#d68910" stroke-width="2.5"
          filter="url(#handdrawn)" />
</svg>
```

### 3.3 注释标记（圈画）

```css
/* 圈画注释 —— SVG 椭圆绘制动画 */
@keyframes handdrawn-circle-draw {
  from { stroke-dashoffset: 1; }
  to   { stroke-dashoffset: 0; }
}

.fragment.custom.handdrawn-circle-mark {
  opacity: 1 !important;
  visibility: visible !important;
}

.fragment.custom.handdrawn-circle-mark ellipse {
  fill: none;
  stroke: #e74c3c;
  stroke-width: 3;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
}

.fragment.custom.handdrawn-circle-mark.visible ellipse {
  animation: handdrawn-circle-draw 0.8s ease-out forwards;
  filter: url(#handdrawn);
}
```

```html
<!-- ✅ 正确：inline 包裹目标文字，SVG 自适应尺寸 -->
<span style="position: relative; display: inline-block;">
  <strong style="color: #DC2626;">目标文字</strong>
  <svg class="fragment custom handdrawn-circle-mark" data-fragment-index="2"
       style="position: absolute; top: -8px; left: -12px; width: calc(100% + 24px); height: calc(100% + 16px); pointer-events: none; overflow: visible;">
    <ellipse cx="50%" cy="50%" rx="48%" ry="45%" pathLength="1"/>
  </svg>
</span>

<!-- ❌ 错误：absolute 定位猜测坐标，Reveal.js 布局变化后必然偏移 -->
<!-- <svg style="position:absolute;top:100px;left:200px;..."> -->
```

### 3.4 注释标记（下划线）

```css
.fragment.custom.handdrawn-underline {
  opacity: 1 !important;
  visibility: visible !important;
}

.fragment.custom.handdrawn-underline line {
  stroke: #e74c3c;
  stroke-width: 3;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
}

.fragment.custom.handdrawn-underline.visible line {
  animation: s3b1b-drawIn 0.6s ease-out forwards;
  filter: url(#handdrawn);
}
```

### 3.5 注释标记（高亮背景）

```css
/* 高亮背景色块 wipe 动画 */
@keyframes handdrawn-highlight-wipe {
  from { transform: scaleX(0); }
  to   { transform: scaleX(1); }
}

.handdrawn-highlight {
  position: relative;
  display: inline;
}

.handdrawn-highlight::after {
  content: '';
  position: absolute;
  left: -4px; right: -4px;
  bottom: 0; height: 40%;
  background: rgba(251, 191, 36, 0.35);
  z-index: -1;
  transform-origin: left center;
  transform: scaleX(0);
}

.fragment.visible .handdrawn-highlight::after {
  animation: handdrawn-highlight-wipe 0.5s ease-out forwards;
}
```

---

## 四、通用动画工具

### 4.1 标签淡入（路径绘制完后显示标签）

```css
@keyframes s3b1b-fadeLabel {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}

.fragment.custom.s3b1b-label {
  opacity: 0 !important;
}

.fragment.custom.s3b1b-label.visible {
  animation: s3b1b-fadeLabel 0.5s ease-out forwards;
  animation-delay: var(--label-delay, 0s);
}
```

### 4.2 Fragment + Custom 使用要点

1. `custom` class **必须**与 `fragment` 一起使用，阻止 Reveal.js 默认 opacity fade
2. 对于 SVG 路径等需要始终"存在于 DOM"的元素，必须加 `opacity: 1 !important; visibility: visible !important;`
3. `data-fragment-index` 控制步骤顺序，同一 index 的元素同时触发
4. `.visible` class 在 fragment 显示后持续存在（用户后退时移除）

### 4.3 风格混用指导

**一份演示文稿中可以混用多种风格**，但需遵守：

| 规则 | 说明 |
|------|------|
| 每张幻灯片只用一种风格 | 不在同一张 slide 混用 3b1b + 手绘 |
| 风格切换需要过渡 | 白色→暗色切换用默认 fade 过渡即可 |
| 暗色→暗色不相邻 | 避免连续 2 张暗色背景（视觉疲劳） |
| 手绘不超过 3 张 | feTurbulence 性能考量 |
| 回形针灰底可多用 | CSS 性能无忧，可自由使用 |

---

## 五、JS 辅助（可选，增强体验）

以下 JS 代码段放在 `Reveal.initialize()` 之后，用于 CSS `@property` 不支持时的回退：

```javascript
/* 仅当浏览器不支持 CSS @property 时启用 JS 计数 */
if (!CSS.registerProperty) {
  Reveal.on('fragmentshown', (event) => {
    const numbers = event.fragment.querySelectorAll('.paperclip-number');
    numbers.forEach(el => {
      const target = parseInt(el.dataset.target);
      const suffix = el.dataset.suffix || '';
      let current = 0;
      const step = target / 125; // ~2s at 60fps
      const timer = setInterval(() => {
        current = Math.min(current + step, target);
        el.textContent = Math.round(current) + suffix;
        if (current >= target) clearInterval(timer);
      }, 16);
    });
  });
}
```
