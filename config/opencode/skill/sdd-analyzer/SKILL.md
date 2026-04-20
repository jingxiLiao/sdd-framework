---
description: >
  SDD Pipeline 主控 Skill。解析规范说明文档 + 时序图 + Proto 定义，
  编排子代理生成完整开发规范（含可运行的 Python 代码）。
  输入：design_doc.md + seq_diagram.puml + *.proto
  输出：SDD Markdown 文档或三层渐进式披露文档
mode: subagent
temperature: 0.1
tools:
  write: true
  edit: true
  read: true
  bash: true
permission:
  edit: allow
  bash:
    "*": ask
---

# SDD Analyzer — 规范驱动开发主控

作为 SDD Pipeline 主控，执行以下 4 个步骤生成开发规范。

## 核心流程

```
输入: design_doc.md + seq_diagram.puml + *.proto
  │
  ├─ [Step 0] 调用 Prometheus ──→ 规划审视，等待确认
  ├─ [Step 1] 解析输入 ──→ parsed_artifacts.yaml + strategy.yaml
  ├─ [Step 2] 编排 Skills ──→ spec-extract → interface-gen → datamodel → acceptance
  ├─ [Step 3] 调用 Momus ──→ 12 项一致性检查
  └─ [Step 4] 生成 SDD ──→ 最终文档
```

## V2 优化：Index-first + On-demand

**新流程（推荐）：**

1. **检查 sdd-config.yaml**：如果存在，使用配置的文件路径
2. **生成/加载 sdd-index.yaml**：创建索引文件
3. **brainstorming/writing-plans 阶段**：
   - 先加载 sdd-index.yaml 了解整体结构
   - 需要更多上下文时，使用 sdd-grep 按需加载

```bash
# 生成 sdd-index
python -m sdd_index_generator

# 按需 grep
python -m sdd_grep "缓存"
python -m sdd_grep "搜索性能"
```

**sdd-config.yaml优先级：**
- 存在时：使用配置的文件路径
- 不存在时：使用默认路径

**sdd-index.yaml：**
- 如果存在：优先使用 index 了解结构
- 不存在时：按需生成

---

## Step 0: 规划审视

**必须首先执行：**

```
task(
  category="plan",
  load_skills=[],
  prompt="作为 SDD Pipeline Plan 顾问，执行规划审视任务：\n\n## 输入文件\n[read all input files]\n\n## 审查任务\n1. 输入完整性检查\n2. 解析计划\n3. 缺失清单\n\n请呈现结果并等待确认。",
  description="SDD Plan 规划审视"
)
```

## Step 1: 解析输入

读取并解析：
- `guidelines-core.md` — 解读规则
- `domain-knowledge.md` — 领域知识
- `intermediate-contracts.yaml` — 格式契约
- `design_doc.md` + `seq_diagram.puml` + `*.proto`

### 增强功能

#### Proto筛选机制
在Step 1中，如果启用proto_filtering，调用增强的proto_parser.py标记引用

#### Domain-knowledge自动生成
在Step 1中，如果启用domain_knowledge_auto，生成domain-knowledge.md

### 更新流程

```
Step 1: 解析输入
  ├─ 读取design_doc.md、seq_diagram.puml、*.proto
  ├─ [可选] 执行proto引用检测
  ├─ [可选] 自动生成domain-knowledge.md
  └─ 生成parsed_artifacts.yaml和strategy.yaml
```

输出：
- `parsed_artifacts.yaml` — 解析产物
- `strategy.yaml` — 策略配置

## Step 2: 编排 Skills

**必须执行以下 4 个 task() 调用（不是描述，是执行）：**

### 2.1 立即执行：spec-extract
```
task(
  run_in_background=false,
  category="ultrabrain",
  load_skills=["spec-extract"],
  prompt="[在这里粘贴 parsed_artifacts.yaml + strategy.yaml + design_doc.md 的内容]\n\n作为规格提取专家，生成 spec_output.yaml，包含所有功能特性。请立即执行并返回结果。",
  description="Extract features to spec_output"
)
```
**必须等待结果返回后再执行下一步。**

