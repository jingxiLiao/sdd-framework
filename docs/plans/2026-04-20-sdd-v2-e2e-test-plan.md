# SDD Framework V2 - Complete E2E Test Plan

## Overview
This test plan verifies that all 5 pain points from the original SDD framework are resolved in V2.

## Pain Points Summary

| # | Pain Point | Solution | Verification |
|---|-----------|----------|---------------|
| 1 | Model slow/too many tokens | sdd-config + sdd-index reduces input | Token count comparison |
| 2 | Sequence diagram parsing unnecessary | parse: false, direct input | No parsing script called |
| 3 | Proto reference not called | parse: false, direct input | No reference matching script called |
| 4 | Script location unclear | sources config | Configurable paths |
| 5 | Prefer pb2 over proto | sources.pb2 priority | pb2 used when available |

## Test Fixtures

### Test Files Created
```
tests/e2e/fixtures/
├── design_doc.md        # Minimal design doc (~50 lines)
├── seq_diagram.puml    # PlantUML sequence diagram
├── device.proto        # Simple proto file
└── device_pb2.py      # Pre-compiled proto (simulated)
```

---

## Task 1: Create Test Fixtures

### Step 1.1: Create minimal design_doc.md

**File:** `tests/e2e/fixtures/design_doc.md`

```markdown
# 参数表管理系统

## 1. 元信息

| 字段 | 值 |
|------|-----|
| 模块名 | param_table |
| 语言 | Python 3.10+ |

## 2. 功能规格

### F1: 缓存功能

支持内存缓存，避免重复 IO。

- 缓存 key: 表名
- 缓存 value: Message 对象
- 命中率统计

### F2: 搜索功能

支持精确和模糊搜索。

- 精确搜索: O(1) 哈希索引
- 模糊搜索: 编辑距离 < 50ms

### F3: 校验功能

支持范围校验和枚举校验。

## 3. 接口

| 方法 | 说明 |
|------|------|
| load_table | 加载表 |
| search | 搜索 |
| validate | 校验 |

## 4. 隐含需求

- IR-01: 缓存已加载的表
- IR-02: 搜索索引失效后重建
- IR-03: 批量更新支持回滚
```

### Step 1.2: Create seq_diagram.puml

**File:** `tests/e2e/fixtures/seq_diagram.puml`

```puml
@startuml
actor User
participant API
participant Cache
database DB

User -> API: load_table("Motor")
API -> Cache: get("Motor")
alt miss
  Cache -> DB: read
  DB --> Cache: data
  Cache --> API: data
end
API --> User: Message
@enduml
```

### Step 1.3: Create device.proto

**File:** `tests/e2e/fixtures/device.proto`

```protobuf
syntax = "proto3";

package device;

message Motor {
  string name = 1;
  int32 max_speed = 2;
  bool enabled = 3;
}
```

---

## Task 2: Test Pain Point 1 - Token Reduction

### Step 2.1: Count tokens in original approach (full files)

```
design_doc.md: ~1000 tokens
seq_diagram.puml: ~500 tokens
device.proto: ~300 tokens
Total: ~1800 tokens
```

### Step 2.2: Count tokens with V2 approach

```
sdd-index.yaml: ~30 tokens (index only)
grep context (on-demand): ~100 tokens per query
Total initial: ~30 tokens
```

### Step 2.3: Verify token reduction

```python
def test_token_reduction():
    # Original approach
    original_tokens = count_tokens("design_doc.md")
    assert original_tokens > 500
    
    # V2 approach - sdd-index
    index_tokens = count_tokens("sdd-index.yaml")
    assert index_tokens < 50
    
    reduction = (original_tokens - index_tokens) / original_tokens
    assert reduction > 0.9  # 90% reduction
```

---

## Task 3: Test Pain Point 2 - Sequence Diagram No Parsing

### Step 3.1: Verify parse: false config

**File:** `tests/e2e/test_config_parse_false.yaml`

```yaml
config:
  version: "1.0"
sources:
  design_doc:
    - path: "./tests/e2e/fixtures/design_doc.md"
  seq_diagram:
    - path: "./tests/e2e/fixtures/seq_diagram.puml"
parse:
  seq_diagram: false  # Direct input, no parsing
  proto_references: false
```

### Step 3.2: Verify no parsing script called

