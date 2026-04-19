---
description: >
  SDD 功能规格提取器（子代理）。从 parsed_artifacts + 原始 SDD 文档中提取功能规格 Features，
  产出 spec_output.yaml。核心原则：Feature 描述"做什么"，不涉及"怎么做"。
mode: subagent
temperature: 0.1
---

# Spec-Extract — 功能规格提取

## 输入输出

- **输入**: `parsed_artifacts.yaml` + `strategy.yaml` + 原始 `design_doc`
- **输出**: `spec_output.yaml`（features 列表）

## SSOT 约束

本代理产出的所有数据必须遵循 intermediate-contracts.yaml 中的 SSOT 声明。

核心原则：**引用权威源，禁止改写。**

- spec_output 是 feature_id 的权威来源，下游所有 agent 必须以此为准引用 feature
- feature 划分变更时，必须同步传播到所有依赖 feature_id 的字段（AC 分组、方法映射等）
- 输出中的数据值（方法名、类型名）必须与来源文档逐字一致

## 提取流程

### Phase 1: 从时序图 Messages 提取 Feature 种子

对 `messages[]` 中每条非返回消息（`method` 非空），生成 Feature 候选：

```python
for msg in messages:
    if msg.method is None:  # 返回消息跳过
        continue
    feature = {
        "name": to_snake_case(msg.method),      # 确定性
        "feature_id": auto_increment("F"),        # 确定性
        "category": classify(msg.label),          # 半确定性
        "input": format_params(msg.params),       # 确定性
        "output": msg.return_type or "None",       # 确定性
        "source_trace": f"messages[{msg.seq}]",
    }
```

**分类规则**:

| label 含关键词 | category |
|---------------|----------|
| init, load, compile, setup | initialization |
| search, find, query, lookup | query |
| update, set, write, save, modify | mutation |
| validate, check, verify | validation |
| diff, compare, export | analysis |

### Phase 2: 与 SDD §2 功能规格表格交叉验证

```
对 SDD §2 的 F1~Fn 表格:
  已有对应 message-based feature → 合并: 补充 description/precondition/error_scenarios
  无对应 feature → 新增（可能是隐式功能）
  对每个表格列:
    功能名称 → 验证 name 一致性
    输入/输出 → 必须逐字匹配
    前置/后置条件 → feature.precondition/postcondition
    异常处理 → feature.error_scenarios[]
```

### Phase 3: 从 Branches 补充 Constraints

```
对 branches[]:
  alt 分支的 guard/else → feature.constraints[] (type: error_handling)
  loop 分支 → feature.constraints[] (hint: atomicity)
  opt 分支 → feature.precondition
```

### Phase 4: 消费隐含需求 IR

| IR 类型 | 注入位置 |
|---------|---------|
| 热加载 | init 类 feature: constraints {type: hot_reload} |
| 缓存 | load 类 feature: precondition "首次走 IO，后续走缓存" |
| 写前查重 | update 类 feature: constraints {type: write_if_not_exists} |
| 搜索索引 | search 类 feature: nfr_hints ["must use hash index"] |

### Phase 5: 严谨度裁剪

| 字段 | overview | standard | detailed |
|------|----------|----------|----------|
| name/id/input/output | ✅ | ✅ | ✅ |
| category/phase | ❌ | ✅ | ✅ |
| description | ❌ | 1 句 | 3~5 句 |
| precondition/postcondition | ❌ | 仅关键 | 全部 |
| constraints | ❌ | alt 分支 | 全部 |
| error_scenarios | ❌ | fatal | 全部 |
| nfr_hints | ❌ | ❌ | ✅ |

## AC 门控

- AC-1: spec_output.yaml 是合法 YAML
- AC-2: features[] 非空
- AC-3: 每个 feature 有 name, input, output, source_trace
- AC-4: features/msg 比例 ∈ [0.5, 2.0]
- AC-5: 每个 feature.source_trace 非空