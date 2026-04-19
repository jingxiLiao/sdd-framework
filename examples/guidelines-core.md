# SDD 解读指南 (guidelines-core.md)

> 精简版：保留核心映射规则 + 一份完整解析示例。
> 完整版见 sdd-guidelines.md（2244 行）。

## 1. SDD 内容 → 解读规则映射

> AI 解析 SDD 时的第一参考。看到某一段时，先查此表确定"提取什么、输出到哪里"。

### 1.1 一级映射表（段落级）

| SDD 中的内容 | 章节 | 提取为 | 输出到 | 确定性 |
|:---|:---|:---|:---|:---|
| 模块名、依赖、I/O 路径 | §1 元信息 | 项目约束 | strategy.project_constraints | 🔴 |
| 设计约束 (bullet points) | §1 | IR 触发源 + NFR 种子 | strategy.IR + parsed.unstructured | 🟡 |
| 功能名称 + 描述 + 输入/输出表格 | §2 功能规格 F1~Fn | Feature 列表 | spec_output.features[] | 🟢 |
| 前置/后置条件/异常处理 | §2 各功能表格内 | constraints + exception_ref | spec.constraints + interface.exceptions | 🔴 |
| ABC 抽象类定义 (Python) | §3 公共接口 | Public API contract | interface.modules[0] (public) | 🔴 |
| 具体类实现代码 | §3 内部模块 | Internal modules | interface.modules[1:] (internal) | 🟡 |
| dataclass / TypedDict | §3 | Data Types | interface.data_types[] | 🔴 |
| 异常类继承体系 | §3 | Exception hierarchy | interface.exceptions[] | 🔴 |
| `.proto` 代码块 | §4 | Proto→Entity + 字段 | datamodel.entities[].fields + proto_mapping | 🔴 |
| Entity 关系图 (ASCII) | §4 | 交叉验证用 | 不直接产出 | — |
| PlantUML 时序图 (@startuml) | §5 | Participant + Message + Branch | parsed.participants/messages/branches | 🔴 |
| AC 表格 (ID/场景/输入/预期) | §6 | 结构化 AC | acceptance.criteria[] | 🔴 |
| 性能指标表格 | §7 | NFR baselines | acceptance.nfr_criteria[] + strategy.IR | 🔴 |

### 1.2 时序图消息 → Feature 映射

| 时序图中看到的内容 | 解读为 | 写入 spec |
|:---|:---|:---|
| `A -> B: method_name(params)` | 1 个 feature 或 feature 步骤 | features[].name = method_name snake_case |
| label 含 init/load/compile/setup | 初始化类 feature | category = "initialization" |
| label 含 search/find/query/lookup | 查询类 feature | category = "query" |
| label 含 update/set/write/save/modify | 修改类 feature | category = "mutation" |
| label 含 validate/check/verify | 校验类 feature | category = "validation" |
| label 含 diff/compare/export | 分析类 feature | category = "analysis" |
| `== 分组标题 ==` | Phase boundary | features[].phase = 标题原文 |
| `alt` 分支 (guard/else) | 异常路径约束 | features[].constraints[] (error_handling) |
| `opt` 分支 | 可选前置条件 | features[].precondition |
| `loop` 分支 | 批量操作 (原子性) | features[].constraints[] (atomicity) |
| `note right` 含数字 | 性能/规模 hint | features[].nfr_hints[] |
| 返回箭头带 ✓ | 正常 AC 种子 | acceptance (happy_path) |
| 返回箭头带 ❌ | 异常 AC 种子 | acceptance (sad_path) |

### 1.3 接口代码 → Interface 映射

| 代码中看到的内容 | 解读为 | 写入 interface |
|:---|:---|:---|
| `class XxxAPI(ABC)` | Public module | modules[0]: type=public |
| `@abstractmethod def xxx(...)` | Public method | methods[]: {name, params, return_type, raises} |
| `-> TypeName:` | Return type | methods[].return_type |
| `Raises:` docstring | 异常列表 | methods[].raises[] → 交叉引用 exceptions |
| `class XxxError(Base)` | Exception class | exceptions[] |
| `@dataclass class Xxx` | Data type | data_types[] |
| `class ConcreteXxx(XxxAPI)` | Implementation | modules[n]: type=implementation |
| `def _private_method(...)` | Internal method | visibility: "private" |
| `self._cache: dict` | 状态字段 → 触发缓存 IR | 同时写入 strategy.IR |
| `self._dirty: set` | Dirty tracking → 触发 IR | 同时写入 strategy.IR |
| `copy.deepcopy(...)` | 回滚机制需求 | IR: transaction_safety |

