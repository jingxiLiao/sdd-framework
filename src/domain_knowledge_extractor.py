#!/usr/bin/env python3
"""
领域知识提取器

从项目文件中提取领域知识，包括技术栈、目录结构等信息。
"""

import re
import yaml
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any

# 创建模块级别的logger
logger = logging.getLogger(__name__)


class DomainKnowledgeExtractor:
    """领域知识提取器"""
    
    def __init__(self, project_root: Path) -> None:
        """
        初始化提取器
        
        Args:
            project_root: 项目根目录路径
            
        Raises:
            ValueError: 如果项目根目录无效或不安全
        """
        self.project_root = Path(project_root).resolve()
        
        # 验证项目根目录
        self._validate_project_root()
        
    def _validate_project_root(self) -> None:
        """验证项目根目录是否有效和安全"""
        # 检查是否存在
        if not self.project_root.exists():
            raise ValueError(f"项目根目录不存在: {self.project_root}")
        
        # 检查是否为目录
        if not self.project_root.is_dir():
            raise ValueError(f"项目根目录不是目录: {self.project_root}")
        
        # 防止路径遍历攻击
        if ".." in str(self.project_root):
            raise ValueError(f"项目根目录包含父目录引用: {self.project_root}")
        
        # 可选：添加更多安全检查
        # 例如，确保不在系统关键目录中
        
    def _is_safe_path(self, path: Path) -> bool:
        """
        检查路径是否安全（在项目根目录内）
        
        Args:
            path: 要检查的路径
            
        Returns:
            如果路径在项目根目录内则返回True，否则返回False
        """
        try:
            # 解析为绝对路径
            resolved_path = path.resolve()
            
            # 检查路径是否在项目根目录内
            # 使用is_relative_to方法（Python 3.9+）
            if hasattr(resolved_path, 'is_relative_to'):
                return resolved_path.is_relative_to(self.project_root)
            else:
                # 兼容Python 3.8及以下版本
                try:
                    resolved_path.relative_to(self.project_root)
                    return True
                except ValueError:
                    return False
        except Exception:
            # 如果路径解析失败，认为不安全
            return False
        
    def extract_tech_stack(self) -> Dict[str, Any]:
        """
        提取技术栈信息
        
        从以下文件中提取技术栈：
        1. AGENT.md - 项目技术栈说明
        2. requirements.txt - Python依赖
        3. package.json - Node.js依赖（如果存在）
        
        Returns:
            技术栈字典，包含以下键：
            - languages: 编程语言列表
            - frameworks: 框架列表
            - libraries: 库列表
            - tools: 工具列表
            - databases: 数据库列表
        """
        tech_stack = {
            "languages": [],
            "frameworks": [],
            "libraries": [],
            "tools": [],
            "databases": []
        }
        
        # 从AGENT.md提取技术栈
        agent_file = self.project_root / "AGENT.md"
        if agent_file.exists():
            self._extract_from_agent_md(agent_file, tech_stack)
        
        # 从requirements.txt提取Python库
        requirements_file = self.project_root / "requirements.txt"
        if requirements_file.exists():
            libraries = self._parse_requirements_txt(requirements_file)
            tech_stack["libraries"].extend(libraries)
        
        # 从package.json提取Node.js依赖（如果存在）
        package_file = self.project_root / "package.json"
        if package_file.exists():
            self._extract_from_package_json(package_file, tech_stack)
        
        return tech_stack
    
    def _extract_from_agent_md(self, agent_file: Path, tech_stack: Dict[str, Any]) -> None:
        """
        从AGENT.md文件提取技术栈信息
        
        Args:
            agent_file: AGENT.md文件路径
            tech_stack: 技术栈字典（会被修改）
        """
        try:
            content = agent_file.read_text(encoding="utf-8")
            
            # 提取编程语言信息
            language_patterns = [
                r"Python\s+(\d+\.\d+(?:\+)?)",
                r"JavaScript\s*(?:ES\d+)?",
                r"TypeScript\s*(?:v?\d+\.\d+)?",
                r"Java\s+\d+",
                r"Go\s+\d+\.\d+",
                r"Rust\s+\d+\.\d+",
                r"C\+\+\s+\d+",
                r"C#\s+\d+\.\d+"
            ]
            
            for pattern in language_patterns:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    language_name = match.group(0).split()[0]  # 获取语言名称
                    version = match.group(1) if match.groups() else ""
                    
                    tech_stack["languages"].append({
                        "name": language_name,
                        "version": version,
                        "source": "AGENT.md"
                    })
            
            # 提取框架信息
            framework_keywords = ["Django", "Flask", "FastAPI", "React", "Vue", "Angular", 
                                 "Spring", "Express", "Next.js", "Nuxt.js", "Laravel", "Ruby on Rails"]
            
            for keyword in framework_keywords:
                if re.search(rf"\b{keyword}\b", content, re.IGNORECASE):
                    tech_stack["frameworks"].append({
                        "name": keyword,
                        "source": "AGENT.md"
                    })
            
            # 提取工具信息
            tool_keywords = ["Docker", "Kubernetes", "Git", "Jenkins", "GitHub Actions", 
                            "Travis CI", "CircleCI", "Ansible", "Terraform", "AWS", "Azure", "GCP"]
            
            for keyword in tool_keywords:
                if re.search(rf"\b{keyword}\b", content, re.IGNORECASE):
                    tech_stack["tools"].append({
                        "name": keyword,
                        "source": "AGENT.md"
                    })
            
            # 提取数据库信息
            db_keywords = ["MySQL", "PostgreSQL", "MongoDB", "Redis", "SQLite", 
                          "Oracle", "SQL Server", "Cassandra", "Elasticsearch"]
            
            for keyword in db_keywords:
                if re.search(rf"\b{keyword}\b", content, re.IGNORECASE):
                    tech_stack["databases"].append({
                        "name": keyword,
                        "source": "AGENT.md"
                    })
                    
        except Exception as e:
            logger.warning(f"解析AGENT.md文件时出错：{e}")
    
    def _parse_requirements_txt(self, requirements_file: Path) -> List[Dict[str, str]]:
        """
        解析requirements.txt文件
        
        Args:
            requirements_file: requirements.txt文件路径
            
        Returns:
            库信息列表，每个元素包含name和version
        """
        libraries = []
        
        try:
            content = requirements_file.read_text(encoding="utf-8")
            
            # 解析每行依赖
            for line in content.splitlines():
                line = line.strip()
                
                # 跳过空行和注释
                if not line or line.startswith("#"):
                    continue
                
                # 解析依赖名称和版本
                # 支持格式：package==1.0.0, package>=1.0.0, package<=1.0.0, package~=1.0.0
                # 也支持没有版本号的格式：package
                
                # 移除行内注释
                if "#" in line:
                    line = line.split("#")[0].strip()
                
                # 解析包名和版本
                if "==" in line:
                    parts = line.split("==", 1)
                    name = parts[0].strip()
                    version = f"=={parts[1].strip()}"
                elif ">=" in line:
                    parts = line.split(">=", 1)
                    name = parts[0].strip()
                    version = f">={parts[1].strip()}"
                elif "<=" in line:
                    parts = line.split("<=", 1)
                    name = parts[0].strip()
                    version = f"<={parts[1].strip()}"
                elif "~=" in line:
                    parts = line.split("~=", 1)
                    name = parts[0].strip()
                    version = f"~={parts[1].strip()}"
                elif ">" in line and not ">=" in line:
                    parts = line.split(">", 1)
                    name = parts[0].strip()
                    version = f">{parts[1].strip()}"
                elif "<" in line and not "<=" in line:
                    parts = line.split("<", 1)
                    name = parts[0].strip()
                    version = f"<{parts[1].strip()}"
                else:
                    # 没有版本号的情况
                    name = line.strip()
                    version = ""
                
                # 清理包名（可能包含额外字符）
                name = re.sub(r"\[.*\]", "", name)  # 移除可选依赖标记
                name = name.strip()
                
                if name:
                    libraries.append({
                        "name": name,
                        "version": version,
                        "source": "requirements.txt"
                    })
                    
        except Exception as e:
            logger.warning(f"解析requirements.txt文件时出错：{e}")
        
        return libraries
    
    def _extract_from_package_json(self, package_file: Path, tech_stack: Dict[str, Any]) -> None:
        """
        从package.json文件提取Node.js依赖信息
        
        Args:
            package_file: package.json文件路径
            tech_stack: 技术栈字典（会被修改）
        """
        try:
            content = package_file.read_text(encoding="utf-8")
            data = yaml.safe_load(content) if content else {}
            
            if not isinstance(data, dict):
                return
            
            # 提取依赖
            dependencies = data.get("dependencies", {})
            dev_dependencies = data.get("devDependencies", {})
            
            all_deps = {**dependencies, **dev_dependencies}
            
            for name, version in all_deps.items():
                tech_stack["libraries"].append({
                    "name": name,
                    "version": version,
                    "source": "package.json"
                })
            
            # 从package.json提取其他信息
            if "engines" in data:
                engines = data["engines"]
                if isinstance(engines, dict):
                    for engine, version in engines.items():
                        if engine.lower() == "node":
                            tech_stack["languages"].append({
                                "name": "Node.js",
                                "version": version,
                                "source": "package.json"
                            })
            
        except Exception as e:
            logger.warning(f"解析package.json文件时出错：{e}")
    
    def extract_directory_structure(self, max_depth: int = 3) -> Dict[str, Any]:
        """
        提取目录结构信息
        
        Args:
            max_depth: 最大遍历深度
            
        Returns:
            目录结构字典，包含以下键：
            - structure: 目录结构列表
            - summary: 目录统计摘要
        """
        structure = []
        
        def scan_directory(dir_path: Path, current_depth: int) -> List[Dict[str, Any]]:
            """递归扫描目录"""
            if current_depth > max_depth:
                return []
            
            # 检查目录路径是否安全
            if not self._is_safe_path(dir_path):
                logger.warning(f"跳过不安全目录 {dir_path}")
                return []
            
            dir_items = []
            
            try:
                for item in dir_path.iterdir():
                    # 检查项目路径是否安全
                    if not self._is_safe_path(item):
                        logger.warning(f"跳过不安全路径 {item}")
                        continue
                    
                    # 跳过隐藏文件和目录
                    if item.name.startswith("."):
                        continue
                    
                    # 跳过常见虚拟环境目录
                    if item.name in ["__pycache__", "node_modules", ".venv", "venv", "env", ".env"]:
                        continue
                    
                    try:
                        # 获取相对路径（安全，因为我们已经检查了_is_safe_path）
                        relative_path = item.relative_to(self.project_root)
                        
                        if item.is_dir():
                            # 分类目录类型
                            dir_type = self._classify_directory(item)
                            
                            dir_info = {
                                "name": item.name,
                                "type": dir_type,
                                "path": str(relative_path),
                                "is_directory": True,
                                "children": scan_directory(item, current_depth + 1)
                            }
                            dir_items.append(dir_info)
                        else:
                            # 文件信息
                            file_info = {
                                "name": item.name,
                                "type": "file",
                                "path": str(relative_path),
                                "is_directory": False,
                                "size": item.stat().st_size if item.exists() else 0
                            }
                            dir_items.append(file_info)
                    except ValueError as e:
                        # 相对路径转换失败（理论上不应该发生，因为我们已经检查了_is_safe_path）
                        logger.warning(f"无法获取相对路径 {item}: {e}")
                        continue
                        
            except (PermissionError, OSError) as e:
                logger.warning(f"无法访问目录 {dir_path}: {e}")
            
            return dir_items
        
        # 扫描项目根目录
        structure = scan_directory(self.project_root, 0)
        
        # 生成摘要统计
        summary = self._generate_structure_summary(structure)
        
        return {
            "structure": structure,
            "summary": summary
        }
    
    def _classify_directory(self, dir_path: Path) -> str:
        """
        分类目录类型
        
        Args:
            dir_path: 目录路径
            
        Returns:
            目录类型：config, source, test, docs, other
        """
        dir_name = dir_path.name.lower()
        
        # 配置目录
        config_keywords = ["config", "conf", "configuration", "settings", "cfg"]
        if any(keyword in dir_name for keyword in config_keywords):
            return "config"
        
        # 源代码目录
        source_keywords = ["src", "source", "lib", "library", "app", "application", 
                          "backend", "frontend", "client", "server", "api"]
        if any(keyword in dir_name for keyword in source_keywords):
            return "source"
        
        # 测试目录
        test_keywords = ["test", "tests", "spec", "specs", "__tests__", "__specs__"]
        if any(keyword in dir_name for keyword in test_keywords):
            return "test"
        
        # 文档目录
        docs_keywords = ["doc", "docs", "documentation", "wiki", "manual", "guide"]
        if any(keyword in dir_name for keyword in docs_keywords):
            return "docs"
        
        # 数据目录
        data_keywords = ["data", "database", "db", "storage", "files", "assets", "media"]
        if any(keyword in dir_name for keyword in data_keywords):
            return "data"
        
        # 构建目录
        build_keywords = ["build", "dist", "output", "target", "bin", "out"]
        if any(keyword in dir_name for keyword in build_keywords):
            return "build"
        
        # 日志目录
        log_keywords = ["log", "logs"]
        if any(keyword in dir_name for keyword in log_keywords):
            return "log"
        
        return "other"
    
    def _generate_structure_summary(self, structure: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        生成目录结构摘要统计
        
        Args:
            structure: 目录结构列表
            
        Returns:
            摘要统计字典
        """
        summary = {
            "total_directories": 0,
            "total_files": 0,
            "by_type": {
                "config": 0,
                "source": 0,
                "test": 0,
                "docs": 0,
                "data": 0,
                "build": 0,
                "log": 0,
                "other": 0
            }
        }
        
        def count_items(items: List[Dict[str, Any]]) -> None:
            """递归统计项目"""
            for item in items:
                if item["is_directory"]:
                    summary["total_directories"] += 1
                    
                    # 统计目录类型
                    dir_type = item.get("type", "other")
                    if dir_type in summary["by_type"]:
                        summary["by_type"][dir_type] += 1
                    else:
                        summary["by_type"]["other"] += 1
                    
                    # 递归统计子目录
                    if "children" in item:
                        count_items(item["children"])
                else:
                    summary["total_files"] += 1
        
        count_items(structure)
        
        return summary
    
    def extract_constants(self) -> List[Dict[str, Any]]:
        """
        提取常量定义
        
        扫描项目中的所有Python文件（排除测试文件），查找常量定义模式：
        CONST_NAME = value
        
        Returns:
            常量列表，每个元素包含：
            - name: 常量名称
            - value: 常量值
            - file: 文件相对路径
            - line: 行号
        """
        constants = []
        
        # 定义要排除的目录和文件模式
        exclude_dirs = {"__pycache__", ".pytest_cache", "node_modules", ".venv", "venv", "env", ".env"}
        exclude_file_patterns = ["test_", "_test.py", "conftest.py"]
        
        # 递归扫描Python文件
        for python_file in self.project_root.rglob("*.py"):
            # 跳过排除的目录
            if any(exclude_dir in python_file.parts for exclude_dir in exclude_dirs):
                continue
            
            # 跳过测试文件
            file_name = python_file.name
            if any(pattern in file_name for pattern in exclude_file_patterns):
                continue
            
            # 跳过tests目录下的文件
            if "tests" in python_file.parts:
                continue
            
            # 读取文件内容
            try:
                content = python_file.read_text(encoding="utf-8")
                lines = content.splitlines()
                
                # 扫描每一行，查找常量定义
                for line_num, line in enumerate(lines, start=1):
                    line = line.strip()
                    
                    # 跳过空行和注释
                    if not line or line.startswith("#"):
                        continue
                    
                    # 查找常量定义模式：全大写字母、下划线、数字，后面跟着等号
                    # 模式：CONST_NAME = value
                    match = re.match(r'^([A-Z][A-Z0-9_]*)\s*=\s*(.+)$', line)
                    if match:
                        const_name = match.group(1)
                        const_value = match.group(2).strip()
                        
                        # 跳过类定义中的常量（它们会在类内部）
                        # 检查前面几行是否有class关键字
                        is_in_class = False
                        for i in range(max(0, line_num - 5), line_num - 1):
                            if i < len(lines) and "class " in lines[i]:
                                is_in_class = True
                                break
                        
                        # 如果是类内部的常量，我们仍然提取，但标记为类属性
                        if is_in_class:
                            # 检查是否是类属性（缩进级别）
                            if line.startswith("    "):  # 4个空格缩进
                                continue  # 跳过类方法内部的赋值
                        
                        # 清理值（移除行尾注释）
                        if "#" in const_value:
                            const_value = const_value.split("#")[0].strip()
                        
                        # 添加到常量列表
                        constants.append({
                            "name": const_name,
                            "value": const_value,
                            "file": str(python_file.relative_to(self.project_root)),
                            "line": line_num
                        })
                        
            except (UnicodeDecodeError, PermissionError, OSError) as e:
                logger.warning(f"无法读取文件 {python_file}: {e}")
                continue
        
        return constants
    
    def extract_architecture_patterns(self) -> List[Dict[str, Any]]:
        """
        提取架构模式
        
        从代码中推断架构模式，检查src目录是否包含分层架构：
        controllers, services, repositories, models, dtos等
        
        Returns:
            架构模式列表，每个元素包含：
            - name: 模式名称
            - description: 模式描述
            - layers: 检测到的层列表
        """
        patterns = []
        
        # 检查src目录是否存在
        src_dir = self.project_root / "src"
        if not src_dir.exists() or not src_dir.is_dir():
            return patterns
        
        # 扫描src目录下的子目录
        src_subdirs = []
        try:
            for item in src_dir.iterdir():
                if item.is_dir():
                    src_subdirs.append(item.name.lower())
        except (PermissionError, OSError) as e:
            logger.warning(f"无法扫描src目录: {e}")
            return patterns
        
        # 定义分层架构的典型层
        layered_architecture_layers = {
            "controllers": ["controller", "controllers", "api", "web", "rest"],
            "services": ["service", "services", "business", "logic", "usecase"],
            "repositories": ["repository", "repositories", "dao", "data", "persistence"],
            "models": ["model", "models", "entity", "entities", "domain"],
            "dtos": ["dto", "dtos", "transfer", "response", "request"]
        }
        
        # 检测分层架构
        detected_layers = []
        for layer_name, keywords in layered_architecture_layers.items():
            for subdir in src_subdirs:
                if any(keyword in subdir for keyword in keywords):
                    detected_layers.append(layer_name)
                    break
        
        # 如果检测到至少3个不同的层，则认为存在分层架构
        if len(detected_layers) >= 3:
            patterns.append({
                "name": "Layered Architecture",
                "description": f"检测到分层架构，包含以下层: {', '.join(detected_layers)}。"
                               f"这种架构将系统分为不同的关注层，每层有明确的职责。",
                "layers": detected_layers
            })
        
        # 检查是否有其他架构模式
        # 这里可以添加更多架构模式的检测逻辑
        
        return patterns