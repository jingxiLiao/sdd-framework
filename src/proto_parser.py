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
    referenced: bool = False
    fields: List[Dict] = None
    
    def __str__(self) -> str:
        return f"{self.type} {self.name} (referenced: {self.referenced})"


def parse_proto_with_reference(
    proto_content: str,
    design_doc_content: Optional[str] = None
) -> Dict:
    """
    解析proto内容并标记被引用的实体
    
    Args:
        proto_content: proto内容字符串
        design_doc_content: 设计文档内容（可选）
        
    Returns:
        包含实体和元数据的字典
    """
    entities = []
    
    try:
        # 提取被引用的实体名称
        referenced_names = set()
        if design_doc_content:
            referenced_names = extract_proto_references(design_doc_content)
        
        # 提取消息定义
        message_pattern = r'message\s+(\w+)\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}'
        for match in re.finditer(message_pattern, proto_content, re.DOTALL):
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
            
            # 检查是否被引用
            referenced = message_name in referenced_names
            
            entity = ProtoEntity(
                name=message_name,
                type="message",
                referenced=referenced,
                fields=fields if fields else None
            )
            entities.append(entity)
        
        # 提取枚举定义
        enum_pattern = r'enum\s+(\w+)\s*\{([^}]+)\}'
        for match in re.finditer(enum_pattern, proto_content, re.DOTALL):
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
            
            # 检查是否被引用
            referenced = enum_name in referenced_names
            
            entity = ProtoEntity(
                name=enum_name,
                type="enum",
                referenced=referenced,
                fields=fields if fields else None
            )
            entities.append(entity)
        
        # 提取服务定义
        service_pattern = r'service\s+(\w+)\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}'
        for match in re.finditer(service_pattern, proto_content, re.DOTALL):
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
            
            # 检查是否被引用
            referenced = service_name in referenced_names
            
            entity = ProtoEntity(
                name=service_name,
                type="service",
                referenced=referenced,
                fields=fields if fields else None
            )
            entities.append(entity)
    
    except Exception as e:
        print(f"解析proto内容时出错: {e}")
    
    # 返回字典格式
    return {
        "entities": [entity.__dict__ for entity in entities],
        "metadata": {
            "total_entities": len(entities),
            "referenced_entities": sum(1 for e in entities if e.referenced)
        }
    }


def extract_proto_references(design_doc: str) -> Set[str]:
    """从design_doc.md中提取引用的proto元素"""
    references = set()
    if not design_doc:
        return references
    
    # 1. 消息名提取（反引号中的名称）
    backtick_pattern = r'`(\w+)`'
    for match in re.finditer(backtick_pattern, design_doc):
        references.add(match.group(1))
    
    # 2. 继承关系描述匹配
    # 如"BaseDeviceParams (1) ──继承──→ MotorController"
    inheritance_pattern = r'(\w+)\s*\([^)]+\)\s*[─\-]+\s*[^→]*→\s*(\w+)'
    for match in re.finditer(inheritance_pattern, design_doc):
        references.add(match.group(1))
        references.add(match.group(2))
    
    return references





if __name__ == "__main__":
    # 测试代码
    import sys
    
    if len(sys.argv) > 1:
        proto_file = sys.argv[1]
        print(f"解析文件: {proto_file}")
        
        try:
            # 读取proto文件内容
            encodings = ['utf-8', 'gbk', 'latin-1']
            content = None
            for encoding in encodings:
                try:
                    with open(proto_file, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if content:
                result = parse_proto_with_reference(content)
                print(f"找到 {result['metadata']['total_entities']} 个实体:")
                for entity_dict in result['entities']:
                    entity = ProtoEntity(**entity_dict)
                    print(f"  - {entity}")
                    if entity.fields:
                        print(f"    字段: {len(entity.fields)} 个")
                
                print(f"被引用的实体: {result['metadata']['referenced_entities']} 个")
        except Exception as e:
            print(f"错误: {e}")
    else:
        print("用法: python proto_parser.py <proto_file>")