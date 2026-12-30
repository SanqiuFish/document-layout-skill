# 模板库

一套模板 = 一个目录 + `template.json`（登记册）+ `notes.md`（人读说明）+ 规范/模板/样例文件。
所有可选基础模板都在这里，不写死在 SKILL.md 里；新增学校或竞赛模板不改脚本、不改入口逻辑。

## 目录

```
templates/
  index.json          # 登记表：id / 名称 / 类型 / 状态 / 优先级
  README.md           # 本文件
  neepu-thesis/       # 内置：东北电力大学研究生学位论文（学位论文基准）
  neepu-cumcm/        # 内置：东北电力大学数学建模论文（LaTeX 校版）
  cumcm-word/         # 内置：国赛论文 Word 通用模板
  _school-blank/      # 骨架：新增「XX 大学」模板时复制它
  <你的模板>/         # 由 scripts/new_template.py 生成
```

## 三类来源

| 来源 | 说明 | 放置方式 |
|---|---|---|
| 内置（bundled） | 随技能提供，见 `index.json` 的 `status: "bundled"` | 已在 `templates/` 下 |
| 项目内（project） | 用户为某次任务临时给的学校/期刊模板 | 放项目目录，例如 `<项目>/模板/`，不登记也能用 |
| 上传（upload） | 竞赛当届官方模板、格式规范 PDF、指导排版文件 | 同上；需要长期复用才入库 |

**一次任务的模板不必入库。** 入库只用于「以后还会用到」的学校/竞赛模板。

## 选择顺序

1. 用户本次给了模板或格式要求 → 用它（并先跑要求扫描，见 `../references/template-selection.md`）。
2. 用户点了模板名 → 从 `index.json` 找 id 读取。
3. 未指定、是学位论文 → 默认 `neepu-thesis`。
4. 未指定、是数学建模竞赛 → 先核对当届官方规范；确认沿用学校格式才用 `neepu-cumcm` / `cumcm-word`。
5. 未指定、是普通报告 → 只用 `neepu-thesis` 的正文与标题规格，不带封面、声明、双面页眉。

## 新增「XX 大学」模板

```powershell
# <技能目录> 为本 Skill 所在根目录（如 <skills_dir>/document-layout）
python "<技能目录>/scripts/new_template.py" xxu-thesis --name "XX 大学硕士学位论文" --kind university-thesis --spec "./path/to/规范.docx"
python "<技能目录>/scripts/check_templates.py"
```

（如选择先手动复制 `templates/_school-blank` 并填好 `template.json`，再运行 `python "<技能目录>/scripts/new_template.py" xxu-thesis --register-existing` 完成登记。）

后续步骤：

1. 把官方模板、成品样例放进 `templates/xxu-thesis/`。
2. 改 `template.json`：`sources` 逐条写真实文件名与角色（spec / sample / parameters），`defaults` 只填规范里读到的值。
3. 改 `notes.md`：适用范围、与内置基准的差异、待确认项。
4. 跑 `check_templates.py`，全部通过才算入库。

`--kind` 取值：`university-thesis` | `university-report` | `competition` | `journal` | `other`。
`--priority` 越小越容易被默认选中；内置东北电力论文是 100，新建的默认 300。

## 模板的字段

标准 `template.json` 示例（可直接复制为合法 JSON）：

```json
{
  "id": "xxu-thesis",
  "name": "XX 大学硕士学位论文",
  "kind": "university-thesis",
  "scope": "硕士 / 2026 届",
  "status": "user",
  "priority": 300,
  "sources": [
    {"role": "spec", "root": "template", "path": "规范.docx", "note": "重点第 2、3 章"},
    {"role": "sample", "root": "template", "path": "模板.dotx", "note": "官方模板原件"}
  ],
  "defaults": {"page": {}, "body": {}, "heading_pt": {}},
  "thesis_only": true,
  "notes": "notes.md"
}
```

字段说明：

| 字段 | 说明 |
|---|---|
| `id` | 模板目录名，唯一（仅允许小写字母、数字、`-`、`_`，且不以下划线开头） |
| `name` | 模板展示名 |
| `kind` | 类型，决定是否启用学位专属开关 |
| `scope` | 适用范围，写清学位类型与年份 |
| `status` | `bundled` 或 `user` |
| `priority` | 优先级（越小越优先） |
| `sources` | `root` 取 `template`（相对本模板目录，默认）或 `skill`（相对技能根）；登记的文件必须真实存在且不得越出允许的根目录 |
| `thesis_only` | 学位论文模板设 `true` |
| `notes` | 模板说明文件名（默认 `notes.md`） |

## 纪律

- 不得把内置东北电力取值直接抄进别的学校模板，读不到的写进 `notes.md` 的待确认。
- 模板与 `SKILL.md` 的通用基准冲突时，本次模板优先；冲突逐条写进该模板的 `notes.md`。
- 同一学校不同学院 / 学位类型可能不同：`scope` 写清楚，必要时拆两套，不要一套模板兼容所有情况。
- 模板文件只读使用；要改内容另建工作副本，不要原地改模板原件。
