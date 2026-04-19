#!/usr/bin/env python3
"""domain-knowledge.md生成脚本"""
import argparse
from pathlib import Path
import sys

# 添加src目录到路径
src_dir = Path(__file__).parent.parent / "src"
if src_dir.exists():
    sys.path.insert(0, str(src_dir.parent))

try:
    from src.domain_knowledge_generator import DomainKnowledgeGenerator
except ImportError:
    print("Error: Could not import DomainKnowledgeGenerator. Make sure src/ directory exists.")
    sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="生成domain-knowledge.md")
    parser.add_argument("project_path", help="项目根目录路径")
    parser.add_argument("-c", "--config", help="配置文件路径")
    parser.add_argument("-o", "--output", help="输出文件路径", default="domain-knowledge-generated.md")
    
    args = parser.parse_args()
    
    project_path = Path(args.project_path)
    if not project_path.exists():
        print(f"Error: Project path does not exist: {project_path}")
        sys.exit(1)
    
    generator = DomainKnowledgeGenerator()
    
    try:
        markdown = generator.generate(
            project_path=str(project_path),
            config_path=args.config
        )
        
        output_path = Path(args.output)
        output_path.write_text(markdown, encoding="utf-8")
        
        print(f"Successfully generated domain-knowledge.md at: {output_path}")
        print(f"Generated {len(markdown)} characters")
        
    except Exception as e:
        print(f"Error generating domain-knowledge: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()