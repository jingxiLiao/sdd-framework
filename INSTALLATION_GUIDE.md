# SDD渐进式披露框架 - 安装指南

## 概述
本指南详细介绍了SDD渐进式披露框架的安装过程，包括自动安装和手动安装两种方式。无论您是初次使用还是升级现有安装，都可以按照本指南完成安装。

## 安装前准备

### 系统要求
- **操作系统**: Windows 10/11, Linux (Ubuntu 20.04+, CentOS 7+), macOS 10.15+
- **Python**: 3.10 或更高版本
- **OhMyOpenAgent**: 1.0 或更高版本
- **磁盘空间**: 至少100MB可用空间
- **内存**: 建议4GB以上
- **网络**: 安装过程中需要下载依赖包（可选离线安装）

### 环境检查
在开始安装前，请运行以下命令检查您的环境：

```bash
# 检查Python版本
python --version

# 检查pip是否安装
pip --version

# 检查OhMyOpenAgent是否安装
python -c "import opencode; print(opencode.__version__)" 2>/dev/null || echo "OpenCode未安装"

# 检查磁盘空间（Linux/Mac）
df -h . 2>/dev/null || echo "使用文件资源管理器检查磁盘空间"

# 检查磁盘空间（Windows）
wmic logicaldisk get size,freespace,caption 2>/dev/null || echo "使用文件资源管理器检查磁盘空间"
```

如果环境检查发现问题，请先解决问题再继续安装。

## 自动安装（推荐）

### 下载安装包
1. 获取安装包文件：`sdd-framework-v1.0.tar.gz`
2. 将安装包复制到您希望安装的目标项目目录中

### 运行安装脚本
```bash
# 解压安装包
tar -xzf sdd-framework-v1.0.tar.gz

# 进入解压后的目录
cd sdd-framework-v1.0

# 运行安装脚本（需要管理员/root权限）
python install.py /path/to/your/project
```

### 安装脚本选项
```bash
# 基本用法（安装到当前目录）
python install.py .

# 详细模式（显示详细输出）
python install.py /path/to/project --verbose

# 跳过测试（仅安装，不运行验证测试）
python install.py /path/to/project --skip-tests

# 指定自定义配置文件
python install.py /path/to/project --config custom_config.yaml

# 静默模式（无交互，适用于脚本）
python install.py /path/to/project --silent

# 显示帮助信息
python install.py --help
```

### 安装过程
安装脚本将执行以下步骤：
1. **参数验证**：检查输入参数的有效性
2. **环境验证**：检查Python、OpenCode等依赖环境
3. **目录创建**：创建必要的目录结构
4. **文件复制**：复制配置文件、脚本文件、示例文件等
5. **配置更新**：更新OpenCode配置文件
6. **依赖安装**：安装Python依赖包
7. **安装验证**：运行测试验证安装成功
8. **完成安装**：生成安装报告和下一步指南

安装过程中会显示实时进度和状态：
```
┌─────────────────────────────────────────────┐
│ SDD渐进式披露框架安装程序 v1.0              │
├─────────────────────────────────────────────┤
│ 项目路径: /path/to/project                  │
│ 安装模式: 完整安装                          │
│ 日志文件: /path/to/install.log              │
├─────────────────────────────────────────────┤
│ [✓] 参数验证成功                           │
│ [✓] Python环境验证成功 (3.11.0)            │
│ [✓] OpenCode检测成功                       │
│ [ ] 正在创建目录结构...                     │
│ [ ] 正在复制配置文件...                     │
│ [ ] 正在更新OpenCode配置...                 │
│ [ ] 正在安装Python依赖...                   │
│ [ ] 正在验证安装...                         │
├─────────────────────────────────────────────┤
│ 进度: ███████░░░░░░░░░░░░ 35%              │
│ 预计剩余时间: 2分钟                         │
└─────────────────────────────────────────────┘
```

## 手动安装

如果您希望更精细地控制安装过程，或者自动安装遇到问题，可以按照以下步骤手动安装。

