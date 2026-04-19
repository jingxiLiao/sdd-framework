# SDD渐进式披露框架 - 开发者指南

## 概述
本指南面向希望扩展、定制或贡献于SDD渐进式披露框架的开发者。通过本指南，您将了解框架的架构设计、扩展点和贡献流程。

## 架构概述

### 系统架构
SDD渐进式披露框架采用模块化设计，包含以下核心组件：

```
SDD渐进式披露框架
├── 核心引擎层 (Core Engine)
│   ├── SDD生成器 (SDD Generator)
│   ├── 渐进式披露管理器 (Progressive Disclosure Manager)
│   └── 质量评估器 (Quality Assessor)
├── 接口适配层 (Interface Adapter)
│   ├── OpenCode代理适配器 (OpenCode Agent Adapter)
│   ├── 批量处理适配器 (Batch Processing Adapter)
│   └── API接口层 (API Interface Layer)
├── 数据管理层 (Data Management)
│   ├── 输入文件解析器 (Input File Parser)
│   ├── 模板管理器 (Template Manager)
│   └── 缓存管理器 (Cache Manager)
├── 扩展点层 (Extension Points)
│   ├── 技能插件系统 (Skill Plugin System)
│   ├── 模板引擎 (Template Engine)
│   └── 质量检查插件 (Quality Check Plugins)
└── 工具与实用程序 (Tools & Utilities)
    ├── 命令行工具 (CLI Tools)
    ├── 测试框架 (Test Framework)
    └── 部署脚本 (Deployment Scripts)
```

### 组件交互
```mermaid
graph TB
    A[输入文件] --> B[SDD生成器]
    C[OpenCode代理] --> B
    B --> D[渐进式披露管理器]
    D --> E[质量评估器]
    E --> F[输出文档]
    B --> G[批量处理器]
    H[配置管理] --> B
    I[模板系统] --> B
    J[插件系统] --> B
    
    style A fill:#e1f5fe
    style F fill:#e8f5e8
```

### 数据流
1. **输入阶段**: 7个输入文件被解析和验证
2. **生成阶段**: sdd-analyzer代理生成原始SDD内容
3. **分层阶段**: 渐进式披露管理器将内容分配到三个层级
4. **质量评估阶段**: 质量评估器检查文档质量
5. **输出阶段**: 生成最终的三层文档

## 扩展技能

### 技能系统概述
框架支持通过技能插件扩展SDD生成能力。每个技能对应SDD文档的一个特定部分或功能。

### 现有技能
框架包含4个核心技能：
1. **acceptance** - 验收标准生成器
2. **datamodel** - 数据模型生成器  
3. **interface-gen** - 接口代码生成器
4. **spec-extract** - 功能规格提取器

### 创建新技能

#### 技能结构
```yaml
# 技能目录结构
skill-name/
├── SKILL.md                    # 技能定义文件（必需）
├── config.yaml                 # 技能配置（可选）
├── templates/                  # 模板目录（可选）
│   └── custom_template.md
├── scripts/                    # 脚本目录（可选）
│   └── preprocess.py
└── tests/                      # 测试目录（可选）
    └── test_skill.py
```

#### SKILL.md 文件格式
```markdown
# 技能名称

## 描述
简要描述技能的功能和用途。

## 输入
- 输入文件类型和格式
- 必需字段和可选字段
- 数据约束和验证规则

## 输出
- 输出格式和结构
- 包含的内容和信息
- 质量标准和验收条件

## 配置参数
```yaml
skill_config:
  param1: default_value
  param2:
    - option1
    - option2
```

## 使用示例
```python
# 代码示例
from skill_module import skill_function
result = skill_function(input_data)
```

## 依赖项
- 外部库依赖
- 其他技能依赖
- 系统要求
```

#### 示例：创建自定义技能
1. **创建技能目录**
```bash
mkdir -p .config/opencode/skill/custom-skill
```

2. **编写SKILL.md**
```markdown
# 自定义技能示例

## 描述
为SDD文档添加自定义分析功能。

## 输入
- design_doc.md: 规范说明文档
- 其他相关输入文件

## 输出
- 分析报告
- 改进建议
- 质量指标

## 配置参数
```yaml
custom_skill:
  analysis_depth: "detailed"
  output_format: "markdown"
