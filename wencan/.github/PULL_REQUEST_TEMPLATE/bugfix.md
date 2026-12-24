<!-- PR 契约：缺陷修复（Bugfix） | 建议标题格式：fix(<scope>): <简述> -->

## 基本信息

- **PR 类别**：Bugfix（缺陷修复）
- **所属模块**：`models/core` / `engine` / `ai` / `backend` / `frontend` / `ci`
- **关联 Issue**：Fixes #

## 根因分析（Root Cause）

- 触发条件与最小复现输入（JSON / Prompt / 命令）：
- 导致 Bug 的根本原因：

## 修复方案

- 本次修复逻辑简述：
- 是否影响其他调用方或已有样例：

## 防回归证明（必须填写）

- [ ] 已新增或补充针对该 Bug 的自动化单元测试 / `fixtures/` 错例
- [ ] 若无法自动单测，已说明原因并附人工复现前后对比结果

```bash
# 贴出修复后实际执行的验证命令与输出摘要
```

## 提交前自检

- [ ] PR 标题符合 Conventional Commits（`fix(scope): ...`）
- [ ] 未顺手修改无关模块代码；若涉及 `models/` 或 `core/` 契约语义变化，已安排至少 1 人 Review
- [ ] 未提交脏文件、密钥或硬编码个人路径
