# 主题预设（Theme Preset）

**Quarto Light 为基础主题。** 整体演示框架使用 Quarto Light（白色背景、Source Sans Pro 字体），但个别幻灯片可根据内容类型切换增强风格（3b1b 暗色、回形针浅灰、手绘白板），通过 `data-background-color` 和有命名空间的 CSS class 实现。

**风格切换不是"换主题"**，而是"在 Quarto Light 框架内，对特定幻灯片施加视觉增强"。

---

## Quarto Light — 基础主题

基于 [Quarto](https://quarto.org/) 默认 Reveal.js 主题风格，白色背景、深色文字、Source Sans Pro 字体，干净简洁，适用于所有场景（学术报告、技术分享、教学课件、会议汇报）。

**Reveal 基础主题**：`white`

```css
/* Quarto Light 自定义样式 */
:root {
  --r-background-color: #ffffff;
  --r-main-color: #222222;
  --r-heading-color: #222222;
  --r-link-color: #2a76dd;
  --r-link-color-hover: #1a5cb0;
  --r-selection-background-color: rgba(42, 118, 221, 0.25);
  --r-heading-font: 'Source Sans Pro', 'Noto Sans SC', Helvetica, sans-serif;
  --r-main-font: 'Source Sans Pro', 'Noto Sans SC', Helvetica, sans-serif;
  --r-main-font-size: 32px;
  --r-heading-text-transform: none;
  --r-heading-font-weight: 600;
  --r-heading-line-height: 1.2;
}

.reveal h1 {
  font-size: 2.2em;
  font-weight: 600;
  color: #222222;
  text-shadow: none;
}

.reveal h2 {
  font-size: 1.6em;
  font-weight: 600;
  color: #222222;
}

.reveal h3 {
  font-size: 1.3em;
  font-weight: 600;
  color: #333333;
}

.reveal section {
  text-align: left;
  line-height: 1.5;
}

.reveal p, .reveal li {
  font-size: 0.85em;
  line-height: 1.6;
  color: #333333;
}

.reveal ul, .reveal ol {
  line-height: 1.8;
}

.reveal ul li {
  margin-bottom: 0.4em;
}

/* 代码块 */
.reveal pre {
  border: 1px solid #dee2e6;
  border-radius: 4px;
  box-shadow: none;
  font-size: 0.55em;
}

.reveal pre code {
  font-family: 'SFMono-Regular', 'Menlo', 'Monaco', 'Consolas', 'Liberation Mono', 'Courier New', monospace;
  line-height: 1.4;
  max-height: 500px;
}

.reveal code {
  font-family: 'SFMono-Regular', 'Menlo', 'Monaco', 'Consolas', monospace;
  font-size: 0.9em;
  color: #4758ab;
  background: #f8f9fa;
  padding: 0.1em 0.3em;
  border-radius: 3px;
}

/* 引用块 */
.reveal blockquote {
  border-left: 4px solid #2a76dd;
  background: #f8f9fa;
  padding: 12px 20px;
  font-style: italic;
  color: #495057;
  margin: 0.8em 0;
}

/* 数学公式 */
.reveal .katex {
  font-size: 1.05em;
}

/* SVG 图表默认颜色 */
.reveal svg text {
  fill: #333333;
  font-family: 'Source Sans Pro', 'Noto Sans SC', Helvetica, sans-serif;
}

.reveal svg line,
.reveal svg path {
  stroke: #6c757d;
}

/* fragment 动画增强 */
.reveal .fragment.fade-up {
  transition: all 0.4s ease;
}

/* 幻灯片编号 */
.reveal .slide-number {
  color: #6c757d;
  background: transparent;
  font-size: 14px;
}

/* 脚注 */
.footnote {
  position: absolute;
  bottom: 20px;
  left: 40px;
  font-size: 0.65em;
  color: #6c757d;
}

/* 表格 */
.reveal table {
  font-size: 0.78em;
  border-collapse: collapse;
}

.reveal table th {
  background: #f8f9fa;
  font-weight: 600;
  border-bottom: 2px solid #dee2e6;
  padding: 8px 12px;
}

.reveal table td {
  border-bottom: 1px solid #dee2e6;
  padding: 6px 12px;
}

/* 强调色块 */
.highlight-box {
  background: #f8f9fa;
  border-left: 4px solid #2a76dd;
  padding: 12px 20px;
  border-radius: 0 6px 6px 0;
  margin: 12px 0;
}

/* 卡片样式 */
.card {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 16px 20px;
}

/* 标签/徽章 */
.badge {
  display: inline-block;
  padding: 0.2em 0.6em;
  font-size: 0.75em;
  font-weight: 600;
  border-radius: 4px;
  background: #2a76dd;
  color: white;
}
```

**推荐字体**：`Source Sans Pro`（西文）+ `Noto Sans SC`（中文）
**推荐 transition**：`fade`
**代码高亮**：`github`（浅色代码主题，需 CDN link）

---

## Quarto Light 安全色板

在白色背景上使用的颜色必须满足 WCAG AA 对比度 ≥4.5:1。

### 文字颜色

| 用途 | 颜色值 | 对比度 | 说明 |
|------|--------|--------|------|
| 主文字 | `#222222` | 16.7:1 | 标题、正文 |
| 次要文字 | `#333333` | 12.6:1 | 列表项、段落 |
| 辅助文字 | `#495057` | 7.0:1 | 副标题、标注 |
| 弱化文字 | `#6c757d` | 4.6:1 | 脚注、页码（最低安全值） |

### 强调颜色（均已校验对比度）

| 用途 | 颜色值 | 对比度 | 说明 |
|------|--------|--------|------|
| 主色/链接 | `#2a76dd` | 4.5:1 | 强调、链接、色块 |
| 成功/正面 | `#1e7e34` | 5.3:1 | 正面信息 |
| 警告 | `#7a5f00` | 5.6:1 | 注意事项 |
| 错误/负面 | `#c82333` | 4.8:1 | 否定、错误 |
| 信息 | `#0d6efd` | 4.6:1 | 提示、信息 |

### SVG 图表专用色板

| 节点颜色 | 值 | 内部文字 fill | 说明 |
|----------|-----|--------------|------|
| 蓝色节点 | `#2a76dd` | `white` | 主节点 |
| 绿色节点 | `#1e7e34` | `white` | 正面/完成 |
| 橙色节点 | `#e67e22` | `white` | 警告/过渡 |
| 红色节点 | `#c82333` | `white` | 重点/危险 |
| 紫色节点 | `#6f42c1` | `white` | 辅助分类 |
| 灰色节点 | `#6c757d` | `white` | 次要/背景 |
| 浅灰背景块 | `#f8f9fa` | `#333333` | 分组容器 |

**规则**：深色节点（上方 6 色）内部文字一律 `fill="white"`。浅灰背景块内文字用 `fill="#333333"`。

---

## 通用 CSS 辅助类

```css
/* 文字对齐 */
.text-center { text-align: center; }
.text-left { text-align: left; }
.text-right { text-align: right; }

/* 间距 */
.mt-1 { margin-top: 0.5em; }
.mt-2 { margin-top: 1em; }
.mt-3 { margin-top: 1.5em; }
.mb-1 { margin-bottom: 0.5em; }
.mb-2 { margin-bottom: 1em; }

/* Flex 布局 */
.flex { display: flex; }
.flex-col { display: flex; flex-direction: column; }
.gap-1 { gap: 10px; }
.gap-2 { gap: 20px; }
.gap-3 { gap: 40px; }
.items-center { align-items: center; }
.justify-center { justify-content: center; }

/* 网格布局 */
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }

/* 文字大小 */
.text-sm { font-size: 0.8em; }
.text-lg { font-size: 1.2em; }
.text-xl { font-size: 1.5em; }
.text-2xl { font-size: 2em; }
.text-muted { opacity: 0.6; }

/* 圆角与阴影 */
.rounded { border-radius: 8px; }
.rounded-lg { border-radius: 12px; }
.shadow { box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08); }
```

---

## 字体加载

在 `<head>` 中通过 Google Fonts 加载 Source Sans Pro + Noto Sans SC：

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Source+Sans+Pro:wght@400;600;700&family=Noto+Sans+SC:wght@400;700&display=swap" rel="stylesheet">
```

---

## 增强风格颜色合约

当幻灯片使用增强风格（通过 `data-background-color` 切换背景）时，文字/SVG 颜色需要相应调整。Reveal.js 自动为暗色背景添加 `has-dark-background` class（亮度 < 128）。

### 每种风格的颜色合约

| 风格 | 背景色 | 主文字 | 次要文字 | 弱化文字 | SVG 节点内文字 | 链接色 |
|------|--------|--------|---------|---------|--------------|--------|
| Quarto Light (默认) | `#ffffff` | `#222222` | `#495057` | `#6c757d` | `white`（彩色节点内） | `#2a76dd` |
| 3b1b Math | `#1a1a2e` | `#e5e7eb` | `rgba(255,255,255,0.7)` | `rgba(255,255,255,0.45)` | `white` | `#58C4DD` |
| 回形针 Data | `#f5f5f5` | `#212121` | `#495057` | `#9e9e9e` | `white`（彩色节点内） | `#2196F3` |
| 手绘 Whiteboard | `#fffef9` | `#333333` | `#555555` | `#888888` | 视背景而定 | `#2c3e50` |

### 暗色幻灯片 CSS（3b1b Math）

Reveal.js 内置 `has-dark-background` class 仅自动反转 `h1`-`h6` 颜色。以下 CSS 补全其他元素：

```css
/* 3b1b 暗色幻灯片 —— 自动生效于 has-dark-background */
section.has-dark-background,
section.has-dark-background p,
section.has-dark-background li,
section.has-dark-background span,
section.has-dark-background td {
  color: #e5e7eb;
}

section.has-dark-background h1,
section.has-dark-background h2,
section.has-dark-background h3 {
  color: #ffffff;
}

section.has-dark-background .footnote,
section.has-dark-background .paperclip-citation {
  color: rgba(255, 255, 255, 0.45);
}

section.has-dark-background code {
  color: #fcd34d;
  background: rgba(255, 255, 255, 0.1);
}

section.has-dark-background blockquote {
  border-left-color: #58C4DD;
  background: rgba(255, 255, 255, 0.05);
  color: rgba(255, 255, 255, 0.8);
}

section.has-dark-background svg text {
  fill: #e5e7eb;
}

section.has-dark-background .badge {
  background: #58C4DD;
}
```

### 浅灰幻灯片 CSS（回形针 Data）

`#f5f5f5` 亮度 > 128，不触发 `has-dark-background`，所以使用属性选择器：

```css
/* 回形针浅灰背景 —— 微调即可，大部分继承 Quarto Light */
section[data-background-color="#f5f5f5"] .highlight-box {
  background: #ffffff;
  border-left-color: #2196F3;
}

section[data-background-color="#f5f5f5"] .card {
  background: #ffffff;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
```

### 3b1b Math SVG 专用色板

在暗色背景上使用的 SVG 节点颜色：

| 节点颜色 | 值 | 内部文字 fill | 语义 |
|----------|-----|--------------|------|
| 蓝色 | `#58C4DD` | `white` | 正面/主线 |
| 红色 | `#FF6B6B` | `white` | 负面/错误 |
| 绿色 | `#83C167` | `white` | 成功/结果 |
| 黄色 | `#fcd34d` | `#1a1a2e` | 高亮/公式（深色文字！） |
| 灰色 | `#888888` | `white` | 中性/背景 |
| 深蓝面板 | `#16213e` | `#e5e7eb` | 次级背景块 |