```

## 使用示例
```python
from custom_skill import analyze_design
report = analyze_design(design_doc_path)
```

## 依赖项
- Python 3.10+
- pandas (用于数据分析)
```

3. **实现技能逻辑**（可选）
```python
# custom_skill.py
import pandas as pd
from pathlib import Path

def analyze_design(design_doc_path: str) -> dict:
    """分析规范说明文档并生成报告"""
    with open(design_doc_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 分析逻辑
    analysis = {
        "word_count": len(content.split()),
        "section_count": content.count('## '),
        "has_diagrams": "```" in content,
        "completeness_score": calculate_completeness(content)
    }
    
    return analysis
```

4. **注册技能**
在OpenCode配置中添加技能引用：
```json
{
  "agents": {
    "sdd-analyzer": {
      "model": "opencode/minimax-m2.5-free",
      "skills": ["acceptance", "datamodel", "interface-gen", "spec-extract", "custom-skill"]
    }
  }
}
```

### 技能集成点
技能可以通过以下方式集成到SDD生成流程：
1. **预处理阶段**: 在SDD生成前处理输入文件
2. **内容生成阶段**: 生成SDD的特定部分
3. **后处理阶段**: 对生成的SDD进行进一步处理
4. **质量检查阶段**: 提供自定义质量检查

## 自定义模板

### 模板系统概述
框架使用模板系统控制SDD文档的格式和结构。模板支持变量替换、条件语句和循环。

### 模板位置
```
templates/
├── default_strategy.yaml      # 默认策略模板
├── security_strategy.yaml     # 安全策略模板
├── sdd_summary_template.md    # L1摘要模板
├── sdd_module_template.md     # L2模块设计模板
└── sdd_spec_template.md       # L3完整规格模板
```

### 模板语法
模板使用Jinja2-like语法：

#### 变量替换
```markdown
# {{ module_name }} - 规范驱动开发文档

**版本**: {{ version }}
**生成日期**: {{ generation_date }}
**质量分数**: {{ quality_score }}/100
```

#### 条件语句
```markdown
{% if has_security_requirements %}
## 安全考虑
{{ security_content }}
{% endif %}
```

#### 循环语句
```markdown
## 功能规格
{% for function in functions %}
### {{ function.name }}
- **描述**: {{ function.description }}
- **输入**: {{ function.input }}
- **输出**: {{ function.output }}
{% endfor %}
```

#### 过滤器
```markdown
{{ description | truncate(100) }}
{{ timestamp | format_date("%Y-%m-%d") }}
```

### 创建自定义模板
1. **复制默认模板**
```bash
cp templates/sdd_summary_template.md templates/custom_summary_template.md
```

2. **修改模板内容**
```markdown
# {{ module_name }} - 自定义摘要模板

## 项目概述
{{ project_overview }}

## 核心功能
{% for feature in core_features %}
- {{ feature }}
{% endfor %}

## 技术栈
- **编程语言**: {{ tech_stack.language }}
- **框架**: {{ tech_stack.framework }}
- **数据库**: {{ tech_stack.database }}
```

3. **配置使用自定义模板**
```yaml
# strategy.yaml
template_config:
  summary_template: "templates/custom_summary_template.md"
  module_template: "templates/sdd_module_template.md"
  spec_template: "templates/sdd_spec_template.md"
  
  template_variables:
    company_name: "Your Company"
    department: "Engineering"
    contact_info: "sdd-team@company.com"
```

### 模板变量参考
| 变量名 | 类型 | 描述 | 示例 |
|--------|------|------|------|
| module_name | string | 模块名称 | "param_table_manager" |
| project_overview | string | 项目概述 | "参数表管理模块..." |
| core_features | list | 核心功能列表 | ["Proto编译", "参数表加载"] |
| tech_stack | dict | 技术栈信息 | {"language": "Python", "framework": "FastAPI"} |
| quality_score | number | 质量分数 | 85 |
| generation_date | string | 生成日期 | "2026-04-19" |
| input_files | list | 输入文件列表 | ["design_doc.md", "seq_diagram.puml"] |
| dependencies | list | 依赖模块列表 | ["protobuf", "sqlite3"] |

## API参考

### sdd_loader.py API

#### load_sdd_layer
```python
def load_sdd_layer(
    module_name: str, 
    layer: Literal["summary", "module", "spec", "full"] = "full",
    base_path: str = "."
) -> str
```
加载指定层级的SDD文档。

**参数**:
- `module_name`: 模块名称
- `layer`: 文档层级（"summary", "module", "spec", "full"）
- `base_path`: 基础路径

**返回**: 文档内容字符串

**异常**:
- `FileNotFoundError`: 文档不存在时抛出

**示例**:
```python
from sdd_loader import load_sdd_layer

