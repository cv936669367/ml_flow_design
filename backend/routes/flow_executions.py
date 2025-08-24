#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
流程执行控制API路由
"""

import logging
from flask import Blueprint, request, jsonify
from marshmallow import Schema, fields, ValidationError
from typing import Dict, Any

from services.flow_execution_service import FlowExecutionService
from services.flow_instance_service import FlowInstanceService
from utils.response import success_response, error_response
from utils.auth import require_auth  # 假设有认证装饰器

logger = logging.getLogger(__name__)

# 创建蓝图
flow_executions_bp = Blueprint('flow_executions', __name__, url_prefix='/api/flow-executions')

# 初始化服务
flow_execution_service = FlowExecutionService()
flow_instance_service = FlowInstanceService()


# ==================== 请求参数验证Schema ====================

class StartExecutionSchema(Schema):
    """开始执行请求参数Schema"""
    instance_id = fields.Str(required=True)
    variables = fields.Dict(missing={})
    execution_mode = fields.Str(missing='full', validate=lambda x: x in ['full', 'single_node'])
    node_id = fields.Str(missing=None, allow_none=True)  # 单节点执行时需要


class UpdateVariablesSchema(Schema):
    """更新变量请求参数Schema"""
    variables = fields.Dict(required=True)


class ListExecutionsSchema(Schema):
    """列表查询请求参数Schema"""
    page = fields.Int(missing=1, validate=lambda x: x > 0)
    page_size = fields.Int(missing=20, validate=lambda x: 0 < x <= 100)
    instance_id = fields.Str(missing=None, allow_none=True)
    status = fields.Str(missing=None, allow_none=True)
    sort_by = fields.Str(missing='created_at')
    sort_order = fields.Str(missing='desc', validate=lambda x: x in ['asc', 'desc'])


# ==================== API路由 ====================

@flow_executions_bp.route('/start', methods=['POST'])
# @require_auth
def start_execution():
    """
    开始执行流程
    
    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = StartExecutionSchema()
        data = schema.load(request.get_json() or {})
        
        instance_id = data['instance_id']
        variables = data['variables']
        execution_mode = data['execution_mode']
        node_id = data['node_id']
        
        # 验证流程实例是否存在
        instance = flow_instance_service.get_instance(instance_id)
        if not instance:
            return error_response(
                message='流程实例不存在',
                status_code=404
            )
        
        # 单节点执行模式需要指定节点ID
        if execution_mode == 'single_node' and not node_id:
            return error_response(
                message='单节点执行模式需要指定node_id',
                status_code=400
            )
        
        # 开始执行
        if execution_mode == 'full':
            execution_id = flow_execution_service.start_flow_execution(
                instance_id=instance_id,
                variables=variables
            )
        else:
            execution_id = flow_execution_service.start_node_execution(
                instance_id=instance_id,
                node_id=node_id,
                variables=variables
            )
        
        logger.info(f"开始执行流程: {execution_id} (模式: {execution_mode})")
        
        return success_response(
            data={
                'execution_id': execution_id,
                'instance_id': instance_id,
                'execution_mode': execution_mode,
                'node_id': node_id
            },
            message='流程执行已开始'
        )
        
    except ValidationError as e:
        logger.warning(f"开始执行流程参数验证失败: {e.messages}")
        return error_response(
            message='参数验证失败',
            details=e.messages,
            status_code=400
        )
        
    except Exception as e:
        logger.error(f"开始执行流程失败: {str(e)}")
        return error_response(
            message='开始执行流程失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('/<execution_id>/stop', methods=['POST'])
# @require_auth
def stop_execution(execution_id: str):
    """
    停止执行流程
    
    Args:
        execution_id: 执行ID
        
    Returns:
        JSON响应
    """
    try:
        # 停止执行
        success = flow_execution_service.stop_flow_execution(execution_id)
        
        if not success:
            return error_response(
                message='执行记录不存在或停止失败',
                status_code=400
            )
        
        logger.info(f"停止执行流程成功: {execution_id}")
        
        return success_response(
            message='流程执行已停止'
        )
        
    except Exception as e:
        logger.error(f"停止执行流程失败: {str(e)}")
        return error_response(
            message='停止执行流程失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('/<execution_id>/status', methods=['GET'])
# @require_auth
def get_execution_status(execution_id: str):
    """
    获取执行状态
    
    Args:
        execution_id: 执行ID
        
    Returns:
        JSON响应
    """
    try:
        # 获取执行状态
        status = flow_execution_service.get_execution_status(execution_id)
        
        if not status:
            return error_response(
                message='执行记录不存在',
                status_code=404
            )
        
        return success_response(
            data=status,
            message='获取执行状态成功'
        )
        
    except Exception as e:
        logger.error(f"获取执行状态失败: {str(e)}")
        return error_response(
            message='获取执行状态失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('', methods=['GET'])
# @require_auth
def list_executions():
    """
    获取执行记录列表
    
    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = ListExecutionsSchema()
        params = schema.load(request.args.to_dict())
        
        # 查询执行记录列表
        result = flow_execution_service.list_executions(
            page=params['page'],
            page_size=params['page_size'],
            instance_id=params['instance_id'],
            status=params['status'],
            sort_by=params['sort_by'],
            sort_order=params['sort_order']
        )
        
        return success_response(
            data=result,
            message='获取执行记录列表成功'
        )
        
    except ValidationError as e:
        logger.warning(f"获取执行记录列表参数验证失败: {e.messages}")
        return error_response(
            message='参数验证失败',
            details=e.messages,
            status_code=400
        )
        
    except Exception as e:
        logger.error(f"获取执行记录列表失败: {str(e)}")
        return error_response(
            message='获取执行记录列表失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('/<execution_id>', methods=['GET'])
# @require_auth
def get_execution_detail(execution_id: str):
    """
    获取执行详情
    
    Args:
        execution_id: 执行ID
        
    Returns:
        JSON响应
    """
    try:
        # 获取执行详情
        execution = flow_execution_service.get_execution_detail(execution_id)
        
        if not execution:
            return error_response(
                message='执行记录不存在',
                status_code=404
            )
        
        return success_response(
            data=execution,
            message='获取执行详情成功'
        )
        
    except Exception as e:
        logger.error(f"获取执行详情失败: {str(e)}")
        return error_response(
            message='获取执行详情失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('/<execution_id>/variables', methods=['GET'])
# @require_auth
def get_execution_variables(execution_id: str):
    """
    获取执行变量
    
    Args:
        execution_id: 执行ID
        
    Returns:
        JSON响应
    """
    try:
        # 获取执行变量
        variables = flow_execution_service.get_execution_variables(execution_id)
        
        if variables is None:
            return error_response(
                message='执行记录不存在',
                status_code=404
            )
        
        return success_response(
            data={'variables': variables},
            message='获取执行变量成功'
        )
        
    except Exception as e:
        logger.error(f"获取执行变量失败: {str(e)}")
        return error_response(
            message='获取执行变量失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('/<execution_id>/variables', methods=['PUT'])
# @require_auth
def update_execution_variables(execution_id: str):
    """
    更新执行变量
    
    Args:
        execution_id: 执行ID
        
    Returns:
        JSON响应
    """
    try:
        # 参数验证
        schema = UpdateVariablesSchema()
        data = schema.load(request.get_json() or {})
        
        # 更新执行变量
        success = flow_execution_service.update_execution_variables(
            execution_id=execution_id,
            variables=data['variables']
        )
        
        if not success:
            return error_response(
                message='执行记录不存在或更新失败',
                status_code=400
            )
        
        logger.info(f"更新执行变量成功: {execution_id}")
        
        return success_response(
            message='执行变量更新成功'
        )
        
    except ValidationError as e:
        logger.warning(f"更新执行变量参数验证失败: {e.messages}")
        return error_response(
            message='参数验证失败',
            details=e.messages,
            status_code=400
        )
        
    except Exception as e:
        logger.error(f"更新执行变量失败: {str(e)}")
        return error_response(
            message='更新执行变量失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('/<execution_id>/logs', methods=['GET'])
# @require_auth
def get_execution_logs(execution_id: str):
    """
    获取执行日志
    
    Args:
        execution_id: 执行ID
        
    Returns:
        JSON响应
    """
    try:
        # 获取查询参数
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 50))
        level = request.args.get('level')  # 日志级别过滤
        
        # 获取执行日志
        logs = flow_execution_service.get_execution_logs(
            execution_id=execution_id,
            page=page,
            page_size=page_size,
            level=level
        )
        
        if logs is None:
            return error_response(
                message='执行记录不存在',
                status_code=404
            )
        
        return success_response(
            data=logs,
            message='获取执行日志成功'
        )
        
    except Exception as e:
        logger.error(f"获取执行日志失败: {str(e)}")
        return error_response(
            message='获取执行日志失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('/<execution_id>/nodes', methods=['GET'])
# @require_auth
def get_node_executions(execution_id: str):
    """
    获取节点执行记录
    
    Args:
        execution_id: 执行ID
        
    Returns:
        JSON响应
    """
    try:
        # 获取节点执行记录
        node_executions = flow_execution_service.get_node_executions(execution_id)
        
        if node_executions is None:
            return error_response(
                message='执行记录不存在',
                status_code=404
            )
        
        return success_response(
            data={'node_executions': node_executions},
            message='获取节点执行记录成功'
        )
        
    except Exception as e:
        logger.error(f"获取节点执行记录失败: {str(e)}")
        return error_response(
            message='获取节点执行记录失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('/<execution_id>/nodes/<node_id>', methods=['GET'])
# @require_auth
def get_node_execution_detail(execution_id: str, node_id: str):
    """
    获取节点执行详情
    
    Args:
        execution_id: 执行ID
        node_id: 节点ID
        
    Returns:
        JSON响应
    """
    try:
        # 获取节点执行详情
        node_execution = flow_execution_service.get_node_execution_detail(
            execution_id=execution_id,
            node_id=node_id
        )
        
        if not node_execution:
            return error_response(
                message='节点执行记录不存在',
                status_code=404
            )
        
        return success_response(
            data=node_execution,
            message='获取节点执行详情成功'
        )
        
    except Exception as e:
        logger.error(f"获取节点执行详情失败: {str(e)}")
        return error_response(
            message='获取节点执行详情失败',
            details=str(e),
            status_code=500
        )


@flow_executions_bp.route('/<execution_id>/cleanup', methods=['POST'])
# @require_auth
def cleanup_execution(execution_id: str):
    """
    清理执行记录
    
    Args:
        execution_id: 执行ID
        
    Returns:
        JSON响应
    """
    try:
        # 清理执行记录
        success = flow_execution_service.cleanup_execution(execution_id)
        
        if not success:
            return error_response(
                message='执行记录不存在或清理失败',
                status_code=400
            )
        
        logger.info(f"清理执行记录成功: {execution_id}")
        
        return success_response(
            message='执行记录清理成功'
        )
        
    except Exception as e:
        logger.error(f"清理执行记录失败: {str(e)}")
        return error_response(
            message='清理执行记录失败',
            details=str(e),
            status_code=500
        )


# ==================== 错误处理 ====================

@flow_executions_bp.errorhandler(404)
def handle_not_found(error):
    """处理404错误"""
    return error_response(
        message='资源不存在',
        status_code=404
    )


@flow_executions_bp.errorhandler(400)
def handle_bad_request(error):
    """处理400错误"""
    return error_response(
        message='请求参数错误',
        status_code=400
    )


@flow_executions_bp.errorhandler(500)
def handle_internal_error(error):
    """处理500错误"""
    logger.error(f"内部服务器错误: {str(error)}")
    return error_response(
        message='内部服务器错误',
        status_code=500
    )