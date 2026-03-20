# Remotion 动画 → Reveal.js 映射表

将 Remotion 视频中的动画概念映射到 Reveal.js 幻灯片中的等效实现。

---

## 核心概念映射

| Remotion 概念 | Reveal.js 等效 | 说明 |
|---------------|----------------|------|
| Scene（场景） | `<section>`（水平幻灯片） | 1 scene → 1 或多张 slides |
| Sub-scene | 垂直 `<section>` 嵌套 | `<section><section>...</section></section>` |
| Sequence（时序） | fragments + data-fragment-index | 步进式揭示 |
| interpolate(frame) | auto-animate CSS 变形 | 属性平滑过渡 |
| spring() | CSS transition easing | `cubic-bezier(0.175, 0.885, 0.32, 1.275)` 近似 |
| TransitionSeries | slide transitions (fade/slide/zoom) | 幻灯片间过渡 |
| AbsoluteFill 叠层 | r-stack 堆叠布局 | 元素堆叠 |
| Audio 音轨 | `<aside class="notes">` | 旁白 → 演讲者备注 |
| durationInFrames | data-timing="N" | 建议演讲时长（秒） |
| useCurrentFrame() | fragment 状态 | 当前步骤控制 |
| Img / staticFile | `<img>` / base64 / 外部 URL | 图片嵌入 |

---

## 动画类型详细映射

### 1. 淡入（Fade In）

**Remotion**:
```tsx
const opacity = interpolate(frame, [0, 30], [0, 1]);
<div style={{ opacity }}>内容</div>
```

**Reveal.js**:
```html
<div class="fragment fade-in" data-fragment-index="1">内容</div>
```

### 2. 从下方滑入（Slide Up）

**Remotion**:
```tsx
const translateY = interpolate(frame, [0, 30], [50, 0]);
<div style={{ transform: `translateY(${translateY}px)` }}>内容</div>
```

**Reveal.js**:
```html
<div class="fragment fade-up" data-fragment-index="1">内容</div>
```

### 3. 弹簧动画（Spring）

**Remotion**:
```tsx
const scale = spring({ frame, fps: 30, config: { damping: 10, mass: 0.5 } });
<div style={{ transform: `scale(${scale})` }}>内容</div>
```

**Reveal.js**（auto-animate 近似）:
```html
<!-- Slide 1 -->
<section data-auto-animate data-auto-animate-easing="cubic-bezier(0.175, 0.885, 0.32, 1.275)">
  <div data-id="box" style="transform: scale(0);">内容</div>
</section>
<!-- Slide 2 -->
<section data-auto-animate>
  <div data-id="box" style="transform: scale(1);">内容</div>
</section>
```

### 4. 序列展示（Sequence）

**Remotion**:
```tsx
<Sequence from={0} durationInFrames={60}><StepA /></Sequence>
<Sequence from={60} durationInFrames={60}><StepB /></Sequence>
<Sequence from={120} durationInFrames={60}><StepC /></Sequence>
```

**Reveal.js**:
```html
<div class="fragment" data-fragment-index="0">Step A</div>
<div class="fragment" data-fragment-index="1">Step B</div>
<div class="fragment" data-fragment-index="2">Step C</div>
```

### 5. 元素替换（堆叠切换）

**Remotion**:
```tsx
{frame < 30 && <VersionA />}
{frame >= 30 && <VersionB />}
```

**Reveal.js**（r-stack）:
```html
<div class="r-stack">
  <div class="fragment fade-out" data-fragment-index="1">Version A</div>
  <div class="fragment fade-in" data-fragment-index="1">Version B</div>
</div>
```

### 6. 高亮强调

**Remotion**:
```tsx
const bg = interpolate(frame, [60, 75], ['transparent', '#ffeb3b']);
<span style={{ backgroundColor: bg }}>关键词</span>
```

**Reveal.js**:
```html
<span class="fragment highlight-yellow" data-fragment-index="2">关键词</span>
```

可用高亮类：`highlight-red`、`highlight-green`、`highlight-blue`、`highlight-yellow`、`highlight-current-red`、`highlight-current-green`、`highlight-current-blue`

### 7. 路径绘制动画

**Remotion**:
```tsx
const progress = interpolate(frame, [0, 60], [0, 1]);
const partialPath = evolvePath(progress, svgPath);
```

**Reveal.js**（CSS 近似）:
```html
<svg>
  <path class="fragment" data-fragment-index="1"
        d="M10,50 L200,50"
        stroke="#fff" stroke-width="2" fill="none"
        style="stroke-dasharray: 190; stroke-dashoffset: 190;
               transition: stroke-dashoffset 1s ease;">
  </path>
</svg>
<style>
  .fragment.visible path,
  path.fragment.visible {
    stroke-dashoffset: 0 !important;
  }
</style>
```

> 注意：此方法只适用于简单路径。复杂 SVG path 变形不被 auto-animate 支持。

### 8. 位置移动（Position Shift）

**Remotion**:
```tsx
const x = interpolate(frame, [0, 30], [0, 200]);
<div style={{ transform: `translateX(${x}px)` }}>元素</div>
```

**Reveal.js**（auto-animate）:
```html
<!-- Slide 1 -->
<section data-auto-animate>
  <div data-id="mover" style="margin-left: 0;">元素</div>
</section>
<!-- Slide 2 -->
<section data-auto-animate>
  <div data-id="mover" style="margin-left: 400px;">元素</div>
</section>
```