# 加载执行摘要
summary = load_sdd_layer("param_table_manager", "summary")

# 加载完整文档
full_doc = load_sdd_layer("param_table_manager", "full")
```

#### list_available_layers
```python
def list_available_layers(module_name: str, base_path: str = ".") -> dict
```
列出可用的SDD文档层级。

**返回**:
```python
{
    "available": ["summary", "module", "spec"],
    "missing": ["full"],
    "quality_scores": {
        "summary": 85,
        "module": 78,
        "spec": 92
    }
}
```

#### check_sdd_quality
```python
def check_sdd_quality(
    module_name: str,
    base_path: str = ".",
    detailed: bool = False
) -> dict
```
检查SDD文档质量。

**返回**:
```python
{
    "score": 85,
    "passed": True,
    "dimension_scores": {
        "completeness": 90,
        "consistency": 85,
        "readability": 80,
        "technical_accuracy": 75,
        "standardization": 95
    },
    "issues": ["缺少性能测试部分", "接口定义不完整"]
}
```

#### generate_sdd
```python
def generate_sdd(
    module_name: str,
    input_dir: str,
    output_dir: str,
    strategy_path: str = None,
    force_regenerate: bool = False
) -> dict
```
生成SDD文档。

**返回**:
```python
{
    "success": True,
    "output_files": {
        "summary": "path/to/summary.md",
        "module": "path/to/module.md",
        "spec": "path/to/spec.md"
    },
    "quality_score": 85,
    "generation_time": 120.5  # 秒
}
```

### batch_processor.py API

#### BatchProcessor 类
```python
class BatchProcessor:
    def __init__(self, config_path: str):
        """初始化批量处理器"""
        
    def run(self) -> BatchResult:
        """运行批量处理"""
        
    def get_progress(self) -> ProgressInfo:
        """获取处理进度"""
        
    def pause(self) -> bool:
        """暂停处理"""
        
    def resume(self) -> bool:
        """恢复处理"""
        
    def cancel(self) -> bool:
        """取消处理"""
```

#### 使用示例
```python
from batch_processor import BatchProcessor

# 初始化处理器
processor = BatchProcessor("batch_config.yaml")

# 运行批量处理
result = processor.run()

# 检查结果
if result.success:
    print(f"处理完成: {result.processed_count}/{result.total_count}")
    print(f"失败: {result.failed_count}")
    print(f"质量报告: {result.quality_report}")
else:
    print(f"处理失败: {result.error_message}")
```

### analyze_sdd_structure.py API

#### analyze_sdd_structure
```python
def analyze_sdd_structure(sdd_path: str) -> dict:
    """分析SDD文档结构"""
```

#### compare_sdd_versions
```python
def compare_sdd_versions(version1_path: str, version2_path: str) -> dict:
    """比较两个版本的SDD文档"""
```

#### extract_sdd_metrics
```python
def extract_sdd_metrics(sdd_dir: str) -> dict:
    """从SDD目录提取指标"""
```

## 测试框架

### 测试结构
```
tests/
├── test_progressive_disclosure.py  # 渐进式披露功能测试
├── test_sdd_loader.py              # sdd_loader API测试
├── test_batch_processor.py         # 批量处理器测试
├── test_quality_assessment.py      # 质量评估测试
├── conftest.py                     # pytest配置
└── fixtures/                       # 测试夹具
    ├── sample_design_doc.md
    └── sample_strategy.yaml
```

### 运行测试
```bash
# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试文件
python -m pytest tests/test_sdd_loader.py -v

# 运行带覆盖率的测试
python -m pytest tests/ --cov=sdd_loader --cov-report=html

# 运行性能测试
python -m pytest tests/ -m "performance"
```

### 编写新测试
```python
import pytest
from sdd_loader import load_sdd_layer

