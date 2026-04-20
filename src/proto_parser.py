#!/usr/bin/env python3
"""
Proto解析器模块

提供proto文件解析功能，支持实体提取和引用检测。
"""

import re
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, TypedDict, Any
from pathlib import Path


# 预编译正则表达式常量
_MESSAGE_PATTERN = re.compile(r'message\s+(\w+)\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}', re.DOTALL)
_ENUM_PATTERN = re.compile(r'enum\s+(\w+)\s*\{([^}]+)\}', re.DOTALL)
_SERVICE_PATTERN = re.compile(r'service\s+(\w+)\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}', re.DOTALL)
# 改进的字段模式，支持repeated、optional、map等修饰符
_FIELD_PATTERN = re.compile(r'\s*(repeated|optional|map<\w+,\s*\w+>)?\s*(\w+(?:\.\w+)*)\s+(\w+)\s*=\s*(\d+)\s*;')
_ENUM_VALUE_PATTERN = re.compile(r'(\w+)\s*=\s*(\d+)\s*;')
_RPC_PATTERN = re.compile(r'rpc\s+(\w+)\s*\(([^)]+)\)\s*returns\s*\(([^)]+)\)\s*;')

# 设计文档引用提取正则表达式
_BACKTICK_PATTERN = re.compile(r'`(\w+)`')
_INHERITANCE_PATTERN = re.compile(r'(\w+)\s*\([^)]+\)\s*[─\-]+\s*[^→]*→\s*(\w+)')


@dataclass
class ProtoEntity:
    """Proto实体表示"""
    name: str
    type: str  # "message", "enum", "service"
    referenced: bool = False
    fields: List[Dict] = field(default_factory=list)
    
    def __str__(self) -> str:
        return f"{self.type} {self.name} (referenced: {self.referenced})"


class ProtoParseResult(TypedDict):
    """Proto解析结果类型定义"""
    entities: List[Dict[str, Any]]
    metadata: Dict[str, int]


def _parse_messages(proto_content: str, referenced_names: Set[str]) -> List[ProtoEntity]:
    """解析proto中的消息定义
    
    Args:
        proto_content: proto内容字符串
        referenced_names: 被引用的实体名称集合
        
    Returns:
        消息实体列表
    """
    entities = []
    
    for match in _MESSAGE_PATTERN.finditer(proto_content):
        message_name = match.group(1)
        message_body = match.group(2)
        
        # 提取字段
        fields = []
        for field_match in _FIELD_PATTERN.finditer(message_body):
            modifier = field_match.group(1) or ""
            field_type = field_match.group(2)
            field_name = field_match.group(3)
            field_number = field_match.group(4)
            
            field_info = {
                'type': field_type,
                'name': field_name,
                'number': field_number
            }
            
            # 添加修饰符信息
            if modifier:
                if modifier == 'repeated':
                    field_info['repeated'] = True
                elif modifier == 'optional':
                    field_info['optional'] = True
                elif modifier.startswith('map<'):
                    field_info['map'] = True
                    # 提取map的键值类型
                    map_match = re.search(r'map<(\w+),\s*(\w+)>', modifier)
                    if map_match:
                        field_info['key_type'] = map_match.group(1)
                        field_info['value_type'] = map_match.group(2)
            
            fields.append(field_info)
        
        # 提取嵌套消息和枚举
        nested_entities = []
        nested_messages = _extract_nested_messages(message_body)
        nested_enums = _extract_nested_enums(message_body)
        
        # 将嵌套实体添加到字段中以便引用检测
        for nested in nested_messages + nested_enums:
            nested_entity = ProtoEntity(
                name=f"{message_name}.{nested['name']}",
                type=nested['type'],
                referenced=False,  # 嵌套实体默认不被引用
                fields=nested.get('fields', [])
            )
            nested_entities.append(nested_entity)
        
        # 检查是否被引用
        referenced = message_name in referenced_names
        
        entity = ProtoEntity(
            name=message_name,
            type="message",
            referenced=referenced,
            fields=fields
        )
        entities.append(entity)
        
        # 添加嵌套实体
        entities.extend(nested_entities)
    
    return entities


def _parse_enums(proto_content: str, referenced_names: Set[str]) -> List[ProtoEntity]:
    """解析proto中的枚举定义
    
    Args:
        proto_content: proto内容字符串
        referenced_names: 被引用的实体名称集合
        
    Returns:
        枚举实体列表
    """
    entities = []
    
    for match in _ENUM_PATTERN.finditer(proto_content):
        enum_name = match.group(1)
        enum_body = match.group(2)
        
        # 提取枚举值
        fields = []
        for value_match in _ENUM_VALUE_PATTERN.finditer(enum_body):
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
            fields=fields
        )
        entities.append(entity)
    
    return entities


def _parse_services(proto_content: str, referenced_names: Set[str]) -> List[ProtoEntity]:
    """解析proto中的服务定义
    
    Args:
        proto_content: proto内容字符串
        referenced_names: 被引用的实体名称集合
        
    Returns:
        服务实体列表
    """
    entities = []
    
    for match in _SERVICE_PATTERN.finditer(proto_content):
        service_name = match.group(1)
        service_body = match.group(2)
        
        # 提取RPC方法
        fields = []
        for rpc_match in _RPC_PATTERN.finditer(service_body):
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
            fields=fields
        )
        entities.append(entity)
    
    return entities


