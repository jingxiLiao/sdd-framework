#!/usr/bin/env python3
"""
渐进式披露功能测试套件

基于TDD方法，测试SDD渐进式披露功能的正确性。
"""

import unittest
import tempfile
import shutil
import yaml
import json
from pathlib import Path
import sys
import os

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from sdd_loader import load_sdd_layer, list_available_layers, Layer


class TestProgressiveDisclosure(unittest.TestCase):
    """渐进式披露功能测试"""
    
    def setUp(self):
        """测试前准备"""
        # 创建临时测试目录
        self.test_dir = Path(tempfile.mkdtemp(prefix="test_sdd_"))
        self.module_name = "test_module"
        self.module_dir = self.test_dir / self.module_name
        self.module_dir.mkdir()
        
        # 创建测试数据
        self._create_test_documents()
    
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.test_dir)
    
    def _create_test_documents(self):
        """创建测试文档"""
        # L1: 执行摘要
        summary_content = """# 执行摘要 - Test Module

> **模块名称**: test_module  
> **项目**: 测试项目  
> **版本**: v1.0 | **生成日期**: 2026-04-19

---

## 1. 项目概述

测试模块用于验证渐进式披露功能。

**核心技术栈**: Python 3.10+

---

## 2. 架构概览

```
┌─────────┐
│   UI    │
└────┬────┘
     │
┌────▼────┐
│   API   │
└─────────┘
```

---

## 3. 质量评分摘要

| 质量属性 | 目标 | 状态 |
|----------|------|------|
| 完备性 | 90% | ✅ |
| 一致性 | 95% | ✅ |

---

## 4. 功能概要

| ID | 功能名称 | 一句话描述 |
|----|----------|-----------|
| F1 | 测试功能 | 测试功能描述 |
"""
        
        # L2: 模块设计
        module_content = """# 模块设计 - Test Module

> **模块名称**: test_module  
> **版本**: v1.0 | **生成日期**: 2026-04-19

---

## 1. 完整元信息

| 字段 | 值 |
|-------|-----|
| 模块名 | test_module |
| 负责人 | Test Owner |
| 依赖模块 | protobuf-python |
| 输入文件 | test.proto |
| 输出产物 | Python模块 |
| 变更频率 | 中 |

### 技术约束

- 语言: Python 3.10+
- 序列化: Protocol Buffers

### 性能要求

| 指标 | 目标 |
|------|------|
| 处理时间 | < 100ms |

---

## 2. 功能规格（简化表格）

| ID | 功能名称 | 输入 | 输出 | 类别 |
|----|----------|------|------|------|
| F1 | 测试功能 | input | output | test |

---

## 3. 接口定义

```python
class TestAPI:
    def test_method(self):
        pass
```

---

## 4. 数据模型概览

- Entity1: 测试实体
- Entity2: 另一个实体

---

## 5. 时序图概览

```
A -> B: 测试消息
```
"""
        
        # L3: 完整规格
        spec_content = """# 软件详细设计说明书 (SDD) - Test Module

> **项目名称**: 测试项目
> **模块名称**: Test Module
> **文档版本**: v1.0
> **严谨度级别**: detailed
> **生成日期**: 2026-04-19

---

## 1. 元信息 (Metadata)

| 字段 | 值 |
|------|-----|
| 模块名 | test_module |
| 负责人 | Test Owner |
| 依赖模块 | protobuf-python |
| 输入文件 | test.proto |
| 输出产物 | Python模块 |
| 变更频率 | 中 |

### 设计约束

- 约束1: 测试约束
- 约束2: 另一个约束

### 技术约束

| 类别 | 约束 |
|------|------|
| 语言 | Python 3.10+ |
| 序列化 | Protocol Buffers |

### 性能要求

| 指标 | 目标 |
|------|------|
| 处理时间 | < 100ms |
| 内存使用 | < 10MB |

---

## 2. 功能规格

### 2.1 功能列表

| ID | 功能名称 | 描述 |
|----|----------|------|
| F1 | 测试功能 | 完整功能描述 |

### 2.2 功能详情

#### F1: 测试功能

**输入**: input  
**输出**: output  
**处理逻辑**:  
1. 步骤1
2. 步骤2

**异常处理**:  
- 异常1: 处理方式1
- 异常2: 处理方式2

---

## 3. 接口定义

### 3.1 TestAPI (Abstract Base Class)

```python
from abc import ABC, abstractmethod

class TestAPI(ABC):
    @abstractmethod
    def test_method(self, param: str) -> bool:
        \"\"\"
        测试方法
        
        Args:
            param: 测试参数
            
        Returns:
            测试结果
        \"\"\"
        pass
```

### 3.2 异常体系

- **TestError**: 基础测试错误
- **ValidationError**: 验证错误

---

## 4. 数据模型

### 4.1 实体定义

#### TestEntity

| 字段 | 类型 | 描述 |
|------|------|------|
| id | int32 | 实体ID |
| name | string | 实体名称 |

### 4.2 关系图

```
TestEntity (1) ──1:N──→ TestChild
```

---

## 5. 时序图

```
@startuml
title 测试时序图

actor User
participant "Test Module" as TM

User -> TM: 调用测试方法
TM --> User: 返回结果
@enduml
```

---

## 6. 验收标准

### 6.1 功能验收标准

| ID | 描述 | 可自动化 | 优先级 |
|----|------|----------|--------|
| AC-1 | 测试功能正常工作 | 是 | 高 |

### 6.2 非功能验收标准

| 属性 | 目标值 | 重要性 |
|------|--------|--------|
| 性能 | < 100ms | 高 |
| 可用性 | 99.9% | 中 |

---

## 7. 非功能需求

| 需求 | 描述 | 验证方法 |
|------|------|----------|
| NFR-1 | 高性能 | 压力测试 |
| NFR-2 | 高可靠 | 故障注入测试 |

---

**文档结束**
"""
        
        # 写入测试文件
        (self.module_dir / "test_module-summary.md").write_text(summary_content, encoding="utf-8")
        (self.module_dir / "test_module-module.md").write_text(module_content, encoding="utf-8")
        (self.module_dir / "test_module-spec.md").write_text(spec_content, encoding="utf-8")
        
        # 创建传统模式文档
        full_content = """# Test Module - 传统模式文档

这是传统模式的完整文档。
"""
        (self.module_dir / "test_module.md").write_text(full_content, encoding="utf-8")
    
    def test_load_sdd_layer_summary(self):
        """测试加载执行摘要"""
        content = load_sdd_layer(
            module_name=self.module_name,
            layer="summary",
            base_path=str(self.test_dir)
        )
        
        self.assertIsInstance(content, str)
        self.assertIn("执行摘要 - Test Module", content)
        self.assertIn("架构概览", content)
        self.assertIn("质量评分摘要", content)
        
        # 检查文档长度
        lines = content.split('\n')
        self.assertGreater(len(lines), 20)
        self.assertLess(len(lines), 100)  # 摘要应该简短
    
    def test_load_sdd_layer_module(self):
        """测试加载模块设计"""
        content = load_sdd_layer(
            module_name=self.module_name,
            layer="module",
            base_path=str(self.test_dir)
        )
        
        self.assertIsInstance(content, str)
        self.assertIn("模块设计 - Test Module", content)
        self.assertIn("完整元信息", content)
        self.assertIn("功能规格", content)
        self.assertIn("接口定义", content)
        
        # 检查文档长度
        lines = content.split('\n')
        self.assertGreater(len(lines), 50)  # 测试数据较短，调整期望值
        self.assertLess(len(lines), 400)  # 模块设计适中
    
    def test_load_sdd_layer_spec(self):
        """测试加载完整规格"""
        content = load_sdd_layer(
            module_name=self.module_name,
            layer="spec",
            base_path=str(self.test_dir)
        )
        
        self.assertIsInstance(content, str)
        self.assertIn("软件详细设计说明书 (SDD) - Test Module", content)
        self.assertIn("元信息", content)
        self.assertIn("功能规格", content)
        self.assertIn("接口定义", content)
        self.assertIn("数据模型", content)
        self.assertIn("时序图", content)
        self.assertIn("验收标准", content)
        
        # 检查文档长度
        lines = content.split('\n')
        self.assertGreater(len(lines), 100)  # 测试数据较短，调整期望值
    
    def test_load_sdd_layer_full(self):
        """测试加载传统模式文档"""
        content = load_sdd_layer(
            module_name=self.module_name,
            layer="full",
            base_path=str(self.test_dir)
        )
        
        self.assertIsInstance(content, str)
        self.assertIn("Test Module - 传统模式文档", content)
    
    def test_list_available_layers(self):
        """测试列出可用层级"""
        available = list_available_layers(
            module_name=self.module_name,
            base_path=str(self.test_dir)
        )
        
        self.assertIsInstance(available, dict)
        self.assertIn("summary", available)
        self.assertIn("module", available)
        self.assertIn("spec", available)
        self.assertIn("full", available)
        
        # 检查每个层级的元数据
        for layer in ["summary", "module", "spec", "full"]:
            self.assertIn(layer, available)
            layer_info = available[layer]
            self.assertIn("path", layer_info)
            self.assertIn("lines", layer_info)
            self.assertIn("readable", layer_info)
            self.assertTrue(layer_info["readable"])
    
    def test_merge_split_layers_fallback(self):
        """测试合并分层文档回退策略"""
        # 删除完整文档，测试回退机制
        (self.module_dir / "test_module.md").unlink()
        
        content = load_sdd_layer(
            module_name=self.module_name,
            layer="full",
            base_path=str(self.test_dir)
        )
        
        # 应该成功合并分层文档
        self.assertIsInstance(content, str)
        self.assertIn("层 SUMMARY 内容", content)
        self.assertIn("层 MODULE 内容", content)
        self.assertIn("层 SPEC 内容", content)
        self.assertIn("执行摘要 - Test Module", content)
        self.assertIn("模块设计 - Test Module", content)
        self.assertIn("软件详细设计说明书 (SDD) - Test Module", content)
    
    def test_missing_document_error(self):
        """测试文档缺失错误"""
        # 删除摘要文档
        (self.module_dir / "test_module-summary.md").unlink()
        
        with self.assertRaises(FileNotFoundError):
            load_sdd_layer(
                module_name=self.module_name,
                layer="summary",
                base_path=str(self.test_dir)
            )
    
    def test_all_documents_missing_error(self):
        """测试所有文档缺失错误"""
        # 删除所有文档
        for file in self.module_dir.iterdir():
            file.unlink()
        
        with self.assertRaises(FileNotFoundError):
            load_sdd_layer(
                module_name=self.module_name,
                layer="full",
                base_path=str(self.test_dir)
            )
    
    def test_layer_validation(self):
        """测试层级验证"""
        # 测试无效层级
        with self.assertRaises(KeyError):
            load_sdd_layer(
                module_name=self.module_name,
                layer="invalid_layer",  # 无效层级
                base_path=str(self.test_dir)
            )
    
    def test_progressive_disclosure_integration(self):
        """测试渐进式披露集成"""
        # 模拟实际使用场景
        
        # 用户需要快速了解模块
        summary = load_sdd_layer(self.module_name, "summary", str(self.test_dir))
        self.assertIn("执行摘要", summary)
        
        # 架构师需要详细设计
        module = load_sdd_layer(self.module_name, "module", str(self.test_dir))
        self.assertIn("功能规格", module)
        
        # 开发人员需要完整规格
        spec = load_sdd_layer(self.module_name, "spec", str(self.test_dir))
        self.assertIn("验收标准", spec)
        
        # 测试按需加载
        available = list_available_layers(self.module_name, str(self.test_dir))
        self.assertEqual(len(available), 4)


