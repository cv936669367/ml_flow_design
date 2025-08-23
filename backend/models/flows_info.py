"""
Author: H_x
Date: 2025-08-21 18:31:59
LastEditTime: 2025-08-21 20:02:26
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/backend/models/flows_info.py
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flow model for storing workflow configurations.
"""

import json
from sqlalchemy import Column, String, Text, Integer, Index
from sqlalchemy.dialects.postgresql import JSON
from .base import BaseModel


class FlowInfo(BaseModel):
    """
    流程表

    用于存储工作流程的配置信息，包括节点、连接、参数等
    """

    __tablename__ = "flows_info"

    # 流程名称
    flow_name = Column(String(100), nullable=False, comment="流程名称")

    # 流程编码
    flow_code = Column(
        String(50), nullable=False, unique=True, comment="流程编码，唯一标识"
    )

    # 流程配置JSON数据
    flow_data = Column(
        JSON, nullable=False, comment="流程配置JSON数据，包含节点、边、参数等信息"
    )

    # # 流程版本
    # version = Column(String(20), nullable=False, default="1.0.0", comment="流程版本号")

    # 是否为模板
    is_template = Column(
        String(1), nullable=False, default="0", comment="是否为模板：1-是，0-否"
    )

    # 是否公开
    is_public = Column(
        String(1), nullable=False, default="0", comment="是否公开：1-公开，0-私有"
    )

    # 流程标签
    tags = Column(Text, nullable=True, comment="流程标签，多个标签用逗号分隔")

    # 节点数量
    node_count = Column(Integer, nullable=False, default=0, comment="流程中的节点数量")

    # 边数量
    edge_count = Column(Integer, nullable=False, default=0, comment="流程中的边数量")

    # 执行次数
    execution_count = Column(Integer, nullable=False, default=0, comment="流程执行次数")
    # 执行结果
    execution_result = Column(
        String(1), nullable=False, default="0", comment="执行结果：1-成功，0-失败"
    )
    # 运行日志
    execution_log = Column(Text, nullable=True, comment="流程执行日志")

    # 最后执行时间
    last_execution_time = Column(String(50), nullable=True, comment="最后执行时间")

    # 创建索引
    __table_args__ = (
        Index("idx_flow_code", "flow_code"),
        Index("idx_flow_template", "is_template"),
        Index("idx_flow_public", "is_public"),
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
            result["flow_data"] = self.flow_data
        return result