def _extract_nested_messages(message_body: str) -> List[Dict]:
    """从消息体中提取嵌套消息定义
    
    Args:
        message_body: 消息体内容
        
    Returns:
        嵌套消息列表
    """
    nested_messages = []
    
    # 查找嵌套的消息定义
    nested_pattern = re.compile(r'message\s+(\w+)\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}', re.DOTALL)
    
    for match in nested_pattern.finditer(message_body):
        nested_name = match.group(1)
        nested_body = match.group(2)
        
        # 提取嵌套消息的字段
        nested_fields = []
        for field_match in _FIELD_PATTERN.finditer(nested_body):
            modifier = field_match.group(1) or ""
            field_type = field_match.group(2)
            field_name = field_match.group(3)
            field_number = field_match.group(4)
            
            field_info = {
                'type': field_type,
                'name': field_name,
                'number': field_number
            }
            
            if modifier:
                if modifier == 'repeated':
                    field_info['repeated'] = True
                elif modifier == 'optional':
                    field_info['optional'] = True
                elif modifier.startswith('map<'):
                    field_info['map'] = True
            
            nested_fields.append(field_info)
        
        nested_messages.append({
            'name': nested_name,
            'type': 'nested_message',
            'fields': nested_fields
        })
    
    return nested_messages


def _extract_nested_enums(message_body: str) -> List[Dict]:
    """从消息体中提取嵌套枚举定义
    
    Args:
        message_body: 消息体内容
        
    Returns:
        嵌套枚举列表
    """
    nested_enums = []
    
    # 查找嵌套的枚举定义
    nested_pattern = re.compile(r'enum\s+(\w+)\s*\{([^}]+)\}', re.DOTALL)
    
    for match in nested_pattern.finditer(message_body):
        enum_name = match.group(1)
        enum_body = match.group(2)
        
        # 提取枚举值
        enum_values = []
        for value_match in _ENUM_VALUE_PATTERN.finditer(enum_body):
            value_name = value_match.group(1)
            value_number = value_match.group(2)
            
            enum_values.append({
                'type': 'enum_value',
                'name': value_name,
                'number': value_number
            })
        
        nested_enums.append({
            'name': enum_name,
            'type': 'nested_enum',
            'fields': enum_values
        })
    
    return nested_enums


def parse_proto_with_reference(
    proto_content: str,
    design_doc_content: Optional[str] = None
) -> ProtoParseResult:
    """
    解析proto内容并标记被引用的实体
    
    Args:
        proto_content: proto内容字符串
        design_doc_content: 设计文档内容（可选）
        
    Returns:
        包含实体和元数据的字典
        
    Raises:
        ValueError: 如果proto内容格式无效
    """
    # 提取被引用的实体名称
    referenced_names = set()
    if design_doc_content:
        referenced_names = extract_proto_references(design_doc_content)
    
    # 使用辅助函数解析不同类型的实体
    entities = []
    entities.extend(_parse_messages(proto_content, referenced_names))
    entities.extend(_parse_enums(proto_content, referenced_names))
    entities.extend(_parse_services(proto_content, referenced_names))
    
    # 处理嵌套实体的引用标记
    # 如果父消息被引用，嵌套消息也应该被标记为引用
    for entity in entities:
        if entity.type in ["nested_message", "nested_enum"]:
            # 提取父消息名称（嵌套消息的名称格式为"Parent.Nested"）
            if "." in entity.name:
                parent_name = entity.name.split(".")[0]
                # 检查父消息是否在实体列表中且被引用
                parent_entity = next((e for e in entities if e.name == parent_name and e.type == "message"), None)
                if parent_entity and parent_entity.referenced:
                    entity.referenced = True
    
    # 返回字典格式
    return {
        "entities": [entity.__dict__ for entity in entities],
        "metadata": {
            "total_entities": len(entities),
            "referenced_entities": sum(1 for e in entities if e.referenced),
            "messages": sum(1 for e in entities if e.type == "message"),
            "enums": sum(1 for e in entities if e.type == "enum"),
            "services": sum(1 for e in entities if e.type == "service"),
            "nested_messages": sum(1 for e in entities if e.type == "nested_message"),
            "nested_enums": sum(1 for e in entities if e.type == "nested_enum")
        }
    }


def extract_proto_references(design_doc: str) -> Set[str]:
    """从design_doc.md中提取引用的proto元素"""
    references = set()
    if not design_doc:
        return references
    
    # 1. 消息名提取（反引号中的名称）
    for match in _BACKTICK_PATTERN.finditer(design_doc):
        references.add(match.group(1))
    
    # 2. 继承关系描述匹配
    # 如"BaseDeviceParams (1) ──继承──→ MotorController"
    for match in _INHERITANCE_PATTERN.finditer(design_doc):
        references.add(match.group(1))
        references.add(match.group(2))
    
    # 3. 提取proto文件引用（如"device_params.proto"）
    proto_file_pattern = re.compile(r'(\w+)\.proto')
    for match in proto_file_pattern.finditer(design_doc):
        references.add(match.group(1))
    
    # 4. 提取包名引用（如"package test;"）
    package_pattern = re.compile(r'package\s+(\w+(?:\.\w+)*)\s*;')
    for match in package_pattern.finditer(design_doc):
        references.add(match.group(1))
    
    # 5. 提取完整消息引用（如"test.User"）
    full_message_pattern = re.compile(r'(\w+(?:\.\w+)+)')
    for match in full_message_pattern.finditer(design_doc):
        # 避免提取太短的标识符（可能是普通单词）
        if len(match.group(1).split('.')) >= 2:
            references.add(match.group(1))
    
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