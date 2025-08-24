#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Node executions model for storing node execution records.
"""

import json
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from .base import BaseModel


class NodeExecution(BaseModel):
    """
    节点执行表
    
    用于存储工作流程中单个节点的执行记录，包括输入输出数据、日志等
    """
    
    __tablename__ = "node_executions"
    
    # 流程执行ID
    execution_id = Column(
        String(32),
        ForeignKey("flow_executions.id", ondelete="CASCADE"),
        nullable=False,
        comment="流程执行ID"
    )
    
    # 节点ID
    node_id = Column(
        String(32),
        ForeignKey("flow_nodes.id", ondelete="CASCADE"),
        nullable=False,
        comment="节点ID"
    )
    
    # 执行状态：pending-等待，running-运行中，success-成功，error-错误，cancelled-已取消
    node_status = Column(
        String(20), nullable=False, default="pending",
        comment="执行状态：pending-等待，running-运行中，success-成功，error-错误，cancelled-已取消"
    )
    
    # 开始时间
    start_time = Column(
        DateTime, nullable=True, comment="开始时间"
    )
    
    # 结束时间
    end_time = Column(
        DateTime, nullable=True, comment="结束时间"
    )
    
    # 输入数据
    input_data = Column(
        JSONB, nullable=False, default={}, comment="输入数据"
    )
    
    # 输出数据
    output_data = Column(
        JSONB, nullable=False, default={}, comment="输出数据"
    )
    
    # 执行日志
    logs = Column(Text, nullable=True, comment="执行日志")
    
    # 错误信息
    error_message = Column(Text, nullable=True, comment="错误信息")
    
    # 执行次数
    execution_count = Column(
        String(10), nullable=False, default="0", comment="执行次数"
    )
    
    # 关联流程执行
    flow_execution = relationship(
        "FlowExecution",
        foreign_keys=[execution_id],
        backref="node_executions"
    )
    
    # 关联节点
    flow_node = relationship(
        "FlowNode",
        foreign_keys=[node_id],
        backref="executions"
    )
    
    # 创建索引
    __table_args__ = (
        Index("idx_node_executions_execution_id", "execution_id"),
        Index("idx_node_executions_node_id", "node_id"),
        Index("idx_node_executions_status", "node_status"),
    )
    
    def to_dict(self):
        """
        转换为字典格式
        """
        result = super().to_dict()
        # 确保JSON字段是字典格式
        for field in ["input_data", "output_data"]:
            value = getattr(self, field)
            if isinstance(value, str):
                try:
                    result[field] = json.loads(value)
                except json.JSONDecodeError:
                    result[field] = {}
            else:
                result[field] = value or {}
        
        # 格式化时间字段
        if self.start_time:
            result["start_time"] = self.start_time.isoformat()
        if self.end_time:
            result["end_time"] = self.end_time.isoformat()
        
        return result
    
    def start_execution(self, input_data=None):
        """
        开始执行
        """
        self.node_status = "running"
        self.start_time = datetime.utcnow()
        if input_data:
            self.input_data = input_data
        self.execution_count = str(int(self.execution_count or "0") + 1)
    
    def complete_execution(self, output_data=None):
        """
        完成执行
        """
        self.node_status = "success"
        self.end_time = datetime.utcnow()
        if output_data:
            self.output_data = output_data
    
    def fail_execution(self, error_message):
        """
        执行失败
        """
        self.node_status = "error"
        self.end_time = datetime.utcnow()
        self.error_message = error_message
    
    def cancel_execution(self):
        """
        取消执行
        """
        self.node_status = "cancelled"
        self.end_time = datetime.utcnow()
    
    def add_log(self, message, level="info"):
        """
        添加执行日志
        """
        timestamp = datetime.utcnow().isoformat()
        log_entry = f"[{timestamp}] [{level.upper()}] {message}\n"
        
        if not self.logs:
            self.logs = ""
        self.logs += log_entry
    
    def get_execution_time(self):
        """
        获取执行时间（秒）
        """
        if not self.start_time:
            return 0
        
        end_time = self.end_time or datetime.utcnow()
        return (end_time - self.start_time).total_seconds()
    
    def set_input(self, port_name, value):
        """
        设置输入数据
        """
        if not self.input_data:
            self.input_data = {}
        self.input_data[port_name] = value
    
    def get_input(self, port_name, default=None):
        """
        获取输入数据
        """
        if not self.input_data:
            return default
        return self.input_data.get(port_name, default)
    
    def set_output(self, port_name, value):
        """
        设置输出数据
        """
        if not self.output_data:
            self.output_data = {}
        self.output_data[port_name] = value
    
    def get_output(self, port_name, default=None):
        """
        获取输出数据
        """
        if not self.output_data:
            return default
        return self.output_data.get(port_name, default)
    
    def clear_data(self):
        """
        清空输入输出数据
        """
        self.input_data = {}
        self.output_data = {}
        self.logs = ""
        self.error_message = None
    
    def __repr__(self):
        return f"<NodeExecution(id='{self.id}', node_id='{self.node_id}', status='{self.node_status}')>"