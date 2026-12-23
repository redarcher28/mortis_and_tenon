# 开发与协作规范（Development Workflow Specification）

> 版本：`v0.1` | 适用范围：全体协作者及所有 AI Coding Agent

---

## 1. 规范性关键词

本文档采用以下分级词汇表述约束强度：

- **MUST / 必须（MUST NOT / 禁止）**：强制要求，违反将被 CI 阻断或在 Code Review 中驳回。
- **SHOULD / 应当（SHOULD NOT / 不应当）**：默认遵循的最佳实践；有充分理由时可在 PR 中说明例外。
- **MAY / 可选**：允许团队或开发者按需采用的弹性选项。

---

## 2. 系统模块划分与技术栈原则

### 2.1 五模块架构与演进映射

为了支持算法、几何校验与前后端并行迭代，系统按职责划分为五个低耦合模块，并辅以样例/测试/文档目录：

1. **契约底座（当前 `models/structures.py` → 未来 `core/`）**
   - 负责：零件类型库（`BLOCK_LIBRARY`）、接口与坐标映射约定、装配体顶层结构、校验报告模型。
   - 约束：作为全项目**唯一数据事实源（Single Source of Truth）**；结构变更 **MUST** 遵循第 4 节契约流程。
2. **几何与规则校验引擎（未来 `engine/`）**
   - 负责：局部到世界坐标变换与正交旋转、体素占用与碰撞检查、榫卯凹凸互补配对校验、整体图连通性检查及结构化错误输出。
   - 约束：**MUST** 保持纯确定性、无大模型/外网依赖，以便离线评测、AI 自修复反馈和 CI 快速回归。
3. **AI / 算法侧（当前 `serve_brickgpt_vllm.sh` → 未来 `ai/`）**
   - 负责：Prompt/Few-shot/微调数据、本地 vLLM 或外部 LLM 统一调用适配、`生成 → 校验 → 报错自修复` 闭环、离线评测脚本。
4. **轻量后端服务（未来 `backend/`）**
   - 负责：暴露生成/校验/零件库元数据 API、流式进度推送（如 SSE）、历史方案读写。
   - 约束：**SHOULD** 保持“薄壳胶水层”，不混入几何校验和 Prompt 编排细节。
5. **前端与 3D 可视化（未来 `frontend/`）**
   - 负责：自然语言输入、迭代日志展示、3D 榫卯装配体渲染、逐步拼装/爆炸图及冲突零件高亮。
   - 约束：**SHOULD** 通过接口或导出的 JSON Schema 动态获取零件尺寸与接口位置，**SHOULD NOT** 在前端硬编码零件库常量。

> **目录迁移约定**：既有文件（`models/structures.py`、`serve_brickgpt_vllm.sh`）在团队未发专向迁移 PR 前保持原位；待架构就绪后由单独重构 PR 迁入对应模块并保留清晰导入路径。

### 2.2 技术栈解耦原则

本项目在寒假迭代期**不强行锁死**具体前后端框架、Python 包管理器或单一模型提供商，仅约定以下兼容基线：

- **Python 基础**：使用标准 `pyproject.toml`（PEP 621），兼容 `pip` / `uv` / `conda` / `poetry`；数据契约基于 `pydantic`，代码检查使用 `ruff`，单元测试使用 `pytest`。
- **后端 / 前端框架**：推荐但不限定（如后端推荐 FastAPI、前端推荐 React/Vue + Three.js），待团队在 `docs/decisions.md` 最终拍板；各端通过 **JSON Schema + HTTP/OpenAPI** 解耦。

---

## 3. 防文档腐烂机制（快速迭代文档分层）

由于项目迭代极快，**MUST NOT** 维护巨型静态设计说明书。文档按变化频率拆为三层：

1. **稳定规范层（低频变化）**：`AGENTS.md` 与 `docs/dev-workflow.md`。仅定义职责边界、协作流程与红线，不记录临时进度与实现细节。
2. **代码即契约层（自动同步，禁止手写副本）**：
   - 数据结构以 Pydantic 模型为唯一源头，后续提供脚本自动导出 `schema.json`；
   - HTTP 接口以后端自动生成的 OpenAPI 文档为准；
   - `fixtures/` 中的合法/非法标准 JSON 样例充当跨端联调契约。
