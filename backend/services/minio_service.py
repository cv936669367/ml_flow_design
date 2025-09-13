from minio import Minio
from minio.error import S3Error
from minio.commonconfig import CopySource
from datetime import datetime, timedelta
import logging
import os
from config import get_minio_config

logger = logging.getLogger(__name__)


class MinIOService:
    def __init__(self):
        """初始化MinIO服务"""
        self.config = get_minio_config()
        self.client = None
        self.is_available = False
        try:
            self._init_client()
            self.is_available = True
        except Exception as e:
            logger.warning(f"MinIO服务初始化失败，将在后续操作中重试: {e}")

    def _init_client(self):
        """初始化MinIO客户端"""
        try:
            self.client = Minio(
                endpoint=self.config["endpoint"],
                access_key=self.config["access_key"],
                secret_key=self.config["secret_key"],
                secure=self.config["secure"],
                region=self.config.get("region"),
            )
            logger.info("MinIO客户端初始化成功")
        except Exception as e:
            logger.error(f"MinIO客户端初始化失败: {e}")
            raise

    def upload_file_to_bucket(
        self, file_data, bucket_name, object_name, content_type=None
    ):
        """上传文件到指定bucket和路径

        Args:
            file_data: 文件数据（bytes或文件对象）
            bucket_name: 目标bucket名称
            object_name: 对象名称（文件路径）
            content_type: 文件MIME类型

        Returns:
            str: 上传成功的对象名称
        """
        try:
            # 确保bucket存在
            if not self.client.bucket_exists(bucket_name):
                self.client.make_bucket(bucket_name)
                logger.info(f"创建bucket: {bucket_name}")

            # 如果file_data是bytes，转换为BytesIO
            if isinstance(file_data, bytes):
                from io import BytesIO

                file_stream = BytesIO(file_data)
                file_length = len(file_data)
            else:
                # 假设是文件对象
                file_stream = file_data
                # 获取文件大小
                current_pos = file_stream.tell()
                file_stream.seek(0, 2)  # 移动到文件末尾
                file_length = file_stream.tell()
                file_stream.seek(current_pos)  # 恢复原位置

            # 上传文件
            result = self.client.put_object(
                bucket_name=bucket_name,
                object_name=object_name,
                data=file_stream,
                length=file_length,
                content_type=content_type,
            )

            logger.info(f"文件上传成功: {bucket_name}/{object_name}")
            return object_name

        except S3Error as e:
            logger.error(f"上传文件失败: {e}")
            raise

    def get_presigned_url_for_bucket(
        self, bucket_name, object_name, expires=timedelta(hours=1)
    ):
        """获取指定bucket中文件的预签名下载URL

        Args:
            bucket_name: bucket名称
            object_name: 对象名称
            expires: URL过期时间

        Returns:
            str: 预签名URL
        """
        try:
            url = self.client.presigned_get_object(
                bucket_name=bucket_name, object_name=object_name, expires=expires
            )

            logger.info(f"生成预签名URL成功: {bucket_name}/{object_name}")
            return url

        except S3Error as e:
            logger.error(f"生成预签名URL失败: {e}")
            raise

    def get_file_info_from_bucket(self, bucket_name, object_name):
        """获取指定bucket中文件的信息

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

    def file_exists_in_bucket(self, bucket_name, object_name):
        """检查指定bucket中文件是否存在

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

    def download_file_from_bucket(self, bucket_name, object_name):
        """从指定bucket下载文件到内存

        Args:
            bucket_name: bucket名称
            object_name: 对象名称

        Returns:
            bytes: 文件内容
        """
        try:
            response = self.client.get_object(bucket_name=bucket_name, object_name=object_name)
            file_data = response.read()
            response.close()
            response.release_conn()
            
            logger.info(f"文件下载成功: {bucket_name}/{object_name}")
            return file_data

        except S3Error as e:
            logger.error(f"下载文件失败: {e}")
            raise


# 创建全局实例
minio_service = MinIOService()
