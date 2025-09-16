#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础节点执行器类

提供所有节点执行器的基础功能，包括数据验证、日志记录、MinIO存储等。
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime

from utils.redis_manager import get_redis_manager
from .data_manager import DataManager

logger = logging.getLogger(__name__)


class BaseNodeExecutor(ABC):
    """
    节点执行器基类

    所有具体的节点执行器都应该继承此类
    """

    def __init__(
        self,
        node_id: str,
        node_type: str,
        node_label: str,
        config: Dict[str, Any],
        execution_id: str = None,
    ):
        """
        初始化执行器

        Args:
            node_id: 节点ID
            node_type: 节点类型
            node_label: 节点标签
            config: 节点配置参数
            execution_id: 执行ID（可选）
        """
        self.node_id = node_id
        self.node_type = node_type
        self.node_label = node_label
        self.config = config
        self.execution_id = (
            execution_id or f"exec_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )

        self.redis_manager = get_redis_manager() if execution_id else None
        self.logger = logging.getLogger(f"{self.__class__.__name__}")
        self.data_manager = DataManager(self.execution_id)

    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行节点

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        pass

    def validate_inputs(self, input_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        验证输入数据

        Args:
            input_data: 输入数据

        Returns:
            (是否有效, 错误列表)
        """
        errors = []

        # 类型检查和防护
        if not isinstance(self.config, dict):
            self.log(
                f"警告: config不是字典类型，而是{type(self.config)}，跳过输入验证",
                "warning",
            )
            return True, []

        # 获取节点的输入定义（从配置中）
        inputs = self.config.get("inputs", [])

        for input_def in inputs:
            # 确保input_def是字典类型
            if not isinstance(input_def, dict):
                self.log(
                    f"警告: input_def不是字典类型，而是{type(input_def)}，跳过此输入定义",
                    "warning",
                )
                continue

            input_name = input_def.get("name")
            input_type = input_def.get("type")
            is_required = input_def.get("required", True)

            if is_required and input_name not in input_data:
                errors.append(f"缺少必需输入: {input_name}")

            if input_name in input_data:
                # 验证数据类型
                value = input_data[input_name]
                if not self._validate_data_type(value, input_type):
                    errors.append(
                        f"输入 {input_name} 的数据类型不匹配，期望: {input_type}"
                    )

        return len(errors) == 0, errors

    def _validate_data_type(self, value: Any, expected_type: str) -> bool:
        """
        验证数据类型

        Args:
            value: 值
            expected_type: 期望类型

        Returns:
            是否匹配
        """
        type_mapping = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict,
            "dataframe": dict,  # DataFrame在传输时转换为dict
            "model": dict,  # 模型在传输时转换为dict
            "any": object,
        }

        expected_python_type = type_mapping.get(expected_type, object)
        return isinstance(value, expected_python_type)

    def log(self, message: str, level: str = "info"):
        """
        记录日志

        Args:
            message: 日志消息
            level: 日志级别
        """
        self.logger.log(getattr(logging, level.upper()), message)
        if self.redis_manager:
            self.redis_manager.add_node_log(
                self.node_id, self.execution_id, message, level
            )

    def prepare_inputs(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        准备输入数据，从MinIO加载大型数据对象

        Args:
            input_data: 原始输入数据

        Returns:
            处理后的输入数据
        """
        self.log(
            f"prepare_inputs开始处理，输入数据: {type(input_data)}, 键: {list(input_data.keys()) if isinstance(input_data, dict) else 'N/A'}"
        )

        prepared_data = {}

        for key, value in input_data.items():
            self.log(f"处理键'{key}', 值类型: {type(value)}")

            if isinstance(value, dict) and "bucket" in value and "object_name" in value:
                # 这是一个MinIO引用，需要加载实际数据
                self.log(f"检测到MinIO引用: {key} -> {value}")
                try:
                    loaded_data = self.data_manager.load_data(value)
                    prepared_data[key] = loaded_data
                    self.log(
                        f"从MinIO加载数据成功: {key} -> {value['object_name']}, 加载数据类型: {type(loaded_data)}"
                    )
                except Exception as e:
                    self.log(f"加载数据失败: {key} -> {str(e)}", "error")
                    prepared_data[key] = value
            else:
                self.log(f"直接使用数据: {key}, 类型: {type(value)}")
                prepared_data[key] = value

        self.log(f"prepare_inputs完成，输出数据键: {list(prepared_data.keys())}")
        return prepared_data

    def save_outputs(self, output_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        保存输出数据，将大型数据对象存储到MinIO

        Args:
            output_data: 原始输出数据

        Returns:
            处理后的输出数据（包含MinIO引用）
        """
        saved_data = {}

        for key, value in output_data.items():
            try:
                # 检查是否需要存储到MinIO
                if self.data_manager.should_store_to_minio(value):
                    minio_ref = self.data_manager.save_data(
                        value, f"{self.node_id}_{key}"
                    )
                    saved_data[key] = minio_ref
                    self.log(f"数据已保存到MinIO: {key} -> {minio_ref['object_name']}")
                else:
                    saved_data[key] = value
            except Exception as e:
                self.log(f"保存数据失败: {key} -> {str(e)}", "error")
                # 对于无法序列化的对象，提供一个安全的替代
                if hasattr(value, "__class__"):
                    saved_data[key] = {
                        "error": f"数据保存失败: {str(e)}",
                        "type": str(type(value)),
                        "description": f"无法序列化的{type(value).__name__}对象",
                    }
                else:
                    saved_data[key] = {"error": f"数据保存失败: {str(e)}"}
        # 数据保存完成，记录到日志
        self.log(f"输出数据保存完成，保存后的数据键: {list(saved_data.keys())}")
        return saved_data

    def get_config_value(self, key: str, default: Any = None) -> Any:
        """
        获取配置值

        Args:
            key: 配置键
            default: 默认值

        Returns:
            配置值
        """
        # 类型检查和防护
        if not isinstance(self.config, dict):
            self.log(
                f"警告: config不是字典类型，而是{type(self.config)}，返回默认值",
                "warning",
            )
            return default
        return self.config.get(key, default)
