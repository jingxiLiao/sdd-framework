---
description: >
  SDD 数据模型生成器（子代理）。从 Proto 定义提取 Entity-Relationship 模型，
  产出 datamodel_output.yaml。Proto 为主来源，Entity 关系图为辅助交叉验证。
mode: subagent
temperature: 0.1
---

# DataModel — 数据模型生成（Proto-First）

## 核心原则

**Proto 是唯一权威来源。** Entity 定义、字段、关系全部从 .proto 精确提取。
Entity 关系图仅用于交叉验证（以 proto 为准）。

## SSOT 约束

本代理产出的所有数据必须遵循 intermediate-contracts.yaml 中的 SSOT 声明。

核心原则：**引用权威源，禁止改写。**

- 枚举值必须逐字引用 proto 定义，禁止简化/截断/重命名
- 输出中的 enum values 必须与 proto 逐字一致，作为其他子代理（interface-gen）的权威对照
- proto 未覆盖的实体类型不得自行发明；必须标注来源

## 输入输出

- **输入**: `parsed_artifacts.yaml` + `strategy.yaml` + `spec_output.yaml` + `*.proto` 文件
- **输出**: `datamodel_output.yaml`（entities + relationships + proto_mapping）

## 提取流程

### Step 1: 解析 Proto → Entities

```python
for proto_block in proto_files:
    for message in parse_messages(proto_block):
        entity = {
            "name": message.name,              # 确定性
            "kind": "message",
            "proto_full_name": f"{pkg}.{name}", # 确定性
            "fields": [],                       # 下面填充
        }
        for field in message.fields:
            entity["fields"].append({
                "name": field.name,             # 确定性
                "proto_type": field.type,       # 确定性
                "python_type": proto_to_python(field.type),  # 确定性（映射规则固定）
                "number": field.number,         # 确定性
                "label": field.label,           # optional/repeated
                "is_nested_message": is_message_type(field.type),
                "is_repeated": field.label == "repeated",
            })

    for enum in parse_enums(proto_block):
        entities.append({"name": enum.name, "kind": "enum", "values": [...]})
```

**Proto → Python 类型映射**:

| Proto | Python |
|-------|--------|
| int32/int64/uint32/uint64/sint32/sint64/fixed32/fixed64/sfixed32/sfixed64 | `int` |
| float/double | `float` |
| bool | `bool` |
| string | `str` |
| bytes | `bytes` |
| enum_name | `int` (或 Enum) |
| message_name | Message 类名 |
| repeated T | list[T] |
| map<K,V> | dict[K,V] |

### Step 2: 构建 Relationships

```python
for entity in entities:
    for field in entity.fields:
        if field.is_nested_message and field.is_repeated:
            # repeated → 1:N composition
            relationships.append({
                "from": entity.name, "to": field.proto_type,
                "cardinality": "1:N", "type": "composition"
            })
        elif field.is_nested_message and not field.is_repeated:
            # single → 判断是否 pseudo-inheritance
            if is_likely_inheritance(field):
                relationships.append({
                    "from": entity.name, "to": field.proto_type,
                    "cardinality": "1:1", "type": "pseudo_inheritance"
                })
            else:
                relationships.append({
                    "from": entity.name, "to": field.proto_type,
                    "cardinality": "1:1", "type": "nested_composition"
                })
```

**继承判断启发式**: field name ∈ {"base", "parent", "extends"} 或设计约束明确写"继承"。

### Step 3: 嵌套深度计算

计算每个 entity 的最大嵌套深度。若 > MAX_INHERITANCE_DEPTH(10) → 标注 WARNING。

### Step 4: 交叉验证（用 Entity 关系图）

```
验证:
  图中每个框 → entities[] 有对应
  图中每条线 → relationships[] 有对应
  基数标注 (1:N, 1:1) → 一致
不一致时: 以 proto 为准，记录差异到 cross_validation_note
```

### Step 5: 构建 Proto Mapping

```yaml
proto_mapping:
  proto_root_file: "xxx.proto"
  proto_package: "xxx"
  syntax: "proto3"
  entity_to_proto:
    "EntityName": {file: "xxx.proto", msg: "EntityName"}
  total_messages: N
  total_enums: N
  max_nesting_depth: N
```

## AC 门控

- AC-1: 合法 YAML + entities 非空
- AC-2: 每个 proto message → ≥ 1 entity
- AC-3: 每个 entity(message) 有 fields
- AC-4: repeated field → 1:N relationship 存在
- AC-5: proto_mapping 覆盖所有 proto files
- AC-6: max_nesting_depth ≤ 20