#!/usr/bin/env python3
"""
Proto筛选功能测试套件

基于TDD方法，测试proto解析和筛选功能的正确性。
"""

import unittest
import sys
import os

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from proto_parser import ProtoEntity, parse_proto_with_reference, extract_proto_references


class TestProtoFiltering(unittest.TestCase):
    """Proto筛选功能测试"""
    
    def test_parse_basic_proto(self):
        """测试基本proto解析功能"""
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
        
        # 解析proto内容
        result = parse_proto_with_reference(proto_content)
        
        # 验证解析结果
        self.assertEqual(result["metadata"]["total_entities"], 3, "应该解析出3个消息")
        self.assertEqual(result["metadata"]["referenced_entities"], 0, "没有设计文档，应该没有引用")
        
        # 验证实体列表
        entities = result["entities"]
        self.assertEqual(len(entities), 3)
        
        # 验证User消息
        user_entity = next(e for e in entities if e["name"] == "User")
        self.assertEqual(user_entity["type"], "message")
        self.assertEqual(user_entity["referenced"], False)
        self.assertEqual(len(user_entity["fields"]), 3)
        
        # 验证Order消息
        order_entity = next(e for e in entities if e["name"] == "Order")
        self.assertEqual(order_entity["type"], "message")
        self.assertEqual(order_entity["referenced"], False)
        self.assertEqual(len(order_entity["fields"]), 4)
        
        # 验证OrderItem消息
        order_item_entity = next(e for e in entities if e["name"] == "OrderItem")
        self.assertEqual(order_item_entity["type"], "message")
        self.assertEqual(order_item_entity["referenced"], False)
        self.assertEqual(len(order_item_entity["fields"]), 3)
    
    def test_parse_proto_with_references(self):
        """测试带引用标记的proto解析"""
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
        
        design_doc_content = """
# 设计文档

本系统使用以下proto消息：
- `User` 用户信息
- `Order` 订单信息

继承关系：
BaseDeviceParams (1) ──继承──→ MotorController
"""
        
        # 解析proto内容并标记引用
        result = parse_proto_with_reference(proto_content, design_doc_content)
        
        # 验证解析结果
        self.assertEqual(result["metadata"]["total_entities"], 3, "应该解析出3个消息")
        self.assertEqual(result["metadata"]["referenced_entities"], 2, "应该标记2个引用")
        
        # 验证实体列表
        entities = result["entities"]
        
        # 验证User消息（应该被引用）
        user_entity = next(e for e in entities if e["name"] == "User")
        self.assertEqual(user_entity["type"], "message")
        self.assertEqual(user_entity["referenced"], True, "User应该被标记为引用")
        
        # 验证Order消息（应该被引用）
        order_entity = next(e for e in entities if e["name"] == "Order")
        self.assertEqual(order_entity["type"], "message")
        self.assertEqual(order_entity["referenced"], True, "Order应该被标记为引用")
        
        # 验证OrderItem消息（不应该被引用）
        order_item_entity = next(e for e in entities if e["name"] == "OrderItem")
        self.assertEqual(order_item_entity["type"], "message")
        self.assertEqual(order_item_entity["referenced"], False, "OrderItem不应该被标记为引用")
    
    def test_extract_proto_references(self):
        """测试从设计文档提取proto引用"""
        design_doc_content = """
# 设备参数管理系统设计

## 核心消息
系统使用以下proto消息：
- `DeviceParams` 设备参数
- `MotorController` 电机控制器
- `SensorData` 传感器数据

## 继承关系
BaseDeviceParams (1) ──继承──→ MotorController
BaseDeviceParams (2) ──继承──→ SensorData

## 其他说明
系统还使用了 `User` 和 `Order` 消息。
"""
        
        # 提取引用
        references = extract_proto_references(design_doc_content)
        
        # 验证引用提取结果
        self.assertEqual(len(references), 6, "应该提取出6个引用")
        
        # 验证反引号中的名称
        self.assertIn("DeviceParams", references)
        self.assertIn("MotorController", references)
        self.assertIn("SensorData", references)
        self.assertIn("User", references)
        self.assertIn("Order", references)
        
        # 验证继承关系中的名称
        self.assertIn("BaseDeviceParams", references)
    
    def test_extract_proto_references_empty(self):
        """测试空设计文档的引用提取"""
        design_doc_content = ""
        
        # 提取引用
        references = extract_proto_references(design_doc_content)
        
        # 验证结果为空
        self.assertEqual(len(references), 0, "空文档应该返回空集合")
    
    def test_proto_entity_str_representation(self):
        """测试ProtoEntity的字符串表示"""
        entity = ProtoEntity(
            name="User",
            type="message",
            referenced=True,
            fields=[{"type": "string", "name": "id", "number": "1"}]
        )
        
        expected_str = "message User (referenced: True)"
        self.assertEqual(str(entity), expected_str)


if __name__ == "__main__":
    unittest.main()