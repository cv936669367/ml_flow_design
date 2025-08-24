#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flow nodes model for storing workflow nodes.
"""

import json
from sqlalchemy import Column, String, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from .base import BaseModel


class FlowNode(BaseModel):
    """
    流程节点表
    
    用于存储工作流程中的节点信息，包括节点类型、位置、参数等
    """
    
    __tablename__ = "flow_nodes"
    
    # 流程实例ID
    instance_id = Column(
        String(32),
        ForeignKey("flow_instances.id", ondelete="CASCADE"),
        nullable=False,
        comment="流程实例ID"
    )
    
    # 节点类型
    node_type = Column(String(50), nullable=False, comment="节点类型")
    
    # 节点标签
    label = Column(String(100), nullable=False, comment="节点标签")
    
    # 节点位置信息
    position = Column(
        JSONB, nullable=False, default={"x": 0, "y": 0}, comment="节点位置信息"
    )
    
    # 节点参数配置
    parameters = Column(
        JSONB, nullable=False, default={}, comment="节点参数配置"
    )
    
    # 输入模式定义
    input_schema = Column(
        JSONB, nullable=False, default={}, comment="输入模式定义"
    )
    
    # 输出模式定义
    output_schema = Column(
        JSONB, nullable=False, default={}, comment="输出模式定义"
    )
    
    # 节点在画布中的唯一标识
    canvas_id = Column(String(50), nullable=False, comment="节点在画布中的唯一标识")
    
    # 关联流程实例
    flow_instance = relationship(
        "FlowInstance",
        foreign_keys=[instance_id],
        backref="nodes"
    )
    
    # 创建索引
    __table_args__ = (
        Index("idx_flow_nodes_instance_id", "instance_id"),
        Index("idx_flow_nodes_type", "node_type"),
        Index("idx_flow_nodes_canvas_id", "canvas_id"),
    )
    
    def to_dict(self):
        """
        转换为字典格式
        """
        result = super().to_dict()
        # 确保JSON字段是字典格式
        for field in ["position", "parameters", "input_schema", "output_schema"]:
            value = getattr(self, field)
            if isinstance(value, str):
                try:
                    result[field] = json.loads(value)
                except json.JSONDecodeError:
                    result[field] = {}
            else:
                result[field] = value or {}
        return result
    
    def update_position(self, x, y):
        """
        更新节点位置
        """
        self.position = {"x": x, "y": y}
    
    def update_parameters(self, parameters):
        """
        更新节点参数
        """
        self.parameters = parameters
    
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
    
    def is_required_input(self, port_name):
        """
        检查输入端口是否为必需
        """
        schema = self.input_schema or {}
        port_config = schema.get(port_name, {})
        return port_config.get("required", False)
    
    def __repr__(self):
        return f"<FlowNode(id='{self.id}', canvas_id='{self.canvas_id}', type='{self.node_type}')>"