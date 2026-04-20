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
    
    def test_parse_enum_definition(self):
        """测试枚举定义解析"""
        proto_content = """
syntax = "proto3";

package test;

// 用户状态枚举
enum UserStatus {
  UNKNOWN = 0;
  ACTIVE = 1;
  INACTIVE = 2;
  SUSPENDED = 3;
}

// 订单状态枚举
enum OrderStatus {
  PENDING = 0;
  PROCESSING = 1;
  SHIPPED = 2;
  DELIVERED = 3;
  CANCELLED = 4;
}
"""
        
        # 解析proto内容
        result = parse_proto_with_reference(proto_content)
        
        # 验证解析结果
        self.assertEqual(result["metadata"]["total_entities"], 2, "应该解析出2个枚举")
        self.assertEqual(result["metadata"]["referenced_entities"], 0, "没有设计文档，应该没有引用")
        
        # 验证实体列表
        entities = result["entities"]
        self.assertEqual(len(entities), 2)
        
        # 验证UserStatus枚举
        user_status_entity = next(e for e in entities if e["name"] == "UserStatus")
        self.assertEqual(user_status_entity["type"], "enum")
        self.assertEqual(user_status_entity["referenced"], False)
        self.assertEqual(len(user_status_entity["fields"]), 4)
        
        # 验证OrderStatus枚举
        order_status_entity = next(e for e in entities if e["name"] == "OrderStatus")
        self.assertEqual(order_status_entity["type"], "enum")
        self.assertEqual(order_status_entity["referenced"], False)
        self.assertEqual(len(order_status_entity["fields"]), 5)
    
    def test_parse_service_definition(self):
        """测试服务定义解析"""
        proto_content = """
syntax = "proto3";

package test;

// 用户服务
service UserService {
  // 获取用户信息
  rpc GetUser (GetUserRequest) returns (GetUserResponse);
  
  // 创建用户
  rpc CreateUser (CreateUserRequest) returns (CreateUserResponse);
  
  // 更新用户
  rpc UpdateUser (UpdateUserRequest) returns (UpdateUserResponse);
  
  // 删除用户
  rpc DeleteUser (DeleteUserRequest) returns (DeleteUserResponse);
}

// 订单服务
service OrderService {
  // 创建订单
  rpc CreateOrder (CreateOrderRequest) returns (CreateOrderResponse);
  
  // 获取订单
  rpc GetOrder (GetOrderRequest) returns (GetOrderResponse);
  
  // 取消订单
  rpc CancelOrder (CancelOrderRequest) returns (CancelOrderResponse);
}
"""
        
        # 解析proto内容
        result = parse_proto_with_reference(proto_content)
        
        # 验证解析结果
        self.assertEqual(result["metadata"]["total_entities"], 2, "应该解析出2个服务")
        self.assertEqual(result["metadata"]["referenced_entities"], 0, "没有设计文档，应该没有引用")
        
        # 验证实体列表
        entities = result["entities"]
        self.assertEqual(len(entities), 2)
        
        # 验证UserService服务
        user_service_entity = next(e for e in entities if e["name"] == "UserService")
        self.assertEqual(user_service_entity["type"], "service")
        self.assertEqual(user_service_entity["referenced"], False)
        self.assertEqual(len(user_service_entity["fields"]), 4)
        
        # 验证OrderService服务
        order_service_entity = next(e for e in entities if e["name"] == "OrderService")
        self.assertEqual(order_service_entity["type"], "service")
        self.assertEqual(order_service_entity["referenced"], False)
        self.assertEqual(len(order_service_entity["fields"]), 3)
    
    def test_parse_mixed_entities_with_references(self):
        """测试混合实体类型（消息、枚举、服务）的解析和引用标记"""
        proto_content = """
syntax = "proto3";

package test;

// 用户消息
message User {
  string id = 1;
  string name = 2;
  UserStatus status = 3;
}

// 用户状态枚举
enum UserStatus {
  UNKNOWN = 0;
  ACTIVE = 1;
  INACTIVE = 2;
}

// 用户服务
service UserService {
  rpc GetUser (GetUserRequest) returns (GetUserResponse);
  rpc UpdateUser (UpdateUserRequest) returns (UpdateUserResponse);
}

// 订单消息
message Order {
  string id = 1;
  string user_id = 2;
  OrderStatus status = 3;
}

// 订单状态枚举
enum OrderStatus {
  PENDING = 0;
  COMPLETED = 1;
  CANCELLED = 2;
}

// 订单服务
service OrderService {
  rpc CreateOrder (CreateOrderRequest) returns (CreateOrderResponse);
  rpc GetOrder (GetOrderRequest) returns (GetOrderResponse);
}
"""
        
        design_doc_content = """
# 系统设计文档

## 核心组件
系统使用以下proto定义：
- `User` 用户信息
- `UserService` 用户服务
- `Order` 订单信息

## 其他说明
系统还使用了 `UserStatus` 枚举。
"""
        
        # 解析proto内容并标记引用
        result = parse_proto_with_reference(proto_content, design_doc_content)
        
        # 验证解析结果
        self.assertEqual(result["metadata"]["total_entities"], 6, "应该解析出6个实体")
        self.assertEqual(result["metadata"]["referenced_entities"], 4, "应该标记4个引用")
        
        # 验证实体列表
        entities = result["entities"]
        
        # 验证被引用的实体
        referenced_entities = [e for e in entities if e["referenced"]]
        self.assertEqual(len(referenced_entities), 4)
        
        # 验证具体实体的引用状态
        entity_map = {e["name"]: e for e in entities}
        
        # 应该被引用
        self.assertTrue(entity_map["User"]["referenced"], "User应该被标记为引用")
        self.assertTrue(entity_map["UserService"]["referenced"], "UserService应该被标记为引用")
        self.assertTrue(entity_map["Order"]["referenced"], "Order应该被标记为引用")
        self.assertTrue(entity_map["UserStatus"]["referenced"], "UserStatus应该被标记为引用")
        
        # 不应该被引用
        self.assertFalse(entity_map["OrderStatus"]["referenced"], "OrderStatus不应该被标记为引用")
        self.assertFalse(entity_map["OrderService"]["referenced"], "OrderService不应该被标记为引用")
    
    def test_extract_references_from_design_doc(self):
        """测试从design_doc提取引用"""
        design_doc_content = """
# 设计文档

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
    
    def test_parse_complex_proto(self):
        """测试复杂proto解析"""
        proto_content = """
