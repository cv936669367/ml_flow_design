"""
Author: H_x
Date: 2025-09-13 23:24:33
LastEditTime: 2025-10-21 20:03:39
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/backend/routes/node_utils.py
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
节点类型管理API路由
"""

import logging
from flask import Blueprint, request, jsonify
from marshmallow import Schema, fields, ValidationError
from typing import Dict, Any

from models import db
from utils.response import success_response, error_response
from utils.auth import require_auth  # 假设有认证装饰器
from services.node_utils_service import NodeUtilsService

logger = logging.getLogger(__name__)

# 创建蓝图
node_types_bp = Blueprint("node_utils", __name__, url_prefix="/api/node-utils")


# ==================== API路由 ====================


@node_types_bp.route("/get_temp_input_options", methods=["GET"])
# @require_auth
def get_temp_input_options():
    """
    获取临时输入选项

    Query Parameters:
        flow_instance_id: 流程实例ID
        node_id: 目标节点ID
        input_param_name: 输入参数名称
        execution_id: 执行ID（可选，用于获取实际执行数据）

    Returns:
        JSON响应，包含选项数据
    """
    try:
        # 获取请求参数
        params = request.args.to_dict()
        flow_instance_id = params.get("flow_instance_id")
        node_id = params.get("node_id")
        input_param_name = params.get("input_param_name")
        execution_id = params.get("flow_execution_id")  # 新增可选参数

        # 参数验证
        if not flow_instance_id:
            return error_response(
                message="缺少必需参数: flow_instance_id", status_code=400
            )

        if not node_id:
            return error_response(message="缺少必需参数: node_id", status_code=400)

        if not input_param_name:
            return error_response(
                message="缺少必需参数: input_param_name", status_code=400
            )

        # 调用服务层方法
        node_utils_service = NodeUtilsService()
        result = node_utils_service.get_temp_input_options(
            flow_instance_id=flow_instance_id,
            execution_id=execution_id,  # 传递 execution_id
            node_id=node_id,
            input_param_name=input_param_name,
        )

        # 检查是否找到了连接的源节点
        if (
            "message" in result
            and result["message"] == "No connected source node found"
        ):
            return error_response(
                details=result, message="该参数暂无连接的上游节点", status_code=500
            )

        return success_response(data=result, message="获取临时输入选项成功")

    except ValueError as e:
        logger.error(f"参数错误: {str(e)}")
        return error_response(message="参数错误", details=str(e), status_code=400)
    except Exception as e:
        logger.error(f"获取临时输入选项失败: {str(e)}")
        return error_response(
            message="获取临时输入选项失败", details=str(e), status_code=500
        )