class TestStrategyConfiguration(unittest.TestCase):
    """策略配置测试"""
    
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp(prefix="test_strategy_"))
    
    def tearDown(self):
        shutil.rmtree(self.test_dir)
    
    def test_strategy_yaml_parsing(self):
        """测试策略YAML解析"""
        strategy_content = """
rigor_level: detailed

project_constraints:
  module_name: "test_module"
  owner: "Test Owner"
  dependencies:
    - protobuf-python
  input_files: "test.proto"
  output_artifacts: "Python模块"
  change_frequency: medium
  tech_stack:
    language: "Python 3.10+"
    serialization: "Protocol Buffers"

layers:
  output_mode: "split"
  layer_config:
    l1:
      filename: "{module}-summary.md"
      estimated_lines: 50
      sections: ["overview", "architecture"]
    l2:
      filename: "{module}-module.md"
      estimated_lines: 300
      sections: ["metadata", "features_brief"]
    l3:
      filename: "{module}-spec.md"
      estimated_lines: 1800
      sections: ["all_full"]
"""
        
        strategy_path = self.test_dir / "strategy.yaml"
        strategy_path.write_text(strategy_content, encoding="utf-8")
        
        # 解析YAML
        with open(strategy_path, 'r', encoding='utf-8') as f:
            strategy = yaml.safe_load(f)
        
        self.assertEqual(strategy['rigor_level'], 'detailed')
        self.assertEqual(strategy['project_constraints']['module_name'], 'test_module')
        self.assertEqual(strategy['layers']['output_mode'], 'split')
        self.assertEqual(strategy['layers']['layer_config']['l1']['estimated_lines'], 50)
    
    def test_strategy_legacy_mode(self):
        """测试传统模式策略"""
        strategy_content = """
rigor_level: detailed

project_constraints:
  module_name: "legacy_module"

layers:
  output_mode: "legacy"
"""
        
        strategy_path = self.test_dir / "strategy.yaml"
        strategy_path.write_text(strategy_content, encoding='utf-8')
        
        with open(strategy_path, 'r', encoding='utf-8') as f:
            strategy = yaml.safe_load(f)
        
        self.assertEqual(strategy['layers']['output_mode'], 'legacy')
    
    def test_strategy_with_implicit_requirements(self):
        """测试包含隐式需求的策略"""
        strategy_content = """
rigor_level: detailed

project_constraints:
  module_name: "complex_module"

implicit_requirements:
  - id: IR-01
    description: "测试隐式需求"
    consumed_by:
      - interface-gen
    evidence_required:
      - "测试证据"
"""
        
        strategy_path = self.test_dir / "strategy.yaml"
        strategy_path.write_text(strategy_content, encoding='utf-8')
        
        with open(strategy_path, 'r', encoding='utf-8') as f:
            strategy = yaml.safe_load(f)
        
        self.assertIn('implicit_requirements', strategy)
        self.assertEqual(len(strategy['implicit_requirements']), 1)
        self.assertEqual(strategy['implicit_requirements'][0]['id'], 'IR-01')


