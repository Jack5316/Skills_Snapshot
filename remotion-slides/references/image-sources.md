# 图片获取与嵌入详情

> **加载时机**：Phase 0 标注配图意图时 + Phase 2 嵌入图片时。
> 本文件包含 Pexels API 调用与下载、Gemini AI 生成流程与提示词约束、论文首页滚动动画的完整实现。

---

## Pexels 配图集成（强制执行）

**核心原则**：在适合的幻灯片中加入 Pexels 高质量图片作为背景或装饰，提升视觉冲击力。纯 SVG/纯文字幻灯片容易显得单调。

**使用时机**：

| 幻灯片类型 | 是否使用 Pexels | 方式 |
|------------|---------------|------|
| 封面/标题页 | ✅ | `data-background-image` + 暗色叠层 |
| 数据对比页（回形针） | ❌ | 数据本身就是视觉焦点 |
| 公式推导页（3b1b） | ❌ | 暗色纯色背景更适合公式 |
| SVG 图表页 | ❌ | SVG 已提供视觉内容 |
| 概念讲解页 | ✅ 可选 | 淡化背景图增加氛围 |
| 总结/结尾页 | ✅ | 收尾页配图增强记忆 |

**搜索策略**：

```bash
# 使用 Pexels API 搜索相关主题图片
eval "$(grep '^export ' ~/.config/secrets.zsh)"
curl -s -H "Authorization: ${PEXELS_API_KEY}" \
  "https://api.pexels.com/v1/search?query=<主题关键词>&per_page=5&orientation=landscape"
```

**嵌入方式**（下载到 images/，相对路径引用）：

```bash
# 下载 Pexels 图片到 images/ 目录（带裁剪参数，CDN 端裁剪）
curl -sL "https://images.pexels.com/photos/<ID>/pexels-photo-<ID>.jpeg?auto=compress&cs=tinysrgb&fit=crop&h=627&w=1200" \
  -o "<output-dir>/images/pexels-<ID>.jpg"
```

```html
<!-- 方式 1：全屏背景图 + 暗色叠层（推荐） -->
<section data-background-image="images/pexels-<id>.jpg"
         data-background-opacity="0.2">
  <!-- 内容在叠层之上 -->
</section>

<!-- 方式 2：行内装饰图 -->
<img src="images/pexels-<id>.jpg"
     style="border-radius:8px; max-width:40%; float:right; margin-left:20px;"
     alt="描述文字">
```

**必须遵守**：
1. 每次使用 Pexels 图片时，在演讲者备注中标注 `Photo: Pexels / 摄影师名`
2. 不超过 4 张 Pexels 图片（过多会分散注意力）
3. `data-background-opacity` 不超过 `0.25`（太高会干扰文字阅读）

---

## Gemini AI 概念配图（v1.6 新增）

**核心定位**：填补 SVG 图表（结构化）和 Pexels 照片（写实）之间的空白——为**抽象概念、隐喻类比、场景叙事**类幻灯片提供定制化 AI 生成插图。

**使用前提**：需要 `GEMINI_API_KEY`（存储在 `~/.config/secrets.zsh`）。如无 API key，降级为 Pexels 照片或纯 SVG。

### 适用场景（仅以下配图意图使用）

| 配图意图 | 示例 | 为什么不用 SVG/Pexels |
|----------|------|----------------------|
| `concept` | "注意力机制像聚光灯" | SVG 无法表达抽象隐喻，Pexels 找不到精确匹配 |
| `metaphor` | "知识蒸馏 = 大师教学徒" | 需要定制化视觉隐喻，通用照片无法传达 |
| `scene` | "传统方式 vs 新方案的工作场景" | 需要特定情境，Pexels 只能近似匹配 |

### 数量限制

- **每份演示文稿最多 3 张** Gemini AI 配图（与 Pexels 的 4 张限制独立计数）
- 大部分幻灯片仍使用 SVG 图表和文字——AI 配图是**点缀**，不是主力

### 生成流程

```bash
# Step 1: 加载 API key
eval "$(grep '^export ' ~/.config/secrets.zsh)"

# Step 2: 调用 Gemini 生成图片
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp-image-generation:generateContent?key=${GEMINI_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "contents": [{"parts": [{"text": "生成一张信息图：[具体描述]。风格要求：扁平几何为主，极简，浅灰白背景 #F8F9FA，留白充足（≥40%），文字只做标签不堆砌。禁止使用：机器人、大脑、电路板、火箭等 AI 陈词滥调。宽高比 16:9。"}]}],
    "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}
  }' > /tmp/gemini_response.json

# Step 3: 提取 base64 图片数据
python3 -c "
import json, base64
r = json.load(open('/tmp/gemini_response.json'))
for part in r['candidates'][0]['content']['parts']:
    if 'inlineData' in part:
        img_data = part['inlineData']['data']
        with open('/tmp/gemini_slide_img.png', 'wb') as f:
            f.write(base64.b64decode(img_data))
        print('OK: saved to /tmp/gemini_slide_img.png')
        break
"

# Step 4: 压缩为 JPEG 并保存到 images/
convert /tmp/gemini_slide_img.png -quality 80 -resize "1200x675>" <output-dir>/images/gemini-01.jpg
# 或使用 Python: PIL Image.open().save(quality=80)
```

