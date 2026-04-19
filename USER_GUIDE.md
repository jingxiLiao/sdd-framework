# SDD渐进式披露框架 - 用户使用指南

## 概述
本指南介绍如何使用SDD渐进式披露框架进行规范驱动开发（Specification-Driven Development）。无论您是生成单个模块的开发规范，还是批量处理数百个软件项，本指南都将为您提供详细的操作说明。

## 基本概念

### SDD（规范驱动开发）
SDD（Specification-Driven Development）是一种以规范为核心的开发方法论，通过详细的开发规范指导软件实现。在本框架中，开发规范通过7个输入文件自动生成。

### 渐进式披露
渐进式披露是指将完整的SDD文档分为三个层级，按需提供不同详细程度的内容：
- **L1 - 执行摘要**（~50行）：高层概述，适合快速理解系统
- **L2 - 模块设计**（~300行）：详细设计，适合架构评审
- **L3 - 完整规格**（600-1200行）：所有详细信息，适合代码生成

### 7个必需输入文件
生成SDD需要以下7个输入文件：
1. **design_doc.md** - 规范说明文档（包含元信息、功能规格等）
2. **seq_diagram.puml** - 时序图（描述模块间交互）
3. **device_params.proto** - Proto文件（定义数据模型和接口）
4. **domain-knowledge.md** - 领域知识（业务规则和约束）
5. **guidelines-core.md** - 规范指南（编码和设计规范）
6. **intermediate-contracts.yaml** - 格式约定（输入输出约定）
7. **strategy.yaml** - 策略配置（生成策略和参数）

## 快速开始

### 生成第一个SDD文档
1. **准备输入文件**：将7个必需文件放在同一目录中
2. **配置生成策略**：编辑`strategy.yaml`设置生成参数
3. **运行SDD生成**：使用sdd-analyzer代理生成文档
4. **查看输出**：生成的SDD文档位于输出目录

### 示例命令
```bash
# 使用sdd-analyzer代理生成SDD
task(category="unspecified-high", load_skills=["sdd-skills"], prompt="生成param_table_manager模块的SDD文档")

# 或使用Python脚本
python -c "
from sdd_loader import generate_sdd
generate_sdd('param_table_manager', 'input_dir', 'output_dir')
"
```

## 输入文件准备

### 1. design_doc.md（规范说明文档）
规范说明文档是SDD生成的核心输入，包含以下部分：
- **元信息**：模块名、负责人、依赖、输入输出等
- **设计约束**：技术限制、性能要求、兼容性要求
- **功能规格**：详细的功能描述、输入输出、前置后置条件
- **非功能需求**：性能、安全、可靠性要求
- **测试策略**：单元测试、集成测试、验收测试计划

**文件位置**: `{模块目录}/design_doc.md`

