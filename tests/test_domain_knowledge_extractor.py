#!/usr/bin/env python3
"""
DomainKnowledgeExtractor测试套件

基于TDD方法，测试领域知识提取功能的正确性。
"""

import unittest
import sys
import os
import tempfile
from pathlib import Path

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# 测试将导入DomainKnowledgeExtractor类


class TestDomainKnowledgeExtractor(unittest.TestCase):
    """DomainKnowledgeExtractor测试"""
    
    def test_extract_tech_stack_from_requirements(self):
        """测试从requirements.txt提取技术栈功能"""
        # 创建临时目录作为测试项目根目录
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            
            # 创建requirements.txt文件
            requirements_content = """# SDD渐进式披露框架依赖包
# 核心依赖
PyYAML>=6.0
protobuf>=4.25.0

# 可选依赖（用于高级功能）
# pandas>=2.0.0  # 用于数据分析（可选）
# matplotlib>=3.7.0  # 用于可视化（可选）
# jinja2>=3.1.0  # 用于模板渲染（可选）
"""
            requirements_file = project_root / "requirements.txt"
            requirements_file.write_text(requirements_content, encoding="utf-8")
            
            # 创建AGENT.md文件
            agent_content = """# 项目技术栈说明

本项目使用以下技术栈：
- Python 3.10+
- PyYAML用于配置解析
- protobuf用于协议缓冲区处理
- pytest用于测试
"""
            agent_file = project_root / "AGENT.md"
            agent_file.write_text(agent_content, encoding="utf-8")
            
            # 导入DomainKnowledgeExtractor类
            from domain_knowledge_extractor import DomainKnowledgeExtractor
            
            # 创建提取器实例
            extractor = DomainKnowledgeExtractor(project_root)
            
            # 提取技术栈
            tech_stack = extractor.extract_tech_stack()
            
            # 验证提取结果
            self.assertIsInstance(tech_stack, dict, "技术栈应该返回字典")
            
            # 验证包含的键
            expected_keys = ["languages", "frameworks", "libraries", "tools", "databases"]
            for key in expected_keys:
                self.assertIn(key, tech_stack, f"技术栈应该包含'{key}'键")
            
            # 验证从requirements.txt提取的库
            libraries = tech_stack["libraries"]
            self.assertIsInstance(libraries, list, "库列表应该是列表")
            
            # 验证PyYAML和protobuf被提取
            library_names = [lib["name"].lower() for lib in libraries]
            self.assertIn("pyyaml", library_names, "应该提取PyYAML库")
            self.assertIn("protobuf", library_names, "应该提取protobuf库")
            
            # 验证版本信息
            for lib in libraries:
                if lib["name"].lower() == "pyyaml":
                    self.assertEqual(lib["version"], ">=6.0", "PyYAML版本应该正确")
                elif lib["name"].lower() == "protobuf":
                    self.assertEqual(lib["version"], ">=4.25.0", "protobuf版本应该正确")
            
            # 验证从AGENT.md提取的语言信息
            languages = tech_stack["languages"]
            self.assertIsInstance(languages, list, "语言列表应该是列表")
            
            # 验证Python被提取
            python_langs = [lang for lang in languages if lang["name"].lower() == "python"]
            self.assertGreater(len(python_langs), 0, "应该提取Python语言")
            
            # 验证Python版本信息
            if python_langs:
                python_info = python_langs[0]
                self.assertIn("3.10", python_info.get("version", ""), "应该包含Python 3.10+版本信息")
    
    def test_extract_directory_structure(self):
        """测试提取目录结构功能"""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            
            # 创建测试目录结构
            (project_root / "src").mkdir()
            (project_root / "tests").mkdir()
            (project_root / "config").mkdir()
            (project_root / "docs").mkdir()
            (project_root / "data").mkdir()
            
            # 创建一些文件
            (project_root / "src" / "__init__.py").touch()
            (project_root / "src" / "main.py").touch()
            (project_root / "tests" / "test_main.py").touch()
            (project_root / "config" / "config.yaml").touch()
            (project_root / "docs" / "README.md").touch()
            (project_root / "data" / "sample.csv").touch()
            
            # 导入DomainKnowledgeExtractor类
            from domain_knowledge_extractor import DomainKnowledgeExtractor
            
            # 创建提取器实例
            extractor = DomainKnowledgeExtractor(project_root)
            
            # 提取目录结构
            dir_structure = extractor.extract_directory_structure()
            
            # 验证提取结果
            self.assertIsInstance(dir_structure, dict, "目录结构应该返回字典")
            
            # 验证包含的键
            self.assertIn("structure", dir_structure, "应该包含'structure'键")
            self.assertIn("summary", dir_structure, "应该包含'summary'键")
            
            # 验证结构信息
            structure = dir_structure["structure"]
            self.assertIsInstance(structure, list, "结构应该是列表")
            
            # 验证目录分类
            dir_names = [item["name"] for item in structure]
            self.assertIn("src", dir_names, "应该包含src目录")
            self.assertIn("tests", dir_names, "应该包含tests目录")
            self.assertIn("config", dir_names, "应该包含config目录")
            self.assertIn("docs", dir_names, "应该包含docs目录")
            
            # 验证目录分类正确
            for item in structure:
                if item["name"] == "src":
                    self.assertEqual(item["type"], "source", "src应该分类为source")
                elif item["name"] == "tests":
                    self.assertEqual(item["type"], "test", "tests应该分类为test")
                elif item["name"] == "config":
                    self.assertEqual(item["type"], "config", "config应该分类为config")
                elif item["name"] == "docs":
                    self.assertEqual(item["type"], "docs", "docs应该分类为docs")
                elif item["name"] == "data":
                    self.assertEqual(item["type"], "data", "data应该分类为data")
            
            # 验证摘要信息
            summary = dir_structure["summary"]
            self.assertIsInstance(summary, dict, "摘要应该是字典")
            self.assertIn("total_directories", summary, "摘要应该包含total_directories")
            self.assertIn("by_type", summary, "摘要应该包含by_type")
            
            # 验证摘要统计
            self.assertGreater(summary["total_directories"], 0, "总目录数应该大于0")
            
            # 验证按类型统计
            by_type = summary["by_type"]
            self.assertIn("source", by_type, "应该统计source类型")
            self.assertIn("test", by_type, "应该统计test类型")
            self.assertIn("config", by_type, "应该统计config类型")
            self.assertIn("docs", by_type, "应该统计docs类型")
            self.assertIn("data", by_type, "应该统计data类型")
            self.assertIn("other", by_type, "应该统计other类型")


if __name__ == "__main__":
    unittest.main()