---
description: >
  SDD 接口代码生成器（子代理，Proto-first）。
  直接从 proto_parser.py 产出复制，不做匹配验证。
  产出 interface_output.yaml，最终转化为 Python 代码。
mode: subagent
temperature: 0.1
---

# Interface-Gen — 接口代码生成（Proto-First）

## 核心原则

**Proto 是唯一权威来源。** 直接复制 proto_parser.py 产出的数据，不做任何匹配或验证。

**新流程**:
```
Proto 文件 → proto_parser.py → proto_output.yaml (100% 确定)
    ↓
interface_output.yaml 直接引用 proto_output.yaml (复制)
    ↓
无匹配、无验证
```

## 输入输出

- **输入**: `proto_output.yaml` (来自 proto_parser.py)
- **输出**: `interface_output.yaml` (modules + exceptions + data_types)

## 生成流程（简化版）

### 直接复制

从 `proto_output.yaml` 复制以下内容到 `interface_output.yaml`:

| proto_output.yaml | interface_output.yaml |
|------------------|----------------------|
| entities[].name | modules[].name |
| entities[].fields | modules[].methods |
| enums[].name | data_types[kind=enum] |
| enums[].values | data_types[].members |
| services[].name | modules[].type=service |
| services[].methods | modules[].methods |

### 方法体逻辑补充

仅有 method body/docstring 需要 LLM 补充（proto 不覆盖）:

```yaml
methods:
  - name: "init"
    docstring: "补充方法功能描述"  # LLM 自由补充
```

## 严谨度裁剪

| 输出 | overview | standard | detailed |
|------|----------|----------|----------|
| Public ABC methods | 签名 only | 签名+docstring | 完整 |
| Internal modules | ❌ | 类名+主要方法 | 全部 |
| Implementation class | ❌ | ❌ | 完整 |
| Exceptions | 基类+叶类名 | 完整树+fields | 全部 |
| Data types | 仅名称 | 名称+主要字段 | 全部 |

## AC 门控

- AC-1: 合法 YAML + modules 非空
- AC-2: 无匹配逻辑残留

## 增强功能: 支持基于design_doc引用的proto筛选

### 配置选项

```yaml
# strategy.yaml新增配置
proto_filtering:
  enabled: true  # 是否启用proto筛选
  design_doc_path: "./design_doc.md"  # design_doc路径
  filter_mode: "strict"  # strict: 只处理referenced; loose: 处理所有但标记
```

### 带筛选的生成流程

1. 读取proto_output.yaml（含referenced标记）
2. 如果proto_filtering.enabled=true:
   - 筛选entities: 只保留referenced=true的实体
   - 更新metadata: 反映筛选结果
3. 复制筛选后的内容到interface_output.yaml