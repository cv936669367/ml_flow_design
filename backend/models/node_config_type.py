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
Node configuration type model.
"""

from sqlalchemy import Column, String, Index
from .base import BaseModel


class NodeConfigType(BaseModel):
    """
    节点配置类型表

    用于存储不同类型的节点配置类型信息，如数据导入、数据处理、机器学习等
    """

    __tablename__ = "node_config_type"

    # 类型名称
    type_name = Column(
        String(100),
        nullable=False,
        comment="节点类型名称，如：数据导入、数据处理、机器学习模型等",
    )

    # 类型编码
    type_code = Column(
        String(50),
        nullable=False,
        unique=True,
        comment="节点类型编码，如：data_import、data_process、ml_model等",
    )

    # 图标
    icon = Column(String(100), nullable=True, comment="节点类型图标")

    def __repr__(self):
        return f"<NodeConfigType(id='{self.id}', type_code='{self.type_code}', type_name='{self.type_name}')>"
