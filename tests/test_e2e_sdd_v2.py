#!/usr/bin/env python3
"""E2E Test for SDD V2 Flow"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from sdd_index_generator import generate_sdd_index, compute_md5
from sdd_grep import sdd_grep, sdd_grep_from_index


def test_e2e_sdd_v2_flow():
    """测试完整的 SDD V2 流程"""
    
    print("=== Testing SDD V2 E2E Flow ===\n")
    
    # Test 1: sdd_index_generator
    print("Task 1: Testing sdd_index_generator...")
    config = {
        'config': {'version': '1.0'},
        'sources': {
            'design_doc': [{'path': './examples/design_doc.md'}],
            'proto': [{'path': './examples/device_params.proto'}]
        }
    }
    
    index = generate_sdd_index(config)
    assert 'features' in index, "features missing"
    assert 'proto_entities' in index, "proto_entities missing"
    assert 'relationships' in index, "relationships missing"
    print(f"  ✓ Generated index with {len(index['features'])} features")
    print(f"  ✓ Generated index with {len(index['proto_entities'])} proto entities")
    print(f"  ✓ Generated index with {len(index['relationships'])} relationships")
    
    # Test 2: sdd_grep (basic)
    print("\nTask 2: Testing sdd_grep...")
    
    # Create a test file
    test_content = """
# 测试文档

## 功能 F1: 缓存功能

这个功能用于缓存数据。

## 功能 F2: 搜索功能

这个功能用于搜索数据。
"""
    test_file = Path('tests/fixtures/test_doc.md')
    test_file.parent.mkdir(exist_ok=True)
    test_file.write_text(test_content, encoding='utf-8')
    
    result = sdd_grep('缓存', ['tests/fixtures/test_doc.md'], context_lines=2)
    assert len(result) > 0, "grep returned empty"
    print(f"  ✓ Grep found {len(result)} lines")
    
    # Cleanup
    test_file.unlink()
    
    # Test 3: compute_md5
    print("\nTask 3: Testing compute_md5...")
    md5 = compute_md5([{'path': './examples/design_doc.md'}])
    assert len(md5) == 32, "md5 should be 32 chars"
    print(f"  ✓ MD5: {md5}")
    
    print("\n=== All E2E Tests Passed ===")


if __name__ == '__main__':
    try:
        test_e2e_sdd_v2_flow()
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)