### 嵌入方式

```html
<!-- 方式 1：概念配图（居中展示，带圆角） -->
<div style="text-align:center;">
  <img src="images/gemini-01.jpg"
       style="border-radius:12px; max-width:70%; box-shadow: 0 4px 20px rgba(0,0,0,0.1);"
       alt="概念描述" />
</div>

<!-- 方式 2：左图右文（概念 + 解释） -->
<div style="display:flex; align-items:center; gap:30px;">
  <img src="images/gemini-02.jpg"
       style="border-radius:12px; max-width:45%;" alt="隐喻描述" />
  <div>
    <h3>核心概念</h3>
    <p>解释文字...</p>
  </div>
</div>
```

### 提示词设计约束（来自 smart-illustrator 方法论）

生成 Gemini 提示词时必须遵守以下规则：

1. **75/25 法则**：画面 75% 为几何扁平元素，≤25% 手绘点缀（箭头、圈画、短标注）
2. **留白 ≥40%**：画面不拥挤，信息聚焦
3. **文字只做标签**：图中文字限关键词/短语，不写段落
4. **禁忌符号**：禁止机器人、大脑、电路板、火箭、霓虹渐变、全息效果、粒子特效——这些是 AI 绘图最常见的"AI 味"败笔
5. **色彩克制**：背景浅灰白 `#F8F9FA`，主色 Sky Blue `#38BDF8` + Amber `#F59E0B`，不用霓虹色
6. **单一焦点**：一张图只表达一个核心概念，不混合多个隐喻

---

## 论文展示：滚动缩放动画（论文类输入专用）

**适用条件**：输入为学术论文时，必须在首尾添加「论文展示」幻灯片。

**继承自** remotion-video 的 Scene01-02 论文展示机制，适配 Reveal.js：

### 开场（2 张 auto-animate 幻灯片）

| 幻灯片 | 内容 | 动画 |
|--------|------|------|
| Paper-01 | 论文首页全屏展示 | CSS `@keyframes paper-scroll` 自动从上向下滚动 |
| Paper-02 | 论文缩至左侧 + 右侧信息卡 | `data-auto-animate` 平滑缩放+位移 |

### 收尾（1 张幻灯片，在总结页之前）

| 幻灯片 | 内容 | 动画 |
|--------|------|------|
| Paper-End | 论文首页再次出现 + 核心贡献标注 | fragment 逐条揭示 |

### 论文首页图片获取

```bash
# 从 arxiv 下载论文 PDF 并转换首页为 PNG
curl -sL "https://arxiv.org/pdf/<PAPER_ID>" -o paper.pdf
pdftoppm -f 1 -l 1 -r 200 -png paper.pdf paper-page
# 保存到 images/ 目录
mv paper-page-01.png <output-dir>/images/paper-page-01.png
```

### CSS 实现

```css
/* 论文滚动动画：当幻灯片可见时自动播放 */
@keyframes paper-scroll {
  0%   { transform: translateY(0); }
  100% { transform: translateY(-25%); }
}
.present .paper-scroll-img {
  animation: paper-scroll 4s ease-in-out 0.5s forwards;
}

/* 论文容器：白色圆角卡片 + 阴影 */
.paper-container {
  overflow: hidden;
  border-radius: 8px;
  box-shadow: 0 8px 40px rgba(0,0,0,0.5);
  background: white;
}
```

### HTML 结构

```html
<!-- Paper-01: 全屏展示 + 滚动 -->
<section data-auto-animate data-background-color="#0f0f1a">
  <div data-id="paper" class="paper-container"
       style="width:480px; height:640px; margin:0 auto;">
    <img class="paper-scroll-img" src="images/paper-page-01.png"
         style="width:100%;" />
  </div>
  <p data-id="hint" style="text-align:center; color:rgba(255,255,255,0.4);
     font-size:0.7em; margin-top:1em;">论文来源信息</p>
</section>

<!-- Paper-02: 缩小 + 信息卡 -->
<section data-auto-animate data-background-color="#0f0f1a">
  <div style="display:flex; align-items:center; justify-content:center; gap:40px;">
    <div data-id="paper" class="paper-container"
         style="width:260px; height:350px;">
      <img src="images/paper-page-01.png" style="width:100%;" />
    </div>
    <div>
      <h2>论文标题</h2>
      <p>作者列表</p>
      <blockquote>摘要节选</blockquote>
      <span class="badge">会议/期刊</span>
    </div>
  </div>
</section>
```

**关键参数**：

| 参数 | 值 | 说明 |
|------|---|------|
| Paper-01 容器 | 480×640px | 接近 A4 比例 |
| Paper-02 容器 | 260×350px | 缩小约 54% |
| 滚动距离 | translateY(-25%) | 滚过标题区到摘要区 |
| 滚动时长 | 4s | 不急不慢 |
| auto-animate 时长 | 默认 1s | 缩放过渡 |
