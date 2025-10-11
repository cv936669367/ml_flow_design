#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
流程实例管理API路由
"""

import logging
from flask import Blueprint, request, jsonify
from marshmallow import Schema, fields, ValidationError
from typing import Dict, Any

from services.flow_instance_service import FlowInstanceService
from utils.response import success_response, error_response
from utils.auth import require_auth  # 假设有认证装饰器
from websocket.events import get_websocket_manager

logger = logging.getLogger(__name__)

# 创建蓝图
flow_instances_bp = Blueprint(
    "flow_instances", __name__, url_prefix="/api/flow-instances"
)

# 初始化服务
flow_instance_service = FlowInstanceService()


# ==================== 请求参数验证Schema ====================

websocket_manager = None


def _get_websocket_manager():
    """
    获取WebSocket管理器实例，延迟初始化以避免循环依赖
    """
    global websocket_manager
    if websocket_manager is None:
        try:
            websocket_manager = get_websocket_manager()
        except RuntimeError:
            # WebSocket管理器未初始化时的处理
            logger.warning("WebSocket管理器未初始化，将跳过WebSocket广播")
            return None
    return websocket_manager


class CreateFlowInstanceSchema(Schema):
    """创建流程实例请求参数Schema"""

    name = fields.Str(required=True, validate=lambda x: len(x.strip()) > 0)
    description = fields.Str(load_default="")
    template_id = fields.Str(load_default=None, allow_none=True)
    flow_data = fields.Dict(load_default={"nodes": [], "edges": []})


class UpdateFlowInstanceSchema(Schema):
    """更新流程实例请求参数Schema"""

    name = fields.Str(validate=lambda x: len(x.strip()) > 0)
    description = fields.Str()
    flow_data = fields.Dict()


class UpdateFlowSchema(Schema):
    """更新流程数据请求参数Schema"""

    flow_data = fields.Dict(required=True)


class ListFlowInstancesSchema(Schema):
    """列表查询请求参数Schema"""

    page = fields.Int(load_default=1, validate=lambda x: x > 0)
    page_size = fields.Int(load_default=20, validate=lambda x: 0 < x <= 100)
    search = fields.Str(load_default="")
    status = fields.Str(load_default=None, allow_none=True)
    template_id = fields.Str(load_default=None, allow_none=True)
    sort_by = fields.Str(load_default="created_at")
    sort_order = fields.Str(
        load_default="desc", validate=lambda x: x in ["asc", "desc"]
    )


# ==================== API路由 ====================


@flow_instances_bp.route("", methods=["POST"])
# @require_auth  # 需要认证
def create_flow_instance():
    """
    创建流程实例

    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = CreateFlowInstanceSchema()
        data = schema.load(request.get_json() or {})

        # 创建流程实例
        success, message, instance = flow_instance_service.create_instance(
            name=data["name"],
            description=data["description"],
            template_id=data["template_id"],
            flow_data=data["flow_data"],
        )

        if not success:
            logger.warning(f"创建流程实例失败: {message}")
            return error_response(message=message, status_code=400)

        logger.info(f"创建流程实例成功: {instance.id}")

        return success_response(data=instance.to_dict(), message="流程实例创建成功")

    except ValidationError as e:
        logger.warning(f"创建流程实例参数验证失败: {e.messages}")
        return error_response(
            message="参数验证失败", details=e.messages, status_code=400
        )

    except Exception as e:
        logger.error(f"创建流程实例失败: {str(e)}")
        return error_response(
            message="创建流程实例失败", details=str(e), status_code=500
        )


