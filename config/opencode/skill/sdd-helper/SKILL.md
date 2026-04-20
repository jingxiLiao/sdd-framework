---
name: sdd-helper
description: SDD 索引查询工具，用于在 brainstorming/writing-plans 阶段获取上下文
---

## 使用方法

### Step 1: 加载 sdd-index.yaml
先读取 sdd-index.yaml（如果有的话）了解整体结构和关键词

### Step 2: 按需 grep
需要细节时，在终端执行：

```bash
# 方式1：搜索指定文件
python -m sdd_grep "缓存" --files "design_doc.md,seq_diagram.puml"

# 方式2：从 sdd-index.yaml 自动读取文件
python -m sdd_grep "缓存"
```

### 常用参数
- `--context N`: 显示前后 N 行（默认 10）
- `--index FILE`: 指定 index 文件（默认 sdd-index.yaml）
- `--output FILE`: 输出到文件

## 触发条件

在以下情况使用：
- brainstorming 阶段需要了解更多细节时
- writing-plans 阶段需要参考具体文档时
- 需要了解某个主题的上下文时

## 示例

```
User: 我需要了解缓存相关的内容

Model: 使用 sdd-grep 搜索 "缓存"
> 执行: python -m sdd_grep "缓存"

Model: (显示 grep 结果，包含上下文)
```

## 关键词来源

从 sdd-index.yaml 的 `relationships` 部分获取具体关键词：
- subject: 主题名称
- keywords: grep 关键词列表
- sources: 要搜索的文件

## 依赖
- sdd-index.yaml（可选）
- src/sdd_grep.py