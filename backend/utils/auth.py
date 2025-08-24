#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证装饰器

提供API认证和权限控制功能
"""

import logging
from functools import wraps
from flask import request, g
from typing import Optional, Callable, Any

from .response import unauthorized_response, forbidden_response

logger = logging.getLogger(__name__)


def require_auth(f: Callable) -> Callable:
    """
    需要认证的装饰器
    
    Args:
        f: 被装饰的函数
        
    Returns:
        装饰后的函数
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 获取认证信息
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            logger.warning(f"未提供认证信息: {request.endpoint}")
            return unauthorized_response('缺少认证信息')
        
        # 解析认证头
        try:
            # 假设使用Bearer Token格式
            if not auth_header.startswith('Bearer '):
                return unauthorized_response('无效的认证格式')
            
            token = auth_header.split(' ')[1]
            
            # 验证token（这里需要根据实际认证方案实现）
            user_info = validate_token(token)
            
            if not user_info:
                return unauthorized_response('无效的认证令牌')
            
            # 将用户信息存储到g对象中
            g.current_user = user_info
            
        except Exception as e:
            logger.error(f"认证验证失败: {str(e)}")
            return unauthorized_response('认证验证失败')
        
        return f(*args, **kwargs)
    
    return decorated_function


def require_permission(permission: str) -> Callable:
    """
    需要特定权限的装饰器
    
    Args:
        permission: 所需权限
        
    Returns:
        装饰器函数
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # 检查用户是否已认证
            if not hasattr(g, 'current_user') or not g.current_user:
                return unauthorized_response('用户未认证')
            
            # 检查用户权限
            user_permissions = g.current_user.get('permissions', [])
            
            if permission not in user_permissions:
                logger.warning(
                    f"用户权限不足: {g.current_user.get('user_id')} 需要权限 {permission}"
                )
                return forbidden_response(f'缺少权限: {permission}')
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def require_role(role: str) -> Callable:
    """
    需要特定角色的装饰器
    
    Args:
        role: 所需角色
        
    Returns:
        装饰器函数
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # 检查用户是否已认证
            if not hasattr(g, 'current_user') or not g.current_user:
                return unauthorized_response('用户未认证')
            
            # 检查用户角色
            user_role = g.current_user.get('role')
            
            if user_role != role:
                logger.warning(
                    f"用户角色不符: {g.current_user.get('user_id')} 当前角色 {user_role}, 需要角色 {role}"
                )
                return forbidden_response(f'需要角色: {role}')
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def optional_auth(f: Callable) -> Callable:
    """
    可选认证的装饰器
    
    如果提供了认证信息则验证，否则继续执行
    
    Args:
        f: 被装饰的函数
        
    Returns:
        装饰后的函数
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 获取认证信息
        auth_header = request.headers.get('Authorization')
        
        if auth_header:
            try:
                # 解析认证头
                if auth_header.startswith('Bearer '):
                    token = auth_header.split(' ')[1]
                    
                    # 验证token
                    user_info = validate_token(token)
                    
                    if user_info:
                        g.current_user = user_info
                    
            except Exception as e:
                logger.warning(f"可选认证验证失败: {str(e)}")
                # 可选认证失败不阻止请求继续
                pass
        
        return f(*args, **kwargs)
    
    return decorated_function


def validate_token(token: str) -> Optional[dict]:
    """
    验证认证令牌
    
    Args:
        token: 认证令牌
        
    Returns:
        用户信息字典，验证失败返回None
    """
    try:
        # 这里需要根据实际的认证方案实现
        # 例如：JWT验证、数据库查询等
        
        # 示例实现（实际项目中需要替换）
        if token == 'demo_token':
            return {
                'user_id': 'demo_user',
                'username': 'demo',
                'role': 'admin',
                'permissions': [
                    'flow_instance:read',
                    'flow_instance:write',
                    'flow_execution:read',
                    'flow_execution:write',
                    'node_type:read',
                    'node_type:write'
                ]
            }
        
        # 实际实现示例：
        # import jwt
        # try:
        #     payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        #     user_id = payload.get('user_id')
        #     
        #     # 从数据库获取用户信息
        #     user = User.query.get(user_id)
        #     if user and user.is_active:
        #         return {
        #             'user_id': user.id,
        #             'username': user.username,
        #             'role': user.role,
        #             'permissions': user.get_permissions()
        #         }
        # except jwt.InvalidTokenError:
        #     pass
        
        return None
        
    except Exception as e:
        logger.error(f"令牌验证异常: {str(e)}")
        return None


def get_current_user() -> Optional[dict]:
    """
    获取当前用户信息
    
    Returns:
        当前用户信息字典，未认证返回None
    """
    return getattr(g, 'current_user', None)


def get_current_user_id() -> Optional[str]:
    """
    获取当前用户ID
    
    Returns:
        当前用户ID，未认证返回None
    """
    user = get_current_user()
    return user.get('user_id') if user else None


def has_permission(permission: str) -> bool:
    """
    检查当前用户是否有指定权限
    
    Args:
        permission: 权限名称
        
    Returns:
        是否有权限
    """
    user = get_current_user()
    if not user:
        return False
    
    user_permissions = user.get('permissions', [])
    return permission in user_permissions


def has_role(role: str) -> bool:
    """
    检查当前用户是否有指定角色
    
    Args:
        role: 角色名称
        
    Returns:
        是否有角色
    """
    user = get_current_user()
    if not user:
        return False
    
    return user.get('role') == role