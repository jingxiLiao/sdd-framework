#!/usr/bin/env python3
"""domain-knowledge.md生成脚本"""
import argparse
from pathlib import Path
import sys
import yaml
import logging

def import_domain_knowledge_generator():
    """
    安全导入DomainKnowledgeGenerator
    
    尝试多种导入方式，避免修改sys.path导致冲突
    """
    # 方法1：尝试从当前包的src目录导入
    try:
        # 将项目根目录添加到sys.path（临时）
        project_root = Path(__file__).parent.parent
        src_dir = project_root / "src"
        
        if src_dir.exists():
            # 临时添加，避免永久修改sys.path
            original_sys_path = sys.path.copy()
            try:
                sys.path.insert(0, str(project_root))
                from src.domain_knowledge_generator import DomainKnowledgeGenerator
                return DomainKnowledgeGenerator
            finally:
                # 恢复原始sys.path
                sys.path = original_sys_path
    except ImportError:
        pass
    
    # 方法2：尝试直接导入（如果已经在PYTHONPATH中）
    try:
        from domain_knowledge_generator import DomainKnowledgeGenerator
        return DomainKnowledgeGenerator
    except ImportError:
        pass
    
    # 方法3：尝试相对导入（如果脚本在正确的位置运行）
    try:
        # 添加src目录到路径
        src_dir = Path(__file__).parent.parent / "src"
        if src_dir.exists():
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                "domain_knowledge_generator",
                src_dir / "domain_knowledge_generator.py"
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.DomainKnowledgeGenerator
    except Exception:
        pass
    
    # 所有方法都失败
    raise ImportError(
        "Could not import DomainKnowledgeGenerator. "
        "Make sure:\n"
        "1. The script is run from the project root directory\n"
        "2. The src/ directory exists and contains domain_knowledge_generator.py\n"
        "3. Or install the package with 'pip install -e .'"
    )

# 导入DomainKnowledgeGenerator
try:
    DomainKnowledgeGenerator = import_domain_knowledge_generator()
except ImportError as e:
    print(f"Error: {e}")
    sys.exit(1)

def setup_logging(verbose: bool = False) -> logging.Logger:
    """设置日志配置"""
    # 创建logger
    logger = logging.getLogger("domain_knowledge_generator")
    
    # 设置日志级别
    level = logging.DEBUG if verbose else logging.INFO
    logger.setLevel(level)
    
    # 创建控制台handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    
    # 创建格式器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    # 添加handler到logger
    logger.addHandler(console_handler)
    
    return logger

def main():
    parser = argparse.ArgumentParser(description="生成domain-knowledge.md")
    parser.add_argument("project_path", help="项目根目录路径")
    parser.add_argument("-c", "--config", help="配置文件路径")
    parser.add_argument("-o", "--output", help="输出文件路径", default="domain-knowledge-generated.md")
    parser.add_argument("-v", "--verbose", action="store_true", help="详细输出模式")
    
    args = parser.parse_args()
    
    # 设置日志
    logger = setup_logging(args.verbose)
    logger.info("开始生成domain-knowledge.md")
    
    project_path = Path(args.project_path)
    
    # 路径安全检查
    try:
        # 解析路径为绝对路径
        project_path = project_path.resolve()
        logger.debug(f"解析后的项目路径: {project_path}")
        
        # 检查路径是否存在
        if not project_path.exists():
            logger.error(f"项目路径不存在: {project_path}")
            sys.exit(1)
            
        # 检查是否为目录
        if not project_path.is_dir():
            logger.error(f"项目路径不是目录: {project_path}")
            sys.exit(1)
            
        # 防止路径遍历攻击：检查路径是否包含父目录引用
        if ".." in str(project_path):
            logger.error(f"项目路径包含父目录引用: {project_path}")
            sys.exit(1)
            
        logger.info(f"项目路径验证通过: {project_path}")
        
    except Exception as e:
        logger.error(f"验证项目路径时出错: {e}", exc_info=args.verbose)
        sys.exit(1)
    
    generator = DomainKnowledgeGenerator()
    
    try:
        logger.info("开始生成领域知识文档")
        if args.config:
            logger.debug(f"使用配置文件: {args.config}")
        
        markdown = generator.generate(
            project_path=str(project_path),
            config_path=args.config
        )
        
        output_path = Path(args.output)
        output_path.write_text(markdown, encoding="utf-8")
        
        logger.info(f"成功生成domain-knowledge.md: {output_path}")
        logger.info(f"生成字符数: {len(markdown)}")
        
    except (ValueError, FileNotFoundError, PermissionError) as e:
        # 特定异常：参数错误、文件不存在、权限错误
        logger.error(f"参数错误: {e}")
        logger.error("请检查项目路径和权限")
        sys.exit(1)
    except yaml.YAMLError as e:
        # YAML解析错误
        logger.error(f"YAML配置文件解析错误: {e}")
        sys.exit(1)
    except ImportError as e:
        # 导入错误
        logger.error(f"导入模块错误: {e}")
        logger.error("请确保所有依赖已安装")
        sys.exit(1)
    except OSError as e:
        # 操作系统错误（文件IO等）
        logger.error(f"文件访问错误: {e}")
        sys.exit(1)
    except Exception as e:
        # 其他未预期的错误
        logger.error(f"生成领域知识时发生未预期错误: {e}", exc_info=args.verbose)
        logger.error(f"错误类型: {type(e).__name__}")
        sys.exit(1)

if __name__ == "__main__":
    main()