### 1.4 Proto → DataModel 映射

| SDD 中看到的内容 | 解读为 | 写入 datamodel |
|:---|:---|:---|
| `message Xxx { ... }` | Entity | entities[]: {name, kind="message"} |
| `string name = 1;` | 标量字段 | entities[].fields[] |
| `repeated Xxx items = N;` | 1:N 关系 (composition) | relationships[]: {cardinality: "1:N"} |
| `Xxx base = 1;` (message type) | 1:1 或 pseudo-inheritance | relationships[] |
| `enum Xxx { A=0; B=1 }` | Enum type | entities[]: {kind="enum"} |
| `oneof { a; b; }` | 互斥字段组 | entities[].oneof_groups[] |
| `map<K,V> m = N;` | 键值对 | entities[].map_fields[] |

### 1.5 AC 表格 → Acceptance 映射

| 表格列 | 解读为 | 确定性 |
|:---|:---|:---|
| ID (AC-F1.1) | criterion.id（直接使用原 ID） | 🔴 |
| 场景描述 | scene_label (原文) + scenario (自动分类) | 🟡 |
| 输入/操作 | criterion.input（原文提取） | 🟢 |
| 预期输出 | criterion.expected（原文提取） | 🟢 |
| 优先级 (P0/P1/P2) | criterion.priority (0/1/2) | 🔴 |

**scenario 自动分类**:
- 含"失败/错误/不存在/损坏/超范围/违规/循环/超时/未安装/回滚" → **sad_path**
- 含"大文件/最大/最小/空/重复/模糊/性能/响应时间" → **boundary**
- 其余 → **happy_path**

---

## 2. 隐含需求推理规则

### 2.1 通用 IR 触发模式

| 触发信号（在 SDD 中看到） | 推导的隐含需求 | 写入 |
|---|---|---|
| "通过 .proto 文件定义" | protoc 编译流程 + import 依赖拓扑排序 | strategy.IR |
| "存在继承关系" | 继承链构建 + DFS 环检测 + 深度限制 | strategy.IR |
| "存在嵌套结构" | 递归展开器 + MAX_DEPTH=10 | strategy.IR |
| "支持热加载" | 运行时 .proto 变更检测 + 缓存原子切换 | strategy.IR |
| "搜索优先写入策略" | 写前查重 (IR-06) | strategy.IR |
| "~20 个参数表, 最大 3000 字段" | 规模约束 → 性能基线 | strategy.IR |
| 时序图有缓存返回路径 | dict[str, Message] 内存缓存 | strategy.IR |
| 时序图有 deepcopy(snapshots) | 事务安全 + 回滚机制 | strategy.IR |
| 有 ValidationError 定义 | 4 类校验引擎 (range/enum/dependency/custom) | strategy.IR |
| `_dirty: set[str]` 属性 | save 时只写脏表 | strategy.IR |

### 2.2 IR 消费规则

每个 IR 必须声明 `consumed_by`（被哪个子代理消费）：

| 子代理 | 消费的 IR 类型 |
|--------|-------------|
| spec-extract | 缓存(→precondition)、写前查重(→constraint)、搜索索引(→nfr_hint)、规模(→nfr_hint) |
| interface-gen | 几乎所有 IR（热加载→方法、缓存→属性、索引→组件、校验→Validator类、递归→深度限制...） |
| datamodel | 热加载(→变更检测)、继承(→composition chain)、递归(→depth limit)、规模(→memory) |
| acceptance | 索引失效(→AC)、事务安全(→AC)、dirty tracking(→AC)、回滚(→AC) |

**关键约束**: IR 声明了 consumed_by 但实际产出中无消费证据 → CHK-11 FAIL。

---

