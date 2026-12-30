# 新增学校模板骨架

这是给「基于 XX 大学给定模板」用的空壳，**不要直接使用**，复制成新目录或用脚本生成后再填。

## 四步（两种创建方式任选其一）

### 方式 A：脚本一步建目录并登记（推荐）

```powershell
# <技能目录> 为本 Skill 所在根目录
python "<技能目录>/scripts/new_template.py" xxu-thesis --name "XX 大学硕士学位论文" --kind university-thesis
```

### 方式 B：手动复制骨架后再登记

1. 复制目录：`templates/_school-blank` → `templates/<学校缩写>-<用途>`，例如 `xxu-thesis`、`neau-report`。
2. 放文件：规范（docx/pdf）、官方模板（docx/dotx/tex）、成品样例（可选）、参数文件（可选）放进新目录。
3. 填空：改 `template.json` 的 `id`/`name`/`kind`/`scope`（`status` 建议设为 `"user"`），把 `sources` 逐条写成真实文件名；改 `defaults` 为规范里读到的值。
4. 登记并校验：

```powershell
python "<技能目录>/scripts/new_template.py" xxu-thesis --register-existing
python "<技能目录>/scripts/check_templates.py"
```

## 填写纪律

- 只写文件里能找到依据的值；找不到的写 `notes.md` 的「待确认」，不要拿东北电力基准或通用默认值冒充别的学校的规定。
- 学校模板与内置基准冲突时，模板优先；冲突逐条记在 `notes.md` 的「与内置基准的差异」。
- 同一所学校的不同学院、不同学位类型可能不同，`scope` 写清楚，必要时拆成两套模板。
