# 软件详细设计说明书 (SDD)

> **项目名称**: 上位机控制系统 — 参数表管理模块
> **模块名称**: ParamTable Manager（参数表管理器）
> **文档版本**: v1.0
> **严谨度级别**: `detailed`
> **生成日期**: 2026-04-17

---

## 1. 元信息 (Metadata)

| 字段 | 值 |
|------|-----|
| 模块名 | param_table_manager |
| 负责人 | AI Code Gen Pipeline Test |
| 依赖模块 | protobuf-python, PySide6（UI层，本模块范围外）, sqlite3（本地缓存） |
| 输入文件 | `param_tables/*.proto`（~20 个参数表，最大 3000 字段/表） |
| 输出产物 | `param_table/` 目录下的 Python 模块 |
| 变更频率 | **高** — proto 结构每迭代可能变更字段 |

### 设计约束

- 所有参数表通过 `.proto` 文件定义 → 由 `protoc` 编译为 Python `_pb2.py`
- 参数表之间存在**继承关系**（BaseParamTable → DeviceSpecificTable，通过 composition 模拟）
- 参数表内部存在**嵌套结构**（Group → SubGroup → Field），最大嵌套深度 6 级
- 必须支持**热加载**（运行时检测 .proto 变更并重新编译）
- UI 层需要**搜索优先写入**策略（先查重再插入）
- 搜索性能要求：3000 字段表的精确搜索 < 1ms，模糊搜索 < 50ms

---

## 2. 功能规格 (Functional Specification)

### F1: Proto 文件解析与编译

| 属性 | 说明 |
|------|------|
| **功能名称** | parse_and_compile_protos |
| **描述** | 扫描 `param_tables/` 目录下所有 .proto 文件，解析 import 依赖拓扑排序，调用 protoc 编译为 _pb2.py |
| **输入** | proto_dir: Path, output_dir: Path, compile_options: CompileOptions |
| **输出** | CompileResult(success_count, fail_count, errors) |
| **前置条件** | protoc 已安装且在 PATH 中 |
| **后置条件** | output_dir 下存在对应的 _pb2.py 文件 |
| **异常处理** | 编译失败时记录错误日志，跳过该文件继续处理；全部失败则抛出 ProtoCompileError |

### F2: 参数表加载与反序列化

| 属性 | 说明 |
|------|------|
| **功能名称** | load_param_table |
| **描述** | 根据表名加载已编译的 pb2 模块，读取二进制 .pb 文件并反序列化为 Python Message 对象 |
| **输入** | table_name: str, pb_path: Optional[Path] = None |
| **输出** | Message 对象 |
| **约束** | 支持懒加载（首次访问时才反序列化）；缓存已加载的表避免重复 IO |
| **异常处理** | 表不存在 → TableNotFoundError；二进制格式损坏 → DeserializationError |

### F3: 参数搜索与定位

| 属性 | 说明 |
|------|------|
| **功能名称** | search_param |
| **描述** | 在整个参数表树中按字段名、字段编号、或路径模糊匹配查找参数。支持嵌套路径如 `"motor_group.axis_0.max_speed"` |
| **输入** | query: str, search_scope: SearchScope = ALL, fuzzy: bool = True |
| **输出** | list[ParamMatch(field_path, field_number, field_type, current_value)] |
| **性能要求** | 3000 字段表的搜索响应时间 < 50ms（使用预建索引） |
| **约束** | 模糊搜索使用编辑距离算法（阈值 ≥ 0.6 相似度）；精确搜索使用哈希索引 O(1) |

### F4: 参数修改与回写

| 属性 | 说明 |
|------|------|
| **功能名称** | update_param |
| **描述** | 通过字段路径修改参数值，执行校验后更新内存中的 Message。支持批量更新事务 |
| **输入** | field_path: str, new_value: Any, validate: bool = True |
| **输出** | UpdateResult(old_value, new_value, validation_warnings) |
| **约束** | 写入前必须通过范围校验（min/max）、类型校验、依赖校验；批量更新支持原子性（全成功或全回滚） |
| **异常处理** | 校验失败 → ValidationError 并列出所有不合规项；IO 失败 → 自动重试 3 次 |

### F5: 参数差异比对

| 属性 | 说明 |
|------|------|
| **功能名称** | diff_param_tables |
| **描述** | 对比两个版本的参数表（通常用于导入配置前的预览），生成结构化差异报告 |
| **输入** | base_table: str, target_pb: Path, diff_mode: DiffMode = DETAILED |
| **输出** | DiffReport(added, removed, modified, unchanged_count) |
| **约束** | 嵌套字段以完整路径显示；对 List/repeated 类型逐元素对比 |

### F6: 参数表序列化与保存

