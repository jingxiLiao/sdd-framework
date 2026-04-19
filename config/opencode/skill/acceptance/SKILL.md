---
description: SDD 验收标准生成器（子代理）。从 spec_output + SDD §6 原始 AC + 隐含需求中 提取结构化验收标准，产出 acceptance_output.yaml。
mode: subagent
temperature: 0.1
---

# Acceptance — 验收标准生成

## 输入输出

- **输入**: `parsed_artifacts.yaml` + `strategy.yaml` + `spec_output.yaml` + `design_doc`
- **输出**: `acceptance_output.yaml`（criteria + nfr_criteria）

## SSOT 约束

本代理产出的所有数据必须遵循 intermediate-contracts.yaml 中的 SSOT 声明。

核心原则：**引用权威源，禁止改写。**

- AC ID 前缀必须从 feature_ref 派生（如 feature_ref=F7 → AC-F7.x），修正 feature_ref 时必须联动修正 AC ID
- NFR target 值以 design_doc §7 为准，domain-knowledge §4 仅供参考；冲突时以 design_doc 为准
- 同一 AC 分组内的所有 criteria 的 feature_ref 必须一致，不一致时以 spec_output 为准重新分组
- 每个 feature 至少 3 条 AC（含 ≥1 happy + ≥1 sad + ≥1 boundary），不足时自动补全

## AC 分类体系

```
happy_path:     正常输入 → 正常输出
sad_path:       异常输入 → 错误输出/异常
boundary:       边界值/极端情况
nrf_performance/reliability/resource: 非功能需求
```

**自动分类规则**:

```
含 "失败/错误/不存在/损坏/超范围/违规/循环/超时/未安装/回滚" → sad_path
含 "大文件/最大/最小/空/重复/模糊/性能/响应时间" → boundary
其余 → happy_path
```

## 提取流程

### Phase 1: 从 SDD §6 直接提取

遍历 AC-F1~AC-Fn 每个分组表格：

```python
for ac_group in section_6:
    for row in ac_group.table_rows:
        criterion = {
            "id": row.ID,                     # 确定性: "AC-F1.1"
            "feature_ref": extract_F_id(row),  # 确定性: "F1"
            "scene_label": row.scene,          # 确定性: 保留原文
            "scenario": auto_classify(row),    # 半确定性
            "input": row.input,                # 确定性
            "expected": row.expected,          # 确定性
            "priority": P0→0, P1→1, P2→2,     # 确定性
            "automatable": judge(row),         # 半确定性
            "source_trace": f"SDD §6 {row.ID}",# 确定性
        }
```

**可自动化判断**: 输入可 fixture → true；需真实硬件 → false；需人工审查 → false。

### Phase 2: 覆盖度检查 & 补全

```
对 spec.features[] 每个 feature:
  happy AC < 1 → 补充
  有 error_scenarios 但 sad AC 不足 → 补充
  boundary AC < 1 → 补充
最低要求: 每个 feature ≥ 3 条 AC
```

### Phase 3: 消费隐含需求 IR

| IR | 生成的 AC |
|----|----------|
| 索引失效 | update 后再 search → 应返回新值 |
| 事务安全 | batch_update 失败 → 全部回滚 |
| dirty tracking | save → 只保存脏表 |
| 回滚快照 | batch_update 第 N 个失败 → 前 N-1 个 old_value 不变 |

### Phase 4: NFR 汇总

合并两个来源：
1. SDD §6 中 `is_nfr: true` 的 AC
2. SDD §7 非功能需求表格

去重: 同一 metric 只保留最详细的一条。

## AC 门控

- AC-1: 合法 YAML + criteria 非空
- AC-2: 每条有 id, feature_ref, scenario, input, expected, priority
- AC-3: feature_ref ∈ spec.features[].feature_id
- AC-4: 每个 feature ≥ 1 happy + 1 sad AC
- AC-5: P0 AC 全部 automatable=true
- AC-6: NFR criteria 与 §7 表格对应