```python
def test_no_seq_diagram_parsing():
    config = load_config("test_config_parse_false.yaml")
    
    # When parse: false, the seq_diagram should be passed directly
    # NOT processed through proto_parser.py
    
    result = generate_sdd(config)
    
    # Verify: seq_diagram passed as raw content
    assert "seq_diagram.puml" in result["sources"]
    assert "parsed" not in result  # No parsed output
```

---

## Task 4: Test Pain Point 3 - Proto References Not Called

### Step 4.1: Verify proto_references: false

```python
def test_no_proto_reference_parsing():
    config = {
        "parse": {
            "proto_references": False  # Direct proto input
        }
    }
    
    result = generate_sdd(config)
    
    # Verify: proto passed as raw content
    assert result["parse_mode"] == "direct"
    assert "proto_reference_extraction" not in result
```

---

## Task 5: Test Pain Point 4 - Flexible Script Location

### Step 5.1: Test custom paths in config

```yaml
# tests/e2e/test_custom_paths.yaml
sources:
  pb2:
    - path: "/custom/path/to/pb2"        # Custom location
  proto:
    - path: "/another/path/proto"          # Custom location
  design_doc:
    - path: "./custom/docs/design.md"      # Custom location
```

### Step 5.2: Verify config loads from custom paths

```python
def test_custom_paths():
    config = load_config("test_custom_paths.yaml")
    
    assert config["sources"]["pb2"][0]["path"] == "/custom/path/to/pb2"
    assert config["sources"]["proto"][0]["path"] == "/another/path/proto"
```

---

## Task 6: Test Pain Point 5 - pb2 Priority

### Step 6.1: Create test with both pb2 and proto

```yaml
# tests/e2e/test_pb2_priority.yaml
sources:
  pb2:
    - path: "./tests/e2e/fixtures/device_pb2.py"  # Exists
  proto:
    - path: "./tests/e2e/fixtures/device.proto"   # Exists
```

### Step 6.2: Verify pb2 is used when available

```python
def test_pb2_priority():
    config = load_config("test_pb2_priority.yaml")
    
    # Generate index
    index = generate_sdd_index(config)
    
    # Verify: pb2 should be used (proto skipped)
    assert index["sources_used"]["pb2"] == True
    assert index["sources_used"]["proto"] == False
    
    # Or in final output: prefer pb2 content
    output = generate_sdd(config)
    assert "compiled" in output["mode"]
```

---

## Task 7: Integration Test - Full V2 Flow

### Step 7.1: Execute complete V2 flow

```python
def test_complete_v2_flow():
    """Full end-to-end test of V2 flow"""
    
    # 1. Load config
    config = load_config("sdd-config.yaml")
    
    # 2. Generate index
    index = generate_sdd_index(config)
    assert index is not None
    assert "features" in index
    
    # 3. On-demand grep for specific info
    context = sdd_grep("缓存", files=["design_doc.md"])
    assert "缓存" in context
    assert len(context) < 500  # Only context lines, not full file
    
    # 4. Verify token reduction
    index_tokens = len(index)
    original_tokens = 1800  # Full files
    reduction = (original_tokens - index_tokens) / original_tokens
    assert reduction > 0.9
```

---

## Running the Tests

### Run All Tests
```bash
cd C:\Users\JingxiLiao\sdd_install_package\sdd-framework-v1.0\.worktrees\sdd-v2
pytest tests/e2e/ -v
```

### Run Specific Pain Point Tests
```bash
# Pain point 1: Token reduction
pytest tests/e2e/::test_token_reduction -v

# Pain point 5: pb2 priority  
pytest tests/e2e/::test_pb2_priority -v
```

---

## Expected Results

| Test | Expected | Pain Point |
|------|----------|-----------|
| test_token_reduction | >90% reduction | 1 |
| test_no_seq_diagram_parsing | parse: false works | 2 |
| test_no_proto_reference_parsing | parse: false works | 3 |
| test_custom_paths | Custom paths loaded | 4 |
| test_pb2_priority | pb2 used over proto | 5 |

---

## Atomic Commits Strategy

```
commit 1: test(e2e): add test fixtures
commit 2: test(e2e): add token reduction test for pain point 1
commit 3: test(e2e): add parse config tests for pain points 2&3
commit 4: test(e2e): add custom paths test for pain point 4
commit 5: test(e2e): add pb2 priority test for pain point 5
commit 6: test(e2e): add complete integration test
```
