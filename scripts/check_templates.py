#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验模板库：index.json 与各模板目录/字段是否一致、登记的文件是否真实存在且无越界。

用法：
  python scripts/check_templates.py
  python scripts/check_templates.py --json
退出码：0 全部通过；1 有错误（缺目录、缺文件、路径越界、字段不全或不一致、id 重复）。
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TPL = ROOT / "templates"
INDEX = TPL / "index.json"
KINDS = {"university-thesis", "university-report", "competition", "journal", "other"}
REQUIRED = ("id", "name", "kind")
SYNC_FIELDS = ("id", "name", "kind", "scope", "status", "priority")


def check():
    problems, warnings, rows = [], [], []
    if not INDEX.is_file():
        return ["缺少 templates/index.json"], warnings, rows
    try:
        index = json.loads(INDEX.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return ["index.json 不是合法 JSON：%s" % exc], warnings, rows

    if not isinstance(index, dict):
        return ["index.json 顶层须为 JSON 对象"], warnings, rows
    entries = index.get("templates")
    if not isinstance(entries, list):
        return ["index.json 的 templates 字段须为数组"], warnings, rows

    tpl_root = TPL.resolve()
    skill_root = ROOT.resolve()
    seen = set()
    registered_dirs = set()

    for idx, entry in enumerate(entries, 1):
        if not isinstance(entry, dict):
            problems.append("index.json 第 %d 条记录不是 JSON 对象" % idx)
            continue
        tid = entry.get("id") or "(无 id)"
        if tid in seen:
            problems.append("%s：index.json 里 id 重复" % tid)
        seen.add(tid)

        dir_name = entry.get("dir", tid)
        if not isinstance(dir_name, str) or not dir_name.strip():
            problems.append("%s：index.json 中 dir 字段无效" % tid)
            continue
        tdir = (TPL / dir_name).resolve()
        rows.append((tid, entry.get("name", ""), entry.get("kind", ""), entry.get("status", ""), str(dir_name)))

        if tdir == tpl_root or not tdir.is_relative_to(tpl_root):
            problems.append("%s：模板目录越界 templates/%s" % (tid, dir_name))
            continue
        registered_dirs.add(tdir)
        if not tdir.is_dir():
            problems.append("%s：目录不存在 templates/%s" % (tid, dir_name))
            continue

        tjson = tdir / "template.json"
        if not tjson.is_file():
            problems.append("%s：缺少 template.json" % tid)
            continue
        try:
            data = json.loads(tjson.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            problems.append("%s：template.json 非法 JSON（%s）" % (tid, exc))
            continue
        if not isinstance(data, dict):
            problems.append("%s：template.json 顶层须为 JSON 对象" % tid)
            continue

        for key in REQUIRED:
            if key not in data or data[key] in ("", [], None):
                problems.append("%s：template.json 缺字段 %s" % (tid, key))

        for field in SYNC_FIELDS:
            if field in entry and data.get(field) != entry.get(field):
                problems.append("%s：index.json 与 template.json 的 %s 不一致（%r vs %r）" %
                                (tid, field, entry.get(field), data.get(field)))

        if data.get("kind") not in KINDS:
            problems.append("%s：kind=%r 不在允许值内" % (tid, data.get("kind")))

        notes_rel = data.get("notes", "notes.md")
        if not isinstance(notes_rel, str) or not notes_rel.strip():
            problems.append("%s：notes 字段无效" % tid)
        else:
            notes = (tdir / notes_rel).resolve()
            if notes == tdir or not notes.is_relative_to(tdir):
                problems.append("%s：notes 路径越界（%s）" % (tid, notes_rel))
            elif not notes.is_file():
                problems.append("%s：notes 文件不存在（%s）" % (tid, notes_rel))

        sources = data.get("sources")
        if not sources:
            warnings.append("%s：sources 为空，还没有登记任何规范或模板文件" % tid)
        elif not isinstance(sources, list):
            problems.append("%s：sources 须为数组" % tid)
        else:
            for src in sources:
                if not isinstance(src, dict):
                    problems.append("%s：sources 条目须为 JSON 对象" % tid)
                    continue
                rel = src.get("path", "")
                if not isinstance(rel, str) or not rel.strip():
                    problems.append("%s：sources 条目缺 path" % tid)
                    continue
                root_kind = src.get("root", "template")
                if root_kind == "skill":
                    base = skill_root
                elif root_kind == "template":
                    base = tdir
                else:
                    problems.append("%s：sources 条目 root=%r 不合法" % (tid, root_kind))
                    continue
                target = (base / rel).resolve()
                if target == base or not target.is_relative_to(base):
                    problems.append("%s：sources 路径越界 %s（root=%s）" % (tid, rel, root_kind))
                elif not target.is_file():
                    problems.append("%s：登记的文件不存在或不是文件 %s（root=%s）" % (tid, rel, root_kind))

        if data.get("kind") == "university-thesis" and not data.get("thesis_only"):
            problems.append("%s：学位论文模板应设置 thesis_only=true" % tid)

    # 目录里有但没登记的模板
    for d in sorted(p for p in TPL.iterdir() if p.is_dir() and not p.name.startswith("_")):
        if (d / "template.json").is_file() and d.resolve() not in registered_dirs:
            problems.append("%s：目录存在但未登记到 index.json" % d.name)
    return problems, warnings, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = ap.parse_args()
    problems, warnings, rows = check()
    if args.json:
        print(json.dumps({"templates": rows, "problems": problems, "warnings": warnings},
                         ensure_ascii=False, indent=2))
    else:
        print("已登记模板：%d 套" % len(rows))
        for tid, name, kind, status, dirname in rows:
            print("  - %-18s %-28s %-18s %-6s %s" % (tid, name[:28], kind, status, dirname))
        print()
        if warnings:
            print("提示（不阻断）：")
            for w in warnings:
                print("  ~ %s" % w)
            print()
        if problems:
            print("发现 %d 个问题：" % len(problems))
            for p in problems:
                print("  ! %s" % p)
        else:
            print("校验通过：登记、目录、文件与字段一致。")
    return 1 if problems else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
