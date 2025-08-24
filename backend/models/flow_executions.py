#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flow executions model for storing workflow execution records.
"""

import json
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from .base import BaseModel


class FlowExecution(BaseModel):
    """
    流程执行表
    
    用于存储工作流程的执行记录，包括执行状态、变量、日志等
    """
    
    __tablename__ = "flow_executions"
    
    # 流程实例ID
    instance_id = Column(
        String(32),
        ForeignKey("flow_instances.id", ondelete="CASCADE"),
        nullable=False,
        comment="流程实例ID"
    )
    
    # 执行状态：pending-等待，running-运行中，completed-已完成，error-错误，cancelled-已取消
    execution_status = Column(
        String(20), nullable=False, default="pending",
        comment="执行状态：pending-等待，running-运行中，completed-已完成，error-错误，cancelled-已取消"
    )
    
    # 开始时间
    start_time = Column(
        DateTime, nullable=True, comment="开始时间"
    )
    
    # 结束时间
    end_time = Column(
        DateTime, nullable=True, comment="结束时间"
    )
    
    # 流程变量池
    variables = Column(
        JSONB, nullable=False, default={}, comment="流程变量池"
    )
    
    # 错误信息
    error_message = Column(Text, nullable=True, comment="错误信息")
    
    # 执行进度（0-100）
    progress = Column(
        String(10), nullable=False, default="0", comment="执行进度（0-100）"
    )
    
    # 当前执行节点ID
    current_node_id = Column(String(32), nullable=True, comment="当前执行节点ID")
    
    # 执行日志
    execution_logs = Column(Text, nullable=True, comment="执行日志")
    
    # 关联流程实例
    flow_instance = relationship(
        "FlowInstance",
        foreign_keys=[instance_id],
        backref="executions"
    )
    
    # 创建索引
    __table_args__ = (
        Index("idx_flow_executions_instance_id", "instance_id"),
        Index("idx_flow_executions_status", "execution_status"),
        Index("idx_flow_executions_start_time", "start_time"),
    )
    
    def to_dict(self):
        """
        转换为字典格式
        """
        result = super().to_dict()
        # 确保variables是字典格式
        if isinstance(self.variables, str):
            try:
                result["variables"] = json.loads(self.variables)
            except json.JSONDecodeError:
                result["variables"] = {}
        else:
            result["variables"] = self.variables or {}
        
        # 格式化时间字段
        if self.start_time:
            result["start_time"] = self.start_time.isoformat()
        if self.end_time:
            result["end_time"] = self.end_time.isoformat()
        
        return result
    
    def start_execution(self):
        """
        开始执行
        """
        self.execution_status = "running"
        self.start_time = datetime.utcnow()
        self.progress = "0"
    
    def complete_execution(self):
        """
        完成执行
        """
        self.execution_status = "completed"
        self.end_time = datetime.utcnow()
        self.progress = "100"
        self.current_node_id = None
    
    def fail_execution(self, error_message):
        """
        执行失败
        """
        self.execution_status = "error"
        self.end_time = datetime.utcnow()
        self.error_message = error_message
    
    def cancel_execution(self):
        """
        取消执行
        """
        self.execution_status = "cancelled"
        self.end_time = datetime.utcnow()
    
    def update_progress(self, progress, current_node_id=None):
        """
        更新执行进度
        """
        self.progress = str(progress)
        if current_node_id:
            self.current_node_id = current_node_id
    
    def set_variable(self, key, value):
        """
        设置流程变量
        """
        if not self.variables:
            self.variables = {}
        self.variables[key] = value
    
    def get_variable(self, key, default=None):
        """
        获取流程变量
        """
        if not self.variables:
            return default
        return self.variables.get(key, default)
    
    def clear_variables(self):
        """
        清空流程变量
        """
        self.variables = {}
    
    def add_log(self, message, level="info", node_id=None):
        """
        添加执行日志
        """
        timestamp = datetime.utcnow().isoformat()
        log_entry = f"[{timestamp}] [{level.upper()}]" + (f" [Node:{node_id}]" if node_id else "") + f" {message}\n"
        
        if not self.execution_logs:
            self.execution_logs = ""
        self.execution_logs += log_entry
    
    def get_execution_time(self):
        """
        获取执行时间（秒）
        """
        if not self.start_time:
            return 0
        
        end_time = self.end_time or datetime.utcnow()
        return (end_time - self.start_time).total_seconds()
    
    def __repr__(self):
        return f"<FlowExecution(id='{self.id}', status='{self.execution_status}', progress='{self.progress}%')>"