@flow_instances_bp.route("", methods=["GET"])
# @require_auth
def list_flow_instances():
    """
    获取流程实例列表

    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = ListFlowInstancesSchema()
        params = schema.load(request.args.to_dict())

        # 查询流程实例列表
        result = flow_instance_service.list_instances(
            page=params["page"],
            per_page=params["page_size"],
            search=params["search"],
            status_filter=params["status"],
            template_id=params["template_id"],
            sort_by=params["sort_by"],
            sort_order=params["sort_order"],
        )

        return success_response(data=result, message="获取流程实例列表成功")

    except ValidationError as e:
        logger.warning(f"获取流程实例列表参数验证失败: {e.messages}")
        return error_response(
            message="参数验证失败", details=e.messages, status_code=400
        )

    except Exception as e:
        logger.error(f"获取流程实例列表失败: {str(e)}")
        return error_response(
            message="获取流程实例列表失败", details=str(e), status_code=500
        )


@flow_instances_bp.route("/<instance_id>", methods=["GET"])
# @require_auth
def get_flow_instance(instance_id: str):
    """
    获取流程实例详情

    Args:
        instance_id: 流程实例ID

    Returns:
        JSON响应
    """
    try:
        # 获取查询参数
        include_details = request.args.get("include_details", "false").lower() == "true"

        # 查询流程实例
        if include_details:
            instance = flow_instance_service.get_instance_with_details(instance_id)
        else:
            instance = flow_instance_service.get_instance(instance_id)

        if not instance:
            return error_response(message="流程实例不存在", status_code=404)

        return success_response(
            data=instance.to_dict() if hasattr(instance, "to_dict") else instance,
            message="获取流程实例详情成功",
        )

    except Exception as e:
        logger.error(f"获取流程实例详情失败: {str(e)}")
        return error_response(
            message="获取流程实例详情失败", details=str(e), status_code=500
        )


@flow_instances_bp.route("/<instance_id>", methods=["PUT"])
# @require_auth
def update_flow_instance(instance_id: str):
    """
    更新流程实例

    Args:
        instance_id: 流程实例ID

    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = UpdateFlowInstanceSchema()
        data = schema.load(request.get_json() or {})

        # 更新流程实例
        success, message, instance = flow_instance_service.update_instance(
            instance_id, **data
        )

        if not success:
            status_code = 404 if "不存在" in message else 400
            return error_response(message=message, status_code=status_code)

        logger.info(f"更新流程实例成功: {instance_id}")

        # WebSocket广播：节点初始化状态
        websocket_manager = _get_websocket_manager()
        logger.info(f"WebSocket管理器状态: {websocket_manager is not None}")
        if websocket_manager:
            logger.info(f"广播节点初始化状态: instance_id={instance_id}")
            websocket_manager.broadcast_instance_update(instance_id, instance.to_dict())
        else:
            logger.error("WebSocket管理器未初始化，无法广播实例状态")

        return success_response(data=instance.to_dict(), message="流程实例更新成功")

    except ValidationError as e:
        logger.warning(f"更新流程实例参数验证失败: {e.messages}")
        return error_response(
            message="参数验证失败", details=e.messages, status_code=400
        )

    except Exception as e:
        logger.error(f"更新流程实例失败: {str(e)}")
        return error_response(
            message="更新流程实例失败", details=str(e), status_code=500
        )


@flow_instances_bp.route("/<instance_id>", methods=["DELETE"])
# @require_auth
def delete_flow_instance(instance_id: str):
    """
    删除流程实例

    Args:
        instance_id: 流程实例ID

    Returns:
        JSON响应
    """
    try:
        # 删除流程实例
        success = flow_instance_service.delete_instance(instance_id)

        if not success:
            return error_response(message="流程实例不存在", status_code=404)

        logger.info(f"删除流程实例成功: {instance_id}")

        return success_response(message="流程实例删除成功")

    except Exception as e:
        logger.error(f"删除流程实例失败: {str(e)}")
        return error_response(
            message="删除流程实例失败", details=str(e), status_code=500
        )


