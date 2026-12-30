#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新增一套学校 / 期刊 / 竞赛模板到模板库，或登记已有模板目录到 templates/index.json。

用法：
  python new_template.py xxu-thesis --name "XX 大学硕士学位论文" --kind university-thesis
  python new_template.py xxu-thesis --name "XX 大学硕士学位论文" --kind university-thesis --spec "./path/to/规范.docx"
  python new_template.py xxu-thesis --register-existing

--kind 取值：university-thesis | university-report | competition | journal | other
注册后把规范、样例、参数文件放进 templates/<slug>/，再运行 check_templates.py 校验。
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TPL = ROOT / "templates"
INDEX = TPL / "index.json"
KINDS = ("university-thesis", "university-report", "competition", "journal", "other")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
RESERVED_NAMES = {"template.json", "notes.md"}

TEMPLATE_JSON = {
    "id": "",
    "name": "",
    "kind": "",
    "scope": "",
    "status": "user",
    "priority": 300,
    "sources": [],
    "defaults": {},
    "thesis_only": False,
    "notes": "notes.md",
}

NOTES_MD = """# {name}

## 适用范围

- 学位类型 / 赛段 / 期刊类型：
- 适用年份或届次：
- 不适用情形：

## 文件清单

| 角色 | 文件 | 说明 |
|---|---|---|
| spec |  | 规范 / 格式要求原文 |
| sample |  | 模板文件或成品样例 |
| parameters |  | 参数覆盖（可无） |

## 与内置基准的差异

逐条写：条款、内置基准取值、本模板取值、依据位置。

## 待确认

- 读不出来的项写在这里，不要用默认值冒充规定。
"""


def _check_cmd():
    chk = Path(__file__).resolve().with_name("check_templates.py")
    cwd = Path.cwd().resolve()
    if chk.is_relative_to(cwd):
        rel = chk.relative_to(cwd).as_posix()
        return 'python %s' % rel
    return 'python "%s"' % chk


def load_index():
    if INDEX.exists():
        data = json.loads(INDEX.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("templates", []), list):
            raise ValueError("templates/index.json 结构无效：顶层须为对象且 templates 为列表")
        return data
    return {"version": 1, "templates": []}


def validate_slug(slug):
    if not SLUG_RE.match(slug):
        return None, "slug 非法：%r（仅允许小写字母、数字、-、_，长度 1~64，且须以字母或数字开头）" % slug
    tpl_root = TPL.resolve()
    tdir = (TPL / slug).resolve()
    if tdir == tpl_root or not tdir.is_relative_to(tpl_root):
        return None, "slug 越界：%r" % slug
    return tdir, None


