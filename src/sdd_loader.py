"""
SDD 渐进式披露加载器

为下游模型提供按需加载不同层级 SDD 文档的能力。
"""

from pathlib import Path
from typing import Literal

Layer = Literal["summary", "module", "spec", "full"]


def load_sdd_layer(
    module_name: str, 
    layer: Layer = "full",
    base_path: str = "."
) -> str:
    """
    加载 SDD 文档的指定层级。
    
    Args:
        module_name: 模块名称（例如 "device_params"）
        layer: 要加载的层级
            - "summary": 执行摘要 (~50行)
            - "module": 模块设计 (~300行)
            - "spec": 完整规格 (~1800行)
            - "full": 完整文档（传统模式）
        base_path: SDD 输出目录的基础路径
    
    Returns:
        指定层级文档的内容
    
    Raises:
        FileNotFoundError: 当请求的文档不存在时
    """
    base_dir = Path(base_path) / module_name
    
    # 文件映射
    file_map = {
        "summary": f"{module_name}-summary.md",
        "module": f"{module_name}-module.md",
        "spec": f"{module_name}-spec.md",
        "full": f"{module_name}.md"
    }
    
    target_file = base_dir / file_map[layer]
    
    if not target_file.exists():
        # 尝试回退策略
        if layer == "full":
            # 如果完整文档不存在，尝试合并分层文档
            return _merge_split_layers(module_name, base_dir)
        raise FileNotFoundError(
            f"SDD文档不存在: {target_file}. "
            f"请确保已生成渐进式披露文档。"
        )
    
    return target_file.read_text(encoding="utf-8")


def _merge_split_layers(module_name: str, base_dir: Path) -> str:
    """
    合并分层文档以创建完整文档（回退策略）。
    
    当完整文档不存在但分层文档存在时使用。
    """
    layers = ["summary", "module", "spec"]
    contents = []
    
    for layer in layers:
        file_map = {
            "summary": f"{module_name}-summary.md",
            "module": f"{module_name}-module.md",
            "spec": f"{module_name}-spec.md"
        }
        layer_file = base_dir / file_map[layer]
        
        if layer_file.exists():
            contents.append(f"# 层 {layer.upper()} 内容\n")
            contents.append(layer_file.read_text(encoding="utf-8"))
            contents.append("\n" + "="*80 + "\n")
        else:
            contents.append(f"# 警告: 层 {layer} 文档缺失\n")
    
    if not any(layer_file.exists() for layer in layers):
        raise FileNotFoundError(
            f"没有找到任何SDD文档。请先生成SDD文档。"
        )
    
    return "\n".join(contents)


def list_available_layers(module_name: str, base_path: str = ".") -> dict:
    """
    列出可用的SDD文档层级。
    
    Args:
        module_name: 模块名称
        base_path: 基础路径
    
    Returns:
        字典，包含可用的层级及其文件路径
    """
    base_dir = Path(base_path) / module_name
    
    layers = {
        "summary": base_dir / f"{module_name}-summary.md",
        "module": base_dir / f"{module_name}-module.md",
        "spec": base_dir / f"{module_name}-spec.md",
        "full": base_dir / f"{module_name}.md"
    }
    
    available = {}
    for layer_name, file_path in layers.items():
        if file_path.exists():
            # 计算文档大小（行数）
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    line_count = sum(1 for _ in f)
                available[layer_name] = {
                    "path": str(file_path),
                    "lines": line_count,
                    "readable": True
                }
            except Exception:
                available[layer_name] = {
                    "path": str(file_path),
                    "lines": "unknown",
                    "readable": False
                }
    
    return available


# 使用示例
if __name__ == "__main__":
    module_name = "param_table_manager"
    
    # 示例：检查可用文档
    print("可用的SDD文档层级:")
    available = list_available_layers(module_name, ".")
    for layer, info in available.items():
        print(f"  - {layer}: {info['path']} ({info['lines']} 行)")
    
    # 示例：加载执行摘要
    if "summary" in available:
        try:
            summary = load_sdd_layer(module_name, "summary")
            # 使用ASCII安全的方式打印预览
            preview = summary[:100].encode('ascii', 'ignore').decode('ascii')
            print(f"\n执行摘要预览 (前100字符):")
            print(preview + "...")
        except FileNotFoundError as e:
            print(f"\n错误: {e}")
        except Exception as e:
            print(f"\n加载错误: {e}")
    
    # 测试所有层级
    print(f"\n--- 测试所有层级加载功能 ---")
    for layer in ["summary", "module", "spec"]:
        if layer in available:
            try:
                content = load_sdd_layer(module_name, layer)
                lines = len(content.split('\n'))
                print(f"[OK] {layer}: 成功加载 ({lines} 行)")
            except Exception as e:
                print(f"[FAIL] {layer}: 加载失败 - {type(e).__name__}: {str(e)[:50]}")
        else:
            print(f"[MISSING] {layer}: 文档不存在")
    
    print("\n提示: 要生成SDD文档，请运行 sdd-analyzer agent。")