### 步骤1：创建目录结构
```bash
# 在项目根目录下创建以下目录
mkdir -p .config/opencode/agents
mkdir -p .config/opencode/skill
mkdir -p examples
mkdir -p src
mkdir -p templates
mkdir -p tests
mkdir -p tools
```

### 步骤2：复制配置文件
```bash
# 从安装包复制配置文件
cp config/opencode/agents/sdd-analyzer.md .config/opencode/agents/
cp config/opencode/skill/acceptance/SKILL.md .config/opencode/skill/acceptance/
cp config/opencode/skill/datamodel/SKILL.md .config/opencode/skill/datamodel/
cp config/opencode/skill/interface-gen/SKILL.md .config/opencode/skill/interface-gen/
cp config/opencode/skill/spec-extract/SKILL.md .config/opencode/skill/spec-extract/
cp config/opencode/oh-my-openagent.json.sample .config/opencode/
```

### 步骤3：复制核心脚本
```bash
# 复制核心Python脚本
cp src/sdd_loader.py src/
cp src/batch_processor.py src/
cp src/analyze_sdd_structure.py src/
```

### 步骤4：复制示例文件
```bash
# 复制7个输入文件示例
cp examples/design_doc.md examples/
cp examples/seq_diagram.puml examples/
cp examples/device_params.proto examples/
cp examples/domain-knowledge.md examples/
cp examples/guidelines-core.md examples/
cp examples/intermediate-contracts.yaml examples/
cp examples/strategy.yaml examples/
```

### 步骤5：复制模板文件
```bash
# 复制文档模板
cp templates/default_strategy.yaml templates/
cp templates/security_strategy.yaml templates/
cp templates/sdd_summary_template.md templates/
cp templates/sdd_module_template.md templates/
```

### 步骤6：复制测试文件
```bash
# 复制测试套件
cp tests/test_progressive_disclosure.py tests/
cp tests/test_sdd_loader.py tests/
```

### 步骤7：复制工具脚本
```bash
# 复制辅助工具
cp tools/create_new_module.py tools/
cp tools/validate_sdd.py tools/
```

### 步骤8：更新OpenCode配置
1. 打开OpenCode配置文件：`.config/opencode/oh-my-openagent.json`
2. 添加或更新`sdd-analyzer`代理配置：
```json
{
  "sdd-analyzer": {
    "model": "opencode/minimax-m2.5-free"
  }
}
```
3. 如果文件不存在，可以复制示例文件：
```bash
cp .config/opencode/oh-my-openagent.json.sample .config/opencode/oh-my-openagent.json
```

### 步骤9：安装Python依赖
```bash
# 安装依赖包
pip install -r requirements.txt
```

### 步骤10：验证安装
```bash
# 运行测试套件
python -m pytest tests/ -v

# 验证sdd_loader可导入
python -c "from sdd_loader import load_sdd_layer; print('SDD加载器正常')"

# 验证批量处理器
python -c "from batch_processor import BatchProcessor; print('批量处理器正常')"
```

## 配置验证

### 验证OpenCode配置
```bash
# 检查OpenCode代理配置
python -c "
import json
import os
config_path = os.path.expanduser('~/.config/opencode/oh-my-openagent.json')
if os.path.exists(config_path):
    with open(config_path) as f:
        config = json.load(f)
    print('OpenCode配置正常，已配置代理:', list(config.get('agents', {}).keys()))
else:
    print('OpenCode配置文件不存在')
"
```

### 验证SDD技能
```bash
# 检查SDD技能是否可用
python -c "
import subprocess
result = subprocess.run(['opencode', 'skill', 'list'], capture_output=True, text=True)
if 'sdd' in result.stdout.lower():
    print('SDD技能已安装')
else:
    print('SDD技能未安装')
"
```

## 故障排除

### 常见问题

#### 问题1：Python版本不兼容
**症状**: 安装脚本提示"Python版本必须≥3.10"
**解决方案**:
```bash
# 检查当前Python版本
python --version

# 如果版本低于3.10，请升级Python
# Windows: 从python.org下载最新版本
# Linux: sudo apt update && sudo apt install python3.11
# macOS: brew install python@3.11
```

