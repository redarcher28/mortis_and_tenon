<!-- PR 契约：新功能（Feature） | 建议标题格式：feat(<scope>): <简述> -->

## 基本信息

- **PR 类别**：Feature（新功能）
- **所属模块**：`engine` / `ai` / `backend` / `frontend` / `infra`
- **关联 Issue**：Closes #

## 核心改动说明

- 解决了什么需求：
- 主要实现思路：
- 明确不在本次范围内的事项（Non-goals，可选）：

## 契约与跨端影响声明

- [ ] **不涉及** `models/`（未来 `core/`）数据结构或核心对外 API 变更
- [ ] 若依赖或新增了 `fixtures/` 标准样例，已同步提交并校验通过
- [ ] 若改动了启动命令、依赖或模块约定，已同步更新对应 `README.md` / `docs/decisions.md`

## 验证证据（请如实填写，严禁编造未执行的测试）

```bash
# 填写本地实际执行的检查命令与输出摘要（如 ruff check . / pytest / npm run build）
```

- 若涉及前端或 3D 渲染改动，请附截图或预览链接：

## 提交前自检

- [ ] PR 标题符合 Conventional Commits（`feat(scope): ...`）
- [ ] 仅改动目标模块相关文件，未越界重构无关代码
- [ ] 未提交缓存（`.pyc`）、密钥（`.env`）、大权重文件或硬编码个人路径
