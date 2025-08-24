#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flow edges model for storing workflow connections.
"""

from sqlalchemy import Column, String, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from .base import BaseModel


class FlowEdge(BaseModel):
    """
    流程连线表
    
    用于存储工作流程中节点间的连接关系，包括参数映射
    """
    
    __tablename__ = "flow_edges"
    
    # 流程实例ID
    instance_id = Column(
        String(32),
        ForeignKey("flow_instances.id", ondelete="CASCADE"),
        nullable=False,
        comment="流程实例ID"
    )
    
    # 源节点ID
    source_node_id = Column(
        String(32),
        ForeignKey("flow_nodes.id", ondelete="CASCADE"),
        nullable=False,
        comment="源节点ID"
    )
    
    # 目标节点ID
    target_node_id = Column(
        String(32),
        ForeignKey("flow_nodes.id", ondelete="CASCADE"),
        nullable=False,
        comment="目标节点ID"
    )
    
    # 源端口名称
    source_port = Column(String(50), nullable=False, comment="源端口名称")
    
    # 目标端口名称
    target_port = Column(String(50), nullable=False, comment="目标端口名称")
    
    # 数据类型
    data_type = Column(String(50), nullable=False, comment="数据类型")
    
    # 是否为必需连接
    is_required = Column(
        Boolean, nullable=False, default=False, comment="是否为必需连接"
    )
    
    # 连线在画布中的唯一标识
    canvas_id = Column(String(50), nullable=False, comment="连线在画布中的唯一标识")
    
    # 关联流程实例
    flow_instance = relationship(
        "FlowInstance",
        foreign_keys=[instance_id],
        backref="edges"
    )
    
    # 关联源节点
    source_node = relationship(
        "FlowNode",
        foreign_keys=[source_node_id],
        backref="outgoing_edges"
    )
    
    # 关联目标节点
    target_node = relationship(
        "FlowNode",
        foreign_keys=[target_node_id],
        backref="incoming_edges"
    )
    
    # 创建索引
    __table_args__ = (
        Index("idx_flow_edges_instance_id", "instance_id"),
        Index("idx_flow_edges_source", "source_node_id"),
        Index("idx_flow_edges_target", "target_node_id"),
        Index("idx_flow_edges_canvas_id", "canvas_id"),
    )
    
    def validate_connection(self):
        """
        验证连接的有效性
        """
        # 检查源节点是否有该输出端口
        source_outputs = self.source_node.get_output_ports()
        if self.source_port not in source_outputs:
            return False, f"源节点没有输出端口: {self.source_port}"
        
        # 检查目标节点是否有该输入端口
        target_inputs = self.target_node.get_input_ports()
        if self.target_port not in target_inputs:
            return False, f"目标节点没有输入端口: {self.target_port}"
        
        # 检查数据类型兼容性
        source_schema = self.source_node.output_schema or {}
        target_schema = self.target_node.input_schema or {}
        
        source_type = source_schema.get(self.source_port, {}).get("type")
        target_type = target_schema.get(self.target_port, {}).get("type")
        
        if source_type and target_type and source_type != target_type:
            # 检查类型兼容性
            compatible_types = {
                "dataframe": ["dataframe", "data"],
                "data": ["dataframe", "data"],
                "array": ["array", "list"],
                "list": ["array", "list"],
                "number": ["number", "integer", "float"],
                "integer": ["number", "integer"],
                "float": ["number", "float"],
            }
            
            if source_type not in compatible_types.get(target_type, []):
                return False, f"数据类型不兼容: {source_type} -> {target_type}"
        
        return True, "连接有效"
    
    def __repr__(self):
        return f"<FlowEdge(id='{self.id}', {self.source_port}->{self.target_port})>"