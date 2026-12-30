# 东北电力大学数学建模论文（LaTeX 校版，neepu-cumcm）

## 来源与边界

- 按学校数学建模论文 Word 格式整理为 `main.tex` + `school-layout.sty`。
- 来源是学校通用《建模论文格式》，不是本届官方模板；当届官方《全国大学生数学建模竞赛论文格式规范》与通知优先。
- 只提供版式，不提供页数、字数、图表数量要求；这些以当届规则或用户明确要求为准。

## 环境与字体依赖

- 需使用 **XeLaTeX** 编译（`main.tex` 使用 `ctexart` 与 `fontspec`）。
- `school-layout.sty` 默认依赖 `SimSun`（宋体）、`SimHei`（黑体）与 `Times New Roman`。Windows 通常已自带；**macOS / Linux 环境若未安装这些字体，编译会报字体缺失，请先安装对应字体，或修改 `school-layout.sty` 顶部的 `\setmainfont`、`\setCJKmainfont`、`\setCJKfamilyfont` 与 `\newfontface\WordHeiLatin` 为本机可用宋体、黑体与衬线西文字体**。

## 用法

1. 新稿：把 `main.tex`、`school-layout.sty` 复制到项目目录，将方括号 `[...]` 占位文字替换为真实内容，并按需补齐 `figs/` 图片文件（缺失 `figs/result.pdf` 时会自动显示占位框以保证能先试编译）。
2. 已有 `main.tex`：只补 `\usepackage{school-layout}` 与必要宏，不要整篇替换。
3. 不写 LaTeX：可选用 `../cumcm-word/国赛论文模板.docx` 作为 Word 起步骨架（页面边距与部分章节骨架和本 LaTeX 校版存在差异，详见 `../cumcm-word/notes.md`）。
4. 编译产物检查：电子版必须是可提取文字的 PDF，不是整页图片；摘要首面、正文另页、无目录。

## 关键版式

- A4、四边 2.5 cm；正文小四宋体 + Times New Roman，首行缩进 2 字。
- 表三线表、表题在上；图题在下；行间公式居中、需要引用的编号靠右。
- 参考文献悬挂缩进，正文引用与条目对应；按 GB/T 7714 填写真实文献。

## 待确认

- 本届是否仍要求无目录、摘要单独首面、附录含完整可运行源程序（历届改动过，须核对当届文件）。
- 学校是否更新了建模论文格式要求。
