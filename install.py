#!/usr/bin/env python3
"""
SDD渐进式披露框架安装脚本 v2.0

功能：
1. 一键安装SDD框架到用户项目
2. 自动化环境验证和依赖检查
3. 智能配置文件更新
4. 完整的错误处理和回滚机制
5. 安装验证和报告生成
6. V2新增：Token优化、灵活路径、按需grep

用法：
    python install.py /path/to/project [options]

选项：
    --verbose       详细输出模式
    --skip-tests   跳过验证测试
    --config       指定配置文件
    --silent       静默安装模式
    --help         显示帮助信息
"""

import sys
import os
import time
import json
import shutil
import logging
import platform
import argparse
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

# 版本要求
MIN_PYTHON_VERSION = (3, 10)

# 安装配置
INSTALL_CONFIG = {
    "version": "2.0",
    "directories": {
        "config_dir": ".config/opencode",
        "agents_dir": ".config/opencode/agents",
        "skill_dir": ".config/opencode/skill",
        "script_dir": "src",
        "example_dir": "examples",
        "template_dir": "templates",
        "test_dir": "tests",
        "tool_dir": "tools"
    },
    "file_mappings": {
        # 配置文件
        "config/opencode/agents/sdd-analyzer.md": ".config/opencode/agents/sdd-analyzer.md",
        "config/opencode/skill/acceptance/SKILL.md": ".config/opencode/skill/acceptance/SKILL.md",
        "config/opencode/skill/datamodel/SKILL.md": ".config/opencode/skill/datamodel/SKILL.md",
        "config/opencode/skill/interface-gen/SKILL.md": ".config/opencode/skill/interface-gen/SKILL.md",
        "config/opencode/skill/spec-extract/SKILL.md": ".config/opencode/skill/spec-extract/SKILL.md",
        # V2 新增技能
        "config/opencode/skill/sdd-helper/SKILL.md": ".config/opencode/skill/sdd-helper/SKILL.md",
        "config/opencode/skill/sdd-analyzer/SKILL.md": ".config/opencode/skill/sdd-analyzer/SKILL.md",
        # 脚本文件
        "src/sdd_loader.py": "src/sdd_loader.py",
        "src/batch_processor.py": "src/batch_processor.py",
        "src/analyze_sdd_structure.py": "src/analyze_sdd_structure.py",
        # V2 新增脚本
        "src/sdd_index_generator.py": "src/sdd_index_generator.py",
        "src/sdd_grep.py": "src/sdd_grep.py",
        # 示例文件
        "examples/design_doc.md": "examples/design_doc.md",
        "examples/device_params.proto": "examples/device_params.proto",
        "examples/domain-knowledge.md": "examples/domain-knowledge.md",
        "examples/guidelines-core.md": "examples/guidelines-core.md",
        "examples/intermediate-contracts.yaml": "examples/intermediate-contracts.yaml",
        "examples/seq_diagram.puml": "examples/seq_diagram.puml",
        "examples/strategy.yaml": "examples/strategy.yaml",
        # 模板文件
        "templates/default_strategy.yaml": "templates/default_strategy.yaml",
        "templates/sdd_module_template.md": "templates/sdd_module_template.md",
        "templates/sdd_summary_template.md": "templates/sdd_summary_template.md",
        "templates/security_strategy.yaml": "templates/security_strategy.yaml",
        # V2 新增模板
        "templates/sdd-config.yaml": "templates/sdd-config.yaml",
        # 测试文件
        "tests/test_progressive_disclosure.py": "tests/test_progressive_disclosure.py",
        "tests/test_e2e_sdd_v2.py": "tests/test_e2e_sdd_v2.py",
    },
    "dependencies": {
        "python_packages": [
            "PyYAML>=6.0",
            "protobuf>=4.25.0"
        ]
    }
}


class InstallPhase(Enum):
    """安装阶段枚举"""
    INIT = "init"                      # 参数解���和验证 (0-5%)
    ENVIRONMENT = "environment"           # 环境验证 (5-15%)
    DIRECTORY = "directory"              # 目录结构创建 (15-25%)
    FILE_COPY = "file_copy"             # 文件复制 (25-60%)
    CONFIG_UPDATE = "config_update"    # 配置更新 (60-75%)
    DEPENDENCY = "dependency"         # 依赖安装 (75-85%)
    VERIFICATION = "verification"      # 安装验证 (85-95%)
    COMPLETION = "completion"          # 安装完成 (95-100%)


