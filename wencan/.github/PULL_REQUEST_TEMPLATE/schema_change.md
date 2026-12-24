<!-- PR 契约：核心契约变更（Schema Change） | 建议标题格式：feat(core)!: <简述> 或 feat(models): <简述> -->

## 基本信息

- **PR 类别**：Schema Change（受保护契约变更 — **合并前 MUST 至少 1 人 Approve**）
- **关联 RFC / 决策编号**：Closes # / `docs/decisions.md` 编号 D-___

## 契约变更前后对比

- **变更前**：
- **变更后**：
- **变更理由**：

## 兼容性与版本号

- **是否破坏性变更（Breaking Change）**：`是` / `否`
- **Schema 版本变动**：例如 `v0.1` -> `v0.2`（若尚未版本化请注明）

## 下游联动清单

请勾选受影响的模块并 `@` 对应负责人知悉：

- [ ] `engine`（几何变换 / 碰撞 / 配对 / 连通性校验）
- [ ] `ai`（Prompt / Structured Output Schema / 评测脚本）
- [ ] `backend`（API 路由 / 响应模型）
- [ ] `frontend`（3D 渲染 / 报错高亮 / TS 类型）

## 同步与验证检查

- [ ] 已同步更新 `fixtures/` 下的标准合法/非法样例 JSON（若目录已建立）
- [ ] 已同步更新 `docs/decisions.md` 中的对应决策条目
- [ ] 已执行核心模型导入、Schema 导出及全量测试

```bash
# 贴出本地实际执行的校验命令与输出摘要
```
