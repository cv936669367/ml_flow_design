#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
变量管理器服务

负责流程执行过程中的变量存储、读取和管理，支持：
- Redis变量池的精确节点参数管理
- 参数类型识别和处理
- MinIO存储封装（大型对象）
- 自动序列化/反序列化
- 垃圾回收和过期清理

按照技术架构文档第7.2章节的Redis键设计规范：
- flow:variables:{execution_id}:node:{node_id}:params
- flow:variables:{execution_id}:node:{node_id}:outputs
- flow:variables:{execution_id}:global
"""

import json
import pickle
import joblib
import logging
import hashlib
import requests
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple, Union
from io import BytesIO
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator

from utils.redis_manager import RedisManager
from services.minio_storage_service import MinIOStorageService

logger = logging.getLogger(__name__)


class VariableType:
    """变量类型常量"""
    # 基础类型
    STRING = "string"
    NUMBER = "number"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"
    NULL = "null"
    
    # 科学计算类型
    NUMPY_ARRAY = "numpy.ndarray"
    PANDAS_DATAFRAME = "pandas.DataFrame"
    PANDAS_SERIES = "pandas.Series"
    
    # 机器学习类型
    SKLEARN_MODEL = "sklearn.model"
    CUSTOM_MODEL = "custom.model"
    
    # 大型对象（需要存储到MinIO）
    LARGE_OBJECT_TYPES = {
        NUMPY_ARRAY,
        PANDAS_DATAFRAME,
        PANDAS_SERIES,
        SKLEARN_MODEL,
        CUSTOM_MODEL
    }


class VariableMetadata:
    """变量元数据"""
    
    def __init__(self, var_type: str, size: int = 0, shape: Optional[Tuple] = None,
                 dtype: Optional[str] = None, minio_key: Optional[str] = None,
                 created_at: Optional[datetime] = None, expires_at: Optional[datetime] = None):
        self.var_type = var_type
        self.size = size
        self.shape = shape
        self.dtype = dtype
        self.minio_key = minio_key
        self.created_at = created_at or datetime.utcnow()
        self.expires_at = expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "var_type": self.var_type,
            "size": self.size,
            "shape": list(self.shape) if self.shape else None,
            "dtype": self.dtype,
            "minio_key": self.minio_key,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VariableMetadata':
        """从字典创建"""
        return cls(
            var_type=data["var_type"],
            size=data.get("size", 0),
            shape=tuple(data["shape"]) if data.get("shape") else None,
            dtype=data.get("dtype"),
            minio_key=data.get("minio_key"),
            created_at=datetime.fromisoformat(data["created_at"]),
            expires_at=datetime.fromisoformat(data["expires_at"]) if data.get("expires_at") else None
        )


class VariableManager:
    """变量管理器
    
    按照技术架构文档第7.2章节的Redis键设计规范实现：
    - flow:variables:{execution_id}:node:{node_id}:params -> hash
    - flow:variables:{execution_id}:node:{node_id}:outputs -> hash  
    - flow:variables:{execution_id}:global -> hash
    """
    
    def __init__(self, redis_manager: Optional[RedisManager] = None, minio_storage: Optional[MinIOStorageService] = None):
        """初始化变量管理器
        
        Args:
            redis_manager: Redis管理器实例
            minio_storage: MinIO存储服务实例
        """
        self.redis_manager = redis_manager or RedisManager()
        self.minio_storage = minio_storage or MinIOStorageService()
        self.redis = self.redis_manager.variables  # 使用DB 2变量池
        self.default_ttl = 3600 * 24  # 默认24小时过期
    
    def _get_node_params_key(self, execution_id: str, node_id: str) -> str:
        """生成节点参数的Redis键"""
        return f"flow:variables:{execution_id}:node:{node_id}:params"
    
    def _get_node_outputs_key(self, execution_id: str, node_id: str) -> str:
        """生成节点输出的Redis键"""
        return f"flow:variables:{execution_id}:node:{node_id}:outputs"
    
    def _get_global_variables_key(self, execution_id: str) -> str:
        """生成全局变量的Redis键"""
        return f"flow:variables:{execution_id}:global"
    
    def _get_cache_key(self, execution_id: str, node_id: str) -> str:
        """生成节点执行缓存的Redis键"""
        return f"flow:cache:{execution_id}:{node_id}"
    
    def detect_data_type(self, value: Any) -> str:
        """自动检测数据类型
        
        按照技术架构文档第10.1章节的数据类型分类：
        - basic: string, number, boolean, array, object
        - dataframe: pandas.DataFrame
        - model: sklearn, tensorflow, pytorch, xgboost模型
        - numpy: numpy.ndarray, numpy.matrix
        
        Returns:
            数据类型字符串: basic/dataframe/model/numpy
        """
        if value is None:
            return "basic"
        elif isinstance(value, (bool, int, float, str, list, dict)):
            return "basic"
        elif isinstance(value, pd.DataFrame):
            return "dataframe"
        elif isinstance(value, (np.ndarray, np.matrix)):
            return "numpy"
        elif isinstance(value, BaseEstimator):
            return "model"
        elif hasattr(value, 'predict') or hasattr(value, 'fit'):
            # 检测其他机器学习模型（tensorflow, pytorch等）
            return "model"
        else:
            # 默认作为基础类型处理
            return "basic"
    
    def should_store_in_minio(self, value: Any, data_type: str) -> bool:
        """判断是否需要存储到MinIO
        
        复杂类型(dataframe/model/numpy)存储到MinIO
        基础类型(basic)存储到Redis
        
        Args:
            value: 数据值
            data_type: 数据类型
            
        Returns:
            是否需要存储到MinIO
        """
        return data_type in ["dataframe", "model", "numpy"]
    
    def _create_metadata(self, value: Any, data_type: str) -> Dict[str, Any]:
        """创建变量元数据
        
        Args:
            value: 数据值
            data_type: 数据类型
            
        Returns:
            元数据字典
        """
        metadata = {
            "type": data_type,
            "created_at": datetime.utcnow().isoformat()
        }
        
        try:
            if data_type == "numpy" and isinstance(value, (np.ndarray, np.matrix)):
                metadata["shape"] = list(value.shape)
                metadata["dtype"] = str(value.dtype)
                metadata["size"] = int(value.nbytes)
            elif data_type == "dataframe" and isinstance(value, pd.DataFrame):
                metadata["shape"] = list(value.shape)
                metadata["columns"] = list(value.columns)
                metadata["dtypes"] = {col: str(dtype) for col, dtype in value.dtypes.items()}
                metadata["size"] = int(value.memory_usage(deep=True).sum())
            elif data_type == "model":
                metadata["model_type"] = type(value).__name__
                metadata["module"] = type(value).__module__
            elif data_type == "basic":
                if isinstance(value, (str, bytes)):
                    metadata["size"] = len(value)
                elif isinstance(value, (list, dict)):
                    metadata["size"] = len(str(value))
        except Exception as e:
            logger.warning(f"创建元数据时出错: {e}")
        
        return metadata
    
    def _serialize_for_minio(self, value: Any, data_type: str) -> bytes:
        """序列化大型对象用于MinIO存储
        
        Args:
            value: 要序列化的值
            data_type: 数据类型
            
        Returns:
            序列化后的字节数据
        """
        try:
            if data_type == "numpy":
                # 使用numpy的save方法
                buffer = BytesIO()
                np.save(buffer, value)
                return buffer.getvalue()
            
            elif data_type == "dataframe":
                # 使用pickle序列化pandas对象
                return pickle.dumps(value)
            
            elif data_type == "model":
                # 使用joblib序列化模型
                buffer = BytesIO()
                joblib.dump(value, buffer)
                return buffer.getvalue()
            
            else:
                # 默认使用pickle
                return pickle.dumps(value)
        
        except Exception as e:
            logger.error(f"序列化失败: {e}")
            raise
    
    def _deserialize_from_minio(self, data: bytes, data_type: str) -> Any:
        """从MinIO反序列化大型对象
        
        Args:
            data: 序列化的字节数据
            data_type: 数据类型
            
        Returns:
            反序列化后的对象
        """
        try:
            if data_type == "numpy":
                # 使用numpy的load方法
                buffer = BytesIO(data)
                return np.load(buffer)
            
            elif data_type == "dataframe":
                # 使用pickle反序列化pandas对象
                return pickle.loads(data)
            
            elif data_type == "model":
                # 使用joblib反序列化模型
                buffer = BytesIO(data)
                return joblib.load(buffer)
            
            else:
                # 默认使用pickle
                return pickle.loads(data)
        
        except Exception as e:
            logger.error(f"反序列化失败: {e}")
            raise
    
    def _generate_minio_key(self, execution_id: str, node_id: str, param_name: str, data_type: str) -> str:
        """生成MinIO对象键
        
        格式: {execution_id}/{node_id}/{param_name}.{extension}
        
        Args:
            execution_id: 执行ID
            node_id: 节点ID
            param_name: 参数名称
            data_type: 数据类型
            
        Returns:
            MinIO对象键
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
    
    def set_node_param(self, execution_id: str, node_id: str, param_name: str, value: Any, param_type: Optional[str] = None) -> bool:
        """设置节点参数，自动识别类型并选择存储策略
        
        Args:
            execution_id: 执行ID
            node_id: 节点ID
            param_name: 参数名称
            value: 参数值
            param_type: 参数类型（可选，自动检测）
            
        Returns:
            是否设置成功
        """
        try:
            # 检测数据类型
            data_type = param_type or self.detect_data_type(value)
            
            # 生成Redis键
            params_key = self._get_node_params_key(execution_id, node_id)
            
            # 创建元数据
            metadata = self._create_metadata(value, data_type)
            
            # 判断是否需要存储到MinIO
            if self.should_store_in_minio(value, data_type):
                # 大型对象存储到MinIO
                minio_key = self._generate_minio_key(execution_id, node_id, param_name, data_type)
                
                if self.minio_storage.is_available:
                    # 使用新的MinIOStorageService接口直接存储原始对象
                    if data_type == "dataframe":
                        self.minio_storage.store_dataframe(value, minio_key)
                    elif data_type == "numpy":
                        self.minio_storage.store_numpy_array(value, minio_key)
                    elif data_type == "model":
                        self.minio_storage.store_model(value, minio_key)
                    else:
                        # 通用对象存储
                        self.minio_storage.store_generic_object(value, minio_key)
                    
                    # 在Redis中存储引用和元数据
                    param_data = {
                        "type": data_type,
                        "value": None,  # 大型对象不存储值
                        "minio_ref": minio_key,
                        "metadata": json.dumps(metadata)
                    }
                else:
                    logger.warning("MinIO不可用，使用Redis存储大型对象")
                    # MinIO不可用时，序列化后存储到Redis（不推荐）
                    serialized_data = self._serialize_for_minio(value, data_type)
                    param_data = {
                        "type": data_type,
                        "value": serialized_data.hex(),
                        "minio_ref": None,
                        "metadata": json.dumps(metadata)
                    }
            else:
                # 基础类型直接存储到Redis
                param_data = {
                    "type": data_type,
                    "value": json.dumps(value) if not isinstance(value, str) else value,
                    "minio_ref": None,
                    "metadata": json.dumps(metadata)
                }
            
            # 存储到Redis hash
            field_mapping = {}
            for key, val in param_data.items():
                field_mapping[f"{param_name}:{key}"] = val or ""
            
            self.redis.hmset(params_key, field_mapping)
            self.redis.expire(params_key, self.default_ttl)
            
            logger.info(f"节点参数设置成功: {node_id}.{param_name} (类型: {data_type})")
            return True
            
        except Exception as e:
            logger.error(f"设置节点参数失败: {e}")
            return False
    
    def get_node_param(self, execution_id: str, node_id: str, param_name: str) -> Tuple[bool, Any]:
        """获取节点参数，自动从Redis或MinIO加载
        
        Args:
            execution_id: 执行ID
            node_id: 节点ID
            param_name: 参数名称
            
        Returns:
            (是否成功, 参数值)
        """
        try:
            # 生成Redis键
            params_key = self._get_node_params_key(execution_id, node_id)
            
            # 获取参数数据
            param_fields = [
                f"{param_name}:type",
                f"{param_name}:value", 
                f"{param_name}:minio_ref",
                f"{param_name}:metadata"
            ]
            
            param_data = self.redis.hmget(params_key, param_fields)
            
            # 检查参数是否存在
            if not param_data[0]:  # type字段不存在
                logger.warning(f"节点参数不存在: {node_id}.{param_name}")
                return False, None
            
            data_type = param_data[0]
            value_str = param_data[1]
            minio_ref = param_data[2]
            metadata_str = param_data[3]
            
            # 解析元数据
            metadata = json.loads(metadata_str) if metadata_str else {}
            
            # 判断是否需要从MinIO读取
            if minio_ref:
                # 从MinIO读取大型对象
                if self.minio_storage.is_available:
                    try:
                        # 使用新的MinIOStorageService接口直接加载对象
                        if data_type == "dataframe":
                            value = self.minio_storage.load_dataframe(minio_ref)
                        elif data_type == "numpy":
                            value = self.minio_storage.load_numpy_array(minio_ref)
                        elif data_type == "model":
                            value = self.minio_storage.load_model(minio_ref)
                        else:
                            # 通用对象加载
                            value = self.minio_storage.load_generic_object(minio_ref)
                    except Exception as e:
                        logger.error(f"从MinIO读取失败: {e}")
                        return False, None
                else:
                    logger.error("MinIO不可用，无法读取大型对象")
                    return False, None
            
            elif value_str:
                # 从Redis直接读取
                if data_type in ["dataframe", "model", "numpy"] and isinstance(value_str, str) and len(value_str) > 100:
                    # 可能是十六进制字符串存储的大型对象
                    try:
                        serialized_data = bytes.fromhex(value_str)
                        value = self._deserialize_from_minio(serialized_data, data_type)
                    except ValueError:
                        # 不是十六进制，按普通值处理
                        value = json.loads(value_str) if value_str != value_str else value_str
                else:
                    # 基础类型数据
                    try:
                        value = json.loads(value_str) if value_str and value_str != 'null' else None
                    except json.JSONDecodeError:
                        value = value_str
            else:
                logger.error(f"节点参数数据格式错误: {node_id}.{param_name}")
                return False, None
            
            logger.info(f"节点参数获取成功: {node_id}.{param_name} (类型: {data_type})")
            return True, value
            
        except Exception as e:
            logger.error(f"获取节点参数失败: {e}")
            return False, None
    
    def set_node_output(self, execution_id: str, node_id: str, output_name: str, value: Any, output_type: Optional[str] = None) -> bool:
        """设置节点输出
        
        Args:
            execution_id: 执行ID
            node_id: 节点ID
            output_name: 输出名称
            value: 输出值
            output_type: 输出类型（可选，自动检测）
            
        Returns:
            是否设置成功
        """
        try:
            # 检测数据类型
            data_type = output_type or self.detect_data_type(value)
            
            # 生成Redis键
            outputs_key = self._get_node_outputs_key(execution_id, node_id)
            
            # 创建元数据
            metadata = self._create_metadata(value, data_type)
            
            # 判断是否需要存储到MinIO
            if self.should_store_in_minio(value, data_type):
                # 大型对象存储到MinIO
                minio_key = self._generate_minio_key(execution_id, node_id, output_name, data_type)
                
                # 序列化并上传到MinIO
                serialized_data = self._serialize_for_minio(value, data_type)
                
                if self.minio_storage.is_available:
                    # 使用新的MinIOStorageService接口直接存储原始对象
                    if data_type == "dataframe":
                        self.minio_storage.store_dataframe(value, minio_key)
                    elif data_type == "numpy":
                        self.minio_storage.store_numpy_array(value, minio_key)
                    elif data_type == "model":
                        self.minio_storage.store_model(value, minio_key)
                    else:
                        self.minio_storage.store_generic_object(value, minio_key)
                    
                    # 在Redis中存储引用和元数据
                    output_data = {
                        "type": data_type,
                        "value": None,
                        "minio_ref": minio_key,
                        "metadata": json.dumps(metadata)
                    }
                else:
                    logger.warning("MinIO不可用，使用Redis存储大型对象")
                    serialized_data = self._serialize_for_minio(value, data_type)
                    output_data = {
                        "type": data_type,
                        "value": serialized_data.hex(),
                        "minio_ref": None,
                        "metadata": json.dumps(metadata)
                    }
            else:
                # 基础类型直接存储到Redis
                output_data = {
                    "type": data_type,
                    "value": json.dumps(value) if not isinstance(value, str) else value,
                    "minio_ref": None,
                    "metadata": json.dumps(metadata)
                }
            
            # 存储到Redis hash
            field_mapping = {}
            for key, val in output_data.items():
                field_mapping[f"{output_name}:{key}"] = val or ""
            
            self.redis.hmset(outputs_key, field_mapping)
            self.redis.expire(outputs_key, self.default_ttl)
            
            logger.info(f"节点输出设置成功: {node_id}.{output_name} (类型: {data_type})")
            return True
            
        except Exception as e:
            logger.error(f"设置节点输出失败: {e}")
            return False
    
    def get_node_output(self, execution_id: str, node_id: str, output_name: str) -> Tuple[bool, Any]:
        """获取节点输出
        
        Args:
            execution_id: 执行ID
            node_id: 节点ID
            output_name: 输出名称
            
        Returns:
            (是否成功, 输出值)
        """
        try:
            # 生成Redis键
            outputs_key = self._get_node_outputs_key(execution_id, node_id)
            
            # 获取输出数据
            output_fields = [
                f"{output_name}:type",
                f"{output_name}:value", 
                f"{output_name}:minio_ref",
                f"{output_name}:metadata"
            ]
            
            output_data = self.redis.hmget(outputs_key, output_fields)
            
            # 检查输出是否存在
            if not output_data[0]:  # type字段不存在
                logger.warning(f"节点输出不存在: {node_id}.{output_name}")
                return False, None
            
            data_type = output_data[0]
            value_str = output_data[1]
            minio_ref = output_data[2]
            metadata_str = output_data[3]
            
            # 解析元数据
            metadata = json.loads(metadata_str) if metadata_str else {}
            
            # 判断是否需要从MinIO读取
            if minio_ref:
                # 从MinIO读取大型对象
                if self.minio_storage.is_available:
                    try:
                        # 使用新的MinIOStorageService接口直接加载对象
                        if data_type == "dataframe":
                            value = self.minio_storage.load_dataframe(minio_ref)
                        elif data_type == "numpy":
                            value = self.minio_storage.load_numpy_array(minio_ref)
                        elif data_type == "model":
                            value = self.minio_storage.load_model(minio_ref)
                        else:
                            value = self.minio_storage.load_generic_object(minio_ref)
                    except Exception as e:
                        logger.error(f"从MinIO读取失败: {e}")
                        return False, None
                else:
                    logger.error("MinIO不可用，无法读取大型对象")
                    return False, None
            
            elif value_str:
                # 从Redis直接读取
                if data_type in ["dataframe", "model", "numpy"] and isinstance(value_str, str) and len(value_str) > 100:
                    try:
                        serialized_data = bytes.fromhex(value_str)
                        value = self._deserialize_from_minio(serialized_data, data_type)
                    except ValueError:
                        value = json.loads(value_str) if value_str != value_str else value_str
                else:
                    try:
                        value = json.loads(value_str) if value_str and value_str != 'null' else None
                    except json.JSONDecodeError:
                        value = value_str
            else:
                logger.error(f"节点输出数据格式错误: {node_id}.{output_name}")
                return False, None
            
            logger.info(f"节点输出获取成功: {node_id}.{output_name} (类型: {data_type})")
            return True, value
            
        except Exception as e:
            logger.error(f"获取节点输出失败: {e}")
            return False, None
    
    def set_global_variable(self, execution_id: str, var_name: str, value: Any, var_type: Optional[str] = None) -> bool:
        """设置全局变量
        
        Args:
            execution_id: 执行ID
            var_name: 变量名称
            value: 变量值
            var_type: 变量类型（可选，自动检测）
            
        Returns:
            是否设置成功
        """
        try:
            # 检测数据类型
            data_type = var_type or self.detect_data_type(value)
            
            # 生成Redis键
            global_key = self._get_global_variables_key(execution_id)
            
            # 创建元数据
            metadata = self._create_metadata(value, data_type)
            
            # 判断是否需要存储到MinIO
            if self.should_store_in_minio(value, data_type):
                # 大型对象存储到MinIO
                minio_key = self._generate_minio_key(execution_id, "global", var_name, data_type)
                
                # 序列化并上传到MinIO
                serialized_data = self._serialize_for_minio(value, data_type)
                
                if self.minio_storage.is_available:
                    # 使用新的MinIOStorageService接口直接存储原始对象
                    if data_type == "dataframe":
                        self.minio_storage.store_dataframe(value, minio_key)
                    elif data_type == "numpy":
                        self.minio_storage.store_numpy_array(value, minio_key)
                    elif data_type == "model":
                        self.minio_storage.store_model(value, minio_key)
                    else:
                        self.minio_storage.store_generic_object(value, minio_key)
                    
                    var_data = {
                        "type": data_type,
                        "value": None,
                        "minio_ref": minio_key
                    }
                else:
                    logger.warning("MinIO不可用，使用Redis存储大型对象")
                    serialized_data = self._serialize_for_minio(value, data_type)
                    var_data = {
                        "type": data_type,
                        "value": serialized_data.hex(),
                        "minio_ref": None
                    }
            else:
                # 基础类型直接存储到Redis
                var_data = {
                    "type": data_type,
                    "value": json.dumps(value) if not isinstance(value, str) else value,
                    "minio_ref": None
                }
            
            # 存储到Redis hash
            field_mapping = {}
            for key, val in var_data.items():
                field_mapping[f"{var_name}:{key}"] = val or ""
            
            self.redis.hmset(global_key, field_mapping)
            self.redis.expire(global_key, self.default_ttl)
            
            logger.info(f"全局变量设置成功: {var_name} (类型: {data_type})")
            return True
            
        except Exception as e:
            logger.error(f"设置全局变量失败: {e}")
            return False
    
    def get_global_variable(self, execution_id: str, var_name: str) -> Tuple[bool, Any]:
        """获取全局变量
        
        Args:
            execution_id: 执行ID
            var_name: 变量名称
            
        Returns:
            (是否成功, 变量值)
        """
        try:
            # 生成Redis键
            global_key = self._get_global_variables_key(execution_id)
            
            # 获取变量数据
            var_fields = [
                f"{var_name}:type",
                f"{var_name}:value", 
                f"{var_name}:minio_ref"
            ]
            
            var_data = self.redis.hmget(global_key, var_fields)
            
            # 检查变量是否存在
            if not var_data[0]:  # type字段不存在
                logger.warning(f"全局变量不存在: {var_name}")
                return False, None
            
            data_type = var_data[0]
            value_str = var_data[1]
            minio_ref = var_data[2]
            
            # 判断是否需要从MinIO读取
            if minio_ref:
                # 从MinIO读取大型对象
                if self.minio_storage.is_available:
                    try:
                        # 使用新的MinIOStorageService接口直接加载对象
                        if data_type == "dataframe":
                            value = self.minio_storage.load_dataframe(minio_ref)
                        elif data_type == "numpy":
                            value = self.minio_storage.load_numpy_array(minio_ref)
                        elif data_type == "model":
                            value = self.minio_storage.load_model(minio_ref)
                        else:
                            value = self.minio_storage.load_generic_object(minio_ref)
                    except Exception as e:
                        logger.error(f"从MinIO读取失败: {e}")
                        return False, None
                else:
                    logger.error("MinIO不可用，无法读取大型对象")
                    return False, None
            
            elif value_str:
                # 从Redis直接读取
                if data_type in ["dataframe", "model", "numpy"] and isinstance(value_str, str) and len(value_str) > 100:
                    try:
                        serialized_data = bytes.fromhex(value_str)
                        value = self._deserialize_from_minio(serialized_data, data_type)
                    except ValueError:
                        value = json.loads(value_str) if value_str != value_str else value_str
                else:
                    try:
                        value = json.loads(value_str) if value_str and value_str != 'null' else None
                    except json.JSONDecodeError:
                        value = value_str
            else:
                logger.error(f"全局变量数据格式错误: {var_name}")
                return False, None
            
            logger.info(f"全局变量获取成功: {var_name} (类型: {data_type})")
            return True, value
            
        except Exception as e:
            logger.error(f"获取全局变量失败: {e}")
            return False, None
    
    def delete_variable(self, instance_id: str, execution_id: str, node_canvas_id: str,
                       param_name: str) -> bool:
        """删除变量
        
        Args:
            instance_id: 流程实例ID
            execution_id: 执行ID
            node_canvas_id: 节点画布ID
            param_name: 参数名称
            
        Returns:
            是否删除成功
        """
        try:
            # 生成Redis键
            meta_key = self._get_variable_key(instance_id, execution_id, 
                                            node_canvas_id, param_name, self.METADATA_SUFFIX)
            value_key = self._get_variable_key(instance_id, execution_id, 
                                             node_canvas_id, param_name, self.VALUE_SUFFIX)
            
            redis_client = self.redis_manager.get_client()
            
            # 获取元数据以删除MinIO对象
            meta_data = redis_client.get(meta_key)
            if meta_data:
                metadata = VariableMetadata.from_dict(json.loads(meta_data))
                
                # 删除MinIO对象
                if metadata.minio_key and self.minio_service.is_available:
                    try:
                        self.minio_service.delete_temp_file(metadata.minio_key)
                    except Exception as e:
                        logger.warning(f"删除MinIO对象失败: {e}")
            
            # 删除Redis键
            redis_client.delete(meta_key, value_key)
            
            logger.info(f"变量删除成功: {param_name}")
            return True
            
        except Exception as e:
            logger.error(f"删除变量失败: {e}")
            return False
    
    def list_variables(self, instance_id: str, execution_id: str, 
                      node_canvas_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """列出变量
        
        Args:
            instance_id: 流程实例ID
            execution_id: 执行ID
            node_canvas_id: 节点画布ID，None表示列出所有节点的变量
            
        Returns:
            变量列表
        """
        try:
            redis_client = self.redis_manager.get_client()
            
            # 构建搜索模式
            if node_canvas_id:
                pattern = self._get_variable_key(instance_id, execution_id, node_canvas_id, "*", self.METADATA_SUFFIX)
            else:
                pattern = f"{self.KEY_PREFIX}:{instance_id}:{execution_id}:*:{self.METADATA_SUFFIX}"
            
            # 搜索匹配的键
            keys = redis_client.keys(pattern)
            
            variables = []
            for key in keys:
                try:
                    meta_data = redis_client.get(key)
                    if meta_data:
                        metadata = VariableMetadata.from_dict(json.loads(meta_data))
                        
                        # 解析键获取参数信息
                        key_parts = key.decode().split(':')
                        if len(key_parts) >= 6:
                            node_id = key_parts[4]
                            param_name = key_parts[5]
                            
                            variables.append({
                                "node_canvas_id": node_id,
                                "param_name": param_name,
                                "var_type": metadata.var_type,
                                "size": metadata.size,
                                "shape": metadata.shape,
                                "dtype": metadata.dtype,
                                "created_at": metadata.created_at.isoformat(),
                                "expires_at": metadata.expires_at.isoformat() if metadata.expires_at else None
                            })
                except Exception as e:
                    logger.warning(f"解析变量元数据失败: {e}")
            
            return variables
            
        except Exception as e:
            logger.error(f"列出变量失败: {e}")
            return []
    
    def cleanup_expired_variables(self) -> int:
        """清理过期变量
        
        Returns:
            清理的变量数量
        """
        try:
            redis_client = self.redis_manager.get_client()
            
            # 搜索所有元数据键
            pattern = f"{self.KEY_PREFIX}:*:{self.METADATA_SUFFIX}"
            keys = redis_client.keys(pattern)
            
            cleaned_count = 0
            current_time = datetime.utcnow()
            
            for key in keys:
                try:
                    meta_data = redis_client.get(key)
                    if meta_data:
                        metadata = VariableMetadata.from_dict(json.loads(meta_data))
                        
                        # 检查是否过期
                        if metadata.expires_at and current_time > metadata.expires_at:
                            # 解析键获取变量信息
                            key_parts = key.decode().split(':')
                            if len(key_parts) >= 6:
                                instance_id = key_parts[1]
                                execution_id = key_parts[2]
                                node_canvas_id = key_parts[3]
                                param_name = key_parts[4]
                                
                                # 删除过期变量
                                if self.delete_variable(instance_id, execution_id, node_canvas_id, param_name):
                                    cleaned_count += 1
                except Exception as e:
                    logger.warning(f"清理变量失败: {e}")
            
            logger.info(f"清理了 {cleaned_count} 个过期变量")
            return cleaned_count
            
        except Exception as e:
            logger.error(f"清理过期变量失败: {e}")
            return 0
    
    def clear_execution_variables(self, execution_id: str) -> bool:
        """清理执行相关的所有变量
        
        Args:
            execution_id: 执行ID
            
        Returns:
            是否清理成功
        """
        try:
            # 搜索该执行的所有变量键
            patterns = [
                f"flow:variables:{execution_id}:node:*:params",
                f"flow:variables:{execution_id}:node:*:outputs", 
                f"flow:variables:{execution_id}:global",
                f"flow:cache:{execution_id}:*"
            ]
            
            # 收集需要删除的MinIO对象
            minio_keys = []
            all_keys = []
            
            for pattern in patterns:
                keys = self.redis.keys(pattern)
                all_keys.extend(keys)
                
                # 从hash中提取MinIO引用
                for key in keys:
                    try:
                        # 获取hash中所有字段
                        hash_data = self.redis.hgetall(key)
                        for field, value in hash_data.items():
                            if field.endswith(':minio_ref') and value:
                                minio_keys.append(value)
                    except Exception as e:
                        logger.warning(f"解析hash数据失败: {e}")
            
            # 删除MinIO对象
            if minio_keys and self.minio_storage.is_available:
                for minio_key in minio_keys:
                    try:
                        self.minio_storage.delete_file('ai-instance-files', minio_key)
                    except Exception as e:
                        logger.warning(f"删除MinIO对象失败: {e}")
            
            # 删除Redis键
            if all_keys:
                self.redis.delete(*all_keys)
            
            logger.info(f"清理执行变量成功: {execution_id}")
            return True
            
        except Exception as e:
            logger.error(f"清理执行变量失败: {e}")
            return False


# 全局变量管理器实例
_variable_manager = None


def get_variable_manager() -> VariableManager:
    """获取变量管理器实例"""
    global _variable_manager
    if _variable_manager is None:
        _variable_manager = VariableManager()
    return _variable_manager