class TestSDDLoader:
    """sdd_loader模块测试"""
    
    @pytest.fixture
    def sample_module(self, tmp_path):
        """创建测试用的SDD文档"""
        module_dir = tmp_path / "test_module"
        module_dir.mkdir()
        
        # 创建测试文档
        summary_file = module_dir / "test_module-summary.md"
        summary_file.write_text("# Test Summary\nThis is a test.")
        
        return str(tmp_path)
    
    def test_load_summary(self, sample_module):
        """测试加载执行摘要"""
        content = load_sdd_layer("test_module", "summary", sample_module)
        assert "Test Summary" in content
        assert len(content) > 0
    
    def test_missing_document(self, sample_module):
        """测试文档不存在的情况"""
        with pytest.raises(FileNotFoundError):
            load_sdd_layer("non_existent", "summary", sample_module)
    
    @pytest.mark.performance
    def test_load_performance(self, sample_module):
        """测试加载性能"""
        import time
        start = time.time()
        for _ in range(100):
            load_sdd_layer("test_module", "summary", sample_module)
        end = time.time()
        assert (end - start) < 1.0  # 100次加载应在1秒内完成
```

### 测试夹具
使用pytest fixture提供测试数据：

```python
# conftest.py
import pytest
import yaml
from pathlib import Path

@pytest.fixture
def sample_strategy_yaml():
    """提供示例策略配置"""
    return """
strategy:
  output_mode: "split"
  quality_gate:
    enabled: true
    threshold: 70
  content_routing:
    summary_layer: ["概述", "架构"]
    module_layer: ["设计", "接口"]
    spec_layer: ["实现", "测试"]
"""

@pytest.fixture
def sample_design_doc(tmp_path):
    """创建示例规范说明文档"""
    doc_path = tmp_path / "design_doc.md"
    doc_content = """
# 测试规范说明文档

## 元信息
| 字段 | 值 |
|------|-----|
| 模块名 | test_module |
| 负责人 | Test User |

## 功能规格
### F1: 测试功能
- 描述: 测试功能描述
- 输入: 测试输入
- 输出: 测试输出
"""
    doc_path.write_text(doc_content)
    return str(doc_path)
```

## 性能优化

### 缓存策略
框架实现多级缓存提高性能：

```python
# 缓存配置示例
cache_config = {
    "memory_cache": {
        "max_size": 100,  # 最大缓存条目数
        "ttl": 300        # 生存时间（秒）
    },
    "disk_cache": {
        "enabled": True,
        "cache_dir": "./.sdd_cache",
        "max_size_mb": 1024  # 最大缓存大小（MB）
    },
    "prefetch": {
        "enabled": True,
        "strategy": "lru"  # 最近最少使用
    }
}
```

### 并行处理
批量处理器支持并行处理：

```python
# 并行处理配置
parallel_config = {
    "max_workers": 4,           # 最大工作线程数
    "chunk_size": 10,           # 每个工作线程处理的任务数
    "timeout_per_task": 300,    # 每个任务超时时间（秒）
    "retry_on_failure": True,   # 失败重试
    "max_retries": 3            # 最大重试次数
}
```

### 内存管理
```python
# 内存管理配置
memory_config = {
    "max_memory_mb": 4096,      # 最大内存使用（MB）
    "monitor_interval": 5,      # 监控间隔（秒）
    "cleanup_threshold": 0.8,   # 清理阈值（内存使用率）
    "gc_strategy": "aggressive" # GC策略
}
```

## 错误处理和日志

### 错误类型
框架定义以下错误类型：

```python
class SDDError(Exception):
    """SDD框架基类错误"""
    
class InputValidationError(SDDError):
    """输入验证错误"""
    
class GenerationError(SDDError):
    """文档生成错误"""
    
class QualityCheckError(SDDError):
    """质量检查错误"""
    
class CacheError(SDDError):
    """缓存错误"""
```

### 日志配置
```python
# 日志配置示例
import logging

logging_config = {
    "version": 1,
    "formatters": {
        "detailed": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        },
        "simple": {
            "format": "%(levelname)s: %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "simple",
            "level": "INFO"
        },
        "file": {
            "class": "logging.FileHandler",
            "filename": "sdd_framework.log",
            "formatter": "detailed",
            "level": "DEBUG"
        }
    },
    "loggers": {
        "sdd_loader": {
            "level": "DEBUG",
            "handlers": ["console", "file"]
        },
        "batch_processor": {
            "level": "INFO",
            "handlers": ["file"]
        }
    }
}
```

## 部署和发布

### 打包流程
1. **版本管理**
```bash
# 更新版本号
echo "v1.0.1" > VERSION

