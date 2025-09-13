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
        self.temp_bucket = self.config['temp_bucket']
        self.formal_bucket = self.config['formal_bucket']
        self.is_available = False
        try:
            self._init_client()
            self._ensure_buckets_exist()
            self.is_available = True
        except Exception as e:
            logger.warning(f"MinIO服务初始化失败，将在后续操作中重试: {e}")
    
    def _init_client(self):
        """初始化MinIO客户端"""
        try:
            self.client = Minio(
                endpoint=self.config['endpoint'],
                access_key=self.config['access_key'],
                secret_key=self.config['secret_key'],
                secure=self.config['secure'],
                region=self.config.get('region')
            )
            logger.info("MinIO客户端初始化成功")
        except Exception as e:
            logger.error(f"MinIO客户端初始化失败: {e}")
            raise
    
    def _ensure_buckets_exist(self):
        """确保bucket存在"""
        try:
            # 检查并创建临时bucket
            if not self.client.bucket_exists(self.temp_bucket):
                self.client.make_bucket(self.temp_bucket)
                logger.info(f"创建临时bucket: {self.temp_bucket}")
            
            # 检查并创建正式bucket
            if not self.client.bucket_exists(self.formal_bucket):
                self.client.make_bucket(self.formal_bucket)
                logger.info(f"创建正式bucket: {self.formal_bucket}")
                
        except S3Error as e:
            logger.error(f"创建bucket失败: {e}")
            raise
    
    def upload_temp_file(self, file_data, filename, content_type=None):
        """上传文件到临时bucket"""
        try:
            # 生成唯一文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_filename = f"{timestamp}_{filename}"
            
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
                bucket_name=self.temp_bucket,
                object_name=unique_filename,
                data=file_stream,
                length=file_length,
                content_type=content_type
            )
            
            logger.info(f"文件上传到临时bucket成功: {unique_filename}")
            return unique_filename
            
        except S3Error as e:
            logger.error(f"上传临时文件失败: {e}")
            raise
    
    def move_to_formal_storage(self, temp_filename, formal_filename=None):
        """将文件从临时bucket移动到正式bucket"""
        try:
            if formal_filename is None:
                formal_filename = temp_filename
            
            # 复制文件到正式bucket
            copy_source = CopySource(
                bucket_name=self.temp_bucket,
                object_name=temp_filename
            )
            
            self.client.copy_object(
                bucket_name=self.formal_bucket,
                object_name=formal_filename,
                source=copy_source
            )
            
            # 删除临时文件
            self.client.remove_object(
                bucket_name=self.temp_bucket,
                object_name=temp_filename
            )
            
            logger.info(f"文件移动到正式存储成功: {temp_filename} -> {formal_filename}")
            return formal_filename
            
        except S3Error as e:
            logger.error(f"移动文件到正式存储失败: {e}")
            raise
    
    def delete_temp_file(self, filename):
        """删除临时文件"""
        try:
            self.client.remove_object(
                bucket_name=self.temp_bucket,
                object_name=filename
            )
            logger.info(f"删除临时文件成功: {filename}")
            
        except S3Error as e:
            logger.error(f"删除临时文件失败: {e}")
            raise
    
    def delete_formal_file(self, filename):
        """删除正式文件"""
        try:
            self.client.remove_object(
                bucket_name=self.formal_bucket,
                object_name=filename
            )
            logger.info(f"删除正式文件成功: {filename}")
            
        except S3Error as e:
            logger.error(f"删除正式文件失败: {e}")
            raise
    
    def get_presigned_url(self, filename, bucket_type='formal', expires=timedelta(hours=1)):
        """获取文件的预签名下载URL"""
        try:
            bucket_name = self.formal_bucket if bucket_type == 'formal' else self.temp_bucket
            
            url = self.client.presigned_get_object(
                bucket_name=bucket_name,
                object_name=filename,
                expires=expires
            )
            
            logger.info(f"生成预签名URL成功: {filename}")
            return url
            
        except S3Error as e:
            logger.error(f"生成预签名URL失败: {e}")
            raise
    
    def list_temp_files(self, prefix=None):
        """列出临时bucket中的文件"""
        try:
            objects = self.client.list_objects(
                bucket_name=self.temp_bucket,
                prefix=prefix,
                recursive=True
            )
            
            files = []
            for obj in objects:
                files.append({
                    'name': obj.object_name,
                    'size': obj.size,
                    'last_modified': obj.last_modified,
                    'etag': obj.etag
                })
            
            return files
            
        except S3Error as e:
            logger.error(f"列出临时文件失败: {e}")
            raise
    
    def list_formal_files(self, prefix=None):
        """列出正式bucket中的文件"""
        try:
            objects = self.client.list_objects(
                bucket_name=self.formal_bucket,
                prefix=prefix,
                recursive=True
            )
            
            files = []
            for obj in objects:
                files.append({
                    'name': obj.object_name,
                    'size': obj.size,
                    'last_modified': obj.last_modified,
                    'etag': obj.etag
                })
            
            return files
            
        except S3Error as e:
            logger.error(f"列出正式文件失败: {e}")
            raise
    
    def cleanup_expired_temp_files(self, hours=24):
        """清理过期的临时文件"""
        try:
            cutoff_time = datetime.now() - timedelta(hours=hours)
            objects = self.client.list_objects(
                bucket_name=self.temp_bucket,
                recursive=True
            )
            
            deleted_count = 0
            for obj in objects:
                if obj.last_modified < cutoff_time:
                    self.client.remove_object(
                        bucket_name=self.temp_bucket,
                        object_name=obj.object_name
                    )
                    deleted_count += 1
            
            logger.info(f"清理过期临时文件完成，删除了 {deleted_count} 个文件")
            return deleted_count
            
        except S3Error as e:
            logger.error(f"清理过期临时文件失败: {e}")
            raise
    
    def get_file_info(self, filename, bucket_type='formal'):
        """获取文件信息"""
        try:
            bucket_name = self.formal_bucket if bucket_type == 'formal' else self.temp_bucket
            
            stat = self.client.stat_object(
                bucket_name=bucket_name,
                object_name=filename
            )
            
            return {
                'name': filename,
                'size': stat.size,
                'last_modified': stat.last_modified,
                'etag': stat.etag,
                'content_type': stat.content_type
            }
            
        except S3Error as e:
            logger.error(f"获取文件信息失败: {e}")
            raise
    
    def file_exists(self, filename, bucket_type='formal'):
        """检查文件是否存在"""
        try:
            bucket_name = self.formal_bucket if bucket_type == 'formal' else self.temp_bucket
            self.client.stat_object(
                bucket_name=bucket_name,
                object_name=filename
            )
            return True
        except S3Error:
            return False

# 创建全局实例
minio_service = MinIOService()