### 9. 缩放变形

**Remotion**:
```tsx
const scale = interpolate(frame, [0, 30], [0.5, 1.5]);
```

**Reveal.js**（auto-animate）:
```html
<!-- Slide 1 -->
<section data-auto-animate>
  <h2 data-id="title" style="font-size: 24px;">标题</h2>
</section>
<!-- Slide 2 -->
<section data-auto-animate>
  <h2 data-id="title" style="font-size: 72px;">标题</h2>
</section>
```

### 10. 颜色过渡

**Remotion**:
```tsx
const color = interpolateColors(frame, [0, 30], ['#ff0000', '#00ff00']);
```

**Reveal.js**（auto-animate）:
```html
<!-- Slide 1 -->
<section data-auto-animate>
  <div data-id="box" style="background: #ff0000; width: 200px; height: 200px;"></div>
</section>
<!-- Slide 2 -->
<section data-auto-animate>
  <div data-id="box" style="background: #00ff00; width: 200px; height: 200px;"></div>
</section>
```

---

## Transition 类型映射

| Remotion TransitionSeries | Reveal.js transition | 设置方式 |
|---------------------------|---------------------|----------|
| fade() | `transition: 'fade'` | 全局或 `data-transition="fade"` |
| slide() | `transition: 'slide'` | 默认 |
| wipe() | `transition: 'convex'` | 近似效果 |
| clockWipe() | `transition: 'zoom'` | 近似效果 |
| none() | `transition: 'none'` | 无过渡 |

单张 slide 覆盖全局 transition：
```html
<section data-transition="zoom">
  <!-- 只有这张 slide 使用 zoom 过渡 -->
</section>

<!-- 进出分别设置 -->
<section data-transition="slide-in fade-out">
  <!-- 进入时滑入，离开时淡出 -->
</section>
```

---

## Easing 函数映射

| Remotion spring config | CSS cubic-bezier | 效果 |
|----------------------|------------------|------|
| damping: 200 (overdamped) | `ease-out` / `cubic-bezier(0, 0, 0.58, 1)` | 减速进入 |
| damping: 10 (underdamped) | `cubic-bezier(0.175, 0.885, 0.32, 1.275)` | 弹性过冲 |
| 线性 | `linear` | 匀速 |
| Easing.inOutCubic | `ease-in-out` | 缓入缓出 |

在 auto-animate 中使用：
```html
<section data-auto-animate
         data-auto-animate-easing="cubic-bezier(0.175, 0.885, 0.32, 1.275)"
         data-auto-animate-duration="0.8">
```

---

## Enhanced Animation Mappings

### 3b1b Math Animations → Reveal.js

| Remotion/3b1b Concept | Reveal.js Equivalent | Implementation |
|---|---|---|
| SVG path evolvePath() draw-in | `pathLength="1"` + CSS `stroke-dashoffset` animation | `.fragment.custom.s3b1b-draw` class |
| Glow/pulse effect | CSS `filter: drop-shadow()` animation | `.s3b1b-glow` / `.s3b1b-glow-pulse` class |
| Staggered element entry | CSS `animation-delay: calc(var(--draw-order) * Ns)` | `.s3b1b-draw-stagger` wrapper |
| Semantic colors (blue=positive, red=negative) | CSS custom properties `--s3b1b-blue`, `--s3b1b-red`, etc. | Defined in enhanced-animations.md |
| Grid background | SVG pattern overlay with low opacity | Manual SVG in section |
| Spotlight focus | CSS radial-gradient overlay | `.s3b1b-spotlight` div |
| Dark canvas background | `data-background-color="#1a1a2e"` | Section attribute |
| Formula highlight | CSS glow + color change | `.s3b1b-glow` + KaTeX styling |

### Excalidraw Hand-drawn Animations → Reveal.js

| Remotion/Excalidraw Concept | Reveal.js Equivalent | Implementation |
|---|---|---|
| rough.js hand-drawn shapes | SVG `feTurbulence` + `feDisplacementMap` filter | `filter="url(#handdrawn)"` |
| evolvePath() stroke draw | Same `pathLength="1"` technique | `.fragment.custom.s3b1b-draw` (shared) |
| WhiteboardBackground presets | `data-background-color` per slide | `#fffef9` for whiteboard feel |
| HandDrawnText character-by-character | Fragments or CSS animation | Not directly mapped (use fragment steps) |
| Annotation circle/underline | SVG ellipse/line + draw-in animation | `.handdrawn-circle-mark`, `.handdrawn-underline` |
| DrawInDiagram staggered timing | CSS `--draw-order` variable | Same as 3b1b stagger |

### Paperclip Data Animations → Reveal.js

| Remotion/Paperclip Concept | Reveal.js Equivalent | Implementation |
|---|---|---|
| CountUp number animation | CSS `@property --paperclip-counter` + transition | `.paperclip-number` class |
| ComparisonBar animated fill | CSS `width` transition on fragment visible | `.paperclip-bar-fill` class |
| DocumentCard skeuomorphic | CSS box-shadow, border-radius, gradients | `.paperclip-doc-card` class |
| Receipt torn edges | CSS pseudo-element radial-gradient | `.paperclip-receipt` class |
| Source citation | Absolute positioned footer text | `.paperclip-citation` class |
| FadeInUp element entrance | Reveal.js built-in `fade-up` fragment | Standard fragment |
| DataImpactCard | CSS counter + card styling | Combination of `.paperclip-number` + card CSS |
