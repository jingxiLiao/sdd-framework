#!/usr/bin/env python3
"""
分析SDD文档结构
"""

from pathlib import Path
import re

def analyze_sdd_structure(file_path: str):
    """分析SDD文档结构"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    print(f"文档总行数: {len(lines)}")
    
    # 分析章节结构
    sections = []
    current_section = None
    current_subsection = None
    line_counts = {}
    
    for i, line in enumerate(lines, 1):
        line = line.rstrip()
        
        # 检测章节标题
        if line.startswith('# '):
            sections.append(('main', line, i))
        elif line.startswith('## '):
            sections.append(('section', line, i))
            current_section = line
            current_subsection = None
        elif line.startswith('### '):
            sections.append(('subsection', line, i))
            current_subsection = line
        elif line.startswith('#### '):
            sections.append(('subsubsection', line, i))
    
    # 打印章节结构
    print("\n章节结构:")
    indent = ''
    for level, title, line_num in sections:
        if level == 'main':
            print(f"{line_num:4d}: {title}")
            indent = ''
        elif level == 'section':
            print(f"{line_num:4d}:   {title}")
            indent = '    '
        elif level == 'subsection':
            print(f"{line_num:4d}:     {title}")
            indent = '      '
        elif level == 'subsubsection':
            print(f"{line_num:4d}:       {title}")
            indent = '        '
    
    # 计算各章节行数
    print("\n主要章节统计:")
    section_pattern = re.compile(r'^##\s+(.+?)\s*$')
    current_section = None
    section_start = 0
    
    for i, line in enumerate(lines, 1):
        if line.startswith('## '):
            if current_section:
                section_lines = i - section_start - 1
                print(f"  {current_section}: {section_lines} 行")
            
            match = section_pattern.match(line)
            if match:
                current_section = match.group(1)
                section_start = i
    
    # 最后一部分
    if current_section:
        section_lines = len(lines) - section_start + 1
        print(f"  {current_section}: {section_lines} 行")
    
    # 分析内容密度
    code_blocks = re.findall(r'```[\s\S]*?```', content)
    code_lines = sum(len(block.split('\n')) for block in code_blocks)
    
    tables = re.findall(r'\|.*?\|', content)
    table_count = len([t for t in tables if '---' not in t])
    
    print(f"\n内容分析:")
    print(f"  代码块: {len(code_blocks)} 个，约 {code_lines} 行")
    print(f"  表格: {table_count} 个")
    print(f"  纯文本行: {len(lines) - code_lines} 行")
    
    # 建议
    print(f"\n优化建议:")
    if len(lines) < 800:
        print(f"  1. 文档较短 ({len(lines)} 行)，建议扩展以下内容:")
        print(f"     - 添加更多实现细节和设计决策")
        print(f"     - 扩展异常处理策略")
        print(f"     - 添加性能优化建议")
        print(f"     - 提供更多配置示例")
    elif len(lines) < 1500:
        print(f"  2. 文档长度适中 ({len(lines)} 行)，适合大多数模块")
    else:
        print(f"  3. 文档非常详细 ({len(lines)} 行)，适合复杂模块")
    
    if len(code_blocks) < 5:
        print(f"  4. 代码示例较少，建议添加更多接口实现示例")
    
    if table_count < 10:
        print(f"  5. 表格较少，建议用表格展示更多结构化信息")

if __name__ == '__main__':
    file_path = Path(__file__).parent / 'param_table_manager' / 'param_table_manager-spec.md'
    if file_path.exists():
        analyze_sdd_structure(str(file_path))
    else:
        print(f"文件不存在: {file_path}")
        print("可用文件:")
        for f in (Path(__file__).parent / 'param_table_manager').glob('*.md'):
            print(f"  - {f.name}")