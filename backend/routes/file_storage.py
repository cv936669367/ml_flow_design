#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件存储路由模块

提供文件上传、下载、移动、删除等API接口
"""

import os
import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from services.minio_service import minio_service
from utils.response import success_response, error_response
from utils.auth import require_auth

# 创建蓝图
file_storage_bp = Blueprint('file_storage', __name__, url_prefix='/api/file-storage')

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {
    'xls', 'xlsx', 'csv', 'json', 
}

# 最大文件大小 (100MB)
MAX_FILE_SIZE = 100 * 1024 * 1024


def allowed_file(filename):
    """
    检查文件扩展名是否允许
    
    Args:
        filename: 文件名
        
    Returns:
        bool: 是否允许
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_unique_filename(original_filename):
    """
    生成唯一的文件名
    
    Args:
        original_filename: 原始文件名
        
    Returns:
        str: 唯一文件名
    """
    # 获取文件扩展名
    if '.' in original_filename:
        name, ext = original_filename.rsplit('.', 1)
        ext = ext.lower()
    else:
        name = original_filename
        ext = ''
    
    # 生成唯一标识符
    unique_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 组合新文件名
    if ext:
        return f"{timestamp}_{unique_id}.{ext}"
    else:
        return f"{timestamp}_{unique_id}"


@file_storage_bp.route('/upload-temp', methods=['POST'])
def upload_temp_file():
    """
    上传临时文件
    
    Returns:
        JSON响应
    """
    try:
        # 检查是否有文件
        if 'file' not in request.files:
            return error_response(message="没有选择文件")
        
        file = request.files['file']
        
        # 检查文件名
        if file.filename == '':
            return error_response(message="文件名不能为空")
        
        # 检查文件类型
        if not allowed_file(file.filename):
            return error_response(message="不支持的文件类型")
        
        # 检查文件大小
        file.seek(0, 2)  # 移动到文件末尾
        file_size = file.tell()
        file.seek(0)  # 重置到文件开头
        
        if file_size > MAX_FILE_SIZE:
            return error_response(message=f"文件大小超过限制（最大{MAX_FILE_SIZE // (1024*1024)}MB）")
        
        # 获取文件路径参数
        file_path = request.form.get('file_path')
        if not file_path:
            # 如果没有指定路径，生成默认路径
            unique_filename = generate_unique_filename(file.filename)
            file_path = f"temp/{unique_filename}"
        
        # 确保文件路径安全
        file_path = secure_filename(file_path.replace('/', '_'))
        
        # 上传文件到MinIO
        result = minio_service.upload_temp_file(file, file_path)
        
        return success_response(
            data=result,
            message="临时文件上传成功"
        )
        
    except Exception as e:
        return error_response(message=f"文件上传失败: {str(e)}")


@file_storage_bp.route('/move-to-formal', methods=['POST'])
def move_to_formal_storage():
    """
    将临时文件移动到正式存储
    
    Returns:
        JSON响应
    """
    try:
        data = request.get_json()
        
        if not data:
            return error_response(message="请求数据不能为空")
        
        temp_file_path = data.get('temp_file_path')
        formal_file_path = data.get('formal_file_path')
        
        if not temp_file_path:
            return error_response(message="临时文件路径不能为空")
        
        if not formal_file_path:
            return error_response(message="正式文件路径不能为空")
        
        # 确保文件路径安全
        temp_file_path = secure_filename(temp_file_path.replace('/', '_'))
        formal_file_path = secure_filename(formal_file_path.replace('/', '_'))
        
        # 移动文件
        result = minio_service.move_to_formal_storage(temp_file_path, formal_file_path)
        
        return success_response(
            data=result,
            message="文件移动到正式存储成功"
        )
        
    except Exception as e:
        return error_response(message=f"文件移动失败: {str(e)}")


@file_storage_bp.route('/delete-temp', methods=['DELETE'])
def delete_temp_file():
    """
    删除临时文件
    
    Returns:
        JSON响应
    """
    try:
        data = request.get_json()
        
        if not data:
            return error_response(message="请求数据不能为空")
        
        file_path = data.get('file_path')
        
        if not file_path:
            return error_response(message="文件路径不能为空")
        
        # 确保文件路径安全
        file_path = secure_filename(file_path.replace('/', '_'))
        
        # 删除文件
        success = minio_service.delete_temp_file(file_path)
        
        if success:
            return success_response(message="临时文件删除成功")
        else:
            return error_response(message="临时文件删除失败")
        
    except Exception as e:
        return error_response(message=f"文件删除失败: {str(e)}")