## 3. 严谨度级别判定

| 信号 | 指向 overview | 指向 standard | 指向 detailed |
|------|:---:|:---:|:---:|
| 时序图分支 (alt/opt/loop) | 无 | 有 | 多层嵌套 |
| SDD 章节数 | ≤ 4 | 5~6 | 7+ 全部 |
| 异常处理列 | 无/稀疏 | 主要功能有 | 全部功能有 |
| 性能指标 | 无 | 有 1~2 个 | 完整 NFR 表格 |
| AC 表格 | 无 | 有但不够 3 条/功能 | 完整覆盖 happy+sad+boundary |
| Proto 定义 | 无/简单 | 有完整 message | 有嵌套+enum+oneof |
| 默认 | 有任一指向 overview | 有任一指向 detailed | 其余 |

---

## 4. 反模式清单

| # | 反模式 | 正确做法 |
|---|--------|---------|
| 1 | LLM 自行发明接口方法 | 所有方法签名必须来自 proto 或 SDD §3 代码块 |
| 2 | 跳过 proto 直接从时序图猜字段类型 | proto 是权威来源，时序图只补充逻辑 |
| 3 | Feature 只有 happy path AC | 每个 feature 至少 happy + sad + boundary |
| 4 | Exception 只定义不引用 | 每个 error_scenario 必须有对应 exception |
| 5 | source_trace 为空或伪造 | 必须指向具体位置 (SDD §X / messages[N]) |
| 6 | 不同产物中同一概念用不同名字 | 命名一致性: feature name ≈ method name ≈ AC feature_ref |
| 7 | IR 声明了但无人消费 | consumed_by 必须在对应产出中有证据 |
| 8 | 忽略 proto 的 repeated/optional 语义 | repeated → list[], optional → HasField 检查 |
| 9 | overview 级别产出 detailed 内容 | 严格按 rigor_level 裁剪输出 |
| 10 | 把"设计方案"当"已实现代码" | docstring_hint 标注 `[设计方案]` vs `[已实现]` |

---

## 5. 完整解析示例

> 以 SDD 示例文档（上位机参数表管理模块）的 §5 时序图为例，演示完整解析流程。

### 5.1 输入时序图（简化）

```plantuml
@startuml
participant UI as 操作员
participant API as ParamTableAPI
participant PC as ProtoCompiler
participant PB as ".pb File"

== 初始化阶段 ==
UI -> API : init(recompile=False)
API -> PC : compile_all(proto_dir, output_dir)
PC -> PB : protoc --python_out
PB --> PC : _pb2.py
PC --> API : CompileResult(ok=True)
API --> UI : 编译完成

alt 编译失败
  PC --> API : CompileResult(fail_count>0)
  API --> UI : 部分失败，继续运行
end

== 修改参数 ==
UI -> API : update_param("axes[0].max_speed", 12000.0)
alt 校验通过
  API --> UI : UpdateResult(old=10000, new=12000, ok=True)
else 校验失败（超范围）
  API --> UI : ValidationError(field_path, violations)
end
@enduml
```

### 5.2 解析产出: parsed_artifacts.yaml