3. **轻量动态层（高频更新）**：
   - `docs/decisions.md`：以极简 ADR 表格记录团队拍板结论（`编号 + 状态 + 结论 + 原因`），防止不同轮次开发或 Agent 反复推翻既有决定。
   - 各模块局部 `README.md`（如 `ai/README.md`、`frontend/README.md`）：记录本模块启动命令与局部说明。

**文档同步铁律**：任何改动若影响公开契约、命令行用法或已拍板决策，**MUST** 在同一 PR 中更新对应文档；已失效的草稿文档 **SHOULD** 直接删除或在顶部标注 `[DEPRECATED]`。

---

## 4. 契约变更与 Mock 并行开发流

### 4.1 并行联调顺序

1. 先对齐 `models/structures.py`（未来 `core/`）模型定义与 `fixtures/` 下的标准样例（例如合法椅子 JSON、碰撞错例 JSON、不连通错例 JSON）。
2. `engine/`、`ai/`、`backend/`、`frontend/` 四条线依据同一份 Schema 与 Mock JSON **完全并行开发**，互不阻塞等待。

### 4.2 受保护契约变更流程

凡修改以下内容，均视为**契约变更**：零件类型与接口定义、坐标轴/原点/旋转映射约定、装配体顶层 JSON 字段、校验报告错误结构、对外核心 API 路径或响应字段。

变更 **MUST** 遵循：
1. 较大变更先提 `schema_rfc` Issue 说明影响面并达成共识；
2. 单独提交 `schema_change` 类型 PR（标题建议 `feat(core)!: ...` 或 `feat(models): ...`）；
3. 同 PR 更新受影响的 `fixtures/` 样例与 `docs/decisions.md`；
4. 至少获得 **1 名协作者 Approve** 后方可合入 `main`，并通知下游模块适配。

---

## 5. Issue 契约规范

新建任务或反馈缺陷 **SHOULD** 使用 `.github/ISSUE_TEMPLATE/` 下的分类模板，确保人类队友或 AI Agent 拿到 Issue 即可明确输入与验收标准：

| 模板文件 | 适用场景 | 核心必填项 |
| :--- | :--- | :--- |
| `feature.yml` | 新功能开发 | 所属模块、目标与非目标（Non-goals）、是否改契约、验收标准（AC） |
| `bug.yml` | 缺陷报告 | 所属模块、**最小复现输入（JSON/Prompt/命令）**、预期 vs 实际、日志/截图 |
| `schema_rfc.yml` | 契约/规则拍板 | 变更对比、受影响模块、向后兼容性分析 |
| `experiment.yml` | AI 算法/Prompt 实验 | 实验假设、基线配置、测试场景（椅子/飞机/小亭）、评测指标 |

---

## 6. Git 分支、提交与多格式 PR 契约

### 6.1 分支与提交规范

- `main` 分支 **MUST** 始终保持可导入、CI 通过状态；禁止直接向 `main` 强推（`force push`）。
- 工作分支命名 **SHOULD** 采用 `<type>/<scope>-<short-topic>`，例如：
  - `feat/engine-voxel-collision`
  - `fix/models-axis-validation`
  - `exp/ai-self-repair-loop`
  - `docs/update-decisions`
  - `chore/init-dev-workflow`
- Commit 与 PR 标题 **MUST** 遵循 Conventional Commits：

  ```text
  <type>(<scope>): <subject>
  # scope 可选，如省略写作 <type>: <subject>
  # 破坏性契约变更在冒号前加 !，如 feat(core)!: ...
  ```

  允许的 `type`：`feat`、`fix`、`exp`、`refactor`、`docs`、`test`、`chore`、`ci`、`perf`、`style`、`build`、`revert`。

### 6.2 多格式 PR 契约

PR 契约按改动性质分流，**MUST** 根据本次 PR 类型选用对应模板（位于 `.github/PULL_REQUEST_TEMPLATE/`）：

| PR 类别 | 模板文件 | 适用范围 | 必须提供的核心交付证明 |
| :--- | :--- | :--- | :--- |
| **功能新增** | `feature.md` | 新模块、新特性、新接口 | 关联 Issue、模块范围、**契约影响声明**、验证命令输出或界面截图 |
| **缺陷修复** | `bugfix.md` | 修 Bug、边缘异常 | 关联 Bug Issue、**根因分析（Root Cause）**、**防回归测试或错例证明** |
| **契约变更** | `schema_change.md` | 改动 `models/`、`core/` 或核心 API | 变更前后对比、版本/兼容性说明、`fixtures/` 同步情况、下游联动清单 |
| **算法实验** | `ai_experiment.md` | Prompt/微调/推理参数/自修复策略 | 基线 vs 本次**量化指标对比表**、显存/依赖变化、样例产出说明 |
| **文档/工程杂项** | `chore_docs.md` | 文档、重构、CI、依赖配置 | 明确声明**无功能/无契约行为变化**、涉及清理或同步的文档清单 |

