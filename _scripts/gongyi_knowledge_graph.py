"""Build a knowledge graph for 工艺文件 process engineering documents.

Scans the 工艺文件 directory, reads key PDFs and markdown seeds,
then uses AI to generate a structured Obsidian knowledge graph note.
"""

import argparse
import subprocess
import sys
from datetime import date
from pathlib import Path

from config import summarize, save_note, track

# Default path to 工艺文件 directory
DEFAULT_GONGYI_PATH = Path.home() / "Downloads" / "工艺文件"

# Key PDFs to read for deeper context (most representative of product families)
KEY_PDFS = [
    "1作业指导书/C014-MC1027 柴发方舱集成生产作业指导书.pdf",
    "1作业指导书/C014-MC1019 配电方舱集成生产控制作业指导书.pdf",
    "1作业指导书/C014-MC1020 IT液冷撬块集成生产控制作业指导书.pdf",
    "1作业指导书/C014-MC1026 配电方舱上电测试作业指导书.pdf",
    "1作业指导书/C014-MC1007 手工电弧焊工艺规范.pdf",
]

# Markdown seed files
SEED_FILES = [
    "工艺文件学习记录汇总.md",
    "工艺科实习学习手册.md",
]

GRAPH_PROMPT = """你是一位工业设备制造领域的知识图谱专家，也是一位新入职管培生的学习导师。

基于以下工艺文件目录和内容，构建一份结构化的工艺知识图谱，以 Obsidian Markdown 格式输出。

**输出要求（按此顺序，每节用 ## 二级标题）：**

## 工艺文件全景图（Mermaid）
用 Mermaid graph TD 绘制三层关系图：
- 顶层：产品族（柴发方舱、配电方舱、IT液冷、集装箱、钣金件等）
- 中层：核心工艺环节（结构件→焊接→管道→电气→测试→防护）
- 底层：关键文档编号（MC1027、MC1019等）
节点间用箭头表示依赖关系。

## 产品体系
用表格列出每个产品族及其核心文档、对应过程卡和工序流转卡编号。

## 知识领域分类
按以下领域分类所有文档（每类用 ### 三级标题 + 列表）：
- 安全规范（高处/动火/化学品/吊装）
- 焊接工艺（弧焊/氩弧焊/CO2/法兰焊）
- 电气装配（电缆/铜排/母线/配电柜）
- 管道系统（安装/吹扫/严密性试验/柴油管路）
- 结构件制造（集装箱/钣金/降噪箱/防火门）
- 检测与测试（上电测试/绝缘测试/PT探伤/盐雾）
- 集成生产（方舱整机集成/撬块集成）

## 项目地图
用表格列出已实施项目（从过程卡文件名推断）：地区 × 产品类型 × 过程卡版本。

## 管培生8周学习路径
基于文档依赖关系和实习手册，给出按周排列的学习顺序（先基础后专业，先安全后工艺）。
每项标注文档编号，用 [[wikilink]] 格式。

## 核心概念索引
列出 20-30 个关键工艺概念，每个概念用 [[wikilink]] 格式，简要说明（1-2句）。

**格式规范：**
- 文档引用一律用 [[MC编号 文档名]] 格式
- 产品名用 [[产品族名]] 格式
- 不要输出 YAML frontmatter
- Mermaid 代码块用 ```mermaid 包裹
- 保持中文输出

**注意：** 注意工艺知识与质量管理、安全合规的交叉点，在适当位置标注跨域关联。"""


def scan_directory(gongyi_path: Path) -> dict:
    """Scan 工艺文件 directory and return categorized file index."""
    categories = {}
    for subdir in sorted(gongyi_path.iterdir()):
        if subdir.is_dir() and not subdir.name.startswith("."):
            files = []
            for f in sorted(subdir.rglob("*")):
                if f.is_file() and not f.name.startswith(".") and f.suffix not in (".json",):
                    # Use relative path from subdir
                    rel = f.relative_to(subdir)
                    files.append(str(rel))
            if files:
                categories[subdir.name] = files
    return categories


