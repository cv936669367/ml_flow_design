#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
响应格式化工具

提供统一的API响应格式
"""

from flask import jsonify
from typing import Any, Dict, Optional
from datetime import datetime


def success_response(
    data: Any = None,
    message: str = '操作成功',
    status_code: int = 200
) -> tuple:
    """
    成功响应格式
    
    Args:
        data: 响应数据
        message: 响应消息
        status_code: HTTP状态码
        
    Returns:
        Flask响应元组
    """
    response_data = {
        'success': True,
        'message': message,
        'data': data,
        'timestamp': datetime.utcnow().isoformat()
    }
    
    return jsonify(response_data), status_code


def error_response(
    message: str = '操作失败',
    details: Any = None,
    error_code: Optional[str] = None,
    status_code: int = 400
) -> tuple:
    """
    错误响应格式
    
    Args:
        message: 错误消息
        details: 错误详情
        error_code: 错误代码
        status_code: HTTP状态码
        
    Returns:
        Flask响应元组
    """
    response_data = {
        'success': False,
        'message': message,
        'timestamp': datetime.utcnow().isoformat()
    }
    
    if details is not None:
        response_data['details'] = details
    
    if error_code is not None:
        response_data['error_code'] = error_code
    
    return jsonify(response_data), status_code


def paginated_response(
    items: list,
    page: int,
    page_size: int,
    total: int,
    message: str = '获取数据成功'
) -> tuple:
    """
    分页响应格式
    
    Args:
        items: 数据项列表
        page: 当前页码
        page_size: 每页大小
        total: 总数量
        message: 响应消息
        
    Returns:
        Flask响应元组
    """
    pages = (total + page_size - 1) // page_size
    
    data = {
        'items': items,
        'pagination': {
            'page': page,
            'page_size': page_size,
            'total': total,
            'pages': pages,
            'has_prev': page > 1,
            'has_next': page < pages
        }
    }
    
    return success_response(data=data, message=message)


def validation_error_response(errors: Dict[str, Any]) -> tuple:
    """
    参数验证错误响应
    
    Args:
        errors: 验证错误字典
        
    Returns:
        Flask响应元组
    """
    return error_response(
        message='参数验证失败',
        details=errors,
        error_code='VALIDATION_ERROR',
        status_code=400
    )


def not_found_response(resource: str = '资源') -> tuple:
    """
    资源不存在响应
    
    Args:
        resource: 资源名称
        
    Returns:
        Flask响应元组
    """
    return error_response(
        message=f'{resource}不存在',
        error_code='NOT_FOUND',
        status_code=404
    )


def unauthorized_response(message: str = '未授权访问') -> tuple:
    """
    未授权响应
    
    Args:
        message: 错误消息
        
    Returns:
        Flask响应元组
    """
    return error_response(
        message=message,
        error_code='UNAUTHORIZED',
        status_code=401
    )


def forbidden_response(message: str = '禁止访问') -> tuple:
    """
    禁止访问响应
    
    Args:
        message: 错误消息
        
    Returns:
        Flask响应元组
    """
    return error_response(
        message=message,
        error_code='FORBIDDEN',
        status_code=403
    )


def internal_error_response(message: str = '内部服务器错误') -> tuple:
    """
    内部服务器错误响应
    
    Args:
        message: 错误消息
        
    Returns:
        Flask响应元组
    """
    return error_response(
        message=message,
        error_code='INTERNAL_ERROR',
        status_code=500
    )


def rate_limit_response(message: str = '请求过于频繁') -> tuple:
    """
    请求频率限制响应
    
    Args:
        message: 错误消息
        
    Returns:
        Flask响应元组
    """
    return error_response(
        message=message,
        error_code='RATE_LIMIT_EXCEEDED',
        status_code=429
    )