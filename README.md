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
├── models/                          # 核心数据契约（v0.1 唯一事实源）
│   ├── __init__.py                  # 公开契约 API 导出入口
│   └── structures.py                # 零件库、六面映射、装配体与校验报告 Pydantic 模型
├── fixtures/                        # 跨模块联调标准 JSON 样例
│   ├── valid/                       # 几何与连接一致的合法装配体样例
│   └── invalid/                     # Schema 非法及几何/语义错误样例
├── tests/                           # 确定性离线自动化测试
│   └── test_structures.py           # 契约模型、旋转校验、坐标映射与样例回归测试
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

# 运行静态检查与单元测试
ruff check .
pytest

# 验证核心契约导入并查看契约版本与零件库规模
python -c "import models; print(models.SCHEMA_VERSION, len(models.BLOCK_LIBRARY))"

# 导出核心契约 JSON Schema（SunmaoStructure / SunmaoBlockType / ValidationReport）
python -c "import json, models; print(json.dumps(models.export_json_schemas(), ensure_ascii=False, indent=2))"
```

创建 PR 时请按改动类型选用对应的契约模板（位于 `.github/PULL_REQUEST_TEMPLATE/`）：
`feature.md` | `bugfix.md` | `schema_change.md` | `ai_experiment.md` | `chore_docs.md`。
