# mortis_and_tenon

2027 年寒假实践项目：**AI 辅助榫卯积木结构设计**（自然语言需求 → 结构化榫卯装配方案 → 几何与连接校验 → 3D 可视化）。

---

## 文档与规范导航

> 任何人类协作者与 AI Coding Agent 在修改代码或提交 PR 前，请先阅读协作总则。

- **协作总则（必读）**：[AGENTS.md](AGENTS.md)
- **开发与协作规范**：[docs/dev-workflow.md](docs/dev-workflow.md)（模块划分、防文档过期机制、多格式 Issue/PR 契约、CI/CD 门禁）
- **关键决策日志（ADR）**：[docs/decisions.md](docs/decisions.md)（已拍板规则与待决事项）
- **前期领域调研**：[study_notes/sunmao-part-catalog-and-representation.md](study_notes/sunmao-part-catalog-and-representation.md)

---

## 当前仓库结构

```text
.
├── AGENTS.md                        # 开发者与 AI Agent 协作总则
├── docs/                            # 规范文档与决策日志
│   ├── dev-workflow.md              # 端到端开发流程规范
│   └── decisions.md                 # 关键决策记录表
├── models/
│   └── structures.py                # 榫卯零件、接口、位姿与连接 Pydantic 数据结构草稿
├── study_notes/
│   └── sunmao-part-catalog-and-representation.md
├── serve_brickgpt_vllm.sh           # BrickGPT 本地基线推理启动脚本（vLLM）
├── pyproject.toml                   # Python 基础配置（依赖、Ruff、Pytest）
└── .github/                         # 多类型 Issue/PR 契约模板与 CI 工作流
```

---

## 快速开始（本地基础检查）

```bash
# 安装基础依赖与开发检查工具（兼容 pip / uv）
pip install -e ".[dev]"

# 运行静态检查与核心模型导入验证
ruff check .
python -c "import models.structures; print(len(models.structures.BLOCK_LIBRARY))"
```

创建 PR 时请按改动类型选用对应的契约模板（位于 `.github/PULL_REQUEST_TEMPLATE/`）：
`feature.md` | `bugfix.md` | `schema_change.md` | `ai_experiment.md` | `chore_docs.md`。
