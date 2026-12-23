# AGENTS.md — 开发者与 AI Agent 协作总则

本文件是 `mortis_and_tenon` 仓库的**稳定入口规范**，适用于所有人类协作者与 AI Coding Agent。开始任何编码、文档或提交任务前，**MUST** 先阅读本文件。

---

## 1. 项目概览与阅读顺序

- **项目目标**：2027 年寒假实践课题——AI 辅助榫卯积木结构设计（自然语言需求 → 结构化榫卯装配 JSON → 确定性几何与连接校验 → 3D 可视化）。
- **开工必读顺序**：
  1. `AGENTS.md`（本文件：红线与目录边界）
  2. `docs/decisions.md`（已拍板结论与待决事项，避免反复推翻约定）
  3. `docs/dev-workflow.md`（完整开发、契约、Issue/PR 与 CI/CD 规范）
  4. 目标模块下的源码与局部 `README.md`

---

## 2. 模块边界与目录演进

项目按**五模块 + 辅助目录**组织，目前处于早期阶段，既有文件暂保持原位，后续新代码按目标目录逐步落地：

| 模块 | 当前路径 | 目标路径 | 核心职责 | 变更级别 |
| :--- | :--- | :--- | :--- | :--- |
| **契约底座** | `models/structures.py` | `core/` | 零件库、接口定义、装配体 Schema、校验报告模型 | **受保护契约**（需 Review） |
| **校验引擎** | *(待建)* | `engine/` | 坐标旋转、碰撞与阴阳互补检测、配对与连通性检查 | 确定性纯单测模块 |
| **AI 算法侧** | `serve_brickgpt_vllm.sh` | `ai/` | Prompt/微调、推理适配、生成-校验-自修复循环、评测 | 高频实验模块 |
| **轻量后端** | *(待建)* | `backend/` | 薄壳 API、任务编排、流式进度、零件库接口暴露 | 仅做胶水，不写算法逻辑 |
| **前端 3D** | *(待建)* | `frontend/` | 交互 UI、3D 榫卯渲染、报错零件高亮与逐步拼装 | 动态消费 Schema，不硬编码零件 |
| **样例与测试** | *(待建)* | `fixtures/`, `tests/` | 标准合法/非法样例 JSON、全量自动化测试 | 契约联调基线 |
| **规范与调研** | `docs/`, `study_notes/` | `docs/`, `study_notes/` | 流程规范、决策日志（ADR）、前期调研笔记 | 随代码同 PR 维护 |

> 技术栈不强制锁死：前后端框架与包管理器通过 **JSON Schema + HTTP/OpenAPI 契约** 解耦，推荐默认项见 `docs/decisions.md`。

---

## 3. 五条协作铁律（MUST）

1. **禁止越界修改契约**：在做 `engine/`、`ai/`、`backend/`、`frontend/` 任务时，**MUST NOT** 顺手修改 `models/structures.py`（未来 `core/`）字段或语义。确需变更契约，**MUST** 单开 `schema_change` PR，同步更新 `fixtures/` 样例，并取得至少 1 名协作者 Review。
2. **单任务单模块**：每次任务与 PR **SHOULD** 聚焦单一模块与单一目标，不顺手重构无关文件或格式化未改动的老代码。
3. **文档防过期原则**：不手写容易过时的字段/接口长表格，以 Pydantic Schema 和自动 OpenAPI 为唯一事实来源；若改动影响启动命令、环境变量或已拍板约定，**MUST** 在同一 PR 中更新 `docs/decisions.md` 或对应模块 `README.md`。
4. **诚实验证，严禁编造**：提交 PR 前 **MUST** 运行受影响模块的本地检查；PR 描述中 **MUST** 如实填写已跑命令与结果，未执行的检查项需勾选未跑并说明原因。
5. **仓库卫生与安全红线**：**MUST NOT** 提交 `__pycache__/`、`*.pyc`、`.env`、API Key、模型权重（`.pt`/`.safetensors`/`.bin`/`.gguf` 等大文件）或新增硬编码的个人本地绝对路径。

---

## 4. 常用工作流命令

```bash
# 1. 从 main 切出带模块前缀的工作分支
git checkout main && git pull --ff-only
git checkout -b feat/engine-collision-check   # 或 fix/core-..., exp/ai-..., docs/..., chore/...

# 2. 本地基础检查（按实际环境运行）
ruff check .
pytest                                        # 若已存在 tests/

# 3. 按 PR 类型选用对应的 PR 契约模板提交
# 可选模板：feature.md | bugfix.md | schema_change.md | ai_experiment.md | chore_docs.md
gh pr create --template feature.md
```

---

## 5. 相关文档索引

- 完整开发与协作规范：[docs/dev-workflow.md](docs/dev-workflow.md)
- 项目关键决策日志：[docs/decisions.md](docs/decisions.md)
- 零件库与表示法调研：[study_notes/sunmao-part-catalog-and-representation.md](study_notes/sunmao-part-catalog-and-representation.md)