@file_storage_bp.route('/list-temp', methods=['GET'])
def list_temp_files():
    """
    列出临时文件
    
    Returns:
        JSON响应
    """
    try:
        # 获取查询参数
        prefix = request.args.get('prefix', '')
        
        # 列出文件
        files = minio_service.list_temp_files(prefix)
        
        return success_response(
            data={'files': files},
            message="获取临时文件列表成功"
        )
        
    except Exception as e:
        return error_response(message=f"获取文件列表失败: {str(e)}")


@file_storage_bp.route('/cleanup-temp', methods=['POST'])
def cleanup_expired_temp_files():
    """
    清理过期的临时文件
    
    Returns:
        JSON响应
    """
    try:
        data = request.get_json() or {}
        
        # 获取过期时间（小时），默认24小时
        hours = data.get('hours', 24)
        
        if not isinstance(hours, (int, float)) or hours <= 0:
            return error_response(message="过期时间必须是正数")
        
        # 清理过期文件
        deleted_count = minio_service.cleanup_expired_temp_files(hours)
        
        return success_response(
            data={'deleted_count': deleted_count},
            message=f"清理完成，删除了{deleted_count}个过期临时文件"
        )
        
    except Exception as e:
        return error_response(message=f"清理过期文件失败: {str(e)}")


@file_storage_bp.route('/download-url', methods=['GET'])
def get_file_download_url():
    """
    获取文件下载URL
    
    Returns:
        JSON响应
    """
    try:
        # 获取查询参数
        bucket = request.args.get('bucket')
        file_path = request.args.get('file_path')
        expires = request.args.get('expires', 3600, type=int)
        
        if not bucket:
            return error_response(message="bucket参数不能为空")
        
        if not file_path:
            return error_response(message="文件路径不能为空")
        
        # 确保文件路径安全
        file_path = secure_filename(file_path.replace('/', '_'))
        
        # 获取下载URL
        download_url = minio_service.get_file_url(bucket, file_path, expires)
        
        return success_response(
            data={'download_url': download_url},
            message="获取文件下载URL成功"
        )
        
    except Exception as e:
        return error_response(message=f"获取文件下载URL失败: {str(e)}")


@file_storage_bp.route('/delete-formal', methods=['DELETE'])
def delete_formal_file():
    """
    删除正式存储的文件
    
    Returns:
        JSON响应
    """
    try:
        data = request.get_json()
        
        if not data:
            return error_response(message="请求数据不能为空")
        
        file_path = data.get('file_path')
        
        if not file_path:
            return error_response(message="文件路径不能为空")
        
        # 确保文件路径安全
        file_path = secure_filename(file_path.replace('/', '_'))
        
        # 删除正式存储的文件
        try:
            minio_service.client.remove_object(minio_service.formal_bucket, file_path)
            return success_response(message="正式文件删除成功")
        except Exception as e:
            return error_response(message=f"正式文件删除失败: {str(e)}")
        
    except Exception as e:
        return error_response(message=f"文件删除失败: {str(e)}")


@file_storage_bp.route('/list-formal', methods=['GET'])
def list_formal_files():
    """
    列出正式存储的文件
    
    Returns:
        JSON响应
    """
    try:
        # 获取查询参数
        prefix = request.args.get('prefix', '')
        
        # 列出正式存储的文件
        try:
            objects = minio_service.client.list_objects(
                bucket_name=minio_service.formal_bucket,
                prefix=prefix,
                recursive=True
            )
            
            files = []
            for obj in objects:
                files.append({
                    'name': obj.object_name,
                    'size': obj.size,
                    'last_modified': obj.last_modified.isoformat() if obj.last_modified else None,
                    'etag': obj.etag
                })
            
            return success_response(
                data={'files': files},
                message="获取正式文件列表成功"
            )
            
        except Exception as e:
            return error_response(message=f"获取正式文件列表失败: {str(e)}")
        
    except Exception as e:
        return error_response(message=f"获取文件列表失败: {str(e)}")


@file_storage_bp.route('/health', methods=['GET'])
def health_check():
    """
    健康检查接口
    
    Returns:
        JSON响应
    """
    try:
        # 检查MinIO连接
        temp_bucket_exists = minio_service.client.bucket_exists(minio_service.temp_bucket)
        formal_bucket_exists = minio_service.client.bucket_exists(minio_service.formal_bucket)
        
        return success_response(
            data={
                'minio_connected': True,
                'temp_bucket_exists': temp_bucket_exists,
                'formal_bucket_exists': formal_bucket_exists,
                'temp_bucket_name': minio_service.temp_bucket,
                'formal_bucket_name': minio_service.formal_bucket
            },
            message="文件存储服务健康检查通过"
        )
        
    except Exception as e:
        return error_response(
            message=f"文件存储服务健康检查失败: {str(e)}",
            data={'minio_connected': False}
        )