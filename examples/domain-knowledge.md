# domain-knowledge.md — 上位机参数表管理领域知识库

> 领域: 工业上位机 / 参数表管理 / Protocol Buffers
> 维护者: 架构师 / 领域专家（非 AI 自动生成）

## 1. 技术栈约束

| 维度 | 约束 |
|------|------|
| 语言 | Python 3.10+ (match-case, TypeAlias) |
| 序列化 | Protocol Buffers (proto3) |
| UI 框架 | PySide6 (Qt6)，SDD 范围外但影响 API 设计 |
| 编译工具 | protoc (protobuf compiler) |

## 2. 架构模式

```
Public API (ABC) → Internal Modules → External Resources (.proto/.pb/protoc)

设计原则:
- 接口层: ABC 抽象基类 + 具体实现类分离
- 数据层: protobuf Message 作为核心数据载体
- 缓存层: 内存缓存 (dict[str, Message]) + 文件缓存 (.pb)
- 错误处理: 自定义异常层次结构 (ParamTableError 为根)
```

## 3. 隐含需求模板

| # | 触发条件 | 隐含需求 | 消费者 |
|---|---------|---------|--------|
| 1 | 时序图有缓存返回路径 | `_loaded_tables: dict[str, Message]`；load 先查 cache | interface-gen |
| 2 | 时序图有 `invalidate()` | 每次 update/save 后自动调用；索引重建 < 1ms | interface-gen, acceptance |
| 3 | 时序图有 `deep_copy(snapshots)` | batch_update 前 deepcopy；失败回滚 | interface-gen, acceptance |
| 4 | 时序图有 `dry-run validate` | 先逐项校验不改数据；全部通过才写入 | interface-gen |
| 5 | Proto 有 `repeated` + 深层嵌套 | 递归展开；MAX_INHERITANCE_DEPTH=10；visited set 防环 | interface-gen, datamodel |
| 6 | 性能指标 `< 50ms` 搜索 | 预建 3 个哈希索引 (by_name/number/path)；禁止 O(n) 线性扫描 | interface-gen |
| 7 | 有 ValidationError 定义 | 校验引擎支持 range/enum/dependency/custom 4 类规则 | interface-gen |
| 8 | 有 CircularInheritanceError | DFS + visited set 检测环；深度超限同处理 | interface-gen, acceptance |
| 9 | 设计约束写"热加载" | `reload_protos()` 监听 .proto 变更 → 重编译 → 缓存原子切换 | interface-gen, datamodel |
| 10 | `_dirty: set[str]` 属性 | `save()` 只序列化 dirty 表；save 后清空 | interface-gen |

## 4. 非功能需求基线

> **来源优先级**: 当 domain-knowledge 与 design_doc §7 的 NFR 值冲突时，以 design_doc §7 为准。
> domain-knowledge 提供行业通用基线，design_doc 提供项目特定约束，后者优先。

| ID | 维度 | 指标 | 目标 | 测量方法 |
|----|------|------|------|---------|
| NFR-01 | performance | 大表加载 | < 500ms | time.perf_counter |
| NFR-02 | performance | 精确搜索 | < 1ms | 哈希索引 1000 次平均 |
| NFR-03 | performance | 模糊搜索 | < 50ms | 3000 字段编辑距离 |
| NFR-04 | performance | 序列化 | < 100ms | 2MB SerializeToString |
| NFR-05 | resource | 单表内存占用 | < 10MB | tracemalloc |
| NFR-06 | reliability | 回滚成功 | 100% | 构造失败用例 |

## 5. 异常体系规范

```
ParamTableError (Exception) ← 基类
├── TableNotFoundError         ← .pb 文件缺失
├── ProtoCompileError          ← protoc 编译失败 (fields: proto_file, errors)
├── DeserializationError       ← 二进制损坏
├── ValidationError            ← 校验失败 (fields: field_path, violations)
└── CircularInheritanceError   ← 循环继承 / 深度超限
```

| 场景 | 异常 | Fatal? |
|------|------|--------|
| 表 .pb 不存在 | TableNotFoundError | Yes |
| protoc 未安装 | RuntimeError (封装) | Yes |
| 单 .proto 语法错误 | 记日志跳过 | No (degraded) |
| 全部编译失败 | ProtoCompileError | Yes |
| .pb 二进制损坏 | DeserializationError | Yes |
| 字段超范围 | ValidationError | No (字段级) |
| 循环继承 | CircularInheritanceError | Yes (Safety) |
| 搜索无结果 | 不抛异常，返回空列表 | N/A |

## 6. Proto → Python 映射规则

| Proto Type | Python Type |
|------------|------------|
| int32/int64/uint32/uint64/sint32/sint64/fixed32/fixed64/sfixed32/sfixed64 | `int` |
| float/double | `float` |
| bool | `bool` |
| string | `str` |
| bytes | `bytes` |
| `message Xxx {}` | `class Xxx(Message)` 或 dataclass |
| `enum Xxx { A=0; B=1 }` | `class Xxx(IntEnum)` |
| `repeated T items = N;` | `list[T]` |
| `oneof { a; b; }` | 运行时互斥检查 |
| `map<K, V> m = N;` | `dict[K, V]` |
| `optional T f = N;` | `T` (HasField 检查) |

## 7. 命名规范

| 类别 | 规范 | 示例 |
|------|------|------|
| 模块名 | snake_case | param_table_manager |
| ABC 类 | PascalCase + API 后缀 | ParamTableAPI |
| 实现类 | Concrete + PascalCase | ConcreteParamTableAPI |
| 组件类 | PascalCase | ProtoCompiler, SearchEngine |
| 方法名 | snake_case | load_table, build_index |
| 私有方法 | _前缀 | _collect_fields |
| 常量 | UPPER_SNAKE | MAX_INHERITANCE_DEPTH |
| 异常类 | PascalCase + Error | ValidationError |
| dataclass | PascalCase + 含义 | CompileResult |
| Enum 值 | UPPER_SNAKE | MODE_POSITION |
| AC ID | AC-F{N}.{M} | AC-F1.1 |

## 8. 目录结构

```
project_root/
├── param_tables/              # .proto 源文件
├── generated/                 # protoc 产物 (_pb2.py)
├── pb_data/                   # .pb 二进制文件（运行时）
├── schemas/                   # 校验规则 JSON Schema
├── param_table_manager.py     # 主入口（ParamTableAPI 实现）
├── components/                # 内部组件模块
│   ├── proto_compiler.py
│   ├── search_engine.py
│   ├── validator.py
│   └── inheritance_builder.py
└── tests/
    └── fixtures/
```

## 9. 常量定义

```python
MAX_INHERITANCE_DEPTH = 10
DEFAULT_PROTO_DIR = "param_tables"
DEFAULT_GENERATED_DIR = "generated"
DEFAULT_PB_DATA_DIR = "pb_data"
SEARCH_INDEX_TYPES = ["by_name", "by_number", "by_path"]
FUZZY_SEARCH_RATIO_THRESHOLD = 0.6
BATCH_UPDATE_MAX_SIZE = 1000
RETRY_COUNT = 3
RETRY_DELAY_MS = 100
```
