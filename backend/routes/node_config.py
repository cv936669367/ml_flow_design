#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Node configuration routes.
节点配置相关的API路由
"""

from flask import Blueprint, request, jsonify, current_app
import logging
from datetime import datetime

# 导入模型
from models.node_config_type import NodeConfigType
from models.node_config_info import NodeConfigInfo
from models.database import db

node_config_bp = Blueprint("node_config", __name__)
logger = logging.getLogger(__name__)


@node_config_bp.route("/node_config_tree", methods=["GET"])
def get_node_config_tree():
    """
    获取节点配置树形结构

    Returns:
        JSON: 树形结构数据，第一级是NodeConfigType按order排序，children是对应的NodeConfigInfo
    """
    try:
        # 查询所有正常状态的节点配置类型，按order排序
        config_types = NodeConfigType.filter_by(status=1).order_by("order").all()

        tree_data = []

        for config_type in config_types:
            # 查询该类型下的所有节点配置信息
            config_infos = (
                NodeConfigInfo.filter_by(type_code=config_type.type_code, status=1)
                .order_by("order")
                .all()
            )

            # 构建树形节点
            type_node = {
                "id": config_type.id,
                "type_code": config_type.type_code,
                "type_name": config_type.type_name,
                "icon": config_type.icon,
                "desc": config_type.desc,
                "order": config_type.order,
                "node_type": "config_type",
                "children": [],
            }

            # 添加子节点（节点配置信息）
            for config_info in config_infos:
                config_node = {
                    "id": config_info.id,
                    "config_code": config_info.config_code,
                    "config_name": config_info.config_name,
                    "type_code": config_info.type_code,
                    "config_data": config_info.config_data,
                    "icon": config_info.icon,
                    "tags": config_info.tags,
                    "desc": config_info.desc,
                    "order": config_info.order,
                    "node_type": "config_info",
                }
                type_node["children"].append(config_node)

            tree_data.append(type_node)

        logger.info(f"获取节点配置树形结构成功，共 {len(tree_data)} 个类型节点")

        return (
            jsonify(
                {
                    "success": True,
                    "data": tree_data,
                    "message": "获取节点配置树形结构成功",
                    "total_types": len(tree_data),
                    "total_configs": sum(len(node["children"]) for node in tree_data),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"获取节点配置树形结构失败: {str(e)}")
        return (
            jsonify(
                {
                    "success": False,
                    "error": f"获取节点配置树形结构失败: {str(e)}",
                    "data": [],
                }
            ),
            500,
        )
