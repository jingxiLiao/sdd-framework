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
    
    def test_extract_constants(self):
        """测试提取常量定义功能"""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            
            # 创建src目录和Python文件
            src_dir = project_root / "src"
            src_dir.mkdir()
            
            # 创建包含常量定义的Python文件
            python_content = '''#!/usr/bin/env python3
"""
示例模块，包含常量定义
"""

# 数据库配置常量
DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = "sdd_framework"
DB_USER = "admin"
DB_PASSWORD = "secret_password"  # 注意：实际项目中不应硬编码密码

# API配置常量
API_VERSION = "v1.0"
API_TIMEOUT = 30
MAX_RETRIES = 3

# 业务逻辑常量
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
MIN_PASSWORD_LENGTH = 8

# 这不是常量（小写开头）
temporary_value = "temp"

def some_function():
    """示例函数"""
    local_var = "not a constant"
    return local_var

class Config:
    """配置类"""
    # 类属性常量
    DEBUG = False
    ENVIRONMENT = "production"
    
    def __init__(self):
        # 实例属性，不是常量
        self.instance_var = "not constant"
'''
            python_file = src_dir / "config.py"
            python_file.write_text(python_content, encoding="utf-8")
            
            # 创建另一个Python文件（测试文件，应该被排除）
            test_dir = project_root / "tests"
            test_dir.mkdir()
            test_content = '''# 测试文件中的常量（应该被排除）
TEST_DB_HOST = "test.localhost"
TEST_API_VERSION = "test_v1.0"
'''
            test_file = test_dir / "test_config.py"
            test_file.write_text(test_content, encoding="utf-8")
            
            # 导入DomainKnowledgeExtractor类
            from domain_knowledge_extractor import DomainKnowledgeExtractor
            
            # 创建提取器实例
            extractor = DomainKnowledgeExtractor(project_root)
            
            # 提取常量
            constants = extractor.extract_constants()
            
            # 验证提取结果
            self.assertIsInstance(constants, list, "常量应该返回列表")
            
            # 验证常量数量（应该只提取src目录中的常量，排除tests目录）
            self.assertGreater(len(constants), 0, "应该提取到常量")
            
            # 验证常量结构
            for const in constants:
                self.assertIsInstance(const, dict, "每个常量应该是字典")
                self.assertIn("name", const, "常量应该包含name字段")
                self.assertIn("value", const, "常量应该包含value字段")
                self.assertIn("file", const, "常量应该包含file字段")
                self.assertIn("line", const, "常量应该包含line字段")
            
            # 验证提取了正确的常量
            constant_names = [const["name"] for const in constants]
            
            # 应该提取的常量（大写字母开头）
            expected_constants = [
                "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD",
                "API_VERSION", "API_TIMEOUT", "MAX_RETRIES",
                "DEFAULT_PAGE_SIZE", "MAX_PAGE_SIZE", "MIN_PASSWORD_LENGTH"
            ]
            
            for expected in expected_constants:
                self.assertIn(expected, constant_names, f"应该提取常量 {expected}")
            
            # 不应该提取的（小写开头）
            self.assertNotIn("temporary_value", constant_names, "不应该提取小写开头的变量")
            
            # 不应该提取测试文件中的常量
            test_constant_names = [const["name"] for const in constants 
                                  if "test" in const["file"].lower()]
            self.assertEqual(len(test_constant_names), 0, "不应该提取测试文件中的常量")
            
            # 验证常量值
            for const in constants:
                if const["name"] == "DB_PORT":
                    self.assertEqual(const["value"], "5432", "DB_PORT值应该正确")
                    self.assertIsInstance(const["line"], int, "行号应该是整数")
                    self.assertGreater(const["line"], 0, "行号应该大于0")
                elif const["name"] == "API_TIMEOUT":
                    self.assertEqual(const["value"], "30", "API_TIMEOUT值应该正确")
                elif const["name"] == "MAX_PAGE_SIZE":
                    self.assertEqual(const["value"], "100", "MAX_PAGE_SIZE值应该正确")
    
    def test_extract_architecture_patterns(self):
        """测试提取架构模式功能"""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            
            # 创建分层架构目录结构
            (project_root / "src").mkdir()
            (project_root / "src" / "controllers").mkdir()
            (project_root / "src" / "services").mkdir()
            (project_root / "src" / "repositories").mkdir()
            (project_root / "src" / "models").mkdir()
            (project_root / "src" / "dtos").mkdir()
            
            # 创建一些文件
            (project_root / "src" / "controllers" / "user_controller.py").touch()
            (project_root / "src" / "services" / "user_service.py").touch()
            (project_root / "src" / "repositories" / "user_repository.py").touch()
            (project_root / "src" / "models" / "user.py").touch()
            (project_root / "src" / "dtos" / "user_dto.py").touch()
            
            # 导入DomainKnowledgeExtractor类
            from domain_knowledge_extractor import DomainKnowledgeExtractor
            
            # 创建提取器实例
            extractor = DomainKnowledgeExtractor(project_root)
            
            # 提取架构模式
            patterns = extractor.extract_architecture_patterns()
            
            # 验证提取结果
            self.assertIsInstance(patterns, list, "架构模式应该返回列表")
            
            # 验证应该检测到分层架构
            self.assertGreater(len(patterns), 0, "应该检测到架构模式")
            
            # 验证模式结构
            for pattern in patterns:
                self.assertIsInstance(pattern, dict, "每个模式应该是字典")
                self.assertIn("name", pattern, "模式应该包含name字段")
                self.assertIn("description", pattern, "模式应该包含description字段")
                self.assertIn("layers", pattern, "模式应该包含layers字段")
                self.assertIsInstance(pattern["layers"], list, "layers应该是列表")
            
            # 验证分层架构被检测到
            layered_patterns = [p for p in patterns if "layered" in p["name"].lower() or "分层" in p["name"]]
            self.assertGreater(len(layered_patterns), 0, "应该检测到分层架构")
            
            if layered_patterns:
                layered_pattern = layered_patterns[0]
                self.assertIn("Layered", layered_pattern["name"], "模式名称应该包含'Layered'")
                
                # 验证层信息
                layers = layered_pattern["layers"]
                expected_layers = ["controllers", "services", "repositories", "models", "dtos"]
                
                # 检查是否包含预期的层
                found_layers = [layer.lower() for layer in layers]
                for expected in expected_layers:
                    self.assertIn(expected, found_layers, f"应该检测到{expected}层")
            
            # 测试非分层架构
            with tempfile.TemporaryDirectory() as tmpdir2:
                project_root2 = Path(tmpdir2)
                
                # 创建简单的目录结构（没有分层架构）
                (project_root2 / "app").mkdir()
                (project_root2 / "utils").mkdir()
                (project_root2 / "app" / "main.py").touch()
                (project_root2 / "utils" / "helpers.py").touch()
                
                extractor2 = DomainKnowledgeExtractor(project_root2)
                patterns2 = extractor2.extract_architecture_patterns()
                
                # 如果没有检测到分层架构，列表可能为空或包含其他模式
                # 这取决于实现，我们只验证返回类型
                self.assertIsInstance(patterns2, list, "架构模式应该返回列表")


if __name__ == "__main__":
    unittest.main()