#### 问题2：OpenCode未安装
**症状**: "OpenCode未找到"或"无法导入opencode模块"
**解决方案**:
```bash
# 安装OhMyOpenAgent
pip install oh-my-openagent

# 或使用官方安装脚本
curl -fsSL https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/main/install.sh | bash
```

#### 问题3：权限不足
**症状**: "Permission denied"或"无法写入目录"
**解决方案**:
```bash
# Linux/Mac: 使用sudo
sudo python install.py /path/to/project

# Windows: 以管理员身份运行PowerShell
# 或手动设置目录权限
```

#### 问题4：磁盘空间不足
**症状**: "No space left on device"或文件复制失败
**解决方案**:
```bash
# 清理磁盘空间或选择其他安装位置
python install.py /path/to/another/drive/project
```

#### 问题5：网络问题导致依赖安装失败
**症状**: pip安装超时或连接失败
**解决方案**:
```bash
# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或离线安装
# 1. 在有网络的环境中下载依赖包
pip download -r requirements.txt -d ./packages
# 2. 复制packages目录到目标机器
# 3. 离线安装
pip install --no-index --find-links=./packages -r requirements.txt
```

### 安装日志
安装脚本会生成详细的日志文件，位于：
- `{项目路径}/sdd_install.log` - 详细安装日志
- `{项目路径}/sdd_error.log` - 错误日志（如果有）

查看日志帮助诊断问题：
```bash
# 查看安装日志
tail -f /path/to/project/sdd_install.log

# 查看错误日志
cat /path/to/project/sdd_error.log
```

## 卸载指南

### 完全卸载
如果您需要完全卸载SDD渐进式披露框架，请执行以下步骤：

```bash
# 1. 删除配置文件
rm -rf .config/opencode/agents/sdd-analyzer.md
rm -rf .config/opencode/skill/acceptance/
rm -rf .config/opencode/skill/datamodel/
rm -rf .config/opencode/skill/interface-gen/
rm -rf .config/opencode/skill/spec-extract/

# 2. 从oh-my-openagent.json中移除sdd-analyzer配置
# 手动编辑.config/opencode/oh-my-openagent.json，删除"sdd-analyzer"条目

# 3. 删除脚本文件
rm -rf src/sdd_loader.py
rm -rf src/batch_processor.py
rm -rf src/analyze_sdd_structure.py

# 4. 删除示例和模板文件（可选）
rm -rf examples/
rm -rf templates/

# 5. 删除测试文件（可选）
rm -rf tests/test_progressive_disclosure.py
rm -rf tests/test_sdd_loader.py

# 6. 删除工具脚本（可选）
rm -rf tools/

# 7. 卸载Python依赖（可选）
pip uninstall -y PyYAML protobuf
```

### 部分卸载
如果只想移除某些组件，可以只执行相关步骤。建议在卸载前备份重要文件。

## 升级指南

### 从旧版本升级
如果您已经安装了旧版本的SDD框架，升级到v1.0：

1. **备份现有配置和生成的文件**
2. **按照完全卸载步骤移除旧版本**
3. **按照本指南安装v1.0版本**
4. **恢复备份的配置文件（如有需要）**

### 配置迁移
如果您的旧版本有自定义配置，可以迁移到新版本：

```bash
# 备份旧配置
cp .config/opencode/oh-my-openagent.json oh-my-openagent.json.backup

# 安装新版本
python install.py /path/to/project

# 合并自定义配置
# 手动将备份文件中的自定义设置添加到新的配置文件中
```

## 后续步骤
安装完成后，请参阅：
- [用户指南](USER_GUIDE.md)：了解如何使用SDD渐进式披露框架
- [开发者指南](DEVELOPER_GUIDE.md)：了解如何扩展和定制框架
- [README](README.md)：项目概述和快速开始

如果您在安装过程中遇到问题，请查看本指南的故障排除部分，或检查安装日志文件获取更多信息。