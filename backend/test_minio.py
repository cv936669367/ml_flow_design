#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MinIO集成测试脚本
"""

import sys
import os
import logging
from io import BytesIO

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.minio_service import minio_service
from config import get_minio_config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_minio_connection():
    """
    测试MinIO连接
    """
    try:
        logger.info("开始测试MinIO连接...")
        
        # 获取配置
        config = get_minio_config()
        logger.info(f"MinIO配置: {config['endpoint']}")
        
        # 测试bucket是否存在
        temp_bucket_exists = minio_service.client.bucket_exists(minio_service.temp_bucket)
        formal_bucket_exists = minio_service.client.bucket_exists(minio_service.formal_bucket)
        
        logger.info(f"临时文件bucket ({minio_service.temp_bucket}) 存在: {temp_bucket_exists}")
        logger.info(f"正式文件bucket ({minio_service.formal_bucket}) 存在: {formal_bucket_exists}")
        
        return True
        
    except Exception as e:
        logger.error(f"MinIO连接测试失败: {str(e)}")
        return False


def test_file_operations():
    """
    测试文件操作
    """
    try:
        logger.info("开始测试文件操作...")
        
        # 创建测试文件
        test_content = b"This is a test file for MinIO integration."
        test_file = BytesIO(test_content)
        test_file.name = "test.txt"
        test_file.content_type = "text/plain"
        
        # 测试上传临时文件
        logger.info("测试上传临时文件...")
        temp_filename = "test_file.txt"
        upload_result = minio_service.upload_temp_file(test_content, temp_filename, "text/plain")
        logger.info(f"临时文件上传成功: {upload_result}")
        
        # 测试移动到正式存储
        logger.info("测试移动到正式存储...")
        formal_filename = "test_file_formal.txt"
        move_result = minio_service.move_to_formal_storage(upload_result, formal_filename)
        logger.info(f"文件移动成功: {move_result}")
        
        # 测试获取文件URL
        logger.info("测试获取文件URL...")
        download_url = minio_service.get_presigned_url(move_result, 'formal')
        logger.info(f"文件下载URL: {download_url}")
        
        # 清理测试文件
        logger.info("清理测试文件...")
        minio_service.delete_formal_file(move_result)
        logger.info("测试文件清理完成")
        
        return True
        
    except Exception as e:
        logger.error(f"文件操作测试失败: {str(e)}")
        return False


def main():
    """
    主测试函数
    """
    logger.info("=== MinIO集成测试开始 ===")
    
    # 测试连接
    connection_ok = test_minio_connection()
    if not connection_ok:
        logger.error("MinIO连接测试失败，请检查MinIO服务是否正常运行")
        return False
    
    # 测试文件操作
    operations_ok = test_file_operations()
    if not operations_ok:
        logger.error("文件操作测试失败")
        return False
    
    logger.info("=== MinIO集成测试完成 - 所有测试通过 ===")
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)