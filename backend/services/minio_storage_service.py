#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MinIO存储服务

基础的MinIO存储服务，专注于文件的存储和获取操作：
- 基础文件上传、下载、删除操作
- Bucket管理
- 文件存在性检查
- 预签名URL生成
- 纯粹的存储服务，不处理数据类型转换
"""

import logging
from datetime import datetime, timedelta
from typing import Any, Optional, Dict, Union
from io import BytesIO

from minio import Minio
from minio.error import S3Error
from config import get_minio_config

logger = logging.getLogger(__name__)


class MinIOStorageService:
    """MinIO存储服务

    基础的文件存储服务，提供以下功能：
    - 文件上传、下载、删除
    - Bucket管理和检查
    - 文件存在性验证
    - 预签名URL生成
    - 文件元数据获取
    """

    def __init__(
        self,
        endpoint: Optional[str] = None,
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
    ):
        """初始化MinIO存储服务

        Args:
            endpoint: MinIO端点
            access_key: 访问密钥
            secret_key: 秘密密钥
        """
        # 获取配置
        if not endpoint:
            config = get_minio_config()
            endpoint = config["endpoint"]
            access_key = config["access_key"]
            secret_key = config["secret_key"]

        self.endpoint = endpoint
        self.access_key = access_key
        self.secret_key = secret_key
        self.client = None
        self.is_available = False

        try:
            self._init_client()
            self.is_available = True
            logger.info("MinIO存储服务初始化成功")
        except Exception as e:
            logger.warning(f"MinIO存储服务初始化失败: {e}")

    def _init_client(self):
        """初始化MinIO客户端"""
        self.client = Minio(
            endpoint=self.endpoint,
            access_key=self.access_key,
            secret_key=self.secret_key,
            secure=False,  # 开发环境使用HTTP
        )

    def _ensure_bucket_exists(self, bucket_name) -> bool:
        """确保存储桶存在"""
        try:
            if not self.client.bucket_exists(bucket_name):
                self.client.make_bucket(bucket_name)
                logger.info(f"创建存储桶: {bucket_name}")
            return True
        except Exception as e:
            logger.error(f"创建存储桶失败: {e}")
            return False

    def upload_file(
        self, file_data, bucket_name: str, object_name: str, content_type=None
    ) -> str:
        """
        上传文件到指定bucket和路径

        Args:
            file_data: 文件数据（bytes或文件对象）
            bucket_name: 目标bucket名称
            object_name: 对象名称（文件路径）
            content_type: 文件MIME类型

        Returns:
            str: 上传成功的对象名称
        """
        logger.info(f"开始上传文件到MinIO: bucket={bucket_name}, object_name={object_name}, content_type={content_type}")
        try:
            # 确保bucket存在
            logger.info(f"检查bucket是否存在: {bucket_name}")
            if not self.client.bucket_exists(bucket_name):
                logger.info(f"bucket不存在，正在创建: {bucket_name}")
                self.client.make_bucket(bucket_name)
                logger.info(f"创建bucket成功: {bucket_name}")
            else:
                logger.info(f"bucket已存在: {bucket_name}")

            # 如果file_data是bytes，转换为BytesIO
            if isinstance(file_data, bytes):
                logger.info(f"文件数据类型: bytes, 大小: {len(file_data)} bytes")
                file_stream = BytesIO(file_data)
                file_length = len(file_data)
            else:
                logger.info(f"文件数据类型: {type(file_data)}")
                # 假设是文件对象
                file_stream = file_data
                # 获取文件大小
                current_pos = file_stream.tell()
                file_stream.seek(0, 2)  # 移动到文件末尾
                file_length = file_stream.tell()
                file_stream.seek(current_pos)  # 恢复原位置
                logger.info(f"文件大小: {file_length} bytes")

            # 上传文件
            logger.info(f"开始执行put_object操作")
            result = self.client.put_object(
                bucket_name=bucket_name,
                object_name=object_name,
                data=file_stream,
                length=file_length,
                content_type=content_type,
            )

            logger.info(f"文件上传成功: {bucket_name}/{object_name}, etag: {result.etag}")
            
            # 验证文件是否真的上传成功
            if self.file_exists(bucket_name, object_name):
                logger.info(f"验证成功: 文件确实存在于MinIO中")
            else:
                logger.error(f"验证失败: 文件上传后在MinIO中不存在")
            
            return object_name

        except S3Error as e:
            logger.error(f"上传文件失败 (S3Error): {e}")
            raise
        except Exception as e:
            logger.error(f"上传文件失败 (其他错误): {e}")
            raise

    def download_file(self, bucket_name: str, object_name: str) -> bytes:
        """从指定bucket下载文件到内存

        Args:
            bucket_name: bucket名称
            object_name: 对象名称

        Returns:
            bytes: 文件内容
        """
        try:
            response = self.client.get_object(
                bucket_name=bucket_name, object_name=object_name
            )
            file_data = response.read()
            response.close()
            response.release_conn()

            logger.info(f"文件下载成功: {bucket_name}/{object_name}")
            return file_data

        except S3Error as e:
            logger.error(f"下载文件失败: {e}")
            raise

    def delete_file(self, bucket_name: str, object_name: str) -> bool:
        """从指定bucket删除文件

        Args:
            bucket_name: bucket名称
            object_name: 对象名称

        Returns:
            bool: 删除是否成功
        """
        try:
            self.client.remove_object(bucket_name=bucket_name, object_name=object_name)
            logger.info(f"文件删除成功: {bucket_name}/{object_name}")
            return True

        except S3Error as e:
            logger.error(f"删除文件失败: {e}")
            raise





    # ========== 其他辅助方法 ==========

    def get_presigned_url(
        self, bucket_name: str, object_name: str, expires=None
    ) -> str:
        """获取文件的预签名下载URL

        Args:
            bucket_name: bucket名称
            object_name: 对象名称
            expires: URL过期时间

        Returns:
            str: 预签名URL
        """
        try:
            if expires is None:
                expires = timedelta(hours=1)

            url = self.client.presigned_get_object(
                bucket_name=bucket_name, object_name=object_name, expires=expires
            )

            logger.info(f"生成预签名URL成功: {bucket_name}/{object_name}")
            return url

        except S3Error as e:
            logger.error(f"生成预签名URL失败: {e}")
            raise

    def get_file_info(
        self, bucket_name: str, object_name: str
    ) -> Dict[str, Any]:
        """获取文件的信息

        Args:
            bucket_name: bucket名称
            object_name: 对象名称

        Returns:
            dict: 文件信息
        """
        try:
            stat = self.client.stat_object(
                bucket_name=bucket_name, object_name=object_name
            )

            return {
                "name": object_name,
                "size": stat.size,
                "last_modified": stat.last_modified,
                "etag": stat.etag,
                "content_type": stat.content_type,
                "bucket": bucket_name,
            }

        except S3Error as e:
            logger.error(f"获取文件信息失败: {e}")
            raise

    def file_exists(self, bucket_name: str, object_name: str) -> bool:
        """检查文件是否存在

        Args:
            bucket_name: bucket名称
            object_name: 对象名称

        Returns:
            bool: 文件是否存在
        """
        try:
            self.client.stat_object(bucket_name=bucket_name, object_name=object_name)
            return True
        except S3Error:
            return False


# 全局实例
_minio_storage_service = None


def get_minio_storage_service() -> MinIOStorageService:
    """获取MinIO存储服务实例"""
    global _minio_storage_service
    if _minio_storage_service is None:
        _minio_storage_service = MinIOStorageService()
    return _minio_storage_service
