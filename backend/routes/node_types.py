#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
节点类型管理API路由
"""

import logging
from flask import Blueprint, request, jsonify
from marshmallow import Schema, fields, ValidationError
from typing import Dict, Any

from models import NodeType
from app import db
from utils.response import success_response, error_response
from utils.auth import require_auth  # 假设有认证装饰器

logger = logging.getLogger(__name__)

# 创建蓝图
node_types_bp = Blueprint("node_types", __name__, url_prefix="/api/node-types")


# ==================== 请求参数验证Schema ====================


class CreateNodeTypeSchema(Schema):
    """创建节点类型请求参数Schema"""

    name = fields.Str(required=True, validate=lambda x: len(x.strip()) > 0)
    category = fields.Str(required=True)
    input_schema = fields.Dict(missing={})
    output_schema = fields.Dict(missing={})
    parameter_schema = fields.Dict(missing={})
    icon = fields.Str(missing="")
    description = fields.Str(missing="")


class UpdateNodeTypeSchema(Schema):
    """更新节点类型请求参数Schema"""

    name = fields.Str(validate=lambda x: len(x.strip()) > 0)
    category = fields.Str()
    input_schema = fields.Dict()
    output_schema = fields.Dict()
    parameter_schema = fields.Dict()
    icon = fields.Str()
    description = fields.Str()


class ListNodeTypesSchema(Schema):
    """列表查询请求参数Schema"""

    page = fields.Int(missing=1, validate=lambda x: x > 0)
    page_size = fields.Int(missing=20, validate=lambda x: 0 < x <= 100)
    category = fields.Str(missing=None, allow_none=True)
    search = fields.Str(missing="")
    sort_by = fields.Str(missing="name")
    sort_order = fields.Str(missing="asc", validate=lambda x: x in ["asc", "desc"])


# ==================== API路由 ====================


@node_types_bp.route("", methods=["POST"])
# @require_auth
def create_node_type():
    """
    创建节点类型

    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = CreateNodeTypeSchema()
        data = schema.load(request.get_json() or {})

        # 检查名称是否已存在
        existing = NodeType.query.filter_by(name=data["name"]).first()
        if existing:
            return error_response(message="节点类型名称已存在", status_code=400)

        # 创建节点类型
        node_type = NodeType(
            name=data["name"],
            category=data["category"],
            input_schema=data["input_schema"],
            output_schema=data["output_schema"],
            parameter_schema=data["parameter_schema"],
            icon=data["icon"],
            description=data["description"],
        )

        db.session.add(node_type)
        db.session.commit()

        logger.info(f"创建节点类型成功: {node_type.id}")

        return success_response(data=node_type.to_dict(), message="节点类型创建成功")

    except ValidationError as e:
        logger.warning(f"创建节点类型参数验证失败: {e.messages}")
        return error_response(
            message="参数验证失败", details=e.messages, status_code=400
        )

    except Exception as e:
        db.session.rollback()
        logger.error(f"创建节点类型失败: {str(e)}")
        return error_response(
            message="创建节点类型失败", details=str(e), status_code=500
        )


@node_types_bp.route("", methods=["GET"])
# @require_auth
def list_node_types():
    """
    获取节点类型列表

    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = ListNodeTypesSchema()
        params = schema.load(request.args.to_dict())

        # 构建查询
        query = NodeType.query

        # 分类过滤
        if params["category"]:
            query = query.filter(NodeType.category == params["category"])

        # 搜索过滤
        if params["search"]:
            search_term = f"%{params['search']}%"
            query = query.filter(
                db.or_(
                    NodeType.name.ilike(search_term),
                    NodeType.description.ilike(search_term),
                )
            )

        # 排序
        if params["sort_by"] == "name":
            order_column = NodeType.name
        elif params["sort_by"] == "category":
            order_column = NodeType.category
        elif params["sort_by"] == "created_at":
            order_column = NodeType.created_at
        else:
            order_column = NodeType.name

        if params["sort_order"] == "desc":
            order_column = order_column.desc()

        query = query.order_by(order_column)

        # 分页
        total = query.count()
        node_types = (
            query.offset((params["page"] - 1) * params["page_size"])
            .limit(params["page_size"])
            .all()
        )

        # 构建响应数据
        result = {
            "items": [node_type.to_dict() for node_type in node_types],
            "pagination": {
                "page": params["page"],
                "page_size": params["page_size"],
                "total": total,
                "pages": (total + params["page_size"] - 1) // params["page_size"],
            },
        }

        return success_response(data=result, message="获取节点类型列表成功")

    except ValidationError as e:
        logger.warning(f"获取节点类型列表参数验证失败: {e.messages}")
        return error_response(
            message="参数验证失败", details=e.messages, status_code=400
        )

    except Exception as e:
        logger.error(f"获取节点类型列表失败: {str(e)}")
        return error_response(
            message="获取节点类型列表失败", details=str(e), status_code=500
        )


@node_types_bp.route("/<node_type_id>", methods=["GET"])
# @require_auth
def get_node_type(node_type_id: str):
    """
    获取节点类型详情

    Args:
        node_type_id: 节点类型ID

    Returns:
        JSON响应
    """
    try:
        # 查询节点类型
        node_type = NodeType.query.get(node_type_id)

        if not node_type:
            return error_response(message="节点类型不存在", status_code=404)

        return success_response(
            data=node_type.to_dict(), message="获取节点类型详情成功"
        )

    except Exception as e:
        logger.error(f"获取节点类型详情失败: {str(e)}")
        return error_response(
            message="获取节点类型详情失败", details=str(e), status_code=500
        )


@node_types_bp.route("/<node_type_id>", methods=["PUT"])
# @require_auth
def update_node_type(node_type_id: str):
    """
    更新节点类型

    Args:
        node_type_id: 节点类型ID

    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = UpdateNodeTypeSchema()
        data = schema.load(request.get_json() or {})

        # 查询节点类型
        node_type = NodeType.query.get(node_type_id)

        if not node_type:
            return error_response(message="节点类型不存在", status_code=404)

        # 检查名称是否已存在（如果要更新名称）
        if "name" in data and data["name"] != node_type.name:
            existing = NodeType.query.filter_by(name=data["name"]).first()
            if existing:
                return error_response(message="节点类型名称已存在", status_code=400)

        # 更新字段
        for field, value in data.items():
            setattr(node_type, field, value)

        db.session.commit()

        logger.info(f"更新节点类型成功: {node_type_id}")

        return success_response(data=node_type.to_dict(), message="节点类型更新成功")

    except ValidationError as e:
        logger.warning(f"更新节点类型参数验证失败: {e.messages}")
        return error_response(
            message="参数验证失败", details=e.messages, status_code=400
        )

    except Exception as e:
        db.session.rollback()
        logger.error(f"更新节点类型失败: {str(e)}")
        return error_response(
            message="更新节点类型失败", details=str(e), status_code=500
        )