syntax = "proto3";

package test;

// 用户消息
message User {
  string id = 1;
  string name = 2;
  string email = 3;
  UserStatus status = 4;
  repeated Address addresses = 5;
}

// 用户状态枚举
enum UserStatus {
  UNKNOWN = 0;
  ACTIVE = 1;
  INACTIVE = 2;
  SUSPENDED = 3;
}

// 地址消息
message Address {
  string street = 1;
  string city = 2;
  string country = 3;
  string postal_code = 4;
}

// 用户服务
service UserService {
  rpc GetUser (GetUserRequest) returns (GetUserResponse);
  rpc CreateUser (CreateUserRequest) returns (CreateUserResponse);
  rpc UpdateUser (UpdateUserRequest) returns (UpdateUserResponse);
  rpc DeleteUser (DeleteUserRequest) returns (DeleteUserResponse);
}
"""
        
        # 解析proto内容
        result = parse_proto_with_reference(proto_content)
        
        # 验证解析结果
        self.assertEqual(result["metadata"]["total_entities"], 4, "应该解析出4个实体")
        self.assertEqual(result["metadata"]["referenced_entities"], 0, "没有设计文档，应该没有引用")
        
        # 验证实体列表
        entities = result["entities"]
        self.assertEqual(len(entities), 4)
        
        # 验证User消息
        user_entity = next(e for e in entities if e["name"] == "User")
        self.assertEqual(user_entity["type"], "message")
        self.assertEqual(user_entity["referenced"], False)
        self.assertEqual(len(user_entity["fields"]), 5)
        
        # 验证UserStatus枚举
        user_status_entity = next(e for e in entities if e["name"] == "UserStatus")
        self.assertEqual(user_status_entity["type"], "enum")
        self.assertEqual(user_status_entity["referenced"], False)
        self.assertEqual(len(user_status_entity["fields"]), 4)
        
        # 验证Address消息
        address_entity = next(e for e in entities if e["name"] == "Address")
        self.assertEqual(address_entity["type"], "message")
        self.assertEqual(address_entity["referenced"], False)
        self.assertEqual(len(address_entity["fields"]), 4)
        
        # 验证UserService服务
        user_service_entity = next(e for e in entities if e["name"] == "UserService")
        self.assertEqual(user_service_entity["type"], "service")
        self.assertEqual(user_service_entity["referenced"], False)
        self.assertEqual(len(user_service_entity["fields"]), 4)


if __name__ == "__main__":
    unittest.main()