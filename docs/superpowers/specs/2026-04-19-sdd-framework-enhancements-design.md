# SDD框架增强功能设计文档

**项目**: SDD框架 - Proto筛选与Domain-knowledge自动生成  
**日期**: 2026年4月19日  
**状态**: 设计阶段 - 待审查  
**作者**: Sisyphus (AI Agent)

## 1. 概述

### 1.1 项目背景
SDD（规范驱动开发）框架现有以下痛点需要解决：
1. **Proto文件全量处理问题**：proto文件包含全量接口和message定义，但单个软件项开发只使用design_doc中提到的部分
2. **Domain-knowledge静态模板问题**：当前使用静态`examples/domain-knowledge.md`模板，不能反映实际项目上下文

### 1.2 目标
1. 实现基于design_doc引用的proto智能筛选机制
2. 实现基于项目上下文自动生成domain-knowledge.md的功能
3. 保持向后兼容性，最小化对现有代码的改动
4. 集成到现有SDD流程中

## 2. 核心功能设计

### 2.1 Proto筛选机制

#### 2.1.1 架构设计
```yaml
原始流程:
  Proto文件 → proto_parser.py → proto_output.yaml → interface-gen → interface_output.yaml

增强流程:
  Proto文件 + Design_doc → proto_parser.py → proto_output.yaml (含referenced标记) → interface-gen → interface_output.yaml (只处理referenced)
```

#### 2.1.2 引用检测机制
**输入**：
- 一个或多个.proto文件
- design_doc.md（软件设计文档）

**检测方法**：
1. **消息名匹配**：在design_doc中查找提到的proto消息名称
2. **继承关系匹配**：解析design_doc中的继承关系描述（如"BaseDeviceParams (1) ──继承──→ MotorController"）
3. **字段类型引用**：查找design_doc中提到的proto字段类型
4. **Proto文件引用**：design_doc可能直接引用proto文件名

**输出标记**：
在proto_output.yaml中每个元素添加`referenced: true/false`标记：
```yaml
entities:
  - name: "BaseDeviceParams"
    referenced: true  # design_doc中提到
    fields: [...]
  - name: "UnusedMessage"
    referenced: false # design_doc中未提到
    fields: [...]
```

#### 2.1.3 向后兼容
- 当未提供design_doc时，所有元素默认`referenced: true`
- interface-gen保持现有行为：处理所有元素

#### 2.1.4 接口变化
```python
# proto_parser.py 新接口
def parse_proto_with_reference(
    proto_path: str | List[str],
    design_doc_path: Optional[str] = None  # 新增可选参数
) -> ProtoOutput:
    # 解析proto文件
    # 如果有design_doc_path，检测引用并标记
    # 否则标记所有元素为referenced: true
```

### 2.2 Domain-knowledge自动生成

#### 2.2.1 架构设计
```yaml
输入源:
  - AGENT.md (如果存在)
  - 项目文件结构
  - 依赖配置文件 (requirements.txt, package.json, pom.xml等)
  - 现有代码分析
  - 部署配置文件 (Dockerfile, docker-compose.yml等)
  - 用户配置 (domain-knowledge-config.yaml)

处理流程:
  项目上下文扫描 → 智能提取器 → 内容生成器 → domain-knowledge.md

输出:
  完全基于项目上下文的domain-knowledge.md
```

#### 2.2.2 内容提取源

| 章节 | 提取源 | 方法 |
|------|--------|------|
| **1. 技术栈约束** | AGENT.md, requirements.txt, package.json | 解析依赖文件，提取Python版本、库版本约束 |
| **2. 架构模式** | 现有代码分析、项目结构 | 分析设计模式使用、模块划分 |
| **3. 隐含需求模板** | design_doc.md、seq_diagram.puml | 从设计文档和时序图提取 |
| **4. 非功能需求基线** | 部署配置文件、性能指标文档 | 从配置提取性能、安全、可靠性要求 |
| **8. 目录结构** | 实际文件系统 | 扫描并生成目录树 |
| **9. 常量定义** | 现有代码 | 提取常量定义、枚举值 |

#### 2.2.3 智能提取器组件
```python
class DomainKnowledgeExtractor:
    def __init__(self, project_root: Path):
        self.project_root = project_root
        
    def extract_tech_stack(self) -> TechStackConstraints:
        # 从AGENT.md、requirements.txt等提取
        pass
        
    def extract_architecture_patterns(self) -> ArchitecturePatterns:
        # 分析代码结构、设计模式使用
        pass
        
    def extract_directory_structure(self) -> DirectoryStructure:
        # 扫描文件系统生成目录树
        pass
        
    def extract_constants(self) -> ConstantDefinitions:
        # 从代码中提取常量定义
        pass
        
    def generate(self, config_path: Optional[Path] = None) -> str:
        # 生成完整的domain-knowledge.md
        pass
```

