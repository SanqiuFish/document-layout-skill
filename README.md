# document-layout — 中文论文与项目报告写作排版 Skill（同校分享版）

一套面向 AI Coding / 文档 Agent 的通用中文文稿写作、排版与规范审查 Skill，内置**东北电力大学研究生学位论文规范**、**校版数学建模 LaTeX 模板**、**国赛 Word 通用模板**及**自定义学校模板骨架**，支持“上传模板/规范 → 自动扫描 → 复述确认 → 样式执行 → 渲染自检”的完整流程。

> 说明：本分享版已清理个人路径、隐私元数据（含规范原件及 Word 模板内的文档属性）及大体积第三方论文文件，内置排版参数与通用模板可直接使用；实际提交仍请以学校或赛事当届最新官方通知为准。

---

## 内置模板一览

| 模板 ID | 说明 | 适用场景 |
|---|---|---|
| `neepu-thesis` | 东北电力大学研究生学位论文规范与参数表 | 硕/博学位论文、开题报告；未指定模板的中文正式报告（仅取正文与标题规格） |
| `neepu-cumcm` | 东北电力大学数学建模论文（LaTeX 校版） | 校内数学建模竞赛、采用学校建模格式且要求电子 PDF 可提取文字的竞赛 |
| `cumcm-word` | 全国大学生数学建模竞赛论文（Word 通用模板） | 需要 Word 版竞赛论文且无当届官方模板时的起步骨架（页码及部分章节需按当届规则补齐，见模板内 `notes.md`） |
| `_school-blank` | 自定义学校/期刊模板骨架 | 复制或通过脚本快速接入其他学校/学院/期刊模板 |

---

## 目录结构

```text
document-layout/
├── SKILL.md                          # Skill 主入口与核心排版规则
├── README.md                         # 本说明文件
├── references/                       # 写作与排版细则参考
│   ├── layout-notes.md               # 东电规范条款、三线表与页眉留白说明
│   ├── template-selection.md         # 模板选择、扫描与要求复述表指南
│   ├── task-requirements.md          # 赛事/期刊/学校要求逐项拆解清单
│   ├── current-standard.md           # GB/T 7713.1—2025 与 CY/T 170—2019 适用边界
│   ├── evidence-writing.md           # 基于证据的写作与图表论证
│   └── initial-review.md             # 项目初审稿 / 立项计划书整理指南
├── scripts/                          # 模板辅助脚本（Python 3 标准库）
│   ├── scan_requirements.py          # 扫描 docx / dotx / pdf / md 格式要求并生成复述表初稿
│   ├── new_template.py               # 一键新建或登记已有学校/竞赛模板
│   └── check_templates.py            # 校验 templates/index.json 与各模板完整性
└── templates/                        # 模板库
    ├── index.json
    ├── README.md
    ├── neepu-thesis/                 # 东电学位论文规范(.docx) + parameters.json
    ├── neepu-cumcm/                  # main.tex + school-layout.sty
    ├── cumcm-word/                   # 国赛论文模板.docx（已清理文档隐私属性）
    └── _school-blank/                # 新模板骨架
```

---

## 安装方法（跨平台通用）

### 从 GitHub 获取

```bash
git clone https://github.com/SanqiuFish/document-layout-skill.git
```

或使用 `npx`：

```bash
npx skills add https://github.com/SanqiuFish/document-layout-skill --skill document-layout
```

将整个 `document-layout/` 文件夹（即本仓库根目录）复制到你所使用的 AI 工具的 Skills 目录即可：

- **Claude Code**：
  - 全局：`~/.claude/skills/document-layout/`
  - 项目级：`<你的项目>/.claude/skills/document-layout/`
- **Codex CLI**：`~/.codex/skills/document-layout/`
- **Antigravity**：`~/.gemini/antigravity/skills/document-layout/`（或对应插件 `skills/` 目录）
- **Cursor / 其他兼容 Agent Skills 规范的工具**：放入对应 `.cursor/skills/` 或项目约定目录，或在对话中直接让 Agent 读取 `SKILL.md`。

---

## 可选运行依赖

基础脚本仅依赖 **Python 3**（标准库即可运行 `check_templates.py`、`new_template.py` 及扫描 `.docx`/`.dotx`/`.md`）：

- **读写与修改 `.docx`**：`pip install python-docx lxml`
- **扫描文字版 PDF 要求**：`pip install pypdf`
- **表格与数据处理**：`pip install openpyxl pandas`
- **页面渲染与视觉自检**（强烈建议配置其中一组，用于导出临时 PDF → 转 PNG 看图检查分页与碰线）：
  - **Windows**：已安装 Microsoft Word（通过 COM 导出 PDF）或 LibreOffice，配合 `pip install pypdfium2`
  - **macOS / Linux**：LibreOffice（`soffice --headless --convert-to pdf`）+ `pypdfium2` 或 `poppler`（`pdftoppm`）
- **编译 LaTeX 建模模板**：TeX Live / MiKTeX（使用 `xelatex` 编译 `templates/neepu-cumcm/main.tex`）。注意 `school-layout.sty` 默认依赖 Windows 字体 `SimSun`（宋体）、`SimHei`（黑体）和 `Times New Roman`；**macOS / Linux 环境若未安装这些字体，请先安装或修改 `school-layout.sty` 顶部的 `\setmainfont`、`\setCJKmainfont`、`\setCJKfamilyfont` 与 `\newfontface\WordHeiLatin` 为本机可用字体**。

---

## 常用用法示例

在支持 Skills 的对话中直接提出需求即可（建议把要排版的材料和官方模板放到当前工作区）：

1. **按学校规范或模板排版已有报告 / 论文**：
   > “请使用 `document-layout` 技能，按 `neepu-thesis` 规范帮我把工作区里的 `report.docx` 整理成标准格式，并调整三线表与图题编号。”
2. **上传了竞赛/期刊官方模板，先扫描复述再动手**：
   > “这是今年竞赛的官方格式规范和模板文件，请先扫描并列出要求复述表给我确认，确认后再按模板排版。”
3. **把零散资料整理成给导师/评委看的初审计划书**：
   > “请按 `document-layout` 的项目初审稿模式，基于这几份技术笔记整理一份《××项目计划书（初审版）.docx》，不虚构未完成的实验数据。”
4. **新建其他学校或学院模板入库**（在任意工作目录下，`<技能目录>` 替换为本 Skill 安装路径）：
   ```powershell
   python "<技能目录>/scripts/new_template.py" xxu-thesis --name "XX 大学硕士学位论文" --kind university-thesis --spec "./path/to/规范.docx"
   python "<技能目录>/scripts/check_templates.py"
   ```
