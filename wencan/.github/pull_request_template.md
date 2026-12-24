<!--
⚠️ 本仓库采用「多格式 PR 契约」，请按本次改动类型选用对应模板（详见 docs/dev-workflow.md §6.2）：

- 新功能（Feature）：    `gh pr create --template feature.md`       或网页 URL 追加 `?template=feature.md`
- 缺陷修复（Bugfix）：   `gh pr create --template bugfix.md`        或网页 URL 追加 `?template=bugfix.md`
- 契约变更（Schema）：   `gh pr create --template schema_change.md` 或网页 URL 追加 `?template=schema_change.md`
- 算法实验（AI Exp）：   `gh pr create --template ai_experiment.md` 或网页 URL 追加 `?template=ai_experiment.md`
- 文档/杂项（Chore）：   `gh pr create --template chore_docs.md`    或网页 URL 追加 `?template=chore_docs.md`

若直接填写下方默认模板，请注明 PR 类别并保留真实可核查的验证信息。
-->

## PR 类别与关联 Issue

- **PR 类别**：`feat` / `fix` / `schema_change` / `ai_experiment` / `chore_docs`（请保留一项）
- **所属模块**：`models/core` | `engine` | `ai` | `backend` | `frontend` | `docs/infra`
- **关联 Issue**：Closes #（如无请写“无”）

## 改动摘要

- 

## 契约与文档影响

- [ ] 本次改动 **不涉及** `models/`（未来 `core/`）数据结构或核心对外接口变更（若涉及，请改用 `schema_change.md` 契约并至少 1 人 Review）
- [ ] 若改动了命令、环境变量或已拍板规则，已在本 PR 中同步更新对应文档 / `docs/decisions.md`

## 验证结果（请如实填写实际跑过的命令）

```bash
# 贴出实际运行过的检查命令及结果摘要
```

- [ ] 已确认未提交 `__pycache__`、`*.pyc`、`.env`、模型权重或硬编码个人绝对路径
