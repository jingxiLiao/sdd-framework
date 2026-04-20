#!/usr/bin/env python3
"""
DomainKnowledgeGenerator测试套件

基于TDD方法，测试领域知识生成功能的正确性。
"""

import unittest
import sys
import os
import tempfile
import yaml
from pathlib import Path

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# 测试将导入DomainKnowledgeGenerator类


class TestDomainKnowledgeGenerator(unittest.TestCase):
    """DomainKnowledgeGenerator测试"""
    
    def test_generate_basic_markdown(self):
        """测试基本markdown生成功能"""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            
            # 创建测试项目结构
            (project_root / "src").mkdir()
            (project_root / "tests").mkdir()
            (project_root / "config").mkdir()
            
            # 创建requirements.txt文件
            requirements_content = """# 测试项目依赖
PyYAML>=6.0
protobuf>=4.25.0
pytest>=7.0.0
"""
            requirements_file = project_root / "requirements.txt"
            requirements_file.write_text(requirements_content, encoding="utf-8")
            
            # 创建AGENT.md文件
            agent_content = """# 测试项目技术栈说明

本项目使用以下技术栈：
- Python 3.10+
- PyYAML用于配置解析
- protobuf用于协议缓冲区处理
- pytest用于测试
"""
            agent_file = project_root / "AGENT.md"
            agent_file.write_text(agent_content, encoding="utf-8")
            
            # 创建包含常量的Python文件
            src_dir = project_root / "src"
            python_content = '''#!/usr/bin/env python3
"""
测试模块
"""

# 配置常量
DB_HOST = "localhost"
DB_PORT = 5432
API_VERSION = "v1.0"
MAX_RETRIES = 3
'''
            python_file = src_dir / "config.py"
            python_file.write_text(python_content, encoding="utf-8")
            
            # 创建分层架构目录
            (src_dir / "controllers").mkdir()
            (src_dir / "services").mkdir()
            (src_dir / "repositories").mkdir()
            (src_dir / "models").mkdir()
            
            # 导入DomainKnowledgeGenerator类
            from domain_knowledge_generator import DomainKnowledgeGenerator
            
            # 创建生成器实例
            generator = DomainKnowledgeGenerator()
            
            # 生成markdown文档
            markdown = generator.generate(str(project_root))
            
            # 验证生成结果
            self.assertIsInstance(markdown, str, "应该返回字符串")
            self.assertGreater(len(markdown), 0, "生成的markdown不应该为空")
            
            # 验证包含必要的章节
            self.assertIn("# domain-knowledge.md", markdown, "应该包含标题")
            self.assertIn("## 1. 技术栈约束", markdown, "应该包含技术栈章节")
            self.assertIn("## 2. 架构模式", markdown, "应该包含架构模式章节")
            self.assertIn("## 3. 目录结构", markdown, "应该包含目录结构章节")
            self.assertIn("## 4. 常量定义", markdown, "应该包含常量定义章节")
            
            # 验证技术栈信息
            self.assertIn("Python", markdown, "应该包含Python语言信息")
            self.assertIn("PyYAML", markdown, "应该包含PyYAML库信息")
            self.assertIn("protobuf", markdown, "应该包含protobuf库信息")
            
            # 验证常量信息
            self.assertIn("DB_HOST", markdown, "应该包含DB_HOST常量")
            self.assertIn("DB_PORT", markdown, "应该包含DB_PORT常量")
            self.assertIn("API_VERSION", markdown, "应该包含API_VERSION常量")
            
            # 验证架构模式信息（应该检测到分层架构）
            self.assertIn("Layered Architecture", markdown, "应该检测到分层架构")
            
            # 验证目录结构信息
            self.assertIn("src", markdown, "应该包含src目录")
            self.assertIn("tests", markdown, "应该包含tests目录")
            self.assertIn("config", markdown, "应该包含config目录")
    
    def test_generate_with_config(self):
        """测试带配置文件的markdown生成功能"""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            
            # 创建简单的项目结构
            (project_root / "src").mkdir()
            
            # 创建配置文件
            config_content = {
                "project": {
                    "name": "测试项目",
                    "version": "1.0.0",
                    "description": "这是一个测试项目"
                },
                "constraints": {
                    "python_version": ">=3.10",
                    "dependencies": ["pytest", "black"]
                }
            }
            
            config_file = project_root / "config.yaml"
            with open(config_file, 'w', encoding='utf-8') as f:
                yaml.dump(config_content, f, default_flow_style=False, allow_unicode=True)
            
            # 导入DomainKnowledgeGenerator类
            from domain_knowledge_generator import DomainKnowledgeGenerator
            
            # 创建生成器实例
            generator = DomainKnowledgeGenerator()
            
            # 生成markdown文档（带配置文件）
            markdown = generator.generate(str(project_root), str(config_file))
            
            # 验证生成结果
            self.assertIsInstance(markdown, str, "应该返回字符串")
            
            # 验证包含配置信息章节
            self.assertIn("## 5. 用户配置", markdown, "应该包含用户配置章节")
            self.assertIn("测试项目", markdown, "应该包含配置中的项目名称")
            self.assertIn("1.0.0", markdown, "应该包含配置中的版本号")
    
    def test_generate_empty_project(self):
        """测试空项目的markdown生成功能"""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            
            # 导入DomainKnowledgeGenerator类
            from domain_knowledge_generator import DomainKnowledgeGenerator
            
            # 创建生成器实例
            generator = DomainKnowledgeGenerator()
            
            # 生成markdown文档
            markdown = generator.generate(str(project_root))
            
            # 验证生成结果
            self.assertIsInstance(markdown, str, "应该返回字符串")
            self.assertGreater(len(markdown), 0, "生成的markdown不应该为空")
            
            # 验证包含必要的章节（即使项目为空）
            self.assertIn("# domain-knowledge.md", markdown, "应该包含标题")
            self.assertIn("## 1. 技术栈约束", markdown, "应该包含技术栈章节")
            self.assertIn("## 2. 架构模式", markdown, "应该包含架构模式章节")
            self.assertIn("## 3. 目录结构", markdown, "应该包含目录结构章节")
            self.assertIn("## 4. 常量定义", markdown, "应该包含常量定义章节")
            
            # 验证空项目的信息
            self.assertIn("未检测到明确的技术栈约束", markdown, "应该提示未检测到技术栈")
            self.assertIn("未检测到明确的架构模式", markdown, "应该提示未检测到架构模式")
            self.assertIn("未检测到常量定义", markdown, "应该提示未检测到常量")
    
    def test_format_directory_tree(self):
        """测试目录树格式化功能"""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            
            # 创建测试目录结构
            (project_root / "src").mkdir()
            (project_root / "tests").mkdir()
            (project_root / "docs").mkdir()
            
            # 在src下创建子目录
            src_dir = project_root / "src"
            (src_dir / "controllers").mkdir()
            (src_dir / "services").mkdir()
            (src_dir / "models").mkdir()
            
            # 创建一些文件
            (src_dir / "__init__.py").touch()
            (src_dir / "main.py").touch()
            (src_dir / "controllers" / "user_controller.py").touch()
            (src_dir / "services" / "user_service.py").touch()
            
            # 导入DomainKnowledgeExtractor来获取目录结构
            from domain_knowledge_extractor import DomainKnowledgeExtractor
            extractor = DomainKnowledgeExtractor(project_root)
            dir_structure = extractor.extract_directory_structure(max_depth=3)
            
            # 导入DomainKnowledgeGenerator
            from domain_knowledge_generator import DomainKnowledgeGenerator
            
            # 创建生成器实例
            generator = DomainKnowledgeGenerator()
            
            # 手动调用_format_directory_tree方法
            lines = []
            structure = dir_structure.get("structure", [])
            generator._format_directory_tree(structure, lines, max_items=15)
            
            # 验证目录树格式化结果
            self.assertGreater(len(lines), 0, "应该生成目录树")
            
            # 验证包含预期的目录
            tree_text = "\n".join(lines)
            self.assertIn("src", tree_text, "应该包含src目录")
            self.assertIn("tests", tree_text, "应该包含tests目录")
            self.assertIn("docs", tree_text, "应该包含docs目录")
            self.assertIn("controllers", tree_text, "应该包含controllers子目录")
            self.assertIn("services", tree_text, "应该包含services子目录")
            
            # 验证树形结构符号
            self.assertIn("├──", tree_text, "应该包含树形结构符号")
            self.assertIn("└──", tree_text, "应该包含树形结构符号")
            self.assertIn("│   ", tree_text, "应该包含树形结构符号")


if __name__ == "__main__":
    unittest.main()