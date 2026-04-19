#!/usr/bin/env python3
"""
Proto解析器模块

提供proto文件解析功能，支持实体提取和引用检测。
"""

import re
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from pathlib import Path


@dataclass
class ProtoEntity:
    """Proto实体表示"""
    name: str
    type: str  # "message", "enum", "service"
    package: str
    fields: List[Dict[str, str]] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    file_path: str = ""
    
    def __str__(self) -> str:
        return f"{self.type} {self.name} ({len(self.fields)} fields)"


def parse_proto_with_reference(proto_file_path: str) -> List[ProtoEntity]:
    """
    解析proto文件并提取实体信息
    
    Args:
        proto_file_path: proto文件路径
        
    Returns:
        ProtoEntity列表
    """
    entities = []
    
    try:
        # 尝试多种编码
        encodings = ['utf-8', 'gbk', 'latin-1']
        content = None
        for encoding in encodings:
            try:
                with open(proto_file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                break
            except UnicodeDecodeError:
                continue
        
        if content is None:
            print(f"警告: 无法解码文件: {proto_file_path}")
            return []
        
        # 提取package信息
        package_match = re.search(r'package\s+([\w\.]+)\s*;', content)
        package = package_match.group(1) if package_match else ""
        
        # 提取消息定义
        message_pattern = r'message\s+(\w+)\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}'
        for match in re.finditer(message_pattern, content, re.DOTALL):
            message_name = match.group(1)
            message_body = match.group(2)
            
            # 提取字段
            fields = []
            field_pattern = r'(\w+(?:\.\w+)*)\s+(\w+)\s*=\s*(\d+)\s*;'
            for field_match in re.finditer(field_pattern, message_body):
                field_type = field_match.group(1)
                field_name = field_match.group(2)
                field_number = field_match.group(3)
                
                fields.append({
                    'type': field_type,
                    'name': field_name,
                    'number': field_number
                })
            
            # 提取依赖（其他消息类型）
            dependencies = []
            for field in fields:
                field_type = field['type']
                # 如果是消息类型（不是基本类型），则添加为依赖
                basic_types = {'string', 'int32', 'int64', 'float', 'double', 'bool', 'bytes'}
                if field_type not in basic_types and '.' not in field_type:
                    dependencies.append(field_type)
            
            entity = ProtoEntity(
                name=message_name,
                type="message",
                package=package,
                fields=fields,
                dependencies=dependencies,
                file_path=proto_file_path
            )
            entities.append(entity)
        
        # 提取枚举定义
        enum_pattern = r'enum\s+(\w+)\s*\{([^}]+)\}'
        for match in re.finditer(enum_pattern, content, re.DOTALL):
            enum_name = match.group(1)
            enum_body = match.group(2)
            
            # 提取枚举值
            fields = []
            enum_value_pattern = r'(\w+)\s*=\s*(\d+)\s*;'
            for value_match in re.finditer(enum_value_pattern, enum_body):
                value_name = value_match.group(1)
                value_number = value_match.group(2)
                
                fields.append({
                    'type': 'enum_value',
                    'name': value_name,
                    'number': value_number
                })
            
            entity = ProtoEntity(
                name=enum_name,
                type="enum",
                package=package,
                fields=fields,
                file_path=proto_file_path
            )
            entities.append(entity)
        
        # 提取服务定义
        service_pattern = r'service\s+(\w+)\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}'
        for match in re.finditer(service_pattern, content, re.DOTALL):
            service_name = match.group(1)
            service_body = match.group(2)
            
            # 提取RPC方法
            fields = []
            rpc_pattern = r'rpc\s+(\w+)\s*\(([^)]+)\)\s*returns\s*\(([^)]+)\)\s*;'
            for rpc_match in re.finditer(rpc_pattern, service_body):
                method_name = rpc_match.group(1)
                request_type = rpc_match.group(2).strip()
                response_type = rpc_match.group(3).strip()
                
                fields.append({
                    'type': 'rpc',
                    'name': method_name,
                    'request': request_type,
                    'response': response_type
                })
            
            entity = ProtoEntity(
                name=service_name,
                type="service",
                package=package,
                fields=fields,
                file_path=proto_file_path
            )
            entities.append(entity)
    
    except FileNotFoundError:
        print(f"警告: 文件不存在: {proto_file_path}")
    except Exception as e:
        print(f"解析proto文件时出错 {proto_file_path}: {e}")
    
    return entities


def extract_proto_references(proto_file_path: str) -> Set[str]:
    """
    提取proto文件中的import引用
    
    Args:
        proto_file_path: proto文件路径
        
    Returns:
        引用的proto文件路径集合
    """
    references = set()
    
    try:
        # 尝试多种编码
        encodings = ['utf-8', 'gbk', 'latin-1']
        content = None
        for encoding in encodings:
            try:
                with open(proto_file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                break
            except UnicodeDecodeError:
                continue
        
        if content is None:
            print(f"警告: 无法解码文件: {proto_file_path}")
            return []
        
        # 提取import语句
        import_pattern = r'import\s+"([^"]+)"\s*;'
        for match in re.finditer(import_pattern, content):
            import_path = match.group(1)
            references.add(import_path)
    
    except FileNotFoundError:
        print(f"警告: 文件不存在: {proto_file_path}")
    except Exception as e:
        print(f"提取proto引用时出错 {proto_file_path}: {e}")
    
    return references


def analyze_proto_dependencies(proto_file_path: str) -> Dict[str, List[str]]:
    """
    分析proto文件的依赖关系
    
    Args:
        proto_file_path: proto文件路径
        
    Returns:
        依赖关系字典
    """
    entities = parse_proto_with_reference(proto_file_path)
    references = extract_proto_references(proto_file_path)
    
    # 构建依赖图
    dependencies = {
        'internal': {},  # 内部消息之间的依赖
        'external': list(references)  # 外部proto引用
    }
    
    for entity in entities:
        if entity.dependencies:
            dependencies['internal'][entity.name] = entity.dependencies
    
    return dependencies


if __name__ == "__main__":
    # 测试代码
    import sys
    
    if len(sys.argv) > 1:
        proto_file = sys.argv[1]
        print(f"解析文件: {proto_file}")
        
        entities = parse_proto_with_reference(proto_file)
        print(f"找到 {len(entities)} 个实体:")
        for entity in entities:
            print(f"  - {entity}")
            if entity.fields:
                print(f"    字段: {len(entity.fields)} 个")
        
        references = extract_proto_references(proto_file)
        if references:
            print(f"引用: {', '.join(references)}")
    else:
        print("用法: python proto_parser.py <proto_file>")