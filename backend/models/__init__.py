"""
Author: H_x
Date: 2025-08-21 18:28:13
LastEditTime: 2025-09-06 23:03:23
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/backend/models/__init__.py
"""

"""
Author: H_x
Date: 2025-08-21 18:28:13
LastEditTime: 2025-08-21 19:48:10
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/backend/models/__init__.py
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Models package for AI Flow Design backend.

This package contains all database models for the application.
"""

from flask_sqlalchemy import SQLAlchemy

# 创建SQLAlchemy实例
db = SQLAlchemy()
from .base import BaseModel
from .node_config_type import NodeType
from .node_config_info import NodeConfigInfo
from .flow_instances import FlowInstance
from .flow_executions import FlowExecution
from .node_executions import NodeExecution
from .product_artifacts import ProductArtifact

__all__ = [
    "db",
    "BaseModel",
    "NodeType",
    "NodeConfigInfo",
    "FlowInstance",
    "FlowExecution",
    "NodeExecution",
    "ProductArtifact",
]