@flow_instances_bp.route("/<instance_id>/flow_data", methods=["PUT"])
# @require_auth
def update_flow_data(instance_id: str):
    """
    更新流程数据

    Args:
        instance_id: 流程实例ID

    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = UpdateFlowSchema()
        data = schema.load(request.get_json() or {})

        # 更新流程数据
        success, message = flow_instance_service.update_flow_data(
            instance_id=instance_id,
            flow_data=data["flow_data"],
        )

        if not success:
            return error_response(message=message, status_code=500)

        # 获取更新后的实例
        instance = flow_instance_service.get_instance(instance_id)

        # WebSocket广播：节点初始化状态
        websocket_manager = _get_websocket_manager()
        logger.info(f"WebSocket管理器状态: {websocket_manager is not None}")
        if websocket_manager:
            logger.info(f"广播节点初始化状态: instance_id={instance_id}")
            websocket_manager.broadcast_instance_update(instance_id, instance.to_dict())
        else:
            logger.error("WebSocket管理器未初始化，无法广播实例状态")
        logger.info(f"更新流程数据成功: {instance_id}")

        return success_response(data=instance.to_dict(), message="流程数据更新成功")

    except ValidationError as e:
        logger.warning(f"更新流程数据参数验证失败: {e.messages}")
        return error_response(
            message="参数验证失败", details=e.messages, status_code=400
        )

    except Exception as e:
        logger.error(f"更新流程数据失败: {str(e)}")
        return error_response(
            message="更新流程数据失败", details=str(e), status_code=500
        )


@flow_instances_bp.route("/<instance_id>/lock", methods=["POST"])
# @require_auth
def lock_flow_instance(instance_id: str):
    """
    锁定流程实例

    Args:
        instance_id: 流程实例ID

    Returns:
        JSON响应
    """
    try:
        # 锁定流程实例
        success = flow_instance_service.lock_instance(instance_id)

        if not success:
            return error_response(message="流程实例不存在或锁定失败", status_code=400)

        logger.info(f"锁定流程实例成功: {instance_id}")

        return success_response(message="流程实例锁定成功")

    except Exception as e:
        logger.error(f"锁定流程实例失败: {str(e)}")
        return error_response(
            message="锁定流程实例失败", details=str(e), status_code=500
        )


@flow_instances_bp.route("/<instance_id>/unlock", methods=["POST"])
# @require_auth
def unlock_flow_instance(instance_id: str):
    """
    解锁流程实例

    Args:
        instance_id: 流程实例ID

    Returns:
        JSON响应
    """
    try:
        # 解锁流程实例
        success = flow_instance_service.unlock_instance(instance_id)

        if not success:
            return error_response(message="流程实例不存在或解锁失败", status_code=400)

        logger.info(f"解锁流程实例成功: {instance_id}")

        return success_response(message="流程实例解锁成功")

    except Exception as e:
        logger.error(f"解锁流程实例失败: {str(e)}")
        return error_response(
            message="解锁流程实例失败", details=str(e), status_code=500
        )


@flow_instances_bp.route("/<instance_id>/validate", methods=["POST"])
# @require_auth
def validate_flow_instance(instance_id: str):
    """
    验证流程实例

    Args:
        instance_id: 流程实例ID

    Returns:
        JSON响应
    """
    try:
        # 验证流程实例
        validation_result = flow_instance_service.validate_instance(instance_id)

        if validation_result is None:
            return error_response(message="流程实例不存在", status_code=404)

        return success_response(data=validation_result, message="流程实例验证完成")

    except Exception as e:
        logger.error(f"验证流程实例失败: {str(e)}")
        return error_response(
            message="验证流程实例失败", details=str(e), status_code=500
        )


@flow_instances_bp.route("/<instance_id>/execution-order", methods=["GET"])
# @require_auth
def get_execution_order(instance_id: str):
    """
    获取节点执行顺序

    Args:
        instance_id: 流程实例ID

    Returns:
        JSON响应
    """
    try:
        # 获取执行顺序
        execution_order = flow_instance_service.get_node_execution_order(instance_id)

        if execution_order is None:
            return error_response(message="流程实例不存在", status_code=404)

        return success_response(
            data={"execution_order": execution_order}, message="获取节点执行顺序成功"
        )

    except Exception as e:
        logger.error(f"获取节点执行顺序失败: {str(e)}")
        return error_response(
            message="获取节点执行顺序失败", details=str(e), status_code=500
        )


# ==================== 错误处理 ====================


@flow_instances_bp.errorhandler(404)
def handle_not_found(error):
    """处理404错误"""
    return error_response(message="资源不存在", status_code=404)


@flow_instances_bp.errorhandler(400)
def handle_bad_request(error):
    """处理400错误"""
    return error_response(message="请求参数错误", status_code=400)


@flow_instances_bp.errorhandler(500)
def handle_internal_error(error):
    """处理500错误"""
    logger.error(f"内部服务器错误: {str(error)}")
    return error_response(message="内部服务器错误", status_code=500)
