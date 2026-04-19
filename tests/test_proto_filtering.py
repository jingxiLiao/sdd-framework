#!/usr/bin/env python3
"""
Proto筛选功能测试套件

基于TDD方法，测试proto解析和筛选功能的正确性。
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys
import os

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# 导入proto_parser模块（测试时会失败）
try:
    from proto_parser import ProtoEntity, parse_proto_with_reference, extract_proto_references
except ImportError:
    # 测试时会失败，这是预期的
    pass


class TestProtoFiltering(unittest.TestCase):
    """Proto筛选功能测试"""
    
    def setUp(self):
        """测试前准备"""
        # 创建临时测试目录
        self.test_dir = Path(tempfile.mkdtemp(prefix="test_proto_"))
        
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.test_dir)
    
    def test_parse_basic_proto(self):
        """测试基本proto解析功能"""
        # 创建测试proto文件
        proto_content = """
syntax = "proto3";

package test;

// 用户消息
message User {
  string id = 1;
  string name = 2;
  string email = 3;
}

// 订单消息
message Order {
  string id = 1;
  string user_id = 2;
  repeated OrderItem items = 3;
  double total_amount = 4;
}

// 订单项消息
message OrderItem {
  string product_id = 1;
  int32 quantity = 2;
  double price = 3;
}
"""
        
        proto_file = self.test_dir / "test.proto"
        proto_file.write_text(proto_content)
        
        # 解析proto文件
        entities = parse_proto_with_reference(str(proto_file))
        
        # 验证解析结果
        self.assertEqual(len(entities), 3, "应该解析出3个消息")
        
        # 验证User消息
        user_entity = next(e for e in entities if e.name == "User")
        self.assertEqual(user_entity.type, "message")
        self.assertEqual(user_entity.package, "test")
        self.assertEqual(len(user_entity.fields), 3)
        
        # 验证Order消息
        order_entity = next(e for e in entities if e.name == "Order")
        self.assertEqual(order_entity.type, "message")
        self.assertEqual(order_entity.package, "test")
        self.assertEqual(len(order_entity.fields), 4)
        
        # 验证OrderItem消息
        order_item_entity = next(e for e in entities if e.name == "OrderItem")
        self.assertEqual(order_item_entity.type, "message")
        self.assertEqual(order_item_entity.package, "test")
        self.assertEqual(len(order_item_entity.fields), 3)
    
    def test_extract_proto_references(self):
        """测试proto引用提取功能"""
        # 创建测试proto文件
        proto_content = """
syntax = "proto3";

package test;

import "common/common.proto";
import "google/protobuf/timestamp.proto";

// 用户消息
message User {
  string id = 1;
  string name = 2;
  common.Address address = 3;
  google.protobuf.Timestamp created_at = 4;
}
"""
        
        proto_file = self.test_dir / "test_with_refs.proto"
        proto_file.write_text(proto_content)
        
        # 提取引用
        references = extract_proto_references(str(proto_file))
        
        # 验证引用提取结果
        self.assertEqual(len(references), 2, "应该提取出2个引用")
        self.assertIn("common/common.proto", references)
        self.assertIn("google/protobuf/timestamp.proto", references)


if __name__ == "__main__":
    unittest.main()