#!/usr/bin/env python3
"""
领域知识生成器

从项目文件中提取领域知识，并生成完整的domain-knowledge.md文档。
"""

import yaml
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any

try:
    from .domain_knowledge_extractor import DomainKnowledgeExtractor
except ImportError:
    # 在测试环境中可能需要直接导入
    from domain_knowledge_extractor import DomainKnowledgeExtractor

# 创建模块级别的logger
logger = logging.getLogger(__name__)


class DomainKnowledgeGenerator:
    """领域知识生成器"""
    
    def __init__(self) -> None:
        """初始化生成器"""
        self.extractor = None
    
    def generate(self, project_path: str, config_path: Optional[str] = None) -> str:
        """
        生成领域知识文档
        
        Args:
            project_path: 项目根目录路径
            config_path: 可选配置文件路径
            
        Returns:
            生成的markdown文档字符串
        """
        project_root = Path(project_path)
        
        # 1. 创建DomainKnowledgeExtractor实例
        self.extractor = DomainKnowledgeExtractor(project_root)
        
        # 2. 调用所有提取方法
        tech_stack = self.extractor.extract_tech_stack()
        architecture_patterns = self.extractor.extract_architecture_patterns()
        dir_structure = self.extractor.extract_directory_structure(max_depth=3)
        constants = self.extractor.extract_constants()
        
        # 3. 加载用户配置（如果提供了config_path）
        user_config = {}
        if config_path:
            try:
                config_file = Path(config_path)
                if config_file.exists():
                    with open(config_file, 'r', encoding='utf-8') as f:
                        user_config = yaml.safe_load(f) or {}
            except yaml.YAMLError as e:
                logger.warning(f"配置文件YAML格式错误：{e}")
            except (FileNotFoundError, PermissionError) as e:
                logger.warning(f"无法访问配置文件：{e}")
            except Exception as e:
                logger.warning(f"加载配置文件时发生未预期错误：{e}")
        
        # 4. 调用_generate_markdown生成markdown内容
        markdown = self._generate_markdown(
            project_root=project_root,
            tech_stack=tech_stack,
            architecture_patterns=architecture_patterns,
            dir_structure=dir_structure,
            constants=constants,
            user_config=user_config
        )
        
        # 5. 返回markdown字符串
        return markdown
    
    def _generate_markdown(self, **kwargs) -> str:
        """
        生成完整的markdown文档
        
        Args:
            **kwargs: 包含以下参数：
                - project_root: 项目根目录路径
                - tech_stack: 技术栈信息
                - architecture_patterns: 架构模式信息
                - dir_structure: 目录结构信息
                - constants: 常量定义信息
                - user_config: 用户配置信息
                
        Returns:
            生成的markdown文档字符串
        """
        project_root = kwargs.get("project_root", Path("."))
        tech_stack = kwargs.get("tech_stack", {})
        architecture_patterns = kwargs.get("architecture_patterns", [])
        dir_structure = kwargs.get("dir_structure", {})
        constants = kwargs.get("constants", [])
        user_config = kwargs.get("user_config", {})
        
        # 获取项目名称
        project_name = project_root.name
        
        # 开始构建markdown
        lines = []
        
        # 1. 标题和元信息
        lines.append(f"# domain-knowledge.md — {project_name}领域知识库")
        lines.append("")
        lines.append("> 领域: 自动提取的领域知识")
        lines.append("> 维护者: 领域知识提取器（自动生成）")
        lines.append("")
        
        # 2. 技术栈约束
        lines.append("## 1. 技术栈约束")
        lines.append("")
        
        # 检查是否有任何技术栈信息
        has_tech_info = False
        
        # 编程语言
        languages = tech_stack.get("languages", [])
        # 框架
        frameworks = tech_stack.get("frameworks", [])
        # 库
        libraries = tech_stack.get("libraries", [])
        # 工具
        tools = tech_stack.get("tools", [])
        # 数据库
        databases = tech_stack.get("databases", [])
        
        if languages or frameworks or libraries or tools or databases:
            has_tech_info = True
            lines.append("| 维度 | 约束 |")
            lines.append("|------|------|")
            
            if languages:
                lang_info = []
                for lang in languages[:3]:  # 只显示前3种语言
                    name = lang.get("name", "")
                    version = lang.get("version", "")
                    if version:
                        lang_info.append(f"{name} {version}")
                    else:
                        lang_info.append(name)
                if lang_info:
                    lines.append(f"| 语言 | {', '.join(lang_info)} |")
            
            if frameworks:
                framework_names = [fw.get("name", "") for fw in frameworks[:5]]  # 只显示前5个框架
                if framework_names:
                    lines.append(f"| 框架 | {', '.join(framework_names)} |")
            
            if libraries:
                # 按来源分组
                lib_by_source = {}
                for lib in libraries:
                    source = lib.get("source", "unknown")
                    if source not in lib_by_source:
                        lib_by_source[source] = []
                    name = lib.get("name", "")
                    version = lib.get("version", "")
                    if version:
                        lib_by_source[source].append(f"{name}{version}")
                    else:
                        lib_by_source[source].append(name)
                
                for source, libs in lib_by_source.items():
                    if libs:
                        lines.append(f"| {source}依赖 | {', '.join(libs[:5])} |")  # 只显示前5个
            
            if tools:
                tool_names = [tool.get("name", "") for tool in tools[:5]]  # 只显示前5个工具
                if tool_names:
                    lines.append(f"| 工具 | {', '.join(tool_names)} |")
            
            if databases:
                db_names = [db.get("name", "") for db in databases[:5]]  # 只显示前5个数据库
                if db_names:
                    lines.append(f"| 数据库 | {', '.join(db_names)} |")
        
        if not has_tech_info:
            lines.append("未检测到明确的技术栈约束。")
        
        lines.append("")
        
        # 3. 架构模式
        lines.append("## 2. 架构模式")
        lines.append("")
        
        if architecture_patterns:
            for pattern in architecture_patterns:
                name = pattern.get("name", "未知模式")
                description = pattern.get("description", "")
                layers = pattern.get("layers", [])
                
                lines.append(f"### {name}")
                lines.append("")
                lines.append(f"{description}")
                lines.append("")
                
                if layers:
                    lines.append("检测到的层：")
                    for layer in layers:
                        lines.append(f"- {layer}")
                    lines.append("")
        else:
            lines.append("未检测到明确的架构模式。")
            lines.append("")
        
        # 4. 目录结构
        lines.append("## 3. 目录结构")
        lines.append("")
        
        structure_info = dir_structure.get("structure", [])
        summary = dir_structure.get("summary", {})
        
        if structure_info:
            # 显示目录树（前10个目录）
            lines.append("```")
            self._format_directory_tree(structure_info, lines, max_items=10)
            lines.append("```")
            lines.append("")
            
            # 显示摘要统计
            if summary:
                lines.append("**目录统计摘要：**")
                lines.append("")
                lines.append(f"- 总目录数: {summary.get('total_directories', 0)}")
                lines.append(f"- 总文件数: {summary.get('total_files', 0)}")
                lines.append("")
                
                by_type = summary.get('by_type', {})
                if by_type:
                    lines.append("按类型统计：")
                    for type_name, count in by_type.items():
                        if count > 0:
                            lines.append(f"  - {type_name}: {count}")
        else:
            lines.append("无法提取目录结构信息。")
            lines.append("")
        
        # 5. 常量定义
        lines.append("## 4. 常量定义")
        lines.append("")
        
        if constants:
            # 只显示前10个常量
            display_constants = constants[:10]
            
            lines.append("| 常量名 | 值 | 文件 | 行号 |")
            lines.append("|--------|----|------|------|")
            
            for const in display_constants:
                name = const.get("name", "")
                value = const.get("value", "")
                file_path = const.get("file", "")
                line = const.get("line", 0)
                
                # 截断过长的值
                if len(value) > 50:
                    value = value[:47] + "..."
                
                lines.append(f"| {name} | `{value}` | {file_path} | {line} |")
            
            if len(constants) > 10:
                lines.append("")
                lines.append(f"*注：共检测到 {len(constants)} 个常量，此处仅显示前10个。*")
        else:
            lines.append("未检测到常量定义。")
            lines.append("")
        
        # 6. 用户配置（如果有）
        if user_config:
            lines.append("## 5. 用户配置")
            lines.append("")
            lines.append("```yaml")
            lines.append(yaml.dump(user_config, default_flow_style=False, allow_unicode=True))
            lines.append("```")
            lines.append("")
        
        # 7. 生成信息
        lines.append("---")
        lines.append("")
        lines.append("*本文档由SDD渐进式披露框架的领域知识生成器自动生成。*")
        
        return "\n".join(lines)
    
    def _format_directory_tree(self, items: List[Dict[str, Any]], lines: List[str], 
                              prefix: str = "", max_items: int = 10, 
                              current_count: int = 0) -> int:
        """
        格式化目录树
        
        Args:
            items: 目录项列表
            lines: 输出行列表
            prefix: 前缀字符串
            max_items: 最大显示项数
            current_count: 当前已显示项数
            
        Returns:
            更新后的已显示项数
        """
        if current_count >= max_items:
            lines.append(f"{prefix}... (更多)")
            return current_count
        
        # 排序：目录在前，文件在后
        sorted_items = sorted(items, key=lambda x: (not x.get("is_directory", False), x.get("name", "")))
        
        for i, item in enumerate(sorted_items):
            if current_count >= max_items:
                lines.append(f"{prefix}... (更多)")
                return current_count
            
            name = item.get("name", "")
            is_directory = item.get("is_directory", False)
            item_type = item.get("type", "")
            
            # 确定前缀符号
            is_last = (i == len(sorted_items) - 1)
            connector = "└── " if is_last else "├── "
            
            # 添加类型标记
            type_marker = ""
            if item_type and item_type != "other":
                type_marker = f" [{item_type}]"
            
            lines.append(f"{prefix}{connector}{name}{type_marker}")
            current_count += 1
            
            # 如果是目录且有子项，递归处理
            if is_directory and "children" in item:
                children = item["children"]
                if children:
                    child_prefix = prefix + ("    " if is_last else "│   ")
                    current_count = self._format_directory_tree(
                        children, lines, child_prefix, max_items, current_count
                    )
        
        return current_count