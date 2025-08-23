"""
Author: H_x
Date: 2025-08-21 18:31:05
LastEditTime: 2025-08-21 19:47:28
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/backend/models/node_config_info.py
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Node configuration model.
"""

import json
from sqlalchemy import Column, String, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSON
from .base import BaseModel
from .node_config_type import NodeConfigType


class NodeConfigInfo(BaseModel):
    """
    节点配置表

    用于存储具体的节点配置信息，包括节点的参数、输入输出定义等
    """

    __tablename__ = "node_config_info"

    # 配置名称
    config_name = Column(String(100), nullable=False, comment="节点配置名称")

    # 配置编码
    config_code = Column(
        String(50), nullable=False, unique=True, comment="节点配置编码，唯一标识"
    )

    # 类型编码，关联节点配置类型表
    type_code = Column(
        String(50),
        ForeignKey("node_config_type.type_code"),
        nullable=False,
        comment="节点类型编码，关联node_config_type表",
    )

    # 节点配置JSON数据
    config_data = Column(
        JSON, nullable=False, comment="节点配置JSON数据，包含参数定义、输入输出等"
    )
    # 节点图标
    icon = Column(String(100), nullable=True, comment="节点图标")
    # 配置标签
    tags = Column(Text, nullable=True, comment="配置标签，多个标签用逗号分隔")

    # 关联节点配置类型
    node_config_type = relationship(
        "NodeConfigType",
        foreign_keys=[type_code],
        primaryjoin="NodeConfigInfo.type_code == NodeConfigType.type_code",
    )

    def to_dict(self):
        """
        转换为字典格式
        """
        result = super().to_dict()
        # 确保config_data是字典格式
        if isinstance(self.config_data, str):
            try:
                result["config_data"] = json.loads(self.config_data)
            except json.JSONDecodeError:
                result["config_data"] = {}
        else:
            result["config_data"] = self.config_data or {}

        # 添加节点类型信息
        if self.node_config_type:
            result["type_name"] = self.node_config_type.type_name

        return result

    def __repr__(self):
        return f"<NodeConfig(id='{self.id}', config_code='{self.config_code}', type_code='{self.type_code}')>"