使用 GitHub CLI 创建 PR 时，**SHOULD** 直接指定模板：

```bash
gh pr create --template feature.md
gh pr create --template bugfix.md
gh pr create --template schema_change.md
gh pr create --template ai_experiment.md
gh pr create --template chore_docs.md
```

### 6.3 审查与合并治理（平衡档）

- **CI 门禁**：所有 PR 合并前 **MUST** 通过 `.github/workflows/ci.yml` 中的必选检查。
- **核心契约 PR（改动 `models/` 或 `core/`）**：**MUST** 至少获得 1 名协作者 Approve 后合并。
- **普通功能、实验、前端与文档 PR**：在 CI 全绿且自检完成的前提下，**MAY** 经快速确认后合入，避免寒假迭代期阻塞进度。

---

## 7. CI / CD 规范

### 7.1 CI 门禁（GitHub Actions，CPU Runner）

CI **MUST** 保持轻量快速（目标 1–3 分钟），严禁在 CI 中下载模型权重、依赖 GPU 或调用收费在线 API。

必选硬拦截检查（平衡档）：

1. **PR 标题检查**：校验 PR 标题符合第 6.1 节 Conventional Commits 格式。
2. **仓库卫生与安全门禁**：
   - 拦截 `__pycache__/`、`*.pyc`、`.env`（允许 `.env.example`）；
   - 拦截常见模型权重与超大二进制文件（`.pt`、`.pth`、`.safetensors`、`.bin`、`.gguf`、`.onnx` 或单文件 > 5 MB）；
   - 检测新增改动中的敏感密钥模式。
3. **Python 静态检查与测试**：
   - `ruff check .` 全局 lint 检查；
   - 对本 PR 新增或修改的 `.py` 文件执行 `ruff format --check`；
   - 验证核心模块可正常编译导入（如 `models.structures`）；若仓库存在 `tests/` 目录，执行 `pytest` 离线确定性单测。
4. **前端自动按需检查**：当仓库出现 `frontend/package.json` 且 PR 改动 `frontend/` 时，自动激活依赖安装、类型/Lint 检查与构建验证。

### 7.2 CD 分级策略（克制落地）

- **阶段一（开发期，可选）**：若 `frontend/` 包含纯静态 3D 查看器，**MAY** 接入 GitHub Pages / Vercel 为前端 PR 生成在线预览链接，方便肉眼验收 3D 榫卯结构。
- **阶段二（演示答辩前，可选）**：通过 `docker-compose.yml` + `.env.example` 提供一键本地演示打包，CI 仅验证构建通过，不维护重型云端自动发布流水线。
- **GPU 推理服务**：本地大模型服务（如 `serve_brickgpt_vllm.sh`）**MUST NOT** 纳入云端 CD；由持卡环境通过环境变量在本地启停。

---

## 8. 安全、环境配置与 AI 评测红线

### 8.1 安全与环境约定

- 模型本地路径、API Key、端口与超参数 **MUST** 通过环境变量读取（配套 `.env.example` 模板），**MUST NOT** 在新代码中硬编码个人目录（如 `/home/<user>/...` 或 `C:\Users\<user>\...`）。
- 跨 Windows / Linux 协作统一采用 **UTF-8 + LF** 换行（由 `.editorconfig` 与 `.gitattributes` 约束）。

### 8.2 AI 算法评测基线

凡涉及生成质量改进的 `ai_experiment` PR，**SHOULD** 在相同评测集（至少覆盖课题示例：**椅子、小飞机、中式小亭**）上报告以下核心指标，便于横向对比而非凭体感判断：

1. **Schema 合法率**：输出 JSON 通过 Pydantic 结构校验的比例；
2. **零碰撞率**：通过校验引擎实体/榫卯重叠检测的比例；
3. **接口配对正确率**：所有声明连接满足阴阳互补、法向相对、坐标重合的比例；
4. **整体连通率**：结构形成单一连通图、无悬空孤立件的比例；
5. **平均修复轮数 / 生成耗时**。
