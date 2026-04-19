#!/usr/bin/env python3
"""
批量SDD生成处理器

支持数百个软件项的并行SDD生成，基于渐进式披露框架。
"""

import os
import sys
import yaml
import json
import time
import logging
import concurrent.futures
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import shutil
import tempfile
import subprocess
import signal


class ModuleStatus(Enum):
    """模块状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


class LayerType(Enum):
    """文档层级类型"""
    SUMMARY = "summary"
    MODULE = "module"
    SPEC = "spec"
    FULL = "full"


@dataclass
class ModuleConfig:
    """模块配置"""
    module_name: str
    owner: str
    description: str
    inputs: Dict[str, str]
    strategy_template: str
    custom_constraints: Dict[str, Any]
    output_subdir: str
    include_layers: List[str]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ModuleConfig':
        """从字典创建配置"""
        return cls(
            module_name=data.get('module_name', ''),
            owner=data.get('owner', ''),
            description=data.get('description', ''),
            inputs=data.get('inputs', {}),
            strategy_template=data.get('strategy_template', ''),
            custom_constraints=data.get('custom_constraints', {}),
            output_subdir=data.get('output_subdir', ''),
            include_layers=data.get('include_layers', [])
        )


@dataclass
class ModuleResult:
    """模块执行结果"""
    module_name: str
    status: ModuleStatus
    start_time: float
    end_time: float
    output_dir: str
    generated_files: List[str]
    quality_score: Optional[float] = None
    error_message: Optional[str] = None
    warnings: List[str] = field(default_factory=list)
    
    @property
    def duration(self) -> float:
        """执行时间（秒）"""
        return self.end_time - self.start_time if self.end_time else 0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'module_name': self.module_name,
            'status': self.status.value,
            'duration': self.duration,
            'quality_score': self.quality_score,
            'generated_files': self.generated_files,
            'error_message': self.error_message,
            'warnings': self.warnings
        }


@dataclass
class BatchConfig:
    """批量配置"""
    global_settings: Dict[str, Any]
    modules: Dict[str, Dict[str, Any]]
    dependencies: Dict[str, Any]
    quality_gates: Dict[str, Any]
    notifications: Dict[str, Any]
    templates: Dict[str, Any]
    debug: Dict[str, Any]
    
    @classmethod
    def from_yaml(cls, config_path: str) -> 'BatchConfig':
        """从YAML文件加载配置"""
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
        
        return cls(
            global_settings=config_data.get('global_settings', {}),
            modules=config_data.get('modules', {}),
            dependencies=config_data.get('dependencies', {}),
            quality_gates=config_data.get('quality_gates', {}),
            notifications=config_data.get('notifications', {}),
            templates=config_data.get('templates', {}),
            debug=config_data.get('debug', {})
        )
    
    def get_module_config(self, module_id: str) -> Optional[ModuleConfig]:
        """获取模块配置"""
        if module_id not in self.modules:
            return None
        return ModuleConfig.from_dict(self.modules[module_id])


class DependencyResolver:
    """依赖关系解析器"""
    
    def __init__(self, dependencies: Dict[str, Any]):
        self.dependencies = dependencies
    
    def resolve_execution_order(self, module_ids: List[str]) -> List[List[str]]:
        """
        解析执行顺序
        
        Returns:
            List[List[str]]: 分组执行列表，每组可以并行执行
        """
        # 提取依赖关系
        chains = self.dependencies.get('chains', [])
        
        # 构建依赖图
        graph = {module_id: set() for module_id in module_ids}
        for chain in chains:
            source = chain.get('source')
            depends_on = chain.get('depends_on')
            if source in graph and depends_on in graph:
                graph[source].add(depends_on)
        
        # 拓扑排序
        execution_order = []
        while module_ids:
            # 找到没有依赖的模块
            independent = [
                module_id for module_id in module_ids
                if not graph[module_id]
            ]
            
            if not independent:
                # 存在循环依赖
                logging.warning("检测到循环依赖，将尝试打破循环")
                # 选择依赖最少的模块
                independent = [min(module_ids, key=lambda m: len(graph[m]))]
            
            execution_order.append(independent)
            
            # 移除这些模块并从图中删除依赖
            for module_id in independent:
                module_ids.remove(module_id)
                for deps in graph.values():
                    deps.discard(module_id)
            
            # 从图中移除这些节点
            for module_id in independent:
                graph.pop(module_id, None)
        
        return execution_order


class ProgressTracker:
    """进度跟踪器"""
    
    def __init__(self, total_modules: int, output_dir: str):
        self.total_modules = total_modules
        self.completed_modules = 0
        self.failed_modules = 0
        self.skipped_modules = 0
        self.start_time = time.time()
        self.results: Dict[str, ModuleResult] = {}
        self.output_dir = output_dir
        
    def update_progress(self, module_result: ModuleResult):
        """更新进度"""
        self.results[module_result.module_name] = module_result
        
        if module_result.status == ModuleStatus.SUCCESS:
            self.completed_modules += 1
        elif module_result.status == ModuleStatus.FAILED:
            self.failed_modules += 1
        elif module_result.status == ModuleStatus.SKIPPED:
            self.skipped_modules += 1
        
        self._log_progress()
    
    def _log_progress(self):
        """记录进度"""
        elapsed = time.time() - self.start_time
        progress = (self.completed_modules + self.failed_modules + self.skipped_modules) / self.total_modules * 100
        
        logging.info(
            f"进度: {progress:.1f}% | "
            f"成功: {self.completed_modules} | "
            f"失败: {self.failed_modules} | "
            f"跳过: {self.skipped_modules} | "
            f"耗时: {elapsed:.1f}s"
        )
    
    def generate_summary(self) -> Dict[str, Any]:
        """生成摘要报告"""
        total_time = time.time() - self.start_time
        
        # 计算质量评分统计
        quality_scores = [
            r.quality_score for r in self.results.values()
            if r.quality_score is not None
        ]
        
        summary = {
            'total_modules': self.total_modules,
            'completed_modules': self.completed_modules,
            'failed_modules': self.failed_modules,
            'skipped_modules': self.skipped_modules,
            'success_rate': self.completed_modules / self.total_modules * 100 if self.total_modules > 0 else 0,
            'total_time': total_time,
            'average_time_per_module': total_time / self.total_modules if self.total_modules > 0 else 0,
            'quality_statistics': {
                'average': sum(quality_scores) / len(quality_scores) if quality_scores else 0,
                'min': min(quality_scores) if quality_scores else 0,
                'max': max(quality_scores) if quality_scores else 0,
                'count': len(quality_scores)
            },
            'results': {
                module_name: result.to_dict()
                for module_name, result in self.results.items()
            }
        }
        
        # 保存摘要文件
        summary_path = Path(self.output_dir) / 'batch_summary.json'
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        return summary


class ModuleWorker:
    """模块工作器"""
    
    def __init__(self, config: BatchConfig, base_output_dir: str):
        self.config = config
        self.base_output_dir = Path(base_output_dir)
    
    def process_module(self, module_id: str, module_config: ModuleConfig) -> ModuleResult:
        """
        处理单个模块
        
        Args:
            module_id: 模块ID
            module_config: 模块配置
            
        Returns:
            ModuleResult: 执行结果
        """
        start_time = time.time()
        result = ModuleResult(
            module_name=module_id,
            status=ModuleStatus.IN_PROGRESS,
            start_time=start_time,
            end_time=0,
            output_dir='',
            generated_files=[],
            warnings=[]
        )
        
        try:
            # 1. 准备输入文件
            temp_dir = self._prepare_inputs(module_config)
            
            # 2. 生成策略文件
            strategy_path = self._generate_strategy(module_config, temp_dir)
            
            # 3. 调用SDD生成器
            output_dir = self._run_sdd_generator(module_id, temp_dir, strategy_path)
            
            # 4. 收集输出文件
            generated_files = self._collect_outputs(output_dir, module_config)
            
            # 5. 计算质量评分
            quality_score = self._calculate_quality_score(output_dir, generated_files)
            
            # 6. 验证质量门禁
            self._validate_quality_gates(quality_score, generated_files)
            
            # 更新结果
            result.status = ModuleStatus.SUCCESS
            result.output_dir = str(output_dir)
            result.generated_files = generated_files
            result.quality_score = quality_score
            
        except Exception as e:
            result.status = ModuleStatus.FAILED
            result.error_message = str(e)
            logging.error(f"模块 {module_id} 处理失败: {e}", exc_info=True)
        
        finally:
            result.end_time = time.time()
        
        return result
    
    def _prepare_inputs(self, module_config: ModuleConfig) -> Path:
        """准备输入文件"""
        temp_dir = Path(tempfile.mkdtemp(prefix=f"sdd_{module_config.module_name}_"))
        
        # 复制输入文件到临时目录
        for input_key, input_path in module_config.inputs.get('files', {}).items():
            source_path = Path(module_config.inputs.get('base_dir', '.')) / input_path
            if source_path.exists():
                dest_path = temp_dir / input_key
                shutil.copy2(source_path, dest_path)
            else:
                logging.warning(f"输入文件不存在: {source_path}")
                result.warnings.append(f"缺失输入文件: {input_key}")
        
        return temp_dir
    
    def _generate_strategy(self, module_config: ModuleConfig, temp_dir: Path) -> Path:
        """生成策略文件"""
        # 加载模板
        template_path = module_config.strategy_template
        if not Path(template_path).exists():
            # 使用默认模板
            template_path = self.config.templates.get('default_strategy.yaml', '')
        
        with open(template_path, 'r', encoding='utf-8') as f:
            strategy_template = yaml.safe_load(f)
        
        # 应用自定义约束
        strategy_template['project_constraints']['module_name'] = module_config.module_name
        strategy_template['project_constraints']['owner'] = module_config.owner
        
        for key, value in module_config.custom_constraints.items():
            if key not in strategy_template['project_constraints']:
                strategy_template['project_constraints'][key] = value
        
        # 设置输出模式
        output_mode = self.config.global_settings.get('output_mode', 'split')
        if 'layers' not in strategy_template:
            strategy_template['layers'] = {}
        
        strategy_template['layers']['output_mode'] = output_mode
        
        # 保存策略文件
        strategy_path = temp_dir / 'strategy.yaml'
        with open(strategy_path, 'w', encoding='utf-8') as f:
            yaml.dump(strategy_template, f, default_flow_style=False, allow_unicode=True)
        
        return strategy_path
    
    def _run_sdd_generator(self, module_id: str, temp_dir: Path, strategy_path: Path) -> Path:
        """运行SDD生成器"""
        # 调用sdd-analyzer代理
        # 这里需要集成到OhMyOpenAgent的调用机制
        
        output_dir = self.base_output_dir / module_id
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 模拟SDD生成过程
        # 在实际实现中，这里应该调用task()工具
        logging.info(f"模拟SDD生成: {module_id}")
        
        return output_dir
    
    def _collect_outputs(self, output_dir: Path, module_config: ModuleConfig) -> List[str]:
        """收集输出文件"""
        generated_files = []
        
        # 检查生成的SDD文档
        for layer in module_config.include_layers:
            if layer == 'summary':
                file_name = f"{module_config.module_name}-summary.md"
            elif layer == 'module':
                file_name = f"{module_config.module_name}-module.md"
            elif layer == 'spec':
                file_name = f"{module_config.module_name}-spec.md"
            else:
                file_name = f"{module_config.module_name}.md"
            
            file_path = output_dir / file_name
            if file_path.exists():
                generated_files.append(file_name)
        
        return generated_files
    
    def _calculate_quality_score(self, output_dir: Path, generated_files: List[str]) -> float:
        """计算质量评分"""
        # 简化的质量评分计算
        # 在实际实现中，应该基于SDD检查清单计算
        
        if not generated_files:
            return 0.0
        
        # 文件数量评分
        file_score = len(generated_files) / 4 * 20  # 最多20分
        
        # 文件大小评分（假设文档越大质量越高）
        size_score = 0
        for file_name in generated_files:
            file_path = output_dir / file_name
            if file_path.exists():
                size = os.path.getsize(file_path)
                size_score += min(size / 10000, 10)  # 每个文件最多10分
        
        return min(file_score + size_score, 100)
    
    def _validate_quality_gates(self, quality_score: float, generated_files: List[str]):
        """验证质量门禁"""
        min_score = self.config.quality_gates.get('min_quality_score', 70)
        
        if quality_score < min_score:
            raise ValueError(f"质量评分过低: {quality_score} < {min_score}")
        
        required_layers = self.config.quality_gates.get('required_layers', [])
        for layer in required_layers:
            if layer not in [f.split('-')[-1].replace('.md', '') for f in generated_files]:
                raise ValueError(f"缺少必需的文档层级: {layer}")


class BatchProcessor:
    """批量处理器"""
    
    def __init__(self, config_path: str):
        self.config = BatchConfig.from_yaml(config_path)
        self.base_output_dir = Path(self.config.global_settings.get('base_output_dir', './batch_sdd_output'))
        self.parallelism = self.config.global_settings.get('parallelism', 4)
        
        # 创建输出目录
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        
        # 设置日志
        self._setup_logging()
        
    def _setup_logging(self):
        """设置日志"""
        log_level = self.config.global_settings.get('log_level', 'INFO')
        log_file = self.base_output_dir / 'batch_execution.log'
        
        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
    
    def process(self) -> bool:
        """执行批量处理"""
        logging.info(f"开始批量SDD生成，共 {len(self.config.modules)} 个模块")
        
        # 解析依赖关系
        dependency_resolver = DependencyResolver(self.config.dependencies)
        execution_order = dependency_resolver.resolve_execution_order(list(self.config.modules.keys()))
        
        # 初始化进度跟踪器
        progress_tracker = ProgressTracker(len(self.config.modules), str(self.base_output_dir))
        
        # 创建工作池
        success = True
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.parallelism) as executor:
            # 按依赖顺序执行
            for batch_group in execution_order:
                logging.info(f"处理批次: {batch_group}")
                
                futures = {}
                for module_id in batch_group:
                    module_config = self.config.get_module_config(module_id)
                    if not module_config:
                        logging.warning(f"跳过无效模块: {module_id}")
                        continue
                    
                    worker = ModuleWorker(self.config, str(self.base_output_dir))
                    future = executor.submit(worker.process_module, module_id, module_config)
                    futures[future] = module_id
                
                # 等待当前批次完成
                for future in concurrent.futures.as_completed(futures):
                    module_id = futures[future]
                    try:
                        result = future.result(timeout=self.config.global_settings.get('timeout_per_module', 1800))
                        progress_tracker.update_progress(result)
                        
                        if result.status == ModuleStatus.FAILED:
                            success = False
                            logging.error(f"模块 {module_id} 失败: {result.error_message}")
                            
                            # 检查是否超过最大失败率
                            failure_rate = progress_tracker.failed_modules / len(self.config.modules)
                            max_failure_rate = self.config.quality_gates.get('failure_handling', {}).get('max_failure_rate', 0.2)
                            
                            if failure_rate > max_failure_rate:
                                logging.error(f"失败率超过阈值: {failure_rate:.1%} > {max_failure_rate:.1%}")
                                return False
                            
                    except concurrent.futures.TimeoutError:
                        logging.error(f"模块 {module_id} 执行超时")
                        progress_tracker.update_progress(
                            ModuleResult(
                                module_name=module_id,
                                status=ModuleStatus.FAILED,
                                start_time=time.time() - self.config.global_settings.get('timeout_per_module', 1800),
                                end_time=time.time(),
                                output_dir='',
                                generated_files=[],
                                error_message="执行超时"
                            )
                        )
                        success = False
        
        # 生成摘要报告
        summary = progress_tracker.generate_summary()
        logging.info(f"批量处理完成，成功: {progress_tracker.completed_modules}, 失败: {progress_tracker.failed_modules}")
        
        # 保存失败模块列表
        if progress_tracker.failed_modules > 0:
            failed_modules = [
                name for name, result in progress_tracker.results.items()
                if result.status == ModuleStatus.FAILED
            ]
            failed_path = self.base_output_dir / 'failed_modules.txt'
            with open(failed_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(failed_modules))
        
        return success and progress_tracker.failed_modules == 0


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='批量SDD生成器')
    parser.add_argument('config', help='配置文件路径')
    parser.add_argument('--output', '-o', help='输出目录')
    parser.add_argument('--parallelism', '-p', type=int, help='并行度')
    
    args = parser.parse_args()
    
    try:
        processor = BatchProcessor(args.config)
        
        # 覆盖配置
        if args.output:
            processor.base_output_dir = Path(args.output)
        if args.parallelism:
            processor.parallelism = args.parallelism
        
        success = processor.process()
        
        if success:
            print("批量SDD生成成功完成！")
            sys.exit(0)
        else:
            print("批量SDD生成完成，但有失败模块")
            sys.exit(1)
            
    except Exception as e:
        logging.error(f"批量处理失败: {e}", exc_info=True)
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()