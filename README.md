# SDD渐进式披露框架

## 项目简介
SDD渐进式披露框架是一个基于OhMyOpenAgent的规范驱动开发（Specification-Driven Development）框架。它支持从规范说明文档和时序图生成标准化的开发规范（SDD），并提供了三层渐进式披露功能，满足不同场景下的规范需求。

### 核心特性
- **三层渐进式披露**: 支持L1执行摘要（~50行）、L2模块设计（~300行）、L3完整规格（600-1200行）三个层级的文档生成
- **批量处理能力**: 支持数百个软件项的并行生成，具备依赖感知调度和进度跟踪
- **质量保证机制**: 包含质量评分系统、一致性校验和可配置的质量门禁
- **向后兼容**: 确保现有SDD生成调用不受影响，支持`legacy`模式
- **按需加载**: 提供API按需加载不同层级的文档，优化下游模型使用体验

## 快速开始

### 系统要求
- Python 3.10+
- OhMyOpenAgent 1.0+
- 磁盘空间：至少100MB可用空间
- 内存：建议4GB以上

### 最简安装步骤
1. 下载安装包：`sdd-framework-v1.0.tar.gz`
2. 解压到项目目录：`tar -xzf sdd-framework-v1.0.tar.gz -C /path/to/project`
3. 运行自动安装脚本：`python install.py /path/to/project`
4. 验证安装：`python -c "from sdd_loader import load_sdd_layer; print('安装成功')"`

### 快速使用示例
```python
from sdd_loader import load_sdd_layer

# 加载执行摘要（快速了解系统）
summary = load_sdd_layer("module_name", "summary")

# 加载模块设计（架构评审）
module = load_sdd_layer("module_name", "module")

# 加载完整规格（代码生成）
spec = load_sdd_layer("module_name", "spec")
```

## 文件结构
安装后的目录结构如下：
```
sdd-framework-v1.0/
├── README.md                    # 本文件
├── INSTALLATION_GUIDE.md        # 详细安装指南
├── USER_GUIDE.md                # 用户使用指南
├── DEVELOPER_GUIDE.md           # 开发者扩展指南
├── install.py                   # 自动安装脚本
├── requirements.txt             # Python依赖
├── LICENSE                      # MIT许可证
├── examples/                    # 示例文件
│   ├── design_doc.md            # 规范说明文档示例
│   ├── seq_diagram.puml         # 时序图示例
│   ├── device_params.proto      # Proto文件示例
│   ├── domain-knowledge.md      # 领域知识示例
│   ├── guidelines-core.md       # 规范指南示例
│   ├── intermediate-contracts.yaml # 格式约定
│   └── strategy.yaml            # 策略配置示例
├── config/                      # OpenCode配置
│   ├── opencode/agents/sdd-analyzer.md
│   ├── opencode/skill/          # 4个技能目录
│   └── opencode/oh-my-openagent.json.sample
├── src/                         # 核心源代码
│   ├── sdd_loader.py            # 按需加载API
│   ├── batch_processor.py       # 批量处理器
│   └── analyze_sdd_structure.py # 分析工具
├── templates/                   # 文档模板
│   ├── default_strategy.yaml
│   ├── security_strategy.yaml
│   ├── sdd_summary_template.md
│   └── sdd_module_template.md
├── tests/                       # 测试套件
│   ├── test_progressive_disclosure.py
│   └── test_sdd_loader.py
└── tools/                       # 工具脚本
    ├── create_new_module.py     # 创建新模块模板
    └── validate_sdd.py          # SDD验证工具
```

## 核心功能

### 1. 渐进式披露
- **L1 - 执行摘要**: 高层概述，适合快速理解系统（50-80行）
- **L2 - 模块设计**: 详细设计，适合架构评审（250-350行）
- **L3 - 完整规格**: 所有详细信息，适合代码生成（500-1200行）

### 2. 批量处理
- **并行处理**: 支持4-8个模块同时处理
- **依赖管理**: 智能解析和执行依赖关系
- **容错处理**: 失败重试和跳过机制
- **进度跟踪**: 实时进度报告和日志记录

### 3. 质量保证
- **质量评分**: 5维度加权评分系统（完整性、一致性、可读性、技术准确性、规范性）
- **一致性校验**: 基于SSOT的权威源回溯验证
- **检查清单**: 12项一致性自检项目
- **质量门禁**: 可配置的质量阈值（默认≥70分通过）

## 性能指标
- **单模块生成时间**: < 5分钟（中等复杂度）
- **并行度**: 支持4-8个模块同时处理
- **内存使用**: < 1GB/模块
- **输出文件大小**: 
  - L1摘要: 2-5KB
  - L2模块设计: 10-20KB  
  - L3完整规格: 30-80KB

## 获取帮助
- **详细文档**: 参阅[INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)（安装指南）、[USER_GUIDE.md](USER_GUIDE.md)（使用指南）、[DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)（开发指南）
- **故障排除**: 查看安装指南中的常见问题解决部分
- **报告问题**: 如发现bug或需要新功能，请提交issue

## 许可证
本项目采用MIT许可证。详细信息请参阅[LICENSE](LICENSE)文件。

## 版本信息
- **当前版本**: v1.0
- **发布日期**: 2026年4月19日
- **兼容性**: 与OpenCode v1.0+兼容

---

**开始使用**: 请参阅[安装指南](INSTALLATION_GUIDE.md)获取详细安装说明，或查看[用户指南](USER_GUIDE.md)了解如何使用本框架进行规范驱动开发。