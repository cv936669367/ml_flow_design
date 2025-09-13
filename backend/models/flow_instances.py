#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flow instances model for storing workflow instances.
"""

import json
from sqlalchemy import Column, String, Text, Boolean, Integer, Index
from sqlalchemy.dialects.postgresql import JSONB
from .base import BaseModel


class FlowInstance(BaseModel):
    """
    流程实例表
    
    用于存储工作流程实例的配置信息，包括画布数据、节点位置、连线等
    """
    
    __tablename__ = "flow_instances"
    
    # 流程实例名称
    name = Column(String(100), nullable=False, comment="流程实例名称")
    
    # 流程描述
    description = Column(Text, nullable=True, comment="流程描述")
    
    # 流程数据JSON（包含节点和连线的完整信息）
    flow_data = Column(
        JSONB, nullable=False, default={"nodes": [], "edges": []}, comment="流程数据JSON，包含节点和边的完整信息"
    )
    
    # 流程状态：draft-草稿，running-运行中，completed-已完成，error-错误，stopped-已停止
    flow_status = Column(
        String(20), nullable=False, default="draft", 
        comment="流程状态：draft-草稿，running-运行中，completed-已完成，error-错误，stopped-已停止"
    )
    
    # 是否锁定（执行时锁定，禁止编辑）
    is_locked = Column(
        Boolean, nullable=False, default=False, comment="是否锁定：执行时锁定，禁止编辑"
    )
    
    # 模板ID（如果基于模板创建）
    template_id = Column(String(32), nullable=True, comment="模板ID，如果基于模板创建")
    
    # 节点数量
    node_count = Column(Integer, nullable=False, default=0, comment="流程中的节点数量")
    
    # 边数量
    edge_count = Column(Integer, nullable=False, default=0, comment="流程中的边数量")
    
    # 最后执行时间
    last_execution_time = Column(String(50), nullable=True, comment="最后执行时间")
    
    # 创建索引
    __table_args__ = (
        Index("idx_flow_instances_status", "flow_status"),
        Index("idx_flow_instances_name", "name"),
        Index("idx_flow_instances_template", "template_id"),
    )
    
    def to_dict(self):
        """
        转换为字典格式
        """
        result = super().to_dict()
        # 确保flow_data是字典格式
        if isinstance(self.flow_data, str):
            result["flow_data"] = json.loads(self.flow_data)
        else:
            result["flow_data"] = self.flow_data or {"nodes": [], "edges": []}
        return result
    
    def update_flow_data(self, flow_data):
        """
        更新流程数据
        """
        self.flow_data = flow_data
        # 更新节点和边数量
        if isinstance(flow_data, dict):
            self.node_count = len(flow_data.get("nodes", []))
            self.edge_count = len(flow_data.get("edges", []))
    
    def lock(self):
        """
        锁定流程实例
        """
        self.is_locked = True
        self.flow_status = "running"
    
    def unlock(self):
        """
        解锁流程实例
        """
        self.is_locked = False
        if self.flow_status == "running":
            self.flow_status = "draft"
    
    def __repr__(self):
        return f"<FlowInstance(id='{self.id}', name='{self.name}', status='{self.flow_status}')>"