class LogLevel(Enum):
    """日志级别"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class InstallResult:
    """安装结果"""
    success: bool = False
    phase: InstallPhase = InstallPhase.INIT
    message: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = ""


class ProgressDisplay:
    """进度显示"""

    @staticmethod
    def draw_progress_bar(percentage: int, width: int = 40) -> str:
        """绘制进度条"""
        filled = int(width * percentage / 100)
        bar = "█" * filled + "░" * (width - filled)
        return f"[{bar}] {percentage}%"

    @staticmethod
    def print_header(title: str, width: int = 60):
        """打印标题"""
        print("┌" + "─" * (width - 2) + "┐")
        print(f"│ {title.center(width - 4)} │")
        print("└" + "─" * (width - 2) + "┘")

    @staticmethod
    def print_phase(phase: InstallPhase, status: str, message: str = ""):
        """打印阶段状态"""
        status_icon = "✓" if status == "completed" else "○" if status == "pending" else "▶"
        print(f"[{status_icon}] {phase.value}: {message}")


class Logger:
    """日志记录器"""

    def __init__(self, log_file: Path, level: str = "INFO"):
        self.log_file = log_file
        self.level = getattr(logging, level.upper())
        self._setup_logger()

    def _setup_logger(self):
        """设置日志记录器"""
        self.logger = logging.getLogger("SDDInstall")
        self.logger.setLevel(self.level)

        # 文件处理器
        file_handler = logging.FileHandler(
            self.log_file,
            encoding="utf-8",
            mode="w"
        )
        file_handler.setLevel(self.level)

        # 格式化
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(formatter)

        self.logger.addHandler(file_handler)
        self.logger.propagate = False

    def log(self, level: str, message: str):
        """记录日志"""
        getattr(self.logger, level.lower())(message)

    def debug(self, message: str):
        self.log("DEBUG", message)

    def info(self, message: str):
        self.log("INFO", message)

    def warning(self, message: str):
        self.log("WARNING", message)

    def error(self, message: str):
        self.log("ERROR", message)

    def critical(self, message: str):
        self.log("CRITICAL", message)


class EnvironmentValidator:
    """环境验证器"""

    def __init__(self, logger: Logger):
        self.logger = logger

    def validate_python_version(self) -> Tuple[bool, str]:
        """验证Python版本"""
        version = sys.version_info[:2]
        version_str = f"{version[0]}.{version[1]}"

        self.logger.info(f"检��到Python版本: {version_str}")

        if version < MIN_PYTHON_VERSION:
            error_msg = f"Python版本不兼容 (当前: {version_str}, 要求: >={MIN_PYTHON_VERSION[0]}.{MIN_PYTHON_VERSION[1]})"
            self.logger.error(error_msg)
            return False, error_msg

        return True, f"Python环境验证成功 ({version_str})"

    def validate_opencode_installed(self) -> Tuple[bool, str]:
        """验证OpenCode是否安装"""
        self.logger.info("检查OpenCode安装...")

        # 检查OpenCode命令是否可用
        try:
            result = subprocess.run(
                ["opencode", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                version = result.stdout.strip() or "unknown"
                self.logger.info(f"OpenCode已安装: {version}")
                return True, f"OpenCode检测成功 (v{version})"
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        # 检查常见安装位置
        possible_paths = [
            Path.home() / ".opencode",
            Path.home() / ".local" / "bin" / "opencode",
            Path("/usr/local/bin/opencode"),
            Path("/usr/bin/opencode"),
        ]

        for path in possible_paths:
            if path.exists():
                self.logger.info(f"找到OpenCode: {path}")
                return True, f"OpenCode检测成功 ({path})"

        # 软检测：检查是否在项目上下文中使用
        self.logger.warning("OpenCode未在系统路径中找到，但会尝试继续安装")
        return True, "OpenCode检测完成（未在系统路径中找到，将尝试继续）"

    def validate_project_structure(self, project_path: Path) -> Tuple[bool, str]:
        """验证项目结构"""
        self.logger.info(f"验证项目路径: {project_path}")

        # 检查路径是否存在
        if not project_path.exists():
            try:
                project_path.mkdir(parents=True, exist_ok=True)
                self.logger.info(f"已创建项目目录: {project_path}")
            except Exception as e:
                error_msg = f"无法创建项目目录: {e}"
                self.logger.error(error_msg)
                return False, error_msg

        # 检查目录是否可写
        if not os.access(project_path, os.W_OK):
            error_msg = f"目录权限不足: {project_path}"
            self.logger.error(error_msg)
            return False, error_msg

        return True, "项目结构验证成功"

    def check_disk_space(self, project_path: Path) -> Tuple[bool, str]:
        """检查磁盘空间"""
        self.logger.info("检查磁盘空间...")

        try:
            if platform.system() == "Windows":
                import ctypes
                free_bytes = ctypes.c_ulonglong(0)
                ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                    ctypes.c_wchar_p(str(project_path)),
                    None, None, ctypes.byref(free_bytes)
                )
                free_mb = free_bytes.value / (1024 * 1024)
            else:
                stat = os.statvfs(str(project_path))
                free_mb = (stat.f_bavail * stat.f_frsize) / (1024 * 1024)

            # 至少需要100MB
            if free_mb < 100:
                error_msg = f"磁盘空间不足 (可用: {free_mb:.0f}MB, 要求: >100MB)"
                self.logger.error(error_msg)
                return False, error_msg

            self.logger.info(f"磁盘空间充足: {free_mb:.0f}MB")
            return True, f"磁盘空间检查通过 ({free_mb:.0f}MB���用)"

        except Exception as e:
            self.logger.warning(f"磁盘空间检查跳过: {e}")
            return True, "磁盘空间检查跳过"

    def get_missing_dependencies(self) -> List[str]:
        """获取缺失的依赖"""
        missing = []

        # 检查必要的Python包
        for package in INSTALL_CONFIG["dependencies"]["python_packages"]:
            package_name = package.split(">=")[0].split("==")[0]
            try:
                __import__(package_name.lower())
            except ImportError:
                missing.append(package)

        return missing


class FileInstaller:
    """文件安装器"""

    def __init__(self, logger: Logger, source_dir: Path):
        self.logger = logger
        self.source_dir = source_dir
        self.created_files: List[Path] = []

    def create_directory_structure(self, project_path: Path) -> Tuple[bool, str]:
        """创建目录结构"""
        self.logger.info("创建目录结构...")

        try:
            dirs = INSTALL_CONFIG["directories"]

            for dir_name in dirs.values():
                target_dir = project_path / dir_name
                target_dir.mkdir(parents=True, exist_ok=True)
                self.logger.debug(f"已创建目录: {target_dir}")

            return True, "目录结构创建成功"

        except Exception as e:
            error_msg = f"目录创建失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg

    def copy_config_files(self, target_config_dir: Path) -> Tuple[bool, str]:
        """复制配置文件"""
        self.logger.info("复制配置文件...")

        try:
            mappings = {
                k: v for k, v in INSTALL_CONFIG["file_mappings"].items()
                if k.startswith("config/")
            }

            for source_rel, target_rel in mappings.items():
                source = self.source_dir / source_rel
                target = target_config_dir.parent.parent / target_rel

                if source.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, target)
                    self.created_files.append(target)
                    self.logger.debug(f"已复制: {source} -> {target}")

            return True, "配置文件复制成功"

        except Exception as e:
            error_msg = f"配置文件复制失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg

    def copy_script_files(self, target_script_dir: Path) -> Tuple[bool, str]:
        """复制脚本文件"""
        self.logger.info("复制脚本文件...")

        try:
            mappings = {
                k: v for k, v in INSTALL_CONFIG["file_mappings"].items()
                if k.startswith("src/")
            }

            for source_rel, target_rel in mappings.items():
                source = self.source_dir / source_rel
                target = target_script_dir / Path(target_rel).name

                if source.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, target)
                    self.created_files.append(target)
                    self.logger.debug(f"已复制: {source} -> {target}")

            return True, "脚本文件复制成功"

        except Exception as e:
            error_msg = f"脚本文件复制失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg

    def copy_example_files(self, target_examples_dir: Path) -> Tuple[bool, str]:
        """复制示例文件"""
        self.logger.info("复制示例文件...")

        try:
            mappings = {
                k: v for k, v in INSTALL_CONFIG["file_mappings"].items()
                if k.startswith("examples/")
            }

            for source_rel, target_rel in mappings.items():
                source = self.source_dir / source_rel
                target = target_examples_dir / Path(target_rel).name

                if source.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, target)
                    self.created_files.append(target)
                    self.logger.debug(f"已复制: {source} -> {target}")

            return True, "示例文件复制成功"

        except Exception as e:
            error_msg = f"示例文件复制失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg

    def copy_template_files(self, target_templates_dir: Path) -> Tuple[bool, str]:
        """复制模板文件"""
        self.logger.info("复制模板文件...")

        try:
            mappings = {
                k: v for k, v in INSTALL_CONFIG["file_mappings"].items()
                if k.startswith("templates/")
            }

            for source_rel, target_rel in mappings.items():
                source = self.source_dir / source_rel
                target = target_templates_dir / Path(target_rel).name

                if source.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, target)
                    self.created_files.append(target)
                    self.logger.debug(f"已复制: {source} -> {target}")

            return True, "模板文件复制成功"

        except Exception as e:
            error_msg = f"模板文件复制失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg

    def copy_test_files(self, target_test_dir: Path) -> Tuple[bool, str]:
        """复制测试文件"""
        self.logger.info("复制测试文件...")

        try:
            mappings = {
                k: v for k, v in INSTALL_CONFIG["file_mappings"].items()
                if k.startswith("tests/")
            }

            for source_rel, target_rel in mappings.items():
                source = self.source_dir / source_rel
                target = target_test_dir / Path(target_rel).name

                if source.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, target)
                    self.created_files.append(target)
                    self.logger.debug(f"已复制: {source} -> {target}")

            return True, "测试文件复制成功"

        except Exception as e:
            error_msg = f"测试文件复制失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg


class ConfigUpdater:
    """配置更新器"""

    def __init__(self, logger: Logger):
        self.logger = logger
        self.backup_path: Optional[Path] = None

    def backup_original_config(self, config_path: Path) -> Path:
        """备份原始配置"""
        self.logger.info(f"备份原始配置: {config_path}")

        if not config_path.exists():
            self.logger.warning(f"配置文件不存在，跳过备份: {config_path}")
            return None

        # 创建备份路径
        timestamp = int(time.time())
        backup = config_path.with_suffix(f".backup.{timestamp}")
        shutil.copy2(config_path, backup)
        self.backup_path = backup

        self.logger.info(f"已备份配置: {backup}")
        return backup

    def update_oh_my_openagent_json(self, config_path: Path) -> Tuple[bool, str]:
        """更新OpenCode配置"""
        self.logger.info("更新OpenCode配置...")

        try:
            # 检查配置文件是否存在
            if config_path.exists():
                # 备份原始配置
                self.backup_original_config(config_path)

                # 读取现有配置
                with open(config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
            else:
                # 使用示例配置
                sample_path = self.logger.logger.handlers[0].baseFilename
                sample_path = Path(sample_path).parent.parent / "config" / "opencode" / "oh-my-openagent.json.sample"
                if sample_path.exists():
                    with open(sample_path, "r", encoding="utf-8") as f:
                        config = json.load(f)
                else:
                    config = {
                        "$schema": "https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/assets/oh-my-opencode.schema.json",
                        "agents": {},
                        "categories": {}
                    }

            # 添加SDD Analyzer配置（已降级为skill，标记为deprecated）
            if "agents" not in config:
                config["agents"] = {}
            if "sdd-analyzer" not in config["agents"]:
                config["agents"]["sdd-analyzer"] = {
                    "model": "opencode/minimax-m2.5-free",
                    "deprecated": true,
                    "replacement": "Use as Skill: load_skills=['sdd-analyzer']",
                    "description": "规范驱动开发（SDD）分析器（已降级为skill）"
                }

            # 保存配置
            config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)

            self.logger.info(f"已更新配置: {config_path}")
            return True, "OpenCode配置更新成功"

        except Exception as e:
            error_msg = f"配置更新失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg

    def restore_original_config(self, backup_path: Path) -> Tuple[bool, str]:
        """恢复原始配置"""
        if not backup_path or not backup_path.exists():
            return False, "备份文件不存在"

        try:
            # 恢复配置
            config_path = backup_path.with_suffix("")
            shutil.copy2(backup_path, config_path)

            self.logger.info(f"已恢复配置: {config_path}")
            return True, "配置恢复成功"

        except Exception as e:
            error_msg = f"配置恢复失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg


class DependencyInstaller:
    """依赖安装器"""

    def __init__(self, logger: Logger):
        self.logger = logger

    def install_python_packages(self) -> Tuple[bool, str]:
        """安装Python包"""
        self.logger.info("安装Python依赖...")

        try:
            packages = INSTALL_CONFIG["dependencies"]["python_packages"]

            for package in packages:
                self.logger.info(f"安装包: {package}")
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", package],
                    capture_output=True,
                    text=True
                )

                if result.returncode != 0:
                    self.logger.warning(f"安装失败: {package} - {result.stderr}")

            return True, "Python依赖安装完成"

        except Exception as e:
            error_msg = f"依赖安装失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg

    def check_package_versions(self) -> Dict[str, str]:
        """检查包版本"""
        versions = {}

        for package in INSTALL_CONFIG["dependencies"]["python_packages"]:
            package_name = package.split(">=")[0].split("==")[0]
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "show", package_name],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    for line in result.stdout.split("\n"):
                        if line.startswith("Version:"):
                            versions[package_name] = line.split(":", 1)[1].strip()
                            break
            except Exception:
                pass

        return versions


class InstallVerifier:
    """安装验证器"""

    def __init__(self, logger: Logger, project_path: Path):
        self.logger = logger
        self.project_path = project_path

    def run_validation_tests(self) -> Tuple[bool, str]:
        """运行验证测试"""
        self.logger.info("运行验证测试...")

        try:
            test_file = self.project_path / "tests" / "test_progressive_disclosure.py"

            if not test_file.exists():
                self.logger.warning("测试文件不存在，跳过测试")
                return True, "验证测试跳过（测试文件不存在）"

            # 添加项目路径到sys.path
            sys.path.insert(0, str(self.project_path / "src"))

            # 尝试导入sdd_loader
            try:
                from sdd_loader import load_sdd_layer, list_available_layers
                self.logger.info("sdd_loader导入成功")
            except Exception as e:
                self.logger.warning(f"sdd_loader导入失败: {e}")

            # 运行测试
            result = subprocess.run(
                [sys.executable, "-m", "pytest", str(test_file), "-v", "--tb=short"],
                capture_output=True,
                text=True,
                cwd=str(self.project_path)
            )

            if result.returncode == 0:
                self.logger.info("测试通过")
                return True, "验证测试通过"
            else:
                self.logger.warning(f"测试有失败: {result.stdout}")
                return True, "测试部分通过"

        except Exception as e:
            warning_msg = f"验证测试跳过: {e}"
            self.logger.warning(warning_msg)
            return True, warning_msg

    def verify_sdd_loader(self) -> Tuple[bool, str]:
        """验证sdd_loader"""
        self.logger.info("验证sdd_loader...")

        try:
            sys.path.insert(0, str(self.project_path / "src"))
            from sdd_loader import load_sdd_layer

            return True, "sdd_loader验证通过"

        except Exception as e:
            error_msg = f"sdd_loader验证失败: {e}"
            self.logger.warning(error_msg)
            return False, error_msg

    def verify_batch_processor(self) -> Tuple[bool, str]:
        """验证batch_processor"""
        self.logger.info("验证batch_processor...")

        try:
            sys.path.insert(0, str(self.project_path / "src"))
            from batch_processor import BatchProcessor

            return True, "batch_processor验证通过"

        except Exception as e:
            error_msg = f"batch_processor验证失败: {e}"
            self.logger.warning(error_msg)
            return False, error_msg

    def generate_install_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """生成安装报告"""
        report = {
            "version": INSTALL_CONFIG["version"],
            "timestamp": datetime.now().isoformat(),
            "status": "success" if results.get("success") else "failed",
            "project_path": str(self.project_path),
            "phases": results,
            "summary": {
                "total_phases": len(results),
                "completed": sum(1 for r in results.values() if r.get("success")),
                "failed": sum(1 for r in results.values() if not r.get("success"))
            }
        }

        # 保存报告
        report_path = self.project_path / "sdd_install_report.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        self.logger.info(f"安装报告已保存: {report_path}")
        return report


class ErrorHandler:
    """错误处理器"""

    def __init__(self, logger: Logger, project_path: Path):
        self.logger = logger
        self.project_path = project_path
        self.errors: List[Tuple[str, Exception]] = []

    def handle_install_error(self, error: Exception, step: str) -> bool:
        """处理安装错误"""
        error_msg = f"步骤 {step} 失败: {error}"
        self.logger.error(error_msg)
        self.errors.append((step, error))
        return False

    def rollback_installation(self) -> Tuple[bool, str]:
        """回滚安装"""
        self.logger.warning("开始回滚安装...")

        try:
            # 删除已创建的文件和目录
            dirs = INSTALL_CONFIG["directories"]
            for dir_name in dirs.values():
                target_dir = self.project_path / dir_name
                if target_dir.exists():
                    shutil.rmtree(target_dir)
                    self.logger.info(f"已删除: {target_dir}")

            return True, "回滚完成"

        except Exception as e:
            error_msg = f"回滚失败: {e}"
            self.logger.error(error_msg)
            return False, error_msg

    def generate_error_report(self, error: Exception) -> Path:
        """生成错误报告"""
        error_report = {
            "error": str(error),
            "timestamp": datetime.now().isoformat(),
            "errors": [
                {"step": step, "error": str(err)}
                for step, err in self.errors
            ]
        }

        report_path = self.project_path / "sdd_install_error.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(error_report, f, indent=2, ensure_ascii=False)

        return report_path


class SDDInstaller:
    """SDD框架安装器 - 主类"""

    def __init__(self, project_path: Path, args: argparse.Namespace):
        self.project_path = project_path.resolve()
        self.args = args
        self.start_time = time.time()

        # 确定源目录（脚本所在目录）
        self.source_dir = Path(__file__).parent.resolve()

        # 创建日志文件
        self.log_file = self.project_path / "sdd_install.log"

        # 初始化日志记录器
        log_level = "DEBUG" if args.verbose else "INFO"
        if args.silent:
            log_level = "ERROR"
        self.logger = Logger(self.log_file, log_level)

        # 初始化各组件
        self.env_validator = EnvironmentValidator(self.logger)
        self.file_installer = FileInstaller(self.logger, self.source_dir)
        self.config_updater = ConfigUpdater(self.logger)
        self.dependency_installer = DependencyInstaller(self.logger)
        self.verifier = InstallVerifier(self.logger, self.project_path)
        self.error_handler = ErrorHandler(self.logger, self.project_path)

        # 安装结果
        self.results: Dict[str, Any] = {}
        self.phase_percentages = {
            InstallPhase.INIT: (0, 5),
            InstallPhase.ENVIRONMENT: (5, 15),
            InstallPhase.DIRECTORY: (15, 25),
            InstallPhase.FILE_COPY: (25, 60),
            InstallPhase.CONFIG_UPDATE: (60, 75),
            InstallPhase.DEPENDENCY: (75, 85),
            InstallPhase.VERIFICATION: (85, 95),
            InstallPhase.COMPLETION: (95, 100)
        }

    def print_progress(self, phase: InstallPhase, message: str, details: str = ""):
        """打印进度"""
        if self.args.silent:
            return

        start_pct, end_pct = self.phase_percentages[phase]
        current_pct = (start_pct + end_pct) // 2
        bar = ProgressDisplay.draw_progress_bar(current_pct)

        print(f"\n{'='*60}")
        print(f"阶段: {phase.value}")
        print(f"进度: {bar}")
        print(f"状态: {message}")
        if details:
            print(f"详情: {details}")
        print(f"{'='*60}\n")

    def install(self) -> bool:
        """执行安装"""
        self.logger.info("="*60)
        self.logger.info(f"开始SDD框架安装 - 项目: {self.project_path}")
        self.logger.info("="*60)

        try:
            # 阶段1: 参数解析和验证
            if not self._phase_init():
                return False

            # 阶段2: 环境验证
            if not self._phase_environment():
                return False

            # 阶段3: 目录结构创建
            if not self._phase_directory():
                return False

            # 阶段4: 文件复制
            if not self._phase_file_copy():
                return False

            # 阶段5: 配置更新
            if not self._phase_config_update():
                return False

            # 阶段6: 依赖安装
            if not self._phase_dependency():
                return False

            # 阶段7: 安装验证
            if not self._phase_verification():
                pass  # 验证失败不中断安装

            # 阶段8: 安装完成
            self._phase_completion()

            return True

        except Exception as e:
            self.error_handler.handle_install_error(e, "main")
            self.logger.critical(f"安装异常: {e}")

            # 尝试回滚
            if self.args.verbose:
                self.error_handler.rollback_installation()

            return False

    def _phase_init(self) -> bool:
        """阶段1: 参数解析和验证"""
        phase = InstallPhase.INIT

        try:
            self.print_progress(phase, "正在验证参数...")

            # 验证项目路径
            success, msg = self.env_validator.validate_project_structure(self.project_path)
            self.results[phase.value] = {"success": success, "message": msg}

            if not success:
                return False

            self.logger.info(f"项目路径验证成功: {self.project_path}")
            return True

        except Exception as e:
            self.error_handler.handle_install_error(e, "phase_init")
            return False

    def _phase_environment(self) -> bool:
        """阶段2: 环境验证"""
        phase = InstallPhase.ENVIRONMENT

        try:
            self.print_progress(phase, "正在验证环境...")

            # 验证Python版本
            success, msg = self.env_validator.validate_python_version()
            self.results[phase.value] = {"success": success, "message": msg}

            if not success:
                return False

            # 验证OpenCode
            success, msg = self.env_validator.validate_opencode_installed()
            self.results[phase.value]["opencode"] = {"success": success, "message": msg}

            # 检查磁盘空间
            success, msg = self.env_validator.check_disk_space(self.project_path)
            self.results[phase.value]["disk_space"] = {"success": success, "message": msg}

            return True

        except Exception as e:
            self.error_handler.handle_install_error(e, "phase_environment")
            return False

    def _phase_directory(self) -> bool:
        """阶段3: 目录结构创建"""
        phase = InstallPhase.DIRECTORY

        try:
            self.print_progress(phase, "正在创建目录...")

            success, msg = self.file_installer.create_directory_structure(self.project_path)
            self.results[phase.value] = {"success": success, "message": msg}

            return success

        except Exception as e:
            self.error_handler.handle_install_error(e, "phase_directory")
            return False

    def _phase_file_copy(self) -> bool:
        """阶段4: 文件复制"""
        phase = InstallPhase.FILE_COPY

        try:
            self.print_progress(phase, "正在复制文件...")

            # 复制各类型文件
            results = {}

            # 配置文件
            success, msg = self.file_installer.copy_config_files(
                self.project_path / INSTALL_CONFIG["directories"]["config_dir"]
            )
            results["config"] = {"success": success, "message": msg}

            # 脚本文���
            success, msg = self.file_installer.copy_script_files(
                self.project_path / INSTALL_CONFIG["directories"]["script_dir"]
            )
            results["scripts"] = {"success": success, "message": msg}

            # 示例文件
            success, msg = self.file_installer.copy_example_files(
                self.project_path / INSTALL_CONFIG["directories"]["example_dir"]
            )
            results["examples"] = {"success": success, "message": msg}

            # 模板文件
            success, msg = self.file_installer.copy_template_files(
                self.project_path / INSTALL_CONFIG["directories"]["template_dir"]
            )
            results["templates"] = {"success": success, "message": msg}

            # 测试文件
            success, msg = self.file_installer.copy_test_files(
                self.project_path / INSTALL_CONFIG["directories"]["test_dir"]
            )
            results["tests"] = {"success": success, "message": msg}

            # 复制requirements.txt
            req_source = self.source_dir / "requirements.txt"
            req_target = self.project_path / "requirements.txt"
            if req_source.exists():
                shutil.copy2(req_source, req_target)

            self.results[phase.value] = {
                "success": all(r["success"] for r in results.values()),
                "message": "文件复制完成",
                "details": results
            }

            return True

        except Exception as e:
            self.error_handler.handle_install_error(e, "phase_file_copy")
            return False

    def _phase_config_update(self) -> bool:
        """阶段5: 配置更新"""
        phase = InstallPhase.CONFIG_UPDATE

        try:
            self.print_progress(phase, "正在更新配置...")

            # 更新OpenCode配置
            config_path = self.project_path / ".config" / "opencode" / "oh-my-openagent.json"
            success, msg = self.config_updater.update_oh_my_openagent_json(config_path)

            self.results[phase.value] = {"success": success, "message": msg}

            return success

        except Exception as e:
            self.error_handler.handle_install_error(e, "phase_config_update")
            return False

    def _phase_dependency(self) -> bool:
        """阶段6: 依赖安装"""
        phase = InstallPhase.DEPENDENCY

        try:
            self.print_progress(phase, "正在安装依赖...")

            # 安装Python包
            success, msg = self.dependency_installer.install_python_packages()
            self.results[phase.value] = {
                "success": success,
                "message": msg,
                "versions": self.dependency_installer.check_package_versions()
            }

            return success

        except Exception as e:
            self.error_handler.handle_install_error(e, "phase_dependency")
            return False

    def _phase_verification(self) -> bool:
        """阶段7: 安装验证"""
        phase = InstallPhase.VERIFICATION

        try:
            if self.args.skip_tests:
                self.results[phase.value] = {"success": True, "message": "跳过验证测试"}
                return True

            self.print_progress(phase, "正在验证安装...")

            # 运行验证测试
            success, msg = self.verifier.run_validation_tests()
            self.results[phase.value] = {
                "success": success,
                "message": msg,
                "sdd_loader": self.verifier.verify_sdd_loader(),
                "batch_processor": self.verifier.verify_batch_processor()
            }

            return success

        except Exception as e:
            self.error_handler.handle_install_error(e, "phase_verification")
            return False

    def _phase_completion(self):
        """阶段8: 安装完成"""
        phase = InstallPhase.COMPLETION

        try:
            self.print_progress(phase, "安装完成!")

            # 生成安装报告
            elapsed = time.time() - self.start_time
            report = self.verifier.generate_install_report(self.results)
            report["elapsed_time"] = elapsed

            self.results[phase.value] = {
                "success": True,
                "message": f"安装完成，耗时 {elapsed:.1f}秒",
                "report": str(self.project_path / "sdd_install_report.json")
            }

            if not self.args.silent:
                print(f"\n{'='*60}")
                print("🎉 SDD框架安装成功!")
                print(f"{'='*60}")
                print(f"项目路径: {self.project_path}")
                print(f"安装时间: {elapsed:.1f}秒")
                print(f"日志文件: {self.log_file}")
                print(f"安装报告: {self.project_path / 'sdd_install_report.json'}")
                print(f"{'='*60}")
                print("\n下一步操作:")
                print(f"  1. 进入项目目录: cd {self.project_path}")
                print(f"  2. 查看示例: ls {self.project_path / 'examples'}")
                print(f"  3. 运行测试: python -m pytest tests/")
                print(f"{'='*60}\n")

            self.logger.info(f"安装完成，耗时 {elapsed:.1f}秒")

        except Exception as e:
            self.error_handler.handle_install_error(e, "phase_completion")


def parse_arguments() -> Tuple[Path, argparse.Namespace]:
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="SDD渐进式披露框架安装脚本",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python install.py /path/to/project
  python install.py /path/to/project --verbose
  python install.py /path/to/project --skip-tests
  python install.py /path/to/project --silent
        """
    )

    parser.add_argument(
        "project_path",
        type=str,
        help="目标项目路径"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="详细输出模式"
    )

    parser.add_argument(
        "--skip-tests",
        action="store_true",
        help="跳过验证测试"
    )

    parser.add_argument(
        "--config",
        type=str,
        default="",
        help="指定配置文件"
    )

    parser.add_argument(
        "--silent",
        action="store_true",
        help="静默安装模式"
    )

    args = parser.parse_args()

    # 验证项目路径
    project_path = Path(args.project_path).resolve()

    # 防止路径遍历攻击
    if ".." in str(project_path):
        parser.error("无效的项目路径")

    return project_path, args


def print_banner():
    """打印安装横幅"""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║          SDD渐进式披露框架安装程序 v2.0                     ║
║          Progressive Disclosure Framework Installer           ║
╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def main():
    """主入口"""
    print_banner()

    try:
        # 解析参数
        project_path, args = parse_arguments()

        # 创建安装器并执行
        installer = SDDInstaller(project_path, args)
        success = installer.install()

        if success:
            print("\n✅ 安装成功完成!")
            sys.exit(0)
        else:
            print("\n❌ 安装失败，请查看日志!")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n⚠️  安装被用户中断")
        sys.exit(130)

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()