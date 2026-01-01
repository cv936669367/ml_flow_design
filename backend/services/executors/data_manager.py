#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据管理器

负责处理节点执行过程中的数据存储和加载，包括MinIO存储、数据类型转换等。
"""

import io
import json
import pickle
import logging
import pandas as pd
import numpy as np
from typing import Any, Dict, Optional
from datetime import datetime

from services.minio_storage_service import MinIOStorageService

logger = logging.getLogger(__name__)


class DataManager:
    """
    数据管理器类

    负责处理节点执行过程中的数据存储和加载
    """

    def __init__(self, execution_id: str):
        """
        初始化数据管理器

        Args:
            execution_id: 执行ID
        """
        self.execution_id = execution_id
        self.bucket_name = "ai-execution-data"
        self.minio_service = MinIOStorageService()
        # 确保bucket存在
        self.minio_service._ensure_bucket_exists(self.bucket_name)

    def should_store_to_minio(self, data: Any) -> bool:
        """
        判断数据是否应该存储到MinIO

        Args:
            data: 数据对象

        Returns:
            是否应该存储到MinIO
        """
        # pandas DataFrame
        if isinstance(data, pd.DataFrame):
            return True

        # numpy数组
        if isinstance(data, np.ndarray):
            return True

        # 检查是否是标准化器对象
        if hasattr(data, "scaler") and hasattr(data.scaler, "transform"):
            return True

        # 检查是否是模型对象（通过常见的模型属性判断）
        if hasattr(data, "fit") and hasattr(data, "predict"):
            return True

        # 检查是否是sklearn模型
        if hasattr(data, "__class__") and "sklearn" in str(type(data)):
            return True

        # 检查是否是tensorflow/keras模型
        if hasattr(data, "save") and hasattr(data, "predict"):
            return True

        # 检查是否是torch模型
        if hasattr(data, "state_dict") and hasattr(data, "parameters"):
            return True

        # 大型字典或列表（超过10MB的JSON序列化大小）
        if isinstance(data, (dict, list)):
            try:
                json_str = json.dumps(data, default=str)
                if len(json_str.encode("utf-8")) > 1024 * 1024 * 100:  # 100MB
                    return True
            except:
                pass

        return False

    def save_data(
        self, data: Any, data_name: str, bucket_name: str = None
    ) -> Dict[str, Any]:
        """
        保存数据到MinIO

        Args:
            data: 要保存的数据
            data_name: 数据名称

        Returns:
            MinIO引用信息
        """
        logger.info(
            f"开始保存数据到MinIO: data_name={data_name}, data_type={type(data)}, execution_id={self.execution_id}"
        )
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        try:
            cur_bucket_name = bucket_name or self.bucket_name
            # pandas DataFrame
            if isinstance(data, pd.DataFrame):
                logger.info(
                    f"保存DataFrame: shape={data.shape}, columns={list(data.columns)}"
                )
                result = self._save_dataframe(
                    data, data_name, timestamp, cur_bucket_name
                )
                logger.info(f"DataFrame保存成功: {result['object_name']}")
                return result

            # numpy数组
            elif isinstance(data, np.ndarray):
                logger.info(f"保存numpy数组: shape={data.shape}, dtype={data.dtype}")
                result = self._save_numpy_array(
                    data, data_name, timestamp, cur_bucket_name
                )
                logger.info(f"numpy数组保存成功: {result['object_name']}")
                return result

            # 模型对象
            elif self._is_model_object(data):
                logger.info(f"保存模型对象: type={type(data)}")
                result = self._save_model(data, data_name, timestamp, cur_bucket_name)
                logger.info(f"模型对象保存成功: {result['object_name']}")
                return result

            # 标准化器（仅当对象本身为标准化器）
            elif hasattr(data, "transform") and hasattr(data, "inverse_transform"):
                logger.info(f"保存标准化器: scaler_type={type(data)}")
                result = self._save_pickle_object(
                    data, data_name, timestamp, cur_bucket_name
                )
                logger.info(f"标准化器保存成功: {result['object_name']}")
                return result

            # 其他大型对象（使用pickle）
            else:
                logger.info(f"保存pickle对象: type={type(data)}")
                result = self._save_pickle_object(
                    data, data_name, timestamp, cur_bucket_name
                )
                logger.info(f"pickle对象保存成功: {result['object_name']}")
                return result
        except Exception as e:
            logger.error(f"保存数据到MinIO失败: data_name={data_name}, error={str(e)}")
            raise

    def load_data(self, minio_ref: Dict[str, Any]) -> Any:
        """
        从MinIO加载数据

        Args:
            minio_ref: MinIO引用信息

        Returns:
            加载的数据对象
        """
        bucket = minio_ref["bucket"]
        object_name = minio_ref["object_name"]
        data_type = minio_ref.get("data_type", "unknown")

        try:
            # 获取数据流
            data_bytes = self.minio_service.download_file(bucket, object_name)
            data_stream = io.BytesIO(data_bytes)

            if data_type == "dataframe":
                return self._load_dataframe(data_stream)
            elif data_type == "numpy":
                return self._load_numpy_array(data_stream)
            elif data_type == "model":
                return self._load_model(
                    data_stream, minio_ref.get("model_format", "pickle")
                )
            else:
                return self._load_pickle_object(data_stream)

        except Exception as e:
            logger.error(f"从MinIO加载数据失败: {object_name} -> {str(e)}")
            raise

    def _save_dataframe(
        self, df: pd.DataFrame, data_name: str, timestamp: str, bucket_name: str = None
    ) -> Dict[str, Any]:
        """
        保存pandas DataFrame
        """
        object_name = f"{self.execution_id}/{data_name}_{timestamp}.parquet"
        logger.info(
            f"准备保存DataFrame到MinIO: bucket={bucket_name}, object_name={object_name}"
        )

        try:
            # 转换为parquet格式的字节流
            buffer = io.BytesIO()
            logger.info(f"开始转换DataFrame为parquet格式")
            df.to_parquet(buffer, index=False)
            buffer.seek(0)
            data_size = len(buffer.getvalue())
            logger.info(f"DataFrame转换为parquet成功，大小: {data_size} bytes")

            # 上传到MinIO
            logger.info(
                f"开始上传到MinIO: bucket={bucket_name}, object_name={object_name}"
            )
            self.minio_service.upload_file(
                file_data=buffer.getvalue(),
                bucket_name=bucket_name,
                object_name=object_name,
                content_type="application/octet-stream",
            )
            logger.info(f"DataFrame上传到MinIO成功")

            result = {
                "bucket": bucket_name,
                "object_name": object_name,
                "file_name": f"{data_name}_{timestamp}.parquet",
                "data_type": "dataframe",
                "shape": list(df.shape),
                "columns": list(df.columns),
                "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
                "size_bytes": data_size,
                "created_at": datetime.now().isoformat(),
            }
            logger.info(f"DataFrame保存完成，返回引用: {result}")
            return result
        except Exception as e:
            logger.error(f"保存DataFrame失败: {str(e)}")
            raise

    def _save_numpy_array(
        self, arr: np.ndarray, data_name: str, timestamp: str, bucket_name: str = None
    ) -> Dict[str, Any]:
        """
        保存numpy数组
        """
        object_name = f"{self.execution_id}/{data_name}_{timestamp}.npy"

        # 转换为npy格式的字节流
        buffer = io.BytesIO()
        np.save(buffer, arr)
        buffer.seek(0)

        # 上传到MinIO
        self.minio_service.upload_file(
            file_data=buffer.getvalue(),
            bucket_name=bucket_name,
            object_name=object_name,
            content_type="application/octet-stream",
        )

        return {
            "bucket": bucket_name,
            "object_name": object_name,
            "file_name": f"{data_name}_{timestamp}.npy",
            "data_type": "numpy",
            "shape": list(arr.shape),
            "dtype": str(arr.dtype),
            "size_bytes": len(buffer.getvalue()),
            "created_at": datetime.now().isoformat(),
        }

    def _save_model(
        self, model: Any, data_name: str, timestamp: str, bucket_name: str = None
    ) -> Dict[str, Any]:
        """
        保存模型对象
        """
        # 检测模型类型并选择合适的保存格式
        model_format = self._detect_model_format(model)
        logger.info(f"模型格式检测结果: format={model_format}, type={type(model)}")

        if model_format == "tensorflow":
            object_name = f"{self.execution_id}/{data_name}_{timestamp}.h5"
            return self._save_tensorflow_model(
                model, object_name, data_name, timestamp, bucket_name
            )
        elif model_format == "torch":
            object_name = f"{self.execution_id}/{data_name}_{timestamp}.pth"
            return self._save_torch_model(
                model, object_name, data_name, timestamp, bucket_name
            )
        elif model_format == "xgboost":
            object_name = f"{self.execution_id}/{data_name}_{timestamp}.xgb"
            return self._save_xgboost_model(
                model, object_name, data_name, timestamp, bucket_name
            )
        elif model_format == "lightgbm":
            object_name = f"{self.execution_id}/{data_name}_{timestamp}.lgb"
            return self._save_lightgbm_model(
                model, object_name, data_name, timestamp, bucket_name
            )
        elif model_format == "statsmodels":
            object_name = f"{self.execution_id}/{data_name}_{timestamp}.pkl"
            return self._save_statsmodels_model(
                model, object_name, data_name, timestamp, bucket_name
            )
        else:
            # 默认使用pickle保存（sklearn等）
            object_name = f"{self.execution_id}/{data_name}_{timestamp}.pkl"
            return self._save_sklearn_model(
                model, object_name, data_name, timestamp, bucket_name
            )

    def _save_pickle_object(
        self, obj: Any, data_name: str, timestamp: str, bucket_name: str
    ) -> Dict[str, Any]:
        """
        保存pickle对象
        """
        object_name = f"{self.execution_id}/{data_name}_{timestamp}.pkl"

        # 序列化对象
        buffer = io.BytesIO()
        pickle.dump(obj, buffer)
        buffer.seek(0)

        # 上传到MinIO
        self.minio_service.upload_file(
            file_data=buffer.getvalue(),
            bucket_name=bucket_name,
            object_name=object_name,
            content_type="application/octet-stream",
        )

        return {
            "bucket": bucket_name,
            "object_name": object_name,
            "file_name": f"{data_name}_{timestamp}.pkl",
            "data_type": "pickle",
            "object_type": str(type(obj)),
            "size_bytes": len(buffer.getvalue()),
            "created_at": datetime.now().isoformat(),
        }

    def _load_dataframe(self, data_stream: io.BytesIO) -> pd.DataFrame:
        """
        加载pandas DataFrame
        """
        return pd.read_parquet(data_stream)

    def _load_numpy_array(self, data_stream: io.BytesIO) -> np.ndarray:
        """
        加载numpy数组
        """
        return np.load(data_stream)

    def _load_model(self, data_stream: io.BytesIO, model_format: str) -> Any:
        """
        加载模型对象
        """
        if model_format == "tensorflow":
            return self._load_tensorflow_model(data_stream)
        elif model_format == "torch":
            return self._load_torch_model(data_stream)
        elif model_format == "xgboost":
            return self._load_xgboost_model(data_stream)
        elif model_format == "lightgbm":
            return self._load_lightgbm_model(data_stream)
        elif model_format == "statsmodels":
            return self._load_statsmodels_model(data_stream)
        else:
            return self._load_pickle_object(data_stream)

    def _load_pickle_object(self, data_stream: io.BytesIO) -> Any:
        """
        加载pickle对象
        """
        return pickle.load(data_stream)

    def _is_model_object(self, obj: Any) -> bool:
        """
        判断是否是模型对象
        """
        # 检查常见的模型属性
        if hasattr(obj, "fit") and hasattr(obj, "predict"):
            return True

        # 检查sklearn模型
        if hasattr(obj, "__class__") and "sklearn" in str(type(obj)):
            return True

        # 检查tensorflow/keras模型
        if hasattr(obj, "save") and hasattr(obj, "predict"):
            return True

        # 检查torch模型
        if hasattr(obj, "state_dict") and hasattr(obj, "parameters"):
            return True

        # 检查XGBoost模型
        if hasattr(obj, "__class__") and "xgboost" in str(type(obj)):
            return True

        # 检查LightGBM模型
        if hasattr(obj, "__class__") and "lightgbm" in str(type(obj)):
            return True

        # 检查statsmodels模型（如SARIMA）
        if hasattr(obj, "__class__") and "statsmodels" in str(type(obj)):
            return True

        return False

    def _detect_model_format(self, model: Any) -> str:
        """
        检测模型格式
        """
        model_type = str(type(model))

        # 首先检查是否是PyTorch模型（包括继承自nn.Module的自定义模型）
        try:
            import torch.nn as nn

            if isinstance(model, nn.Module):
                return "torch"
        except ImportError:
            pass

        if "tensorflow" in model_type or "keras" in model_type:
            return "tensorflow"
        elif "torch" in model_type or "pytorch" in model_type:
            return "torch"
        elif "xgboost" in model_type:
            return "xgboost"
        elif "lightgbm" in model_type:
            return "lightgbm"
        elif "statsmodels" in model_type:
            return "statsmodels"
        else:
            return "sklearn"

    def _save_sklearn_model(
        self,
        model: Any,
        object_name: str,
        data_name: str,
        timestamp: str,
        bucket_name: str,
    ) -> Dict[str, Any]:
        """
        保存sklearn模型
        """
        buffer = io.BytesIO()
        pickle.dump(model, buffer)
        buffer.seek(0)
        self.minio_service.upload_file(
            file_data=buffer.getvalue(),
            bucket_name=bucket_name,
            object_name=object_name,
            content_type="application/octet-stream",
        )

        return {
            "bucket": bucket_name,
            "object_name": object_name,
            "file_name": f"{data_name}_{timestamp}.pkl",
            "data_type": "model",
            "model_format": "sklearn",
            "model_type": str(type(model)),
            "size_bytes": len(buffer.getvalue()),
            "created_at": datetime.now().isoformat(),
        }

    def _save_tensorflow_model(
        self,
        model: Any,
        object_name: str,
        data_name: str,
        timestamp: str,
        bucket_name: str,
    ) -> Dict[str, Any]:
        """
        保存TensorFlow模型
        """
        buffer = io.BytesIO()

        try:
            # 尝试使用HDF5格式保存
            model.save(buffer, save_format="h5")
        except:
            # 如果失败，使用pickle
            pickle.dump(model, buffer)

        buffer.seek(0)
        self.minio_service.upload_file(
            file_data=buffer.getvalue(),
            bucket_name=bucket_name,
            object_name=object_name,
            content_type="application/octet-stream",
        )

        return {
            "bucket": bucket_name,
            "object_name": object_name,
            "file_name": f"{data_name}_{timestamp}.h5",
            "data_type": "model",
            "model_format": "tensorflow",
            "model_type": str(type(model)),
            "size_bytes": len(buffer.getvalue()),
            "created_at": datetime.now().isoformat(),
        }

    def _save_torch_model(
        self,
        model: Any,
        object_name: str,
        data_name: str,
        timestamp: str,
        bucket_name: str,
    ) -> Dict[str, Any]:
        """
        保存PyTorch模型
        """
        buffer = io.BytesIO()

        try:
            import torch

            # 脚本化模型
            model_scripted = torch.jit.script(model)
            torch.jit.save(model_scripted, buffer)
            # 保存完整的模型对象而不是状态字典
            # torch.save(model, buffer)
            logger.info(f"成功保存 PyTorch 模型对象: {type(model)}")
        except Exception as e:
            logger.warning(f"PyTorch 模型保存失败，使用 pickle: {e}")
            # 如果失败，使用pickle
            buffer = io.BytesIO()  # 重置buffer
            pickle.dump(model, buffer)

        buffer.seek(0)
        self.minio_service.upload_file(
            file_data=buffer.getvalue(),
            bucket_name=bucket_name,
            object_name=object_name,
            content_type="application/octet-stream",
        )

        return {
            "bucket": bucket_name,
            "object_name": object_name,
            "file_name": f"{data_name}_{timestamp}.pth",
            "data_type": "model",
            "model_format": "torch",
            "model_type": str(type(model)),
            "size_bytes": len(buffer.getvalue()),
            "created_at": datetime.now().isoformat(),
        }

    def _load_tensorflow_model(self, data_stream: io.BytesIO) -> Any:
        """
        加载TensorFlow模型
        """
        try:
            import tensorflow as tf

            return tf.keras.models.load_model(data_stream)
        except:
            return pickle.load(data_stream)

    def _load_torch_model(self, data_stream: io.BytesIO) -> Any:
        """
        加载PyTorch模型
        """
        try:
            import torch

            # 首先尝试使用 weights_only=False 加载完整模型
            try:
                # 优先尝试 torch.load 加载完整模型对象
                data_stream.seek(0)
                # 强制映射到 CPU，解决跨设备（如 MPS -> CPU）加载问题
                model = torch.load(
                    data_stream, map_location=torch.device("cpu"), weights_only=False
                )
                # model = torch.jit.load(data_stream)
                logger.info(f"成功加载 PyTorch 模型: {type(model)}")

                # 检查加载的对象是否为 OrderedDict（状态字典）
                if isinstance(model, dict) or hasattr(model, "keys"):
                    logger.warning(
                        f"加载的对象是字典类型 {type(model)}，可能是状态字典而不是完整模型"
                    )

                return model
            except Exception as torch_error:
                logger.warning(f"PyTorch 模型加载失败: {torch_error}")
                # 重置流位置并尝试 pickle
                data_stream.seek(0)
                raise torch_error

        except Exception as e:
            logger.warning(f"PyTorch 模型加载失败，尝试使用 pickle: {e}")
            data_stream.seek(0)  # 重置流位置
            try:
                return pickle.load(data_stream)
            except Exception as pickle_error:
                logger.error(f"Pickle 加载也失败: {pickle_error}")
                raise pickle_error

    def _save_xgboost_model(
        self,
        model: Any,
        object_name: str,
        data_name: str,
        timestamp: str,
        bucket_name: str,
    ) -> Dict[str, Any]:
        """
        保存XGBoost模型
        """
        buffer = io.BytesIO()

        try:
            # XGBoost模型可以使用save_model方法
            model.save_model(buffer)
        except:
            # 如果失败，使用pickle
            pickle.dump(model, buffer)

        buffer.seek(0)
        self.minio_service.upload_file(
            file_data=buffer.getvalue(),
            bucket_name=bucket_name,
            object_name=object_name,
            content_type="application/octet-stream",
        )

        return {
            "bucket": bucket_name,
            "object_name": object_name,
            "file_name": f"{data_name}_{timestamp}.xgb",
            "data_type": "model",
            "model_format": "xgboost",
            "model_type": str(type(model)),
            "size_bytes": len(buffer.getvalue()),
            "created_at": datetime.now().isoformat(),
        }

    def _save_lightgbm_model(
        self,
        model: Any,
        object_name: str,
        data_name: str,
        timestamp: str,
        bucket_name: str,
    ) -> Dict[str, Any]:
        """
        保存LightGBM模型
        """
        buffer = io.BytesIO()

        try:
            # LightGBM模型可以使用save_model方法
            import lightgbm as lgb

            model.save_model(buffer)
        except:
            # 如果失败，使用pickle
            pickle.dump(model, buffer)

        buffer.seek(0)
        self.minio_service.upload_file(
            file_data=buffer.getvalue(),
            bucket_name=bucket_name,
            object_name=object_name,
            content_type="application/octet-stream",
        )

        return {
            "bucket": bucket_name,
            "object_name": object_name,
            "file_name": f"{data_name}_{timestamp}.lgb",
            "data_type": "model",
            "model_format": "lightgbm",
            "model_type": str(type(model)),
            "size_bytes": len(buffer.getvalue()),
            "created_at": datetime.now().isoformat(),
        }

    def _save_statsmodels_model(
        self,
        model: Any,
        object_name: str,
        data_name: str,
        timestamp: str,
        bucket_name: str,
    ) -> Dict[str, Any]:
        """
        保存statsmodels模型
        """
        buffer = io.BytesIO()
        pickle.dump(model, buffer)
        buffer.seek(0)
        self.minio_service.upload_file(
            file_data=buffer.getvalue(),
            bucket_name=bucket_name,
            object_name=object_name,
            content_type="application/octet-stream",
        )

        return {
            "bucket": bucket_name,
            "object_name": object_name,
            "file_name": f"{data_name}_{timestamp}.pkl",
            "data_type": "model",
            "model_format": "statsmodels",
            "model_type": str(type(model)),
            "size_bytes": len(buffer.getvalue()),
            "created_at": datetime.now().isoformat(),
        }

    def _load_xgboost_model(self, data_stream: io.BytesIO) -> Any:
        """
        加载XGBoost模型
        """
        try:
            import xgboost as xgb

            # 尝试使用XGBoost的load_model方法
            model = xgb.Booster()
            model.load_model(data_stream)
            return model
        except:
            # 如果失败，使用pickle
            data_stream.seek(0)
            return pickle.load(data_stream)

    def _load_lightgbm_model(self, data_stream: io.BytesIO) -> Any:
        """
        加载LightGBM模型
        """
        try:
            import lightgbm as lgb

            # 尝试使用LightGBM的Booster方法
            return lgb.Booster(model_str=data_stream.read().decode())
        except:
            # 如果失败，使用pickle
            data_stream.seek(0)
            return pickle.load(data_stream)

    def _load_statsmodels_model(self, data_stream: io.BytesIO) -> Any:
        """
        加载statsmodels模型
        """
        return pickle.load(data_stream)
