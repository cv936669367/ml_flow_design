#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MinIO存储服务

按照技术架构文档第9.6章节的设计，专门处理复杂数据类型的存储和加载：
- 支持DataFrame、Model、NumPy等复杂类型
- 自动序列化/反序列化
- 对象生命周期管理
- 元数据管理
"""

import logging
import pickle
import joblib
import hashlib
from datetime import datetime
from typing import Any, Optional, Dict
from io import BytesIO
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator

from minio import Minio
from minio.error import S3Error
from config import get_minio_config

logger = logging.getLogger(__name__)


class MinIOStorageService:
    """MinIO存储服务
    
    按照技术架构文档第9.6章节的设计实现：
    - store_dataframe: 存储pandas DataFrame
    - store_model: 存储机器学习模型
    - store_numpy_array: 存储numpy数组
    - load_*: 对应的加载方法
    - 对象生命周期管理
    """
    
    def __init__(self, endpoint: Optional[str] = None, access_key: Optional[str] = None, 
                 secret_key: Optional[str] = None, bucket_name: str = "ai-flow-data"):
        """初始化MinIO存储服务
        
        Args:
            endpoint: MinIO端点
            access_key: 访问密钥
            secret_key: 秘密密钥
            bucket_name: 存储桶名称
        """
        # 获取配置
        if not endpoint:
            config = get_minio_config()
            endpoint = config['endpoint']
            access_key = config['access_key']
            secret_key = config['secret_key']
        
        self.endpoint = endpoint
        self.access_key = access_key
        self.secret_key = secret_key
        self.bucket = bucket_name
        self.client = None
        self.is_available = False
        
        try:
            self._init_client()
            self._ensure_bucket_exists()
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
            secure=False  # 开发环境使用HTTP
        )
    
    def _ensure_bucket_exists(self):
        """确保存储桶存在"""
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)
            logger.info(f"创建存储桶: {self.bucket}")
    
    def store_dataframe(self, df: pd.DataFrame, object_name: str) -> str:
        """存储pandas DataFrame
        
        使用pickle序列化，返回MinIO对象引用
        
        Args:
            df: pandas DataFrame
            object_name: 对象名称
            
        Returns:
            MinIO对象引用
        """
        try:
            # 使用pickle序列化
            serialized_data = pickle.dumps(df)
            
            # 上传到MinIO
            self.client.put_object(
                bucket_name=self.bucket,
                object_name=object_name,
                data=BytesIO(serialized_data),
                length=len(serialized_data),
                content_type="application/octet-stream"
            )
            
            logger.info(f"DataFrame存储成功: {object_name}")
            return object_name
            
        except Exception as e:
            logger.error(f"DataFrame存储失败: {e}")
            raise
    
    def load_dataframe(self, object_name: str) -> pd.DataFrame:
        """加载pandas DataFrame
        
        Args:
            object_name: 对象名称
            
        Returns:
            pandas DataFrame
        """
        try:
            # 从MinIO下载
            response = self.client.get_object(
                bucket_name=self.bucket,
                object_name=object_name
            )
            
            # 反序列化
            data = response.read()
            df = pickle.loads(data)
            
            logger.info(f"DataFrame加载成功: {object_name}")
            return df
            
        except Exception as e:
            logger.error(f"DataFrame加载失败: {e}")
            raise
        finally:
            if 'response' in locals():
                response.close()
                response.release_conn()
    
    def store_model(self, model: Any, object_name: str, model_type: str = "sklearn") -> str:
        """存储机器学习模型
        
        支持sklearn、tensorflow、pytorch等
        
        Args:
            model: 机器学习模型
            object_name: 对象名称
            model_type: 模型类型
            
        Returns:
            MinIO对象引用
        """
        try:
            if model_type == "sklearn" or isinstance(model, BaseEstimator):
                # 使用joblib序列化sklearn模型
                buffer = BytesIO()
                joblib.dump(model, buffer)
                serialized_data = buffer.getvalue()
            else:
                # 其他模型使用pickle
                serialized_data = pickle.dumps(model)
            
            # 上传到MinIO
            self.client.put_object(
                bucket_name=self.bucket,
                object_name=object_name,
                data=BytesIO(serialized_data),
                length=len(serialized_data),
                content_type="application/octet-stream"
            )
            
            logger.info(f"模型存储成功: {object_name} (类型: {model_type})")
            return object_name
            
        except Exception as e:
            logger.error(f"模型存储失败: {e}")
            raise
    
    def load_model(self, object_name: str, model_type: str = "sklearn") -> Any:
        """加载机器学习模型
        
        Args:
            object_name: 对象名称
            model_type: 模型类型
            
        Returns:
            机器学习模型
        """
        try:
            # 从MinIO下载
            response = self.client.get_object(
                bucket_name=self.bucket,
                object_name=object_name
            )
            
            data = response.read()
            
            # 反序列化
            if model_type == "sklearn":
                buffer = BytesIO(data)
                model = joblib.load(buffer)
            else:
                model = pickle.loads(data)
            
            logger.info(f"模型加载成功: {object_name} (类型: {model_type})")
            return model
            
        except Exception as e:
            logger.error(f"模型加载失败: {e}")
            raise
        finally:
            if 'response' in locals():
                response.close()
                response.release_conn()
    
    def store_numpy_array(self, array: np.ndarray, object_name: str) -> str:
        """存储numpy数组
        
        使用numpy.save格式
        
        Args:
            array: numpy数组
            object_name: 对象名称
            
        Returns:
            MinIO对象引用
        """
        try:
            # 使用numpy.save序列化
            buffer = BytesIO()
            np.save(buffer, array)
            serialized_data = buffer.getvalue()
            
            # 上传到MinIO
            self.client.put_object(
                bucket_name=self.bucket,
                object_name=object_name,
                data=BytesIO(serialized_data),
                length=len(serialized_data),
                content_type="application/octet-stream"
            )
            
            logger.info(f"NumPy数组存储成功: {object_name}")
            return object_name
            
        except Exception as e:
            logger.error(f"NumPy数组存储失败: {e}")
            raise
    
    def load_numpy_array(self, object_name: str) -> np.ndarray:
        """加载numpy数组
        
        Args:
            object_name: 对象名称
            
        Returns:
            numpy数组
        """
        try:
            # 从MinIO下载
            response = self.client.get_object(
                bucket_name=self.bucket,
                object_name=object_name
            )
            
            # 反序列化
            data = response.read()
            buffer = BytesIO(data)
            array = np.load(buffer)
            
            logger.info(f"NumPy数组加载成功: {object_name}")
            return array
            
        except Exception as e:
            logger.error(f"NumPy数组加载失败: {e}")
            raise
        finally:
            if 'response' in locals():
                response.close()
                response.release_conn()
    
    def store_generic_object(self, obj: Any, object_name: str) -> str:
        """存储通用Python对象
        
        使用pickle序列化
        
        Args:
            obj: Python对象
            object_name: 对象名称
            
        Returns:
            MinIO对象引用
        """
        try:
            # 使用pickle序列化
            serialized_data = pickle.dumps(obj)
            
            # 上传到MinIO
            self.client.put_object(
                bucket_name=self.bucket,
                object_name=object_name,
                data=BytesIO(serialized_data),
                length=len(serialized_data),
                content_type="application/octet-stream"
            )
            
            logger.info(f"通用对象存储成功: {object_name}")
            return object_name
            
        except Exception as e:
            logger.error(f"通用对象存储失败: {e}")
            raise
    
    def load_generic_object(self, object_name: str) -> Any:
        """加载通用Python对象
        
        Args:
            object_name: 对象名称
            
        Returns:
            Python对象
        """
        try:
            # 从MinIO下载
            response = self.client.get_object(
                bucket_name=self.bucket,
                object_name=object_name
            )
            
            # 反序列化
            data = response.read()
            obj = pickle.loads(data)
            
            logger.info(f"通用对象加载成功: {object_name}")
            return obj
            
        except Exception as e:
            logger.error(f"通用对象加载失败: {e}")
            raise
        finally:
            if 'response' in locals():
                response.close()
                response.release_conn()
    
    def delete_object(self, object_name: str) -> bool:
        """删除对象
        
        Args:
            object_name: 对象名称
            
        Returns:
            是否删除成功
        """
        try:
            self.client.remove_object(
                bucket_name=self.bucket,
                object_name=object_name
            )
            
            logger.info(f"对象删除成功: {object_name}")
            return True
            
        except Exception as e:
            logger.error(f"对象删除失败: {e}")
            return False
    
    def generate_object_name(self, execution_id: str, node_id: str, param_name: str, data_type: str) -> str:
        """生成对象名称
        
        格式: {execution_id}/{node_id}/{param_name}.{extension}
        
        Args:
            execution_id: 执行ID
            node_id: 节点ID
            param_name: 参数名称
            data_type: 数据类型
            
        Returns:
            对象名称
        """
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        hash_input = f"{execution_id}_{node_id}_{param_name}_{timestamp}"
        hash_suffix = hashlib.md5(hash_input.encode()).hexdigest()[:8]
        
        file_ext = {
            "numpy": "npy",
            "dataframe": "pkl",
            "model": "joblib"
        }.get(data_type, "pkl")
        
        return f"flow_vars/{execution_id}/{node_id}/{param_name}_{hash_suffix}.{file_ext}"
    
    def get_object_metadata(self, object_name: str) -> Optional[Dict[str, Any]]:
        """获取对象元数据
        
        Args:
            object_name: 对象名称
            
        Returns:
            对象元数据或None
        """
        try:
            stat = self.client.stat_object(
                bucket_name=self.bucket,
                object_name=object_name
            )
            
            return {
                "name": object_name,
                "size": stat.size,
                "last_modified": stat.last_modified,
                "etag": stat.etag,
                "content_type": stat.content_type
            }
            
        except Exception as e:
            logger.error(f"获取对象元数据失败: {e}")
            return None
    
    def object_exists(self, object_name: str) -> bool:
        """检查对象是否存在
        
        Args:
            object_name: 对象名称
            
        Returns:
            对象是否存在
        """
        try:
            self.client.stat_object(
                bucket_name=self.bucket,
                object_name=object_name
            )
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