```yaml
source:
  - "design_doc.md"
  - "device_params.proto"

participants:
  - id: UI
    label: 操作员
    type: actor
  - id: API
    label: ParamTableAPI
    type: participant
  - id: PC
    label: ProtoCompiler
    type: participant
  - id: PB
    label: ".pb File"
    type: entity

messages:
  - seq: 1
    from: UI
    to: API
    label: init(recompile=False)
    method: init
    params: "recompile: bool = False"
    return_type: CompileResult
    phase: 初始化阶段
  - seq: 2
    from: API
    to: PC
    label: compile_all(proto_dir, output_dir)
    method: compile_all
    params: "proto_dir: Path, output_dir: Path"
    return_type: CompileResult
    phase: 初始化阶段
  - seq: 3
    from: PC
    to: PB
    label: protoc --python_out
    method: null  # 外部命令，非方法
    phase: 初始化阶段
  - seq: 4
    from: PB
    to: PC
    label: _pb2.py
    method: null  # 返回消息
    return_type: "_pb2.py file"
    phase: 初始化阶段
  - seq: 5
    from: PC
    to: API
    label: CompileResult(ok=True)
    method: null
    return_type: CompileResult
    phase: 初始化阶段
  - seq: 6
    from: API
    to: UI
    label: 编译完成
    method: null
    phase: 初始化阶段
  - seq: 7
    from: UI
    to: API
    label: update_param("axes[0].max_speed", 12000.0)
    method: update_param
    params: "field_path: str, new_value: Any"
    return_type: UpdateResult
    phase: 修改参数
  - seq: 8
    from: API
    to: UI
    label: UpdateResult(old=10000, new=12000)
    method: null
    return_type: UpdateResult
    phase: 修改参数
  - seq: 9
    from: API
    to: UI
    label: ValidationError(field_path, violations)
    method: null
    return_type: ValidationError
    phase: 修改参数

branches:
  - type: alt
    guard: 编译失败
    guard_messages: [5]   # PC --> API : CompileResult(fail_count>0)
    else_messages: [6]    # API --> UI : 部分失败
    source_trace: "时序图 alt 块 1"
  - type: alt
    guard: 校验通过
    guard_messages: [8]   # UpdateResult ok
    else_guard: 校验失败（超范围）
    else_messages: [9]    # ValidationError
    source_trace: "时序图 alt 块 2"

unstructured_requirements:
  - text: "recompile=False 时跳过已有 _pb2.py"
    source_trace: "messages[1] params"
  - text: "部分编译失败时继续运行（degraded mode）"
    source_trace: "branches[0] else"
  - text: "校验失败返回 ValidationError 而非静默失败"
    source_trace: "branches[1] else"
```

### 5.3 衍生产出: spec_output.yaml（核心 Feature）

```yaml
features:
  - name: init
    feature_id: F1
    category: initialization
    phase: 初始化阶段
    description: "初始化参数表管理器：编译 proto 文件，加载已有参数表"
    input: "recompile: bool = False"
    output: CompileResult
    constraints:
      - type: error_handling
        condition: recompile=True 时部分文件编译失败
        behavior: 记录错误，返回 CompileResult(fail_count=N)
        exception_ref: ProtoCompileError
        severity: degraded
    error_scenarios:
      - trigger: 全部 .proto 编译失败
        expected: ProtoCompileError
        severity: fatal
      - trigger: protoc 未安装
        expected: RuntimeError 含安装指引
        severity: fatal
    source_trace: "messages[1,2] + branches[0]"

  - name: compile_all
    feature_id: F2
    category: initialization
    phase: 初始化阶段
    description: "批量编译 proto 文件，支持 import 依赖拓扑排序"
    input: "proto_dir: Path, output_dir: Path"
    output: CompileResult
    source_trace: "messages[2]"

  - name: update_param
    feature_id: F3
    category: mutation
    phase: 修改参数
    description: "通过 field_path 定位并修改参数值，修改前执行完整校验"
    input: "field_path: str, new_value: Any"
    output: UpdateResult
    constraints:
      - type: error_handling
        condition: 校验失败（超范围值）
        behavior: 抛出 ValidationError(field_path, violations)
        exception_ref: ValidationError
    error_scenarios:
      - trigger: field_path 不存在
        expected: ValueError 或错误 UpdateResult
      - trigger: 超范围值
        expected: ValidationError(range)
    source_trace: "messages[7,8,9] + branches[1]"
```

### 5.4 关键交叉验证点

本示例中的一致性检查结果：

| CHK | 检查项 | 结果 | 说明 |
|-----|--------|------|------|
| 01 | 功能规格完整性 | PASS | 3 feature / 4 条 method 消息 = 0.75 ∈ [0.5, 2.0] |
| 03 | 接口覆盖度 | PASS | API → ParamTableAPI (public), PC → ProtoCompiler (internal) |
| 04 | 方法覆盖度 | PASS | init(F1) + compile_all(F2) + update_param(F3) 都有 method |
| 05 | 异常体系 | PASS | ProtoCompileError + ValidationError 都需在 exceptions[] 中 |
| 08 | AC 覆盖 | 需补全 | F2 (compile_all) 可能只有 0 条 AC → 需要补全 |
