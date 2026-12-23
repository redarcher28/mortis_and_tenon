# 开发历史决策基线（Decision History Baseline / ADR）

本文件作为项目**开发历史决策基线**长期保留，按时间顺序记录影响跨模块协作的关键架构、契约与工程决策，避免快节奏迭代中不同成员或 AI Agent 反复推翻既有共识。

- **排序规则**：所有条目按**日期升序**排列（最新条目追加在表格底部；同日条目按编号升序排列）。
- **历史保留原则**：既有历史条目 **MUST NOT** 随意删除；状态演进或方案变更时保留原记录并更新状态（`Accepted` 已拍板执行 | `Open` 待团队拍板 | `Superseded` 已被新决策替代），必要时在底部追加新日期条目注明替代关系。
- **更新原则**：拍板或变更任何一条，**MUST** 在对应 PR 中同步更新本基线，仅写清「结论 + 原因」，不写长篇流水账；待决事项（`Open`）拍板前可发起 `schema_rfc` Issue 讨论。前期领域调研参考 [sunmao-part-catalog-and-representation.md](../study_notes/sunmao-part-catalog-and-representation.md)。

---

## 一、决策历史记录（按日期升序）

| 日期 | 编号 | 状态 | 决策主题 | 结论 / 候选方案与理由 |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12-23 | **D-001** | `Accepted` | 工程分层与渐进演进 | 按 `core(原 models)` / `engine` / `ai` / `backend` / `frontend` 五模块划清职责边界；初期先保持现有 `models/structures.py` 与 `serve_brickgpt_vllm.sh` 原位不动，避免阻塞早期开发，成熟后专开迁移 PR。 |
| 2026-12-23 | **D-002** | `Accepted` | 技术栈契约解耦 | 不在初期强行锁死前后端框架与 Python 包管理器；采用标准 `pyproject.toml` + `Pydantic JSON Schema` + `HTTP/OpenAPI` 解耦，降低团队试错成本。 |
| 2026-12-23 | **D-003** | `Accepted` | 平衡档 CI 与合并治理 | GitHub Actions 硬拦截：PR 标题规范、脏文件/权重/密钥、`ruff check`、Python 导入/单测及（出现后的）前端构建；仅核心契约改动强制至少 1 人 Review，其余 PR 在 CI 全绿后可快速合入。 |
| 2026-12-23 | **D-004** | `Accepted` | 跨平台编码与换行 | 团队同时存在 Windows 与 Linux 开发环境，统一通过 `.editorconfig` 与 `.gitattributes` 规范为 UTF-8 与 LF，消除无意义 CRLF diff。 |
| 2026-12-23 | **D-005** | `Accepted` | 零件库与接口扩展范围 | 确立 `PartFamily`（`beam`/`post`/`panel`/`joint_block`）与 `PortKind`（`tenon`/`mortise`/`slot_cross`/`slot_through`）四类枚举，并在 `COMPATIBLE_PORT_KINDS` 固化互补规则（`tenon <-> mortise`、`tenon <-> slot_through`、`slot_cross <-> slot_cross`）；保留原有 5 个 `type_id` 兼容并扩展 `BLOCK_LIBRARY` 至 15 种基础件（覆盖椅子、小飞机、中式小亭，暂不引入专用古建飞檐件）；`SunmaoBlockType` 构造时强制校验正尺寸、`port_id` 唯一及接口不越界。 |
| 2026-12-23 | **D-006** | `Accepted` | 世界网格尺寸与旋转约束 | 采用整数体素网格，`WORLD_GRID_SIZE_X/Y/Z` 默认 `20×20×20`（可通过 `SUNMAO_WORLD_SIZE_X/Y/Z` 环境变量配置）；基线仅允许 24 种三维右手正交旋转（`valid_rotations()`），`SunmaoBlock` 在 Pydantic 层强制校验三轴两两正交且满足右手定则（$\vec{x} \times \vec{y} = \vec{z}$），拒绝共线与左手镜像。 |
| 2026-12-23 | **D-007** | `Accepted` | 六面 `(u, v)` 映射与 `origin` 语义 | 在 `FACE_LOCAL_BASIS` 固化全部 6 个局部面的 `(u, v)` 基向量（见下表）；锁定 `SunmaoBlock.origin_x/y/z` 语义为旋转后**主体包围盒（不含外凸榫头）在世界整数坐标系中的最小角** `(min_x, min_y, min_z)`，并统一通过 `world_body_bounds()`、`local_origin_in_world()`、`local_box_to_world()`、`world_port_bounds()` 提供半开体素包围盒换算。 |
| 2026-12-23 | **D-008** | `Accepted` | 连接关系产出与引擎复验 | 采用「显式声明 + 引擎几何复验」机制：上游在 `SunmaoStructure.connections` 中显式输出 `SunmaoConnection`（含 `connection_id`、`block_a_id`、`port_a_id`、`block_b_id`、`port_b_id` 及可选 `joint_kind`），`engine/` 必须结合三维位姿与 `COMPATIBLE_PORT_KINDS` 独立验证法向相对、坐标重合、无碰撞与整体连通，便于报错定位与 AI 自修复。 |
| 2026-12-23 | **D-009** | `Accepted` | 顶层装配体与校验报告契约 v0.1 | 在 `models/structures.py`（由 `models/__init__.py` 统一导出）落地 `SCHEMA_VERSION = "0.1"` 的 `SunmaoStructure`、`ValidationSeverity`、`ValidationErrorCode`、`ValidationIssue`、`ValidationReport` 及 `export_json_schemas()`。明确两层校验边界：**Pydantic 层**仅强制结构与代数不变量（非空 ID、零件尺寸与接口边界、24 种右手正交旋转、`instance_id`/`connection_id` 唯一、`ValidationReport` 一致性）；**`engine/` 层**负责诊断几何与语义错误（未知类型/实例/接口、自连接、接口复用、越界、碰撞、接口类型/几何不匹配、不连通）并写入 `ValidationReport`，确保非法样例可反序列化进入校验流。 |
| 2026-12-23 | **D-010** | `Open` | 前后端框架与包管理器选型 | 候选默认：后端 FastAPI、Python 管理 `uv`/`pip`、前端 React 或 Vue 3 + Three.js；影响模块：`backend`、`frontend`、`ci`；待对应负责同学认领后更新为 `Accepted`。 |

---

## 二、附：D-007 六面 `(u, v)` 局部基向量映射表

以 `models.FACE_LOCAL_BASIS` 为唯一事实源：

| 局部面（`Face`） | 外法向 `normal` | `u` 轴方向 | `v` 轴方向 | 面内跨度 `(span_u, span_v)` |
| :--- | :--- | :--- | :--- | :--- |
| `+X` / `-X` | `(±1, 0, 0)` | `+Y (0, 1, 0)` | `+Z (0, 0, 1)` | `(width, height)` |
| `+Y` / `-Y` | `(0, ±1, 0)` | `+X (1, 0, 0)` | `+Z (0, 0, 1)` | `(length, height)` |
| `+Z` / `-Z` | `(0, 0, ±1)` | `+X (1, 0, 0)` | `+Y (0, 1, 0)` | `(length, width)` |
