"""
Author: H_x
Date: 2025-08-31 23:32:24
LastEditTime: 2025-09-13 15:11:51
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/backend/routes/file_storage.py
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件存储路由模块

提供文件上传、下载、移动、删除等API接口
"""

import os
import uuid
import logging
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from services.minio_storage_service import MinIOStorageService

minio_service = MinIOStorageService()
from utils.response import success_response, error_response
from utils.auth import require_auth

logger = logging.getLogger(__name__)

# 创建蓝图
file_storage_bp = Blueprint("file_storage", __name__, url_prefix="/api/file-storage")

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {"xls", "xlsx", "csv", "json", "jar"}

# 最大文件大小 (200MB)
MAX_FILE_SIZE = 200 * 1024 * 1024


def allowed_file(filename):
    """
    检查文件扩展名是否允许

    Args:
        filename: 文件名

    Returns:
        bool: 是否允许
    """
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@file_storage_bp.route("/upload", methods=["POST"])
def upload_file():
    """
    上传文件到指定bucket和路径

    接收参数:
    - file: 上传的文件
    - bucket: 目标bucket名称
    - path: 文件存储路径

    Returns:
        JSON响应包含文件路径信息
    """
    try:
        # 检查是否有文件
        if "file" not in request.files:
            return error_response("没有选择文件", 400)

        file = request.files["file"]
        if file.filename == "":
            return error_response("没有选择文件", 400)

        # 获取bucket和path参数
        bucket = request.form.get("bucket")
        path = request.form.get("path")

        if not bucket:
            return error_response("缺少bucket参数", 400)

        if not path:
            return error_response("缺少path参数", 400)

        # 检查文件扩展名
        if not allowed_file(file.filename):
            return error_response(
                f"不支持的文件类型，支持的类型: {', '.join(ALLOWED_EXTENSIONS)}", 400
            )

        # 检查文件大小
        file.seek(0, 2)  # 移动到文件末尾
        file_size = file.tell()
        file.seek(0)  # 重置到文件开头

        if file_size > MAX_FILE_SIZE:
            return error_response(
                f"文件大小超过限制，最大允许 {MAX_FILE_SIZE // (1024*1024)}MB", 400
            )

        # 构建完整的对象路径
        if path.endswith("/"):
            object_name = f"{path}{file.filename}"
        else:
            object_name = f"{path}/{file.filename}" if path else file.filename
        # 上传文件到MinIO
        try:
            result_path = minio_service.upload_file(
                file_data=file,
                bucket_name=bucket,
                object_name=object_name,
                content_type=file.content_type,
            )

            # 返回成功响应
            return success_response(
                {
                    "message": "文件上传成功",
                    "filePath": f"{bucket}/{result_path}",
                    "bucket": bucket,
                    "objectName": result_path,
                    "originalName": file.filename,
                    "size": file_size,
                    "contentType": file.content_type,
                }
            )

        except Exception as e:
            logger.error(f"MinIO上传失败: {str(e)}")
            return error_response(f"文件上传失败: {str(e)}", 500)

    except Exception as e:
        logger.error(f"上传文件时发生错误: {str(e)}")
        return error_response(f"上传失败: {str(e)}", 500)


@file_storage_bp.route("/download", methods=["POST"])
def get_download_url():
    """
    获取文件下载URL（通过查询参数传递bucket和object_name）

    Query Args:
        bucket: bucket名称（必传）
        object_name: 对象名称（文件路径，必传）

    Returns:
        JSON响应包含下载URL
    """
    try:
        # 从查询参数中获取bucket和object_name
        bucket = request.json.get("bucket")
        object_name = request.json.get("object_name")

        # 检查必要参数是否存在
        if not bucket or not object_name:
            return error_response("缺少必要参数：bucket或object_name", 400)

        # 检查文件是否存在
        if not minio_service.file_exists(bucket, object_name):
            return error_response("文件不存在", 404)

        # 生成预签名下载URL
        download_url = minio_service.get_presigned_url(
            bucket_name=bucket, object_name=object_name, expires=timedelta(hours=1)
        )

        return success_response(
            {
                "downloadUrl": download_url,
                "bucket": bucket,
                "objectName": object_name,
                "expiresIn": "1 hour",
            }
        )

    except Exception as e:
        logger.error(f"获取下载URL失败: {str(e)}")
        return error_response(f"获取下载URL失败: {str(e)}", 500)


@file_storage_bp.route("/info/<bucket>/<path:object_name>", methods=["GET"])
def get_file_info(bucket, object_name):
    """
    获取文件信息

    Args:
        bucket: bucket名称
        object_name: 对象名称（文件路径）

    Returns:
        JSON响应包含文件信息
    """
    try:
        # 获取文件信息
        file_info = minio_service.get_file_info(bucket, object_name)

        return success_response({"fileInfo": file_info})

    except Exception as e:
        logger.error(f"获取文件信息失败: {str(e)}")
        return error_response(f"获取文件信息失败: {str(e)}", 500)


@file_storage_bp.route("/delete", methods=["DELETE"])
def delete_file():
    """
    删除文件

    接收参数:
    - bucket: bucket名称
    - object_name: 对象名称（文件路径）

    Returns:
        JSON响应
    """
    try:
        data = request.get_json()
        if not data:
            return error_response("缺少请求数据", 400)

        bucket = data.get("bucket")
        object_name = data.get("object_name")

        if not bucket:
            return error_response("缺少bucket参数", 400)

        if not object_name:
            return error_response("缺少path参数", 400)

        # 检查文件是否存在
        if not minio_service.file_exists(bucket, object_name):
            return error_response("文件不存在", 404)

        # 删除文件
        minio_service.delete_file(bucket_name=bucket, object_name=object_name)

        logger.info(f"文件删除成功: {bucket}/{object_name}")

        return success_response(
            {"message": "文件删除成功", "bucket": bucket, "objectName": object_name}
        )

    except Exception as e:
        logger.error(f"删除文件失败: {str(e)}")
        return error_response(f"删除文件失败: {str(e)}", 500)
