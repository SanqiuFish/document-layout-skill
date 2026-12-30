#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描模板 / 格式规范 / 指导文件，生成「要求复述表」初稿。

用法：
  python scan_requirements.py --out 要求扫描.md 规范.docx 模板.dotx 要求.pdf 说明.md
  python scan_requirements.py --out 要求扫描.md --force --max-para 80 竞赛规则.pdf

只做提取与结构化，不判断对错。提取不到的内容（扫描版 PDF、.doc 二进制、损坏文件）会明确标注
并提示记为「待确认」，不要用猜测补齐。生成后在复述表里逐条填写「我的理解」，交用户确认后再排版。
"""
import argparse
import datetime as _dt
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TWIP_CM = 2.54 / 1440.0


def _tw(val, scale):
    try:
        return round(int(val) * scale, 2)
    except (TypeError, ValueError):
        return None


def _display_path(path):
    cwd = Path.cwd().resolve()
    resolved = path.resolve()
    if resolved.is_relative_to(cwd):
        return resolved.relative_to(cwd).as_posix()
    return path.name


def _sanitize_error(exc, path):
    msg = str(exc)
    disp = _display_path(path)
    resolved = path.resolve()
    full_variants = sorted(
        {str(resolved), resolved.as_posix(), str(path), path.as_posix()},
        key=len,
        reverse=True,
    )
    for pat in full_variants:
        if pat:
            msg = re.sub(re.escape(pat), lambda _: disp, msg, flags=re.IGNORECASE)
    parent_variants = sorted(
        {str(resolved.parent), resolved.parent.as_posix(), str(path.parent), path.parent.as_posix()},
        key=len,
        reverse=True,
    )
    for pat in parent_variants:
        if pat and pat not in (".", "/", "\\"):
            msg = re.sub(re.escape(pat) + r"[\\/]+", "", msg, flags=re.IGNORECASE)
            msg = re.sub(re.escape(pat), ".", msg, flags=re.IGNORECASE)
    return msg


def docx_scan(path, max_para):
    from zipfile import BadZipFile
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            if "word/document.xml" not in names:
                return {"error": "OOXML 缺少 word/document.xml，无法作为 Word 文档/模板解析"}
            doc = ET.fromstring(z.read("word/document.xml"))
            paras, headings = [], []
            for p in doc.iter(W + "p"):
                text = "".join(t.text or "" for t in p.iter(W + "t")).strip()
                if not text:
                    continue
                style = ""
                ppr = p.find(W + "pPr")
                if ppr is not None:
                    ps = ppr.find(W + "pStyle")
                    if ps is not None:
                        style = ps.get(W + "val", "")
                paras.append((style, text))
                if style.lower().startswith("heading") or style in ("1", "2", "3", "4"):
                    headings.append((style, text))
            sections = []
            for sp in doc.iter(W + "sectPr"):
                info = {}
                pg = sp.find(W + "pgSz")
                if pg is not None:
                    info["纸张 cm"] = "%s x %s" % (_tw(pg.get(W + "w"), TWIP_CM), _tw(pg.get(W + "h"), TWIP_CM))
                mg = sp.find(W + "pgMar")
                if mg is not None:
                    for key in ("top", "bottom", "left", "right", "header", "footer", "gutter"):
                        v = mg.get(W + key)
                        if v is not None:
                            info["边距 %s cm" % key] = _tw(v, TWIP_CM)
                cols = sp.find(W + "cols")
                if cols is not None:
                    info["栏数"] = cols.get(W + "num")
                sections.append(info)
            styles = []
            if "word/styles.xml" in names:
                st = ET.fromstring(z.read("word/styles.xml"))
                for s in st.iter(W + "style"):
                    nm = s.find(W + "name")
                    if nm is not None:
                        styles.append((s.get(W + "styleId", ""), nm.get(W + "val", "")))
            tables = len(list(doc.iter(W + "tbl")))
            headers = []
            for name in sorted(n for n in names if re.match(r"word/(header|footer)\d*\.xml$", n)):
                root = ET.fromstring(z.read(name))
                txt = "".join(t.text or "" for t in root.iter(W + "t")).strip()
                headers.append((name.split("/")[-1], txt))
    except (BadZipFile, OSError, KeyError, ET.ParseError, ValueError, RuntimeError) as exc:
        return {"error": "无法解析 docx/dotx：%s" % _sanitize_error(exc, path)}

    return {
        "paras": paras[:max_para],
        "total_paras": len(paras),
        "headings": headings[:60],
        "sections": sections,
        "styles": styles,
        "tables": tables,
        "headers": headers,
    }


def pdf_scan(path, max_para):
    try:
        from pypdf import PdfReader
    except ImportError:
        try:
            from PyPDF2 import PdfReader
        except ImportError:
            return {"error": "未安装 pypdf/PyPDF2，无法抽取 PDF 文本；可先转成 docx 或提供文字版（未提取项须标为「待确认」）"}
    try:
        reader = PdfReader(str(path))
        pages = []
        empty_pages = 0
        for page in reader.pages:
            extracted = (page.extract_text() or "").strip()
            if not extracted:
                empty_pages += 1
            pages.append(extracted)
        text = "\n\n".join(p for p in pages if p)
        paras = [("", ln.strip()) for ln in text.splitlines() if ln.strip()]
        total_pages = len(pages)
        if not paras:
            return {
                "error": "PDF 共 %d 页均未提取到可检索文字，疑似扫描版或纯图片 PDF；条款须人工核对并标为「待确认」，禁止猜测补齐" % total_pages
            }
        res = {"paras": paras[:max_para], "total_paras": len(paras), "pages": total_pages}
        if empty_pages > 0:
            res["scan_warning"] = "共 %d 页中有 %d 页未提取到可检索文字，对应页面条款须人工核对并标为「待确认」" % (
                total_pages, empty_pages
            )
        return res
    except Exception as exc:  # noqa: BLE001 - 报告而不是中断整次扫描
        return {"error": "PDF 解析失败：%s" % _sanitize_error(exc, path)}


def text_scan(path, max_para):
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        return {"error": "无法读取文件：%s" % _sanitize_error(exc, path)}
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            raw = raw_bytes.decode(enc)
            break
        except (UnicodeDecodeError, LookupError):
            continue
    else:
        return {"error": "文本编码无法识别"}
    paras, headings = [], []
    for ln in raw.splitlines():
        s = ln.strip()
        if not s:
            continue
        paras.append(("", s.lstrip("#").strip()))
        if s.startswith("#"):
            headings.append((s.split(" ", 1)[0], s.lstrip("# ").strip()))
    return {"paras": paras[:max_para], "total_paras": len(paras), "headings": headings[:60]}


def scan(path, max_para):
    ext = path.suffix.lower()
    if ext in (".docx", ".dotx"):
        return docx_scan(path, max_para)
    if ext == ".pdf":
        return pdf_scan(path, max_para)
    if ext in (".md", ".txt", ".markdown", ".tex"):
        return text_scan(path, max_para)
    if ext == ".doc":
        return {"error": "旧版 .doc 为二进制格式，脚本不解析；请用 Word/LibreOffice 另存为 .docx 后重扫"}
    return {"error": "不支持的类型 %s" % ext}


def main():
    ap = argparse.ArgumentParser(description="扫描模板与格式要求文件，输出要求复述表初稿")
    ap.add_argument("files", nargs="+", help="模板 / 规范 / 指导文件")
    ap.add_argument("--out", default="要求扫描.md", help="输出 markdown 路径")
    ap.add_argument("--force", action="store_true", help="允许覆盖已存在的输出文件（仍拒绝覆盖输入文件）")
    ap.add_argument("--max-para", type=int, default=120, help="每个文件最多摘录的段落数")
    args = ap.parse_args()

    out_path = Path(args.out).resolve()
    input_resolved = {Path(raw).resolve() for raw in args.files}
    if out_path in input_resolved:
        print("错误：--out 输出路径不能指向待扫描的输入文件，已拒绝覆写：%s" % args.out, file=sys.stderr)
        return 2
    if out_path.exists() and not args.force:
        print("错误：输出文件已存在（如需覆盖请显式加 --force）：%s" % args.out, file=sys.stderr)
        return 2

    out = ["# 要求扫描初稿", "", "生成时间：%s" % _dt.datetime.now().strftime("%Y-%m-%d %H:%M"), ""]
    for raw in args.files:
        path = Path(raw)
        out.append("## 文件：%s" % path.name)
        out.append("")
        if not path.is_file():
            out += ["- 状态：文件不存在或不是常规文件", ""]
            continue
        out.append("- 路径：`%s`" % _display_path(path))
        out.append("- 大小：%.1f KB" % (path.stat().st_size / 1024))
        info = scan(path, args.max_para)
        out.append("")
        if "error" in info:
            out += ["> 提取失败（请标为「待确认」）：%s" % info["error"], ""]
            continue
        if info.get("scan_warning"):
            out += ["> 提示：%s" % info["scan_warning"], ""]
        if "sections" in info and info["sections"]:
            out.append("### 节与页面")
            for i, sec in enumerate(info["sections"], 1):
                out.append("- 第 %d 节：%s" % (i, "，".join("%s=%s" % kv for kv in sec.items()) or "未读到页面设置"))
            out.append("")
        if "headings" in info and info["headings"]:
            out.append("### 识别到的标题结构（供核对章节义务）")
            for style, text in info["headings"]:
                out.append("- [%s] %s" % (style or "无样式", text))
            out.append("")
        if info.get("styles"):
            out.append("### 文档内样式（%d 个，列出非默认项）" % len(info["styles"]))
            skip = {"Normal", "正文", "Default Paragraph Font", "Table Normal", "No List"}
            listed = [s for s in info["styles"] if s[1] not in skip][:40]
            out.append("，".join(nm for _, nm in listed) or "（全部为默认样式）")
            out.append("")
        if "tables" in info:
            out.append("- 表格数量：%s" % info["tables"])
        if "headers" in info:
            for name, txt in info["headers"]:
                out.append("- %s：%s" % (name, txt or "（空）"))
        out.append("")
        out.append("### 文本摘录（前 %d 段，共 %d 段）" % (len(info["paras"]), info["total_paras"]))
        out.append("")
        for style, text in info["paras"]:
            out.append("> %s%s" % ("[%s] " % style if style else "", text[:200]))
        out.append("")

    out += [
        "## 要求复述表（请逐条确认）",
        "",
        "填表规则：只写文件里能找到依据的条款；「我的理解」是把条款翻译成可执行的排版动作；"
        "「性质」区分 明文规定 / 模板示例 / 补充默认；无法从文件读出的写「待确认」，不要猜。",
        "",
        "| # | 对象或层级 | 要求原话（文件/页码或段落） | 我的理解（将执行的动作） | 性质 | 待确认 |",
        "|---|---|---|---|---|---|",
        "| 1 |  |  |  |  |  |",
        "",
        "## 下一步",
        "",
        "1. 确认本表后，再决定「按给定模板直接排版」还是「按条款建立样式」。",
        "2. 模板与内置基准冲突时，本次模板优先；无法裁定的冲突单列出来问用户。",
        "3. 排版完成必须渲染成图片或 PDF 检查页面，不能以「样式已设置」代替视觉验收。",
    ]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("已写入：%s" % args.out)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