def read_markdown_seeds(gongyi_path: Path) -> str:
    """Read the two markdown learning notes as knowledge seeds."""
    content = ""
    for filename in SEED_FILES:
        seed_file = gongyi_path / filename
        if seed_file.exists():
            content += f"\n\n### {filename}\n\n"
            content += seed_file.read_text(encoding="utf-8")
    return content.strip()


def extract_pdf_text(pdf_path: Path, max_chars: int = 4000) -> str:
    """Extract text from PDF using pdftotext (poppler) or pypdf fallback."""
    # Try pdftotext first
    try:
        result = subprocess.run(
            ["pdftotext", "-layout", str(pdf_path), "-"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout[:max_chars]
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Fallback: pypdf
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(pdf_path))
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
            if len(text) >= max_chars:
                break
        if text.strip():
            return text[:max_chars]
    except ImportError:
        pass

    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(str(pdf_path))
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
            if len(text) >= max_chars:
                break
        if text.strip():
            return text[:max_chars]
    except ImportError:
        pass

    return f"[无法提取文本: {pdf_path.name}]"


def read_key_pdfs(gongyi_path: Path) -> str:
    """Read excerpts from key PDFs for deeper product knowledge."""
    content = ""
    for rel_path in KEY_PDFS:
        pdf_path = gongyi_path / rel_path
        if pdf_path.exists():
            print(f"  读取 PDF: {pdf_path.name}")
            text = extract_pdf_text(pdf_path)
            content += f"\n\n### {pdf_path.name}\n\n{text}"
        else:
            print(f"  未找到: {rel_path}")
    return content.strip()


def format_file_index(categories: dict) -> str:
    """Format the file index as structured text for the AI prompt."""
    lines = ["# 工艺文件目录结构\n"]
    total = 0
    for category, files in categories.items():
        lines.append(f"\n## {category} ({len(files)} 个文件)")
        for f in files:
            lines.append(f"  - {f}")
        total += len(files)
    lines.insert(1, f"总计：{total} 个文件，{len(categories)} 个类别\n")
    return "\n".join(lines)


def build_knowledge_graph(gongyi_path: Path, include_pdfs: bool = True) -> str:
    """Build the knowledge graph using AI."""
    print("扫描目录结构...")
    categories = scan_directory(gongyi_path)
    file_index = format_file_index(categories)

    print("读取学习记录...")
    md_seeds = read_markdown_seeds(gongyi_path)

    pdf_excerpts = ""
    if include_pdfs:
        print("读取核心 PDF（5 个）...")
        pdf_excerpts = read_key_pdfs(gongyi_path)

    # Assemble input for AI
    ai_input = f"""{file_index}

---

# 学习记录（用户已整理）

{md_seeds}
"""

    if pdf_excerpts:
        ai_input += f"""

---

# 核心 PDF 摘录（供深度理解产品工艺）

{pdf_excerpts}
"""

    print("AI 生成知识图谱（需要约 30-60 秒）...")
    graph_content = summarize(ai_input, GRAPH_PROMPT)

    today = date.today().strftime("%Y-%m-%d")
    header = f"# 工艺知识图谱\n\n> 生成日期：{today} | 来源：{gongyi_path}\n\n"
    return header + graph_content


def main():
    parser = argparse.ArgumentParser(description="工艺文件知识图谱生成器")
    parser.add_argument(
        "--path",
        type=Path,
        default=DEFAULT_GONGYI_PATH,
        help=f"工艺文件目录路径（默认：{DEFAULT_GONGYI_PATH}）",
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="保存到 Obsidian vault",
    )
    parser.add_argument(
        "--no-pdf",
        action="store_true",
        help="跳过 PDF 读取，仅用文件名和学习记录（更快）",
    )
    args = parser.parse_args()

    gongyi_path = args.path
    if not gongyi_path.exists():
        print(f"错误：目录不存在：{gongyi_path}", file=sys.stderr)
        sys.exit(1)

    result = build_knowledge_graph(gongyi_path, include_pdfs=not args.no_pdf)

    if args.save:
        today = date.today().strftime("%Y-%m-%d")
        path = save_note(f"Sources/工艺知识图谱 - {today}.md", result)
        track("gongyi_knowledge_graph", "generate", "success", saved=str(path))
    else:
        print("\n" + "=" * 60)
        print(result)

    return result


if __name__ == "__main__":
    main()
