#!/usr/bin/env python3
"""SDD Grep Tool - 按需加载上下文"""

import subprocess
import argparse
from pathlib import Path
from typing import List, Optional
import yaml


def sdd_grep(
    keywords: str,
    files: List[str],
    context_lines: int = 10,
    output_file: Optional[str] = None
) -> List[str]:
    """grep 关键词并返回上下文"""
    
    # 过滤存在的文件
    existing_files = [f for f in files if Path(f).exists()]
    if not existing_files:
        return []
    
    # 构建 grep 命令
    cmd = ['grep', '-C', str(context_lines), keywords] + existing_files
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        lines = result.stdout.split('\n') if result.stdout else []
        
        # 可选：保存到文件
        if output_file:
            Path(output_file).write_text(result.stdout)
        
        return lines
    except subprocess.TimeoutExpired:
        return ['[Timeout] grep took too long']
    except Exception as e:
        return [f'[Error] {str(e)}']


def sdd_grep_from_index(
    keywords: str, 
    index_file: str = 'sdd-index.yaml',
    context_lines: int = 10
) -> List[str]:
    """从 sdd-index.yaml 读取配置并执行 grep"""
    
    # 读取 index
    index_path = Path(index_file)
    if not index_path.exists():
        return ['[Error] sdd-index.yaml not found']
    
    try:
        index = yaml.safe_load(index_path.read_text(encoding='utf-8'))
    except Exception as e:
        return [f'[Error] Failed to parse sdd-index.yaml: {e}']
    
    # 收集所有 source 文件
    files = []
    for rel in index.get('relationships', []):
        for src in rel.get('sources', []):
            files.append(src['file'])
    
    # 去重
    files = list(set(files))
    
    if not files:
        return ['[Warning] No files found in sdd-index.yaml']
    
    # 执行 grep
    results = []
    for kw in keywords.split(','):
        kw = kw.strip()
        if kw:
            results.append(f'=== Searching: {kw} ===')
            results.extend(sdd_grep(kw, files, context_lines))
    
    return results


def main():
    parser = argparse.ArgumentParser(description='SDD Grep Tool')
    parser.add_argument('keywords', help='Keywords to search')
    parser.add_argument('--files', help='Comma-separated files to search')
    parser.add_argument('--index', default='sdd-index.yaml', help='Index file')
    parser.add_argument('--context', type=int, default=10, help='Context lines')
    parser.add_argument('--output', help='Output file')
    
    args = parser.parse_args()
    
    if args.files:
        # 使用指定的文件
        files = args.files.split(',')
        results = sdd_grep(args.keywords, files, args.context, args.output)
    else:
        # 从 index 读取
        results = sdd_grep_from_index(args.keywords, args.index, args.context)
    
    for line in results:
        print(line)
    
    if args.output:
        print(f'\n[Saved to {args.output}]')


if __name__ == '__main__':
    main()