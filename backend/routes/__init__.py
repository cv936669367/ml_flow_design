"""
Author: H_x
Date: 2025-08-31 23:32:24
LastEditTime: 2025-09-19 00:21:29
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/backend/routes/__init__.py
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
路由模块

注册所有API蓝图
"""

from flask import Flask
from .flow_instances import flow_instances_bp
from .flow_executions import flow_executions_bp
from .node_types import node_types_bp
from .file_storage import file_storage_bp
from .node_utils import node_types_bp as node_utils_bp


def register_blueprints(app: Flask):
    """
    注册所有蓝图到Flask应用

    Args:
        app: Flask应用实例
    """
    # 注册流程实例管理蓝图
    app.register_blueprint(flow_instances_bp)

    # 注册流程执行控制蓝图
    app.register_blueprint(flow_executions_bp)

    # 注册节点类型管理蓝图
    app.register_blueprint(node_types_bp)

    # 注册文件存储蓝图
    app.register_blueprint(file_storage_bp)

    # 注册节点工具蓝图
    app.register_blueprint(node_utils_bp)


__all__ = [
    "flow_instances_bp",
    "flow_executions_bp",
    "node_types_bp",
    "file_storage_bp",
    "node_utils_bp",
]
