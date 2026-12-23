# 项目关键决策日志（Decision Log / ADR）

本文件用于记录影响跨模块协作的**关键拍板结论**与**待决事项**，避免快节奏迭代中不同成员或 AI Agent 反复推翻既有共识。

- 状态说明：`Accepted`（已拍板执行） | `Open`（待团队拍板） | `Superseded`（已被新决策替代）
- 更新原则：拍板或变更任何一条，**MUST** 在对应 PR 中同步更新本表，仅写清「结论 + 原因」，不写长篇流水账。

---

## 一、已拍板决策（Accepted）

| 编号 | 日期 | 状态 | 决策主题 | 结论与理由 |
| :--- | :--- | :--- | :--- | :--- |
| **D-001** | 2026-12-23 | `Accepted` | 工程分层与渐进演进 | 按 `core(原 models)` / `engine` / `ai` / `backend` / `frontend` 五模块划清职责边界；初期先保持现有 `models/structures.py` 与 `serve_brickgpt_vllm.sh` 原位不动，避免阻塞早期开发，成熟后专开迁移 PR。 |
| **D-002** | 2026-12-23 | `Accepted` | 技术栈契约解耦 | 不在初期强行锁死前后端框架与 Python 包管理器；采用标准 `pyproject.toml` + `Pydantic JSON Schema` + `HTTP/OpenAPI` 解耦，降低团队试错成本。 |
| **D-003** | 2026-12-23 | `Accepted` | 平衡档 CI 与合并治理 | GitHub Actions 硬拦截：PR 标题规范、脏文件/权重/密钥、`ruff check`、Python 导入/单测及（出现后的）前端构建；仅核心契约改动强制至少 1 人 Review，其余 PR 在 CI 全绿后可快速合入。 |
| **D-004** | 2026-12-23 | `Accepted` | 跨平台编码与换行 | 团队同时存在 Windows 与 Linux 开发环境，统一通过 `.editorconfig` 与 `.gitattributes` 规范为 UTF-8 与 LF，消除无意义 CRLF diff。 |

---

## 二、待团队拍板事项（Open）

以下条目整合自 [sunmao-part-catalog-and-representation.md](../study_notes/sunmao-part-catalog-and-representation.md) 第 7 节及 `models/structures.py` 首轮代码审查，拍板前可发起 `schema_rfc` Issue 讨论：

| 编号 | 状态 | 待决主题 | 候选方案 / 推荐默认 | 影响模块 |
| :--- | :--- | :--- | :--- | :--- |
| **D-005** | `Open` | 零件库扩展范围 | **推荐**：在现有 5 种基础梁/柱上，优先补齐 `panel`（板件，椅面/机翼必需）和多向 `joint_block`（节点块），以及槽口接口（如 `slot_cross`），暂不复刻商业古建专用飞檐件。 | `models/core`, `engine`, `ai`, `frontend` |
| **D-006** | `Open` | 世界网格尺寸与旋转约束 | **推荐**：采用整数体素网格（如参照 BrickGPT 设为 `20×20×20` 或可配置上限），基线仅允许 24 种正交右手旋转，并在 Pydantic 层加三轴正交与右手定则校验（$\vec{x} \times \vec{y} = \vec{z}$）。 | `models/core`, `engine`, `ai` |
| **D-007** | `Open` | 六面 `(u, v)` 映射与 `origin` 语义 | 需补全 `+Y/-Y`、`+Z/-Z` 面的 `(face_offset_u, face_offset_v)` 局部坐标轴映射表，并明确 `origin_x/y/z` 是“不含凸榫的主体包围盒最小角”还是“局部原点世界坐标”。 | `models/core`, `engine`, `frontend` |
| **D-008** | `Open` | 连接关系产出方式 | **推荐**：LLM 显式输出 `connections` 列表，校验引擎同时验证几何位姿是否与显式连接一致（满足课题要求并方便报错定位）。 | `models/core`, `engine`, `ai` |
| **D-009** | `Open` | 顶层装配体与校验报告 Schema | 需在 `models/structures.py`（或 `core/`）补齐 `SunmaoStructure`（聚合 `blocks + connections + schema_version`）和 `ValidationReport` 标准结构。 | 全模块 |
| **D-010** | `Open` | 前后端框架与包管理器选型 | 候选默认：后端 FastAPI、Python 管理 `uv`/`pip`、前端 React 或 Vue 3 + Three.js；待对应负责同学认领后更新为 `Accepted`。 | `backend`, `frontend`, `ci` |