def update_index(entry):
    index = load_index()
    entries = [e for e in index.get("templates", []) if isinstance(e, dict) and e.get("id") != entry["id"]]
    entries.append(entry)
    entries.sort(key=lambda e: (e.get("priority", 999), str(e.get("id", ""))))
    index["templates"] = entries
    INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="新增模板或登记已有模板到 index.json")
    ap.add_argument("slug", help="目录名，小写字母/数字/-/_，如 xxu-thesis")
    ap.add_argument("--name", default="", help="模板显示名（新建模式必填）")
    ap.add_argument("--kind", default="", choices=KINDS, help="模板类型（新建模式必填）")
    ap.add_argument("--scope", default="", help="适用范围，如 硕士 / 本科 / CUMCM 2026")
    ap.add_argument("--priority", type=int, default=300, help="数值越小越优先被默认选中")
    ap.add_argument("--spec", default="", help="可选：把规范文件复制进模板目录")
    ap.add_argument("--register-existing", action="store_true",
                    help="登记手动复制并配置好的 templates/<slug>/ 目录到 index.json")
    ap.add_argument("--force", action="store_true", help="新建模式下已存在时仅允许覆盖 template.json（不覆盖 notes.md 或已有规范文件）")
    args = ap.parse_args()

    tdir, err = validate_slug(args.slug)
    if err:
        print(err, file=sys.stderr)
        return 2

    if args.register_existing:
        tjson = tdir / "template.json"
        if not tdir.is_dir() or not tjson.is_file():
            print("目录或 template.json 不存在：%s" % tjson, file=sys.stderr)
            return 2
        try:
            data = json.loads(tjson.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print("template.json 不是合法 JSON：%s" % exc, file=sys.stderr)
            return 2
        if not isinstance(data, dict):
            print("template.json 顶层须为 JSON 对象：%s" % tjson, file=sys.stderr)
            return 2
        tid = data.get("id") or args.slug
        if tid != args.slug:
            print("template.json 的 id (%r) 与目录 slug (%r) 不一致" % (tid, args.slug), file=sys.stderr)
            return 2
        name = data.get("name", "")
        kind = data.get("kind", "")
        if not name or kind not in KINDS:
            print("template.json 缺少有效 name 或 kind=%r 不合法" % kind, file=sys.stderr)
            return 2
        entry = {
            "id": args.slug,
            "name": name,
            "kind": kind,
            "scope": data.get("scope", ""),
            "status": data.get("status") or "user",
            "priority": data.get("priority") if isinstance(data.get("priority"), int) else 300,
            "dir": args.slug,
        }
        try:
            update_index(entry)
        except (json.JSONDecodeError, ValueError) as exc:
            print("更新 index.json 失败：%s" % exc, file=sys.stderr)
            return 2
        print("已登记已有模板：%s -> %s" % (args.slug, INDEX))
        print("下一步：运行 %s 校验完整性" % _check_cmd())
        return 0

    if not args.name or not args.kind:
        print("新建模板模式必须提供 --name 和 --kind（若要登记已有目录请加 --register-existing）", file=sys.stderr)
        return 2

    tjson = tdir / "template.json"
    if tjson.exists() and not args.force:
        print("模板已存在：%s（如需覆盖加 --force，若已手动配置好请加 --register-existing）" % tjson, file=sys.stderr)
        return 2

    spec_path = None
    spec_target = None
    if args.spec:
        spec_path = Path(args.spec)
        if not spec_path.is_file():
            print("错误：--spec 指向的文件不存在：%s" % spec_path, file=sys.stderr)
            return 2
        if spec_path.name.lower() in RESERVED_NAMES:
            print("错误：--spec 文件名不能与保留文件 %s 重名，请重命名后再导入" % sorted(RESERVED_NAMES), file=sys.stderr)
            return 2
        spec_target = tdir / spec_path.name
        if spec_target.exists():
            print("错误：目标模板目录下已存在同名文件，拒绝覆盖：%s" % spec_target, file=sys.stderr)
            return 2

    tdir.mkdir(parents=True, exist_ok=True)
    data = dict(TEMPLATE_JSON)
    data.update({"id": args.slug, "name": args.name, "kind": args.kind,
                 "scope": args.scope, "priority": args.priority,
                 "status": "user", "thesis_only": args.kind == "university-thesis"})
    sources = []
    if spec_path is not None and spec_target is not None:
        spec_target.write_bytes(spec_path.read_bytes())
        sources.append({"role": "spec", "path": spec_path.name, "note": "规范原文"})
    data["sources"] = sources
    tjson.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    notes = tdir / "notes.md"
    if not notes.exists():
        notes.write_text(NOTES_MD.format(name=args.name), encoding="utf-8")

    try:
        update_index({"id": args.slug, "name": args.name, "kind": args.kind,
                      "scope": args.scope, "status": "user", "priority": args.priority,
                      "dir": args.slug})
    except (json.JSONDecodeError, ValueError) as exc:
        print("更新 index.json 失败：%s" % exc, file=sys.stderr)
        return 2

    print("已创建：%s" % tdir)
    print("下一步：")
    print("  1. 把模板 / 规范 / 样例文件放进 %s" % tdir)
    print("  2. 编辑 %s，在 sources 里登记角色与文件名" % tjson)
    print("  3. 运行 %s 校验" % _check_cmd())
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