| 属性 | 说明 |
|------|------|
| **功能名称** | save_param_table |
| **描述** | 将内存中修改过的 Message 序列化回写 .pb 二进制文件。支持 dirty tracking（只保存有修改的表） |
| **输入** | table_name: Optional[str] = None, pb_path: Optional[Path] = None |
| **输出** | void |
| **约束** | save 后清空 dirty 标记；未修改的表不触发 IO |

---

## 3. 接口定义 (Interface Definition)

> **注意**：本节仅描述接口契约（方法签名 + 语义），具体 Python 代码由 interface-gen 子代理从 proto 定义推导生成。

### 3.1 公共接口：ParamTableAPI（ABC）

| 方法 | 参数 | 返回类型 | Raises | 语义 |
|------|------|---------|--------|------|
| load_table | table_name: str, pb_path: Optional[Path] = None | Message | TableNotFoundError, DeserializationError | 加载参数表，缓存已加载的表 |
| search | query: str, scope: SearchScope = ALL, fuzzy: bool = True, limit: int = 100 | list[ParamMatch] | — | 搜索参数，先精确后模糊 |
| update | field_path: str, new_value: Any, validate: bool = True | UpdateResult | ValidationError | 更新单个参数，修改后索引失效 |
| batch_update | updates: dict[str, Any] | list[UpdateResult] | ValidationError | 原子批量更新，失败全回滚 |
| save | table_name: Optional[str] = None, pb_path: Optional[Path] = None | void | — | 序列化回写，dirty tracking |
| diff | base_table: str, target_pb: Path, mode: DiffMode = DETAILED | DiffReport | — | 差异比对 |
| get_inheritance_chain | table_name: str | list[str] | CircularInheritanceError | 获取继承链（从根到叶） |
| reload_protos | — | CompileResult | — | 重新编译 proto（热加载） |

### 3.2 枚举类型

| 枚举 | 值 | 说明 |
|------|-----|------|
| SearchScope | NAME, NUMBER, PATH, VALUE, ALL | 搜索范围 |
| DiffMode | SUMMARY, DETAILED, VALUE_ONLY | 比对模式 |
| ControlMode | POSITION, VELOCITY, TORQUE, HOMING | 控制模式 |
| TriggerMode | IMMEDIATE, DECELERATE, CUSTOM | 触发模式 |

### 3.3 异常体系

```
ParamTableError (基类)
├── TableNotFoundError         — .pb 文件缺失
├── ProtoCompileError          — protoc 编译失败 (fields: proto_file, errors)
├── DeserializationError       — 二进制损坏
├── ValidationError            — 校验失败 (fields: field_path, violations)
└── CircularInheritanceError   — 循环继承 / 深度超限
```

### 3.4 内部模块

| 模块 | 职责 |
|------|------|
| ProtoCompiler | 扫描 proto 目录、调用 protoc、拓扑排序依赖、管理编译输出 |
| InheritanceBuilder | 递归展开 proto Message 字段树、构建虚拟继承链、DFS 环检测 |
| ParamTableSearchEngine | 预建 3 个哈希索引 (by_name/number/path)、精确搜索 O(1)、模糊搜索 |
| ParamTableValidator | 4 类校验规则 (range/enum/dependency/custom)、从 JSON 加载规则、通配符匹配 |

---

## 4. 数据模型 (Data Model)

> 详见 `device_params.proto` 文件。以下为概要说明。

### 4.1 核心实体关系

```
BaseDeviceParams (1) ──继承──→ MotorController (1) ──1:N──→ AxisParams
    │                              │
    ├── NetworkConfig (1:1)        ├── GlobalInterlock (1:1)
    └── SafetyConfig (1:1)         └── KinematicChain (1:N)

AxisParams (1) ──1:1──→ PIDParams (×3: velocity/position/current)
           (1) ──1:1──→ LimitSwitchConfig
           (1) ──1:N──→ CompensationTable
           (1) ──1:1──→ BacklashCompensation
           (1) ──1:1──→ ThermalModel ──1:N──→ ThermalZone ──1:1──→ DeratingCurve
```

### 4.2 规模估算

- 单个 AxisParams: ~30 个字段（含 3 层嵌套）
- 8 轴 MotorController: 8 × 30 + 基础配置 ≈ 280+ 字段
- 考虑嵌套展开后: 1200+ 叶子字段
- 最大嵌套深度: 6 级 (MotorController → axes → AxisParams → thermal → ThermalZone → DeratingCurve → Point)

---

## 5. 时序图 (Sequence Diagram)

> 详见 `seq_diagram.puml` 文件。

核心流程：初始化 → 加载 → 搜索 → 修改 → 批量更新 → 保存