# 生成变更日志
git log --oneline v1.0.0..HEAD > CHANGELOG.md
```

2. **构建安装包**
```bash
# 清理构建目录
rm -rf build/ dist/

# 构建包
python setup.py sdist bdist_wheel

# 创建压缩包
tar -czf sdd-framework-v1.0.1.tar.gz \
  --exclude="*.pyc" \
  --exclude="__pycache__" \
  --exclude=".git" \
  sdd-framework/
```

3. **验证包完整性**
```bash
# 检查包内容
tar -tzf sdd-framework-v1.0.1.tar.gz | head -20

# 验证安装
python -m pip install sdd-framework-v1.0.1.tar.gz --no-deps
python -c "import sdd_loader; print('导入成功')"
```

### 发布检查清单
- [ ] 所有测试通过
- [ ] 文档已更新
- [ ] 版本号已更新
- [ ] 变更日志已编写
- [ ] 依赖项已检查
- [ ] 安装包已验证
- [ ] 发布说明已准备

### 持续集成
```yaml
# GitHub Actions配置示例
name: CI/CD Pipeline

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt -r requirements-dev.txt
      - name: Run tests
        run: python -m pytest tests/ --cov=src --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./coverage.xml
  
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build package
        run: |
          python setup.py sdist bdist_wheel
          tar -czf sdd-framework-${{ github.sha }}.tar.gz dist/
      - name: Upload artifact
        uses: actions/upload-artifact@v3
        with:
          name: sdd-package
          path: sdd-framework-${{ github.sha }}.tar.gz
```

## 贡献指南

### 开发流程
1. **Fork仓库**: 创建个人fork
2. **创建分支**: `git checkout -b feature/your-feature`
3. **编写代码**: 遵循编码规范
4. **编写测试**: 为新功能添加测试
5. **运行测试**: 确保所有测试通过
6. **提交更改**: `git commit -m "Add your feature"`
7. **推送分支**: `git push origin feature/your-feature`
8. **创建PR**: 提交Pull Request

### 编码规范
- **Python代码**: 遵循PEP 8
- **文档字符串**: 使用Google风格
- **类型注解**: 为所有函数添加类型注解
- **测试覆盖**: 新功能应有≥80%测试覆盖率
- **代码审查**: 所有更改需通过代码审查

### 提交信息规范
```
<类型>: <简短描述>

<详细描述>

<相关issue>
```

**类型**:
- `feat`: 新功能
- `fix`: 错误修复
- `docs`: 文档更新
- `style`: 代码格式
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建或工具更新

**示例**:
```
feat: 添加自定义模板支持

- 添加模板引擎基类
- 实现Jinja2模板支持
- 添加模板变量系统
- 更新相关文档

Closes #123
```

### 问题报告
报告问题时请包含：
1. **问题描述**: 清晰描述问题现象
2. **重现步骤**: 如何重现问题
3. **预期行为**: 期望的行为是什么
4. **实际行为**: 实际发生了什么
5. **环境信息**: Python版本、操作系统等
6. **相关日志**: 错误日志和堆栈跟踪

## 未来发展

### 短期路线图（3个月）
1. **性能优化**: 改进缓存和并行处理
2. **模板系统**: 增强模板功能和灵活性
3. **插件架构**: 完善插件系统API
4. **监控指标**: 添加性能监控和指标收集

### 中期路线图（6个月）
1. **多语言支持**: 支持Java、C++等其他语言
2. **AI增强**: 集成更智能的内容生成和优化
3. **云集成**: 支持云端部署和分布式处理
4. **可视化工具**: 添加架构可视化和交互式文档

### 长期愿景（1年）
1. **全自动流水线**: 从需求到代码的完整自动化
2. **智能重构**: 基于生成的SDD自动重构代码
3. **质量预测**: 预测生成代码的质量和性能
4. **生态系统**: 构建完整的代码生成生态系统

## 获取帮助
- **文档**: 参阅[用户指南](USER_GUIDE.md)和[安装指南](INSTALLATION_GUIDE.md)
- **问题**: 在GitHub Issues报告问题
- **讨论**: 加入社区讨论
- **贡献**: 查看CONTRIBUTING.md了解如何贡献

---

**开始开发**: 克隆仓库，安装开发依赖，运行测试套件，然后开始探索代码库。我们欢迎所有形式的贡献！