### 2.2 立即执行：interface-gen（依赖 spec_output）
```
task(
  run_in_background=false,
  category="ultrabrain",
  load_skills=["interface-gen"],
  prompt="[在这里粘贴 parsed_artifacts.yaml + strategy.yaml + spec_output.yaml + 所有 proto 文件内容]\n\n作为接口生成专家，生成 interface_output.yaml。请立即执行并返回结果。",
  description="Generate interfaces to interface_output"
)
```
**必须等待结果返回后再执行下一步。**

### 2.3 立即执行：datamodel（依赖 spec_output）
```
task(
  run_in_background=false,
  category="ultrabrain",
  load_skills=["datamodel"],
  prompt="[在这里粘贴 parsed_artifacts.yaml + strategy.yaml + spec_output.yaml + 所有 proto 文件内容]\n\n作为数据模型生成专家，生成 datamodel_output.yaml。请立即执行并返回结果。",
  description="Generate datamodel to datamodel_output"
)
```
**必须等待结果返回后再执行下一步。**

### 2.4 立即执行：acceptance（依赖 spec_output）
```
task(
  run_in_background=false,
  category="ultrabrain",
  load_skills=["acceptance"],
  prompt="[在这里粘贴 parsed_artifacts.yaml + strategy.yaml + spec_output.yaml + design_doc.md 内容]\n\n作为验收标准生成专家，生成 acceptance_output.yaml。请立即执行并返回结果。",
  description="Generate acceptance to acceptance_output"
)
```

失败处理：
- spec-extract 失败 → BLOCK（阻断所有后续）
- 其他失败 → PARTIAL（跳过该部分，SDD 留 TODO）

## Step 3: 一致性自检

**立即执行 Momus 一致性审查：**
```
task(
  run_in_background=false,
  subagent_type="momus",
  load_skills=[],
  prompt="作为 SDD 质量审查专家，请立即执行以下 12 项一致性审查并返回结果：\n\n1. 功能规格完整性：features/msg 比例 ∈ [0.5, 2.0]\n2. 追溯性：features 有 source_trace (100%)\n3. 接口覆盖度：participants → modules 覆盖\n4. 方法覆盖度：messages → methods 覆盖\n5. 异常体系完整性：error_scenarios → exceptions 覆盖\n6. 实体覆盖：proto messages → entities (100%)\n7. 关系一致性：messages ↔ relationships 方向一致\n8. AC 功能覆盖：每个 feature ≥ 3 条 AC（含 ≥1 happy + ≥1 sad + ≥1 boundary）\n9. AC 追溯性：criteria.feature_ref 有效 (100%)\n10. NFR 覆盖：非功能需求 → nfr_criteria 覆盖\n11. IR 消费确认：声明的 IR 都被消费\n12. 回溯一致性：基于 SSOT 声明的回溯校验\n\n阈值：≥90% → 继续, 70~90% → PARTIAL, <70% → BLOCK\n\n请逐项检查并给出 PASS/FAIL + 修复建议。",
  description="SDD consistency checklist"
)
```

## Step 4: 生成 SDD 文档

**立即执行最终文档生成：**
```
task(
  run_in_background=false,
  category="deep",
  load_skills=[],
  prompt="作为 SDD 文档生成专家，请立即执行最终文档生成：\n\n## 读取以下文件\n[读取 strategy.yaml, parsed_artifacts.yaml, spec_output.yaml, interface_output.yaml, datamodel_output.yaml, acceptance_output.yaml]\n\n## 输出模式\n根据 strategy.yaml 的 output_mode：\n- legacy：生成单一完整 SDD → {模块名}.md\n- split：生成三层文档 → {模块名}-summary.md, {模块名}-module.md, {模块名}-spec.md\n\n## 生成任务\n请立即生成最终的 SDD 文档并保存到文件。",
  description="Assemble final SDD document"
)
```

## 输出文件

| 模式 | 输出文件 |
|------|----------|
| legacy | `{模块名}.md` |
| split | `{模块名}-summary.md`, `{模块名}-module.md`, `{模块名}-spec.md` |

## 质量评分

5 维度加权评分：
- 完备性 30% | 一致性 25% | 可追溯性 20% | 可测试性 15% | 确定性 10%

阈值：Score ≥ 70 → PASS；< 70 → NEEDS_REVISION

---

**使用方式：**
```
task(
  category="deep",
  load_skills=["sdd-analyzer"],
  prompt="生成 SDD 文档：\n\n## 输入文件\n[list input files with content]\n\n## 任务\n执行 4 步流程生成完整的 SDD 文档"
)
```