import os
import shlex
import subprocess
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

SKILL_DIR = Path(os.environ.get(
    "LOGO_SKILL_DIR",
    Path(__file__).resolve().parents[1] / "upstream" / "skills" / "logo-design"
)).resolve()
SCRIPTS = (SKILL_DIR / "scripts").resolve()
WORK_DIR = Path(os.environ.get("LOGO_WORK_DIR", "/tmp/logo-design-work")).resolve()
WORK_DIR.mkdir(parents=True, exist_ok=True)

mcp = FastMCP("Logo Design Studio", host=os.environ.get("HOST", "0.0.0.0"),
              port=int(os.environ.get("PORT", "8000")))

def _check_ready():
    if not (SKILL_DIR / "SKILL.md").is_file():
        raise RuntimeError(
            f"上游 Skill 未找到：{SKILL_DIR}。请设置 LOGO_SKILL_DIR，"
            "并确保其中包含 SKILL.md 和 scripts/。"
        )

def _safe_file(name: str) -> Path:
    p = (WORK_DIR / name).resolve()
    if WORK_DIR not in p.parents and p != WORK_DIR:
        raise ValueError("文件路径必须位于 LOGO_WORK_DIR 内")
    return p

def _run(script: str, args: list[str], timeout: int = 120) -> str:
    _check_ready()
    path = (SCRIPTS / script).resolve()
    if SCRIPTS not in path.parents or not path.is_file():
        raise FileNotFoundError(f"上游脚本不存在：{script}")
    cmd = ["python3", str(path), *args]
    proc = subprocess.run(cmd, cwd=str(SKILL_DIR), capture_output=True,
                          text=True, timeout=timeout)
    out = (proc.stdout or "") + (("\n" + proc.stderr) if proc.stderr else "")
    if proc.returncode:
        raise RuntimeError(f"{script} 执行失败（{proc.returncode}）：\n{out[-12000:]}")
    return out[-12000:] or "执行完成。"

@mcp.tool()
def logo_skill_info() -> str:
    """读取上游 Logo Design Skill 的工作流和设计原则。"""
    _check_ready()
    content = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    return content[:18000]

@mcp.tool()
def logo_search_library(
    query: str = "",
    industry: str = "",
    subject: str = "",
    technique: str = "",
    mark_type: str = "",
    exemplary_only: bool = False,
    summary: bool = False,
    limit: int = 20
) -> str:
    """搜索上游 1,400+ SVG 参考库。只用于学习构造和行业惯例，不复制现有商标。"""
    args = []
    for flag, value in [
        ("--query", query), ("--industry", industry), ("--subject", subject),
        ("--technique", technique), ("--type", mark_type)
    ]:
        if value:
            args += [flag, value]
    if exemplary_only:
        args.append("--exemplary")
    if summary:
        args.append("--summary")
    args += ["--limit", str(max(1, min(limit, 100)))]
    return _run("search_library.py", args)

@mcp.tool()
def logo_write_svg(filename: str, svg_content: str) -> str:
    """将助手生成的 SVG 源码写入工作目录，供上游审查、渲染和导出脚本使用。"""
    p = _safe_file(filename)
    if p.suffix.lower() != ".svg":
        raise ValueError("文件名必须以 .svg 结尾。")
    if "<svg" not in svg_content or "</svg>" not in svg_content:
        raise ValueError("内容看起来不是完整 SVG 文档。")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(svg_content, encoding="utf-8")
    return f"SVG 已写入：{p.name}（{p.stat().st_size} bytes）"

@mcp.tool()
def logo_audit_svg(filename: str) -> str:
    """调用上游 svg_audit.py 审查工作目录中的 SVG。"""
    p = _safe_file(filename)
    if p.suffix.lower() != ".svg" or not p.is_file():
        raise ValueError("请提供工作目录中已存在的 SVG 文件名。")
    return _run("svg_audit.py", [str(p)])

@mcp.tool()
def logo_render_png(filename: str, size: int = 512, output: str = "") -> str:
    """调用上游渲染器把 SVG 渲染成 PNG。"""
    src = _safe_file(filename)
    if src.suffix.lower() != ".svg" or not src.is_file():
        raise ValueError("输入必须是工作目录中已存在的 SVG 文件。")
    dst = _safe_file(output or (src.stem + f"-{size}.png"))
    return _run("render_png.py", [str(src), "--size", str(max(16, min(size, 4096))), "-o", str(dst)])

@mcp.tool()
def logo_make_concept_sheet(
    svg_files: list[str],
    names: list[str],
    notes: list[str],
    output: str = "concepts.png",
    recommend: int = 1,
    greyscale: bool = True
) -> str:
    """调用上游 concept_sheet.py 制作概念总览图；SVG 文件需预先放入工作目录。"""
    if not (2 <= len(svg_files) <= 12) or len(names) != len(svg_files) or len(notes) != len(svg_files):
        raise ValueError("svg_files、names、notes 数量必须相同，且方案数为 2–12。")
    paths = [_safe_file(x) for x in svg_files]
    if any(p.suffix.lower() != ".svg" or not p.is_file() for p in paths):
        raise ValueError("所有输入都必须是工作目录中已存在的 SVG 文件。")
    out = _safe_file(output)
    args = [str(p) for p in paths] + ["--names", *names, "--notes", *notes,
            "--recommend", str(max(1, min(recommend, len(paths)))), "-o", str(out)]
    if greyscale:
        args.append("--greyscale")
    return _run("concept_sheet.py", args)

@mcp.tool()
def logo_preview_sheet(svg_files: list[str], output: str = "preview.html", industry: str = "") -> str:
    """调用上游 preview_sheet.py 生成尺寸、单色、反白等测试页。"""
    paths = [_safe_file(x) for x in svg_files]
    if not paths or any(p.suffix.lower() != ".svg" or not p.is_file() for p in paths):
        raise ValueError("请提供工作目录中已存在的 SVG 文件。")
    out = _safe_file(output)
    args = [str(p) for p in paths]
    args += ["-o", str(out)]
    if industry:
        args += ["--refs-industry", industry]
    return _run("preview_sheet.py", args)

@mcp.tool()
def logo_export_variants(
    filename: str,
    title: str = "Brand logo",
    mono: str = "#111111",
    output_dir: str = "exports",
    web_icons: bool = True
) -> str:
    """调用上游 export_variants.py 导出黑白、单色及图标变体。"""
    src = _safe_file(filename)
    if src.suffix.lower() != ".svg" or not src.is_file():
        raise ValueError("输入必须是工作目录中已存在的 SVG 文件。")
    out = _safe_file(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    args = [str(src), "--title", title, "--mono", mono, "--out-dir", str(out)]
    if web_icons:
        args.append("--web-icons")
    return _run("export_variants.py", args, timeout=180)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
