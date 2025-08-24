"""
Author: H_x
Date: 2025-08-21 18:30:20
LastEditTime: 2025-08-21 19:46:48
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/backend/models/node_config_type.py
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Node types model for storing available node types.
"""

import json
from sqlalchemy import Column, String, Text, Index
from sqlalchemy.dialects.postgresql import JSONB
from .base import BaseModel


class NodeType(BaseModel):
    """
    节点类型表

    用于存储可用的节点类型定义，包括输入输出模式、参数模式等
    """

    __tablename__ = "node_types"

    # 节点类型名称
    name = Column(String(100), nullable=False, unique=True, comment="节点类型名称")

    # 节点类型分类
    category = Column(
        String(50), nullable=False, comment="节点类型分类"
    )

    # 输入模式定义
    input_schema = Column(
        JSONB, nullable=False, default={}, comment="输入模式定义"
    )

    # 输出模式定义
    output_schema = Column(
        JSONB, nullable=False, default={}, comment="输出模式定义"
    )

    # 参数模式定义
    parameter_schema = Column(
        JSONB, nullable=False, default={}, comment="参数模式定义"
    )

    # 节点图标
    icon = Column(String(100), nullable=True, comment="节点图标")

    # 节点描述
    description = Column(Text, nullable=True, comment="节点描述")

    # 创建索引
    __table_args__ = (
        Index("idx_node_types_category", "category"),
        Index("idx_node_types_name", "name"),
    )

    def to_dict(self):
        """
        转换为字典格式
        """
        result = super().to_dict()
        # 确保JSON字段是字典格式
        for field in ["input_schema", "output_schema", "parameter_schema"]:
            value = getattr(self, field)
            if isinstance(value, str):
                try:
                    result[field] = json.loads(value)
                except json.JSONDecodeError:
                    result[field] = {}
            else:
                result[field] = value or {}
        return result

    def get_input_ports(self):
        """
        获取输入端口列表
        """
        schema = self.input_schema or {}
        return list(schema.keys())

    def get_output_ports(self):
        """
        获取输出端口列表
        """
        schema = self.output_schema or {}
        return list(schema.keys())

    def get_required_inputs(self):
        """
        获取必需的输入端口
        """
        schema = self.input_schema or {}
        required = []
        for port, config in schema.items():
            if config.get("required", False):
                required.append(port)
        return required

    def __repr__(self):
        return f"<NodeType(id='{self.id}', name='{self.name}', category='{self.category}')>"