class TestBatchConfiguration(unittest.TestCase):
    """批量配置测试"""
    
    def test_batch_config_parsing(self):
        """测试批量配置解析"""
        batch_config = {
            'global_settings': {
                'output_mode': 'split',
                'base_output_dir': './batch_output',
                'parallelism': 4
            },
            'modules': {
                'module1': {
                    'module_name': 'module1',
                    'owner': 'Test Owner'
                }
            },
            'dependencies': {
                'chains': [
                    {'source': 'module2', 'depends_on': 'module1'}
                ]
            }
        }
        
        # 测试JSON序列化/反序列化
        config_json = json.dumps(batch_config)
        parsed_config = json.loads(config_json)
        
        self.assertEqual(parsed_config['global_settings']['output_mode'], 'split')
        self.assertEqual(parsed_config['global_settings']['parallelism'], 4)
        self.assertIn('module1', parsed_config['modules'])
        self.assertEqual(len(parsed_config['dependencies']['chains']), 1)


def run_tests():
    """运行所有测试"""
    # 创建测试套件
    suite = unittest.TestSuite()
    
    # 添加测试类
    loader = unittest.TestLoader()
    suite.addTests(loader.loadTestsFromTestCase(TestProgressiveDisclosure))
    suite.addTests(loader.loadTestsFromTestCase(TestStrategyConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestBatchConfiguration))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    print("运行SDD渐进式披露测试套件...")
    print("=" * 60)
    
    success = run_tests()
    
    print("=" * 60)
    if success:
        print("[OK] 所有测试通过！")
        sys.exit(0)
    else:
        print("[FAIL] 测试失败！")
        sys.exit(1)