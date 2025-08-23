"""
Author: H_x
Date: 2025-08-21 18:32:53
LastEditTime: 2025-08-21 20:10:04
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/backend/models/data_storage.py
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Data storage model for storing various types of data.
"""

import json
from sqlalchemy import Column, String, Text, Integer, BigInteger, Index
from sqlalchemy.dialects.postgresql import JSON
from .base import BaseModel


class DataStorage(BaseModel):
    """
    数据存储表

    用于存储各种类型的数据，包括数据集、模型结果、图表数据等
    """

    __tablename__ = "data_storages"

    # 数据JSON存储
    data_content = Column(
        JSON, nullable=True, comment="数据内容JSON存储，用于存储结构化数据"
    )

    # 关联流程ID
    flow_id = Column(String(100), nullable=True, comment="关联的流程ID")

    # 关联节点ID
    node_id = Column(String(100), nullable=True, comment="关联的节点ID")

    def to_dict(self):
        """
        转换为字典格式
        """
        result = super().to_dict()

        # 确保data_content是字典格式
        if isinstance(self.data_content, str):
            try:
                result["data_content"] = json.loads(self.data_content)
            except json.JSONDecodeError:
                result["data_content"] = {}
        else:
            result["data_content"] = self.data_content or {}