---

## 6. 验收标准 (Acceptance Criteria)

### AC-F1: Proto 编译

| ID | 场景 | 输入 | 预期输出 | 优先级 |
|----|------|------|---------|--------|
| AC-F1.1 | 正常编译 | 20 个有效 .proto 文件 | success_count=20, fail_count=0 | P0 |
| AC-F1.2 | 含 import 依赖 | A.proto import B.proto | B 先于 A 编译（拓扑排序） | P0 |
| AC-F1.3 | 语法错误 | 含语法错误的 .proto | 该文件 fail，其余正常编译 | P1 |
| AC-F1.4 | protoc 未安装 | PATH 中无 protoc | 抛出明确错误信息，指引安装 URL | P0 |

### AC-F2: 加载与反序列化

| ID | 场景 | 输入 | 预期输出 | 优先级 |
|----|------|------|---------|--------|
| AC-F2.1 | 正常加载 | 有效 .pb 文件 | 返回 Message 对象，字段可访问 | P0 |
| AC-F2.2 | 文件不存在 | 不存在的表名 | TableNotFoundError | P0 |
| AC-F2.3 | 二进制损坏 | 截断的 .pb 文件 | DeserializationError，含原始异常信息 | P1 |
| AC-F2.4 | 重复加载 | 同一表名 load 两次 | 第二次从缓存返回（无重复 IO） | P1 |
| AC-F2.5 | 大文件性能 | 3000 字段表 (~2MB .pb) | 加载时间 < 500ms | P0 |

### AC-F3: 搜索

| ID | 场景 | 查询词 | 预期输出 | 优先级 |
|----|------|--------|---------|--------|
| AC-F3.1 | 精确字段名 | `"max_speed"` | 8 条（每轴一个），ratio=1.0 | P0 |
| AC-F3.2 | 模糊搜索 | `"max_spd"` | 同 AC-F3.1（编辑距离 ≤ 2） | P0 |
| AC-F3.3 | 路径搜索 | `"axes[3]"` | 返回 axes[3] 下所有字段 | P1 |
| AC-F3.4 | 无结果 | `"zzz_not_exist"` | 空列表（不报错） | P1 |
| AC-F3.5 | 性能 | 3000 字段表搜索 | 精确 < 1ms，模糊 < 50ms | P0 |

### AC-F4: 更新与校验

| ID | 场景 | 操作 | 预期输出 | 优先级 |
|----|------|------|---------|--------|
| AC-F4.1 | 正常更新 | update("axes[0].max_speed", 5000) | UpdateResult(old=3000, new=5000) | P0 |
| AC-F4.2 | 超范围值 | update("axes[0].max_speed", 99999) | ValidationError | P0 |
| AC-F4.3 | 批量原子性 | 10 个 update，第 5 个校验失败 | 前 4 个也不生效（全回滚） | P0 |
| AC-F4.4 | 类型转换 | update("axes[0].enabled", "true") | 自动转 bool=True | P1 |

### AC-F5: 继承链

| ID | 场景 | 输入 | 预期输出 | 优先级 |
|----|------|------|---------|--------|
| AC-F5.1 | 标准继承链 | MotorController | [MotorController, BaseDeviceParams] | P0 |
| AC-F5.2 | 循环检测 | 含 A→B→C→A | CircularInheritanceError | P0 |

### AC-F6: 差异比对与保存

| ID | 场景 | 输入 | 预期输出 | 优先级 |
|----|------|------|---------|--------|
| AC-F6.1 | 单字段修改 | 改了一个轴的速度 | modified=1, 其余 unchanged | P0 |
| AC-F6.2 | 摘要模式 | mode=SUMMARY | 只有统计数字，无逐项明细 | P2 |
| AC-F6.3 | dirty tracking | 修改 2 个表后 save() | 只保存被修改的 2 个表 | P1 |

---

## 7. 非功能需求 (Non-functional Requirements)

| 维度 | 指标 | 目标值 | 测量方法 |
|------|------|--------|---------|
| 性能 | 3000 字段表加载时间 | < 500ms | time.perf_counter() |
| 性能 | 精确搜索 | < 1ms | 哈希索引 1000 次平均 |
| 性能 | 模糊搜索 | < 50ms | 3000 字段编辑距离 |
| 性能 | 序列化 | < 100ms | 2MB SerializeToString |
| 内存 | 单表内存占用 | < 10MB | tracemalloc |
| 可靠性 | 批量更新回滚 | 100% | 构造失败用例 |
| 可靠性 | 循环继承检测 | 100% | 构造 11+ 级嵌套 |
| 可维护性 | proto 变更后改动 | 只改 .proto + 重编译 | 不改 Python 业务逻辑 |