#### 2.2.4 用户配置接口
```yaml
# domain-knowledge-config.yaml
domain_knowledge:
  tech_stack:
    # 覆盖自动提取的技术栈
    python_version: "3.10+"
    required_libraries:
      - name: "protobuf"
        version: ">=4.25.0"
      - name: "pydantic"
        version: ">=2.5.0"
        
  architecture:
    patterns:
      - name: "Repository Pattern"
        description: "用于数据访问的抽象层"
      - name: "Strategy Pattern"
        description: "用于验证规则的可插拔实现"
        
  constants:
    manual_constants:
      - name: "MAX_RECURSION_DEPTH"
        value: 10
        description: "最大递归深度限制"
        
  non_functional:
    performance:
      - metric: "查询响应时间"
        target: "< 50ms"
        measurement: "90th percentile"
```

## 3. 集成方案

### 3.1 与现有SDD流程集成

#### 3.1.1 修改sdd-analyzer技能
在现有流程中添加两个新组件：
```
原始流程:
  design_doc + seq_diagram + proto → sdd-analyzer → SDD文档

增强流程:
  design_doc + seq_diagram + proto + 项目上下文 → sdd-analyzer → SDD文档
                  ↓                               ↓
           proto筛选模块                    domain-knowledge生成器
```

#### 3.1.2 执行步骤更新
```python
# 在sdd-analyzer的Step 1中：
1. 解析design_doc、seq_diagram、proto
2. 执行proto引用检测（如果proto_filter_enabled）
3. 自动生成domain-knowledge.md（如果domain_knowledge_auto_enabled）
4. 继续现有流程
```

### 3.2 配置选项
```yaml
# strategy.yaml 新增配置
features:
  proto_filter:
    enabled: true
    design_doc_path: "./design_doc.md"
    
  domain_knowledge_auto:
    enabled: true
    config_path: "./domain-knowledge-config.yaml"
    extract_sources:
      - agent_md: true
      - dependency_files: true
      - code_analysis: true
      - directory_structure: true
```

## 4. 实施计划

### 4.1 Phase 1: Proto筛选机制
1. **proto_parser.py扩展**：添加引用检测功能
2. **测试验证**：确保向后兼容性
3. **集成测试**：在完整SDD流程中测试

### 4.2 Phase 2: Domain-knowledge自动生成
1. **提取器开发**：实现各内容源的提取器
2. **生成器开发**：实现内容生成和模板填充
3. **配置系统**：实现用户配置接口
4. **集成测试**：在完整SDD流程中测试

### 4.3 Phase 3: 完整集成
1. **sdd-analyzer更新**：集成两个新功能
2. **文档更新**：更新用户指南和开发者指南
3. **性能测试**：确保不影响现有性能指标

## 5. 技术考量

### 5.1 兼容性保证
- **Proto筛选**：默认关闭，不影响现有流程
- **Domain-knowledge生成**：默认关闭，优先使用现有文件

### 5.2 性能影响
- **Proto筛选**：增加design_doc解析开销，但减少interface-gen处理量
- **Domain-knowledge生成**：项目扫描可能耗时，可缓存结果

### 5.3 可扩展性
- **模块化设计**：提取器、生成器可独立替换
- **插件架构**：支持添加新的内容提取源

## 6. 验收标准

### 6.1 Proto筛选机制
- [ ] 能正确识别design_doc中引用的proto元素
- [ ] 能正确标记proto_output.yaml中的referenced字段
- [ ] interface-gen只处理referenced: true的元素
- [ ] 未提供design_doc时，所有元素默认为referenced: true
- [ ] 现有SDD流程不受影响（向后兼容）

### 6.2 Domain-knowledge自动生成
- [ ] 能从AGENT.md提取技术栈约束
- [ ] 能从依赖文件提取技术栈信息
- [ ] 能分析项目结构生成目录树
- [ ] 能从代码提取常量定义
- [ ] 能生成符合模板格式的domain-knowledge.md
- [ ] 支持用户配置覆盖自动提取的内容
- [ ] 现有domain-knowledge.md文件优先使用（向后兼容）

## 7. 风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| Proto引用检测不准确 | 遗漏需要的proto元素 | 提供详细日志，支持手动配置覆盖 |
| 项目上下文扫描耗时 | 生成时间增加 | 实现缓存机制，增量更新 |
| 与现有流程冲突 | 破坏向后兼容性 | 功能默认关闭，逐步启用 |
| 用户配置复杂 | 使用门槛高 | 提供合理的默认值，示例配置 |

## 8. 后续扩展

### 8.1 短期扩展
1. **更智能的proto引用检测**：支持模糊匹配、类型推断
2. **更多内容提取源**：支持更多项目类型和配置格式

### 8.2 长期扩展
1. **机器学习增强**：基于历史数据优化提取准确性
2. **云服务集成**：支持从云配置服务提取信息
3. **团队协作特性**：支持domain-knowledge的版本管理和协作编辑

---

**审查状态**: 设计完成，等待用户审查  
**下一步**: 用户批准后，调用writing-plans技能创建详细实施计划