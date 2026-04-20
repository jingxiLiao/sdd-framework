#!/usr/bin/env python3
"""SDD Index Generator - 生成 sdd-index.yaml"""

import yaml
import hashlib
import re
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


def compute_md5(files: List[Dict]) -> str:
    """计算 sources 的 md5"""
    hasher = hashlib.md5()
    for f in files:
        path = Path(f['path'])
        if path.exists():
            try:
                hasher.update(path.read_bytes())
            except:
                pass
    return hasher.hexdigest()


def extract_features(design_doc_path: str) -> List[Dict]:
    """从 design_doc.md 提取 features"""
    features = []
    path = Path(design_doc_path)
    if not path.exists():
        return features
    
    content = path.read_text(encoding='utf-8')
    
    # 简单的 Markdown 标题提取
    # 格式: ### F1: 功能名称
    pattern = re.compile(r'### (F\d+): (.+)')
    for match in pattern.finditer(content):
        features.append({
            'id': match.group(1),
            'title': match.group(2).strip(),
            'keywords': [],
            'source_lines': 'N/A'
        })
    
    return features


def extract_proto_entities(proto_path: str) -> List[Dict]:
    """从 proto 文件提取 entities"""
    entities = []
    path = Path(proto_path)
    if not path.exists():
        return entities
    
    content = path.read_text(encoding='utf-8')
    
    # 提取 message 定义
    pattern = re.compile(r'message (\w+)')
    for match in pattern.finditer(content):
        entities.append({
            'name': match.group(1),
            'type': 'message',
            'fields_count': 0
        })
    
    return entities


def generate_relationships(sources: Dict) -> List[Dict]:
    """生成 relationships（基于预设模板）"""
    relationships = [
        {
            'subject': '缓存',
            'keywords': ['缓存', 'cache', 'loaded'],
            'sources': [{'file': 'design_doc.md', 'search_keywords': ['缓存']}],
            'context_lines': 10
        },
        {
            'subject': '搜索性能',
            'keywords': ['搜索', '索引', 'by_name'],
            'sources': [{'file': 'design_doc.md', 'search_keywords': ['搜索', '索引']}],
            'context_lines': 10
        },
        {
            'subject': '校验规则',
            'keywords': ['校验', 'validate', 'ValidationError'],
            'sources': [{'file': 'design_doc.md', 'search_keywords': ['校验']}],
            'context_lines': 10
        }
    ]
    return relationships


def generate_sdd_index(config: Dict) -> Dict:
    """生成 sdd-index.yaml"""
    sources = config.get('sources', {})
    
    # 收集所有 source 文件
    all_files = []
    for key, files in sources.items():
        if isinstance(files, list):
            all_files.extend(files)
    
    # 生成 index
    index = {
        'version': config.get('config', {}).get('version', '1.0'),
        'generated': datetime.now().isoformat(),
        'sources_md5': compute_md5(all_files),
        'features': [],
        'proto_entities': [],
        'relationships': []
    }
    
    # 提取 features
    design_doc_sources = sources.get('design_doc', [])
    if design_doc_sources:
        index['features'] = extract_features(design_doc_sources[0]['path'])
    
    # 提取 proto entities
    proto_sources = sources.get('proto', [])
    if proto_sources:
        index['proto_entities'] = extract_proto_entities(proto_sources[0]['path'])
    
    # 生成 relationships
    index['relationships'] = generate_relationships(sources)
    
    return index


def save_sdd_index(index: Dict, output_path: str = 'sdd-index.yaml'):
    """保存 sdd-index.yaml"""
    with open(output_path, 'w', encoding='utf-8') as f:
        yaml.dump(index, f, allow_unicode=True, default_flow_style=False)
    print(f"Saved to {output_path}")


if __name__ == '__main__':
    import sys
    import json
    
    # 默认配置
    default_config = {
        'config': {'version': '1.0'},
        'sources': {
            'design_doc': [{'path': './examples/design_doc.md'}],
            'proto': [{'path': './examples/device_params.proto'}]
        }
    }
    
    # 如果有命令行参数，使用它作为 config
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
        with open(config_path, 'r', encoding='utf-8') as f:
            default_config = yaml.safe_load(f)
    
    index = generate_sdd_index(default_config)
    print(json.dumps(index, indent=2, ensure_ascii=False))