@node_types_bp.route("/<node_type_id>", methods=["DELETE"])
# @require_auth
def delete_node_type(node_type_id: str):
    """
    删除节点类型

    Args:
        node_type_id: 节点类型ID

    Returns:
        JSON响应
    """
    try:
        # 查询节点类型
        node_type = NodeType.query.get(node_type_id)

        if not node_type:
            return error_response(message="节点类型不存在", status_code=404)

        # 检查是否有关联的节点在使用
        from models.flow_nodes import FlowNode

        related_nodes = FlowNode.query.filter_by(node_type=node_type.name).first()
        if related_nodes:
            return error_response(
                message="该节点类型正在被使用，无法删除", status_code=400
            )

        # 删除节点类型
        db.session.delete(node_type)
        db.session.commit()

        logger.info(f"删除节点类型成功: {node_type_id}")

        return success_response(message="节点类型删除成功")

    except Exception as e:
        db.session.rollback()
        logger.error(f"删除节点类型失败: {str(e)}")
        return error_response(
            message="删除节点类型失败", details=str(e), status_code=500
        )


@node_types_bp.route("/categories", methods=["GET"])
# @require_auth
def get_node_categories():
    """
    获取节点分类列表

    Returns:
        JSON响应
    """
    try:
        # 查询所有分类
        categories = db.session.query(NodeType.category).distinct().all()
        category_list = [category[0] for category in categories if category[0]]

        return success_response(
            data={"categories": sorted(category_list)}, message="获取节点分类列表成功"
        )

    except Exception as e:
        logger.error(f"获取节点分类列表失败: {str(e)}")
        return error_response(
            message="获取节点分类列表失败", details=str(e), status_code=500
        )


@node_types_bp.route("/<node_type_id>/ports", methods=["GET"])
# @require_auth
def get_node_type_ports(node_type_id: str):
    """
    获取节点类型的端口信息

    Args:
        node_type_id: 节点类型ID

    Returns:
        JSON响应
    """
    try:
        # 查询节点类型
        node_type = NodeType.query.get(node_type_id)

        if not node_type:
            return error_response(message="节点类型不存在", status_code=404)

        # 获取端口信息
        input_ports = node_type.get_input_ports()
        output_ports = node_type.get_output_ports()
        required_inputs = node_type.get_required_inputs()

        return success_response(
            data={
                "input_ports": input_ports,
                "output_ports": output_ports,
                "required_inputs": required_inputs,
            },
            message="获取节点类型端口信息成功",
        )

    except Exception as e:
        logger.error(f"获取节点类型端口信息失败: {str(e)}")
        return error_response(
            message="获取节点类型端口信息失败", details=str(e), status_code=500
        )


@node_types_bp.route("/validate-schema", methods=["POST"])
# @require_auth
def validate_node_schema():
    """
    验证节点Schema

    Returns:
        JSON响应
    """
    try:
        data = request.get_json() or {}
        schema_type = data.get("schema_type")  # input, output, parameter
        schema_data = data.get("schema_data", {})

        if not schema_type or schema_type not in ["input", "output", "parameter"]:
            return error_response(
                message="无效的schema_type，必须是input、output或parameter",
                status_code=400,
            )

        # 这里可以添加具体的Schema验证逻辑
        # 例如验证JSON Schema格式是否正确

        # 简单验证：检查是否是有效的字典
        if not isinstance(schema_data, dict):
            return error_response(
                message="schema_data必须是有效的JSON对象", status_code=400
            )

        # 验证通过
        return success_response(data={"valid": True}, message="Schema验证通过")

    except Exception as e:
        logger.error(f"验证节点Schema失败: {str(e)}")
        return error_response(
            message="验证节点Schema失败", details=str(e), status_code=500
        )


# ==================== 错误处理 ====================


@node_types_bp.errorhandler(404)
def handle_not_found(error):
    """处理404错误"""
    return error_response(message="资源不存在", status_code=404)


@node_types_bp.errorhandler(400)
def handle_bad_request(error):
    """处理400错误"""
    return error_response(message="请求参数错误", status_code=400)


@node_types_bp.errorhandler(500)
def handle_internal_error(error):
    """处理500错误"""
    logger.error(f"内部服务器错误: {str(error)}")
    return error_response(message="内部服务器错误", status_code=500)