**示例结构**:
```markdown
# 软件详细设计说明书 (SDD)

> **项目名称**: 上位机控制系统 — 参数表管理模块
> **模块名称**: ParamTable Manager
> **文档版本**: v1.0
> **严谨度级别**: `detailed`

## 1. 元信息 (Metadata)
| 字段 | 值 |
|------|-----|
| 模块名 | param_table_manager |
| 负责人 | AI Code Gen Pipeline Test |
| 依赖模块 | protobuf-python, PySide6, sqlite3 |
| 输入文件 | `param_tables/*.proto` |
| 输出产物 | `param_table/` 目录下的 Python 模块 |

### 设计约束
- 所有参数表通过 `.proto` 文件定义
- 参数表之间存在继承关系
- 必须支持热加载
- 搜索性能要求：精确搜索 < 1ms
```

### 2. seq_diagram.puml（时序图）
使用时序图描述模块间的交互流程，支持PlantUML格式。

**文件位置**: `{模块目录}/seq_diagram.puml`

**示例内容**:
```plantuml
@startuml
actor User
participant "UI Layer" as UI
participant "ParamTable Manager" as PTM
participant "Proto Compiler" as PC
participant "Cache Manager" as CM

User -> UI: 打开参数表管理界面
UI -> PTM: 加载参数表列表
PTM -> PC: 编译proto文件
PC -> PTM: 返回编译结果
PTM -> CM: 缓存编译结果
PTM -> UI: 返回参数表数据
UI -> User: 显示参数表界面
@enduml
```

### 3. device_params.proto（Proto文件）
使用Protocol Buffers定义数据模型、接口和消息格式。

**文件位置**: `{模块目录}/device_params.proto`

**示例内容**:
```protobuf
syntax = "proto3";

package param_table;

// 参数表基类
message BaseParamTable {
  string table_name = 1;
  string version = 2;
  repeated ParamField fields = 3;
}

// 参数字段定义
message ParamField {
  string field_name = 1;
  DataType data_type = 2;
  string description = 3;
  bool is_required = 4;
}

// 设备特定参数表
message DeviceSpecificTable {
  BaseParamTable base = 1;
  string device_type = 2;
  repeated DeviceConstraint constraints = 3;
}
```

### 4. domain-knowledge.md（领域知识）
描述业务规则、领域约束和专业知识。

**文件位置**: `{模块目录}/domain-knowledge.md`

**示例内容**:
```markdown
# 领域知识：参数表管理

## 业务规则
1. 参数表按设备类型分类，每种设备有专用的参数表
2. 参数字段有严格的取值范围约束
3. 参数变更需要版本控制和审核流程

## 领域约束
- 参数表最大嵌套深度：6级
- 字段命名遵循驼峰命名法
- 所有参数必须有默认值

## 专业知识
- 参数表热加载机制
- 搜索优化策略
- 缓存失效策略
```

### 5. guidelines-core.md（规范指南）
定义编码规范、设计原则和最佳实践。

**文件位置**: `{模块目录}/guidelines-core.md`

**示例内容**:
```markdown
# 核心规范指南

## 编码规范
- Python代码遵循PEP 8
- 使用类型注解
- 文档字符串遵循Google风格

## 设计原则
- 单一职责原则
- 开闭原则
- 依赖倒置原则

## 最佳实践
- 错误处理使用异常而非返回值
- 日志记录使用结构化日志
- 配置外部化
```

### 6. intermediate-contracts.yaml（格式约定）
定义中间产物格式、接口约定和质量标准。

**文件位置**: `{模块目录}/intermediate-contracts.yaml`

**示例内容**:
```yaml
format_conventions:
  input_files:
    design_doc: "必须包含元信息、功能规格、非功能需求"
    seq_diagram: "必须使用PlantUML格式"
    proto_file: "必须使用proto3语法"
  
  output_format:
    sdd_document: "必须包含8个标准章节"
    quality_score: "必须≥70分"
    
  quality_gates:
    completeness: 0.3
    consistency: 0.3
    readability: 0.2
    technical_accuracy: 0.15
    standardization: 0.05
```

### 7. strategy.yaml（策略配置）
配置SDD生成策略、参数和输出选项。

**文件位置**: `{模块目录}/strategy.yaml`

**示例内容**:
```yaml
# SDD生成策略配置
strategy:
  # 输出模式
  output_mode: "split"  # 可选: "split"（渐进式披露）或 "legacy"（传统模式）
  
  # 质量门禁
  quality_gate:
    enabled: true
    threshold: 70  # 质量分数阈值
    
  # 内容路由规则
  content_routing:
    summary_layer: ["项目概述", "架构总览", "主要功能"]
    module_layer: ["详细设计", "接口定义", "数据模型", "测试策略"]
    spec_layer: ["完整功能规格", "实现细节", "错误处理", "性能优化"]
    
  # 生成参数
  generation_params:
    max_summary_length: 80
    max_module_length: 350
    min_spec_length: 500
    max_spec_length: 1200
```

## 单模块生成

### 通过OpenCode代理生成
使用sdd-analyzer代理生成SDD文档：

```typescript
// 生成完整SDD（传统模式）
task(
  category="unspecified-high",
  load_skills=["sdd-skills"],
  prompt="生成param_table_manager模块的SDD文档",
  description="使用传统模式生成完整SDD"
)

// 生成分层SDD（渐进式披露模式）
task(
  category="unspecified-high", 
  load_skills=["sdd-skills"],
  prompt="使用渐进式披露模式生成param_table_manager模块的三层SDD文档",
  description="生成L1/L2/L3分层文档"
)
```

### 通过Python API生成
使用sdd_loader.py提供的API生成SDD：

```python
from sdd_loader import generate_sdd, load_sdd_layer

# 生成完整SDD
generate_sdd(
    module_name="param_table_manager",
    input_dir="./input_files",
    output_dir="./output",
    strategy_path="./strategy.yaml"
)

# 生成指定层级的SDD
generate_sdd_layer(
    module_name="param_table_manager",
    layer="summary",  # 可选: "summary", "module", "spec"
    input_dir="./input_files",
    output_dir="./output"
)
```

### 输出文件
生成完成后，将在输出目录创建以下文件：
```
output/
├── param_table_manager-summary.md    # L1执行摘要
├── param_table_manager-module.md     # L2模块设计
└── param_table_manager-spec.md       # L3完整规格
```

## 批量生成

### 批量配置
使用batch_config.yaml配置批量生成任务：

```yaml
# 批量生成配置文件
batch_config:
  # 全局设置
  global_settings:
    output_mode: "split"
    parallelism: 4
    quality_threshold: 70
    output_base_dir: "./sdd_output"
  
  # 模块配置
  modules:
    param_table_manager:
      input_dir: "./modules/param_table_manager"
      priority: "high"
      dependencies: ["proto_compiler"]
    
    device_manager:
      input_dir: "./modules/device_manager" 
      priority: "medium"
      dependencies: ["param_table_manager"]
    
    data_processor:
      input_dir: "./modules/data_processor"
      priority: "low"
      dependencies: ["device_manager"]
  
  # 依赖关系
  dependencies:
    - from: "device_manager"
      to: "param_table_manager"
      type: "required"
    
    - from: "data_processor"
      to: "device_manager"
      type: "required"
  
  # 质量检查
  quality_checks:
    enabled: true
    auto_retry: true
    max_retries: 3
    skip_on_failure: false
```

### 运行批量处理器
```bash
# 运行批量生成
python batch_processor.py batch_config.yaml

# 带参数运行
python batch_processor.py batch_config.yaml \
  --parallelism 8 \
  --output-dir ./sdd_output \
  --log-level debug
```

### 批量处理输出
批量处理器将生成：
- **SDD文档**：每个模块的三层文档
- **进度报告**：实时进度和状态
- **质量报告**：每个模块的质量评分
- **错误日志**：生成过程中的错误和警告
- **汇总报告**：批量生成的统计信息

## 渐进式披露使用

### 按需加载文档
使用sdd_loader.py按需加载不同层级的文档：

```python
from sdd_loader import load_sdd_layer

# 加载执行摘要（快速了解）
summary = load_sdd_layer("param_table_manager", "summary")
print(f"执行摘要: {len(summary)}行")
print(summary[:500])  # 显示前500字符

# 加载模块设计（架构评审）
module = load_sdd_layer("param_table_manager", "module")
print(f"模块设计: {len(module)}行")

# 加载完整规格（代码生成）
spec = load_sdd_layer("param_table_manager", "spec")
print(f"完整规格: {len(spec)}行")

# 检查文档层级信息
info = get_sdd_layer_info("param_table_manager")
print(f"文档层级: {info['layers']}")
print(f"质量分数: {info['quality_score']}")
```

### 渐进式披露场景

#### 场景1：快速了解系统（产品经理）
```python
# 只需要高层概述
summary = load_sdd_layer("param_table_manager", "summary")
display_summary_to_pm(summary)
```

#### 场景2：架构评审（技术负责人）
```python
# 需要详细设计但不需要实现细节
module = load_sdd_layer("param_table_manager", "module")
review_architecture(module)
```

#### 场景3：代码生成（开发工程师）
```python
# 需要所有实现细节
spec = load_sdd_layer("param_table_manager", "spec")
generate_code_from_spec(spec)
```

#### 场景4：质量检查（QA工程师）
```python
# 检查文档质量
quality_report = check_sdd_quality("param_table_manager")
if quality_report["score"] >= 70:
    print("文档质量合格")
else:
    print(f"文档质量不足: {quality_report['score']}")
    print(f"问题: {quality_report['issues']}")
```

## 质量保证

### 质量评分系统
SDD文档的质量通过5个维度进行评分：

1. **完整性**（30%）：是否包含所有必需章节和信息
2. **一致性**（30%）：不同部分之间是否一致，是否符合输入文件
3. **可读性**（20%）：文档结构是否清晰，语言是否准确
4. **技术准确性**（15%）：技术描述是否准确，设计是否合理
5. **规范性**（5%）：是否符合文档规范和格式要求

### 质量检查
```python
from sdd_loader import check_sdd_quality, validate_sdd

# 检查单个文档质量
quality_report = check_sdd_quality("param_table_manager")
print(f"质量分数: {quality_report['score']}/100")
print(f"维度分数: {quality_report['dimension_scores']}")

# 验证SDD文档
validation_result = validate_sdd("param_table_manager")
if validation_result["valid"]:
    print("SDD文档验证通过")
else:
    print(f"验证失败: {validation_result['errors']}")
```

### 一致性校验
基于SSOT（Single Source of Truth）原则，检查SDD文档是否与输入文件一致：

```python
from sdd_loader import check_consistency

# 检查SDD与输入文件的一致性
consistency_report = check_consistency(
    module_name="param_table_manager",
    sdd_path="./output/param_table_manager-spec.md",
    input_dir="./input_files"
)

if consistency_report["consistent"]:
    print("文档与输入文件一致")
else:
    print(f"不一致项: {consistency_report['inconsistencies']}")
```

### 检查清单
框架提供12项一致性自检项目：
1. 元信息是否完整
2. 功能规格是否覆盖所有需求
3. 接口定义是否与Proto文件一致
4. 数据模型是否准确
5. 时序图是否与设计一致
6. 非功能需求是否明确
7. 测试策略是否完备
8. 错误处理是否全面
9. 性能要求是否量化
10. 安全考虑是否充分
11. 部署说明是否清晰
12. 维护指南是否实用

## 最佳实践

### SDD生成流程
1. **准备阶段**：收集和整理7个输入文件
2. **验证阶段**：验证输入文件的完整性和一致性
3. **生成阶段**：使用sdd-analyzer生成SDD文档
4. **质量检查**：检查生成文档的质量和一致性
5. **评审阶段**：技术评审和反馈
6. **优化阶段**：根据反馈优化文档
7. **发布阶段**：发布最终SDD文档

### 输入文件管理建议
1. **版本控制**：所有输入文件纳入版本控制
2. **模板使用**：使用提供的模板创建输入文件
3. **定期更新**：随着设计变更及时更新输入文件
4. **一致性检查**：定期检查输入文件之间的一致性
5. **文档化**：为输入文件添加注释和说明

### 批量生成优化建议
1. **依赖分析**：正确配置模块间的依赖关系
2. **优先级设置**：为关键模块设置高优先级
3. **并行度调整**：根据系统资源调整并行度
4. **错误处理**：配置适当的错误重试和跳过策略
5. **监控和报告**：启用进度监控和质量报告

### 渐进式披露使用建议
1. **按需加载**：根据使用场景加载不同层级的文档
2. **缓存策略**：对频繁访问的文档实施缓存
3. **预加载**：对预计需要使用的文档进行预加载
4. **版本管理**：管理不同版本的文档
5. **访问控制**：根据需要控制对不同层级文档的访问

## 故障排除

### 常见问题

#### 问题1：SDD生成失败
**症状**: sdd-analyzer返回错误或生成空文档
**可能原因**:
- 输入文件缺失或不完整
- 策略配置错误
- OpenCode配置问题
**解决方案**:
1. 检查7个输入文件是否齐全
2. 验证strategy.yaml配置
3. 检查OpenCode代理配置

#### 问题2：质量分数过低
**症状**: 生成的SDD质量分数低于阈值
**可能原因**:
- 输入文件质量不高
- 内容路由配置不合理
- 生成参数需要调整
**解决方案**:
1. 优化输入文件，提供更详细准确的信息
2. 调整strategy.yaml中的内容路由规则
3. 调整生成参数（如文档长度限制）

#### 问题3：批量处理卡住
**症状**: 批量处理器卡在某个模块
**可能原因**:
- 依赖循环
- 资源不足
- 模块生成超时
**解决方案**:
1. 检查依赖关系是否有循环
2. 增加系统资源或减少并行度
3. 设置超时和重试机制

#### 问题4：文档不一致
**症状**: SDD文档与输入文件不一致
**可能原因**:
- 输入文件更新后未重新生成
- 生成过程中出现错误
- 版本不匹配
**解决方案**:
1. 重新生成SDD文档
2. 运行一致性检查
3. 确保使用最新版本的输入文件

## 高级功能

### 自定义模板
您可以自定义SDD文档模板：

```yaml
# 自定义模板配置
template_config:
  summary_template: "./templates/custom_summary.md"
  module_template: "./templates/custom_module.md"
  spec_template: "./templates/custom_spec.md"
  
  # 模板变量
  variables:
    company_name: "Your Company"
    department: "R&D"
    contact_email: "sdd-support@company.com"
```

### 插件扩展
框架支持通过插件扩展功能：

```python
# 自定义质量检查插件
from sdd_loader import register_quality_plugin

def custom_quality_check(sdd_content, input_files):
    # 实现自定义质量检查逻辑
    score = calculate_custom_score(sdd_content)
    return {"custom_score": score, "recommendations": [...]}

register_quality_plugin("custom_check", custom_quality_check)
```

### 集成到CI/CD
将SDD生成集成到CI/CD流水线：

```yaml
# GitHub Actions示例
name: Generate SDD
on:
  push:
    branches: [main]
    paths: ['modules/**']

jobs:
  generate-sdd:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Generate SDD
        run: python batch_processor.py ci_batch_config.yaml
      - name: Upload artifacts
        uses: actions/upload-artifact@v3
        with:
          name: sdd-documents
          path: sdd_output/
```

## 下一步
- 查阅[开发者指南](DEVELOPER_GUIDE.md)了解如何扩展和定制框架
- 查看[安装指南](INSTALLATION_GUIDE.md)了解安装和配置细节
- 参考示例文件了解输入文件的最佳实践
- 加入社区获取支持和分享经验