#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
预测节点执行器

处理各种机器学习模型的预测任务，支持所有machine_learning_executor.py中的模型类型。
"""

import pandas as pd
import numpy as np
import joblib
import pickle
import json
import base64
from sklearn.metrics import accuracy_score, mean_squared_error, r2_score
import logging
from typing import Dict, Any, Tuple, List, Union
from datetime import datetime
import warnings

warnings.filterwarnings("ignore")

from .base_executor import BaseNodeExecutor

logger = logging.getLogger(__name__)


class PredictionExecutor(BaseNodeExecutor):
    """
    预测执行器
    支持predict_data和field_transform两种节点类型
    """

    def __init__(
        self,
        node_id: str = None,
        node_type: str = None,
        node_label: str = None,
        config: Dict[str, Any] = None,
        execution_id: str = None,
        node_config: Dict[str, Any] = None,
    ):
        # 兼容两种调用方式
        if node_config is not None:
            # 旧版本的单参数调用方式（用于测试）
            if isinstance(node_config, dict) and "node_id" in node_config:
                super().__init__(
                    node_id=node_config.get("node_id", "unknown"),
                    node_type=node_config.get("node_type", "predict_data"),
                    node_label=node_config.get("node_label", "预测节点"),
                    config=node_config.get("config", {}),
                    execution_id=node_config.get("execution_id"),
                )
            else:
                # 简化的构造函数，用于测试
                super().__init__(
                    node_id="test_node",
                    node_type="predict_data",
                    node_label="预测节点",
                    config=node_config,
                    execution_id=None,
                )
        else:
            # 新版本的多参数调用方式（用于生产环境）
            super().__init__(
                node_id=node_id or "unknown",
                node_type=node_type or "predict_data",
                node_label=node_label or "预测节点",
                config=config or {},
                execution_id=execution_id,
            )

    def _deserialize_model(self, model_data):
        """
        反序列化模型数据

        Args:
            model_data: 序列化的模型数据

        Returns:
            反序列化后的模型对象
        """
        try:
            # 如果已经是模型对象，直接返回
            if hasattr(model_data, "predict"):
                return model_data

            # 如果是字典格式的序列化数据
            if isinstance(model_data, dict):
                # 兼容不同的键名格式
                serialization_method = model_data.get(
                    "serialization_method"
                ) or model_data.get("type")

                if serialization_method == "pickle_base64":
                    # 从base64字符串反序列化，兼容不同的数据键名
                    model_b64 = model_data.get("model_data") or model_data.get("data")
                    if model_b64:
                        model_bytes = base64.b64decode(model_b64.encode("utf-8"))
                        model = pickle.loads(model_bytes)
                        self.log(
                            f"成功反序列化模型: {model_data.get('model_type', 'Unknown')}"
                        )
                        return model
                    else:
                        raise ValueError("模型数据为空")
                elif serialization_method == "failed":
                    raise ValueError(
                        f"模型序列化失败: {model_data.get('error', 'Unknown error')}"
                    )
                else:
                    raise ValueError(f"不支持的序列化方法: {serialization_method}")

            # 如果是其他格式，尝试直接返回
            return model_data

        except Exception as e:
            self.log(f"模型反序列化失败: {str(e)}", "error")
            raise ValueError(f"模型反序列化失败: {str(e)}")

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行预测节点

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            self.log(f"开始执行预测节点: {self.node_label} ({self.node_type})")

            # 准备输入数据（从MinIO加载大型对象）
            prepared_input = self.prepare_inputs(input_data)

            # 验证输入
            is_valid, errors = self.validate_inputs(prepared_input)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}

            # 根据节点类型执行相应的预测逻辑
            if self.node_type == "predict_data":
                return self._execute_predict_data(prepared_input)
            elif self.node_type == "field_transform":
                return self._execute_field_transform(prepared_input)
            else:
                return False, f"不支持的预测类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"预测执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_predict_data(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据预测
        支持所有machine_learning_executor.py中的模型类型：
        - 随机森林 (RandomForest)
        - 决策树 (DecisionTree)
        - 主成分分析 (PCA)
        - 偏最小二乘 (PLS)
        - 时间序列 (SARIMA)
        - XGBoost
        - LightGBM
        """
        try:
            # 获取输入数据
            model_data = input_data.get("model")
            X = input_data.get("X_data")
            y_columns = input_data.get("y_columns", [])

            if model_data is None:
                return False, "缺少训练好的模型", {}

            if X is None:
                return False, "缺少输入数据X_data", {}

            if not isinstance(X, pd.DataFrame):
                return False, "输入数据X_data必须是DataFrame格式", {}

            # 记录y_columns信息
            if y_columns:
                self.log(f"接收到目标列信息: {y_columns}")
            else:
                self.log("未提供目标列信息，将使用默认预测列名")

            # 数据清洗和验证
            try:
                # 检查并处理缺失值
                self.log(f"原始数据形状: {X.shape}")
                self.log(f"缺失值统计: {X.isnull().sum().sum()}")

                # 如果有缺失值，进行处理
                if X.isnull().any().any():
                    self.log("检测到缺失值，正在进行数据清洗", level="warning")
                    # 对数值列使用均值填充，对分类列使用众数填充
                    X_cleaned = X.copy()
                    for col in X_cleaned.columns:
                        if X_cleaned[col].dtype in ["float64", "int64"]:
                            # 数值列用均值填充
                            X_cleaned[col] = X_cleaned[col].fillna(
                                X_cleaned[col].mean()
                            )
                        else:
                            # 非数值列用众数填充，如果没有众数则用0
                            mode_val = X_cleaned[col].mode()
                            if len(mode_val) > 0:
                                X_cleaned[col] = X_cleaned[col].fillna(mode_val[0])
                            else:
                                X_cleaned[col] = X_cleaned[col].fillna(0)
                else:
                    X_cleaned = X.copy()

                # 检查是否还有无穷大值
                if np.isinf(X_cleaned.select_dtypes(include=[np.number])).any().any():
                    self.log("检测到无穷大值，正在处理", level="warning")
                    X_cleaned = X_cleaned.replace([np.inf, -np.inf], np.nan)
                    # 再次填充可能产生的NaN
                    for col in X_cleaned.select_dtypes(include=[np.number]).columns:
                        X_cleaned[col] = X_cleaned[col].fillna(X_cleaned[col].mean())

                self.log(f"清洗后数据形状: {X_cleaned.shape}")
                self.log(f"清洗后缺失值: {X_cleaned.isnull().sum().sum()}")

            except Exception as e:
                return False, f"数据清洗失败: {str(e)}", {}

            # 反序列化模型
            model = self._deserialize_model(model_data)

            # 获取配置参数
            output_column = self.get_config_value("output_column", "prediction")
            include_probability = self.get_config_value("include_probability", False)

            self.log(
                f"开始模型预测，数据形状: {X_cleaned.shape}，模型类型: {type(model).__name__}"
            )

            # 执行预测
            try:
                predictions = model.predict(X_cleaned)
                self.log(
                    f"预测完成，预测结果形状: {predictions.shape if hasattr(predictions, 'shape') else len(predictions)}"
                )
            except ValueError as e:
                if "Input contains NaN" in str(e):
                    return False, f"输入数据仍包含NaN值，数据清洗失败: {str(e)}", {}
                elif "Input contains infinity" in str(e):
                    return False, f"输入数据包含无穷大值: {str(e)}", {}
                else:
                    return False, f"模型预测时数据格式错误: {str(e)}", {}
            except Exception as e:
                return False, f"模型预测失败: {str(e)}", {}
            # 创建结果DataFrame
            # result_df = X_cleaned.copy()
            result_df = pd.DataFrame()

            # 处理预测结果形状
            if (
                hasattr(predictions, "shape")
                and len(predictions.shape) > 1
                and predictions.shape[1] > 1
            ):
                # 多输出预测结果
                self.log(f"检测到多输出预测结果，输出维度: {predictions.shape[1]}")
                output_columns = []
                for i in range(predictions.shape[1]):
                    # 如果有y_columns信息且索引有效，使用原始列名，否则使用默认命名
                    if y_columns and i < len(y_columns):
                        col_name = f"pred_{y_columns[i]}"
                        self.log(
                            f"使用目标列名 '{y_columns[i]}' 创建预测列 '{col_name}'"
                        )
                    else:
                        col_name = f"{output_column}_{i+1}"
                        self.log(f"使用默认命名创建预测列 '{col_name}'")

                    result_df[col_name] = predictions[:, i]
                    output_columns.append(col_name)
            else:
                # 单输出预测结果
                if hasattr(predictions, "shape") and len(predictions.shape) > 1:
                    # 如果是2D但只有一列，展平为1D
                    predictions = predictions.flatten()

                # 如果有y_columns信息，使用第一个目标列名，否则使用默认命名
                if y_columns and len(y_columns) > 0:
                    col_name = f"pred_{y_columns[0]}"
                    self.log(f"使用目标列名 '{y_columns[0]}' 创建预测列 '{col_name}'")
                else:
                    col_name = output_column
                    self.log(f"使用默认命名创建预测列 '{col_name}'")

                result_df[col_name] = predictions
                output_columns = [col_name]
            print(result_df, "result_dfresult_dfresult_dfresult_dfresult_df")
            # 准备输出数据
            output_data = {
                "predictions": result_df,
                "prediction_info": {
                    "n_samples": X_cleaned.shape[0],
                    "n_features": X_cleaned.shape[1],
                    "model_type": type(model).__name__,
                    "output_column": output_column,
                    "output_columns": output_columns,
                    "y_columns": y_columns,  # 添加原始目标列信息
                    "prediction_time": datetime.now().isoformat(),
                    "has_probabilities": False,
                },
            }

            # 如果是分类模型且需要概率预测
            if include_probability and hasattr(model, "predict_proba"):
                try:
                    probabilities = model.predict_proba(X_cleaned)
                    output_data["prediction_info"]["has_probabilities"] = True

                    # 获取类别标签
                    if hasattr(model, "classes_"):
                        class_labels = model.classes_
                        # 为每个类别添加概率列
                        for i, class_label in enumerate(class_labels):
                            prob_column = f"prob_{class_label}"
                            result_df[prob_column] = probabilities[:, i]

                        output_data["class_labels"] = class_labels.tolist()
                    else:
                        # 如果没有类别标签，使用索引
                        for i in range(probabilities.shape[1]):
                            prob_column = f"prob_class_{i}"
                            result_df[prob_column] = probabilities[:, i]

                    # 添加最大概率作为置信度
                    confidence_scores = np.max(probabilities, axis=1)
                    result_df["confidence"] = confidence_scores

                    output_data["probabilities"] = probabilities.tolist()
                    output_data["confidence_scores"] = confidence_scores.tolist()

                except Exception as e:
                    self.log(f"概率预测失败: {str(e)}", "warning")
                    output_data["prediction_info"]["has_probabilities"] = False

            # 更新预测结果
            output_data["predictions"] = result_df

            # 计算预测统计信息
            if hasattr(predictions, "dtype") and np.issubdtype(
                predictions.dtype, np.number
            ):
                # 数值预测统计
                pred_stats = {
                    "mean": float(np.mean(predictions)),
                    "std": float(np.std(predictions)),
                    "min": float(np.min(predictions)),
                    "max": float(np.max(predictions)),
                    "median": float(np.median(predictions)),
                }
                output_data["prediction_statistics"] = pred_stats
            else:
                # 分类预测统计
                unique_preds, counts = np.unique(predictions, return_counts=True)
                pred_stats = {
                    "unique_predictions": unique_preds.tolist(),
                    "prediction_counts": counts.tolist(),
                    "prediction_distribution": dict(
                        zip(unique_preds.tolist(), counts.tolist())
                    ),
                }
                output_data["prediction_statistics"] = pred_stats

            self.log(f"模型预测完成，预测样本数: {len(predictions)}")

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"模型预测成功，预测样本数: {len(predictions)}", saved_output

        except Exception as e:
            error_msg = f"数据预测失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_field_transform(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行字段转换
        基于字典映射进行字段值转换
        """
        try:
            # 获取输入数据
            data = input_data.get("data")

            if data is None:
                return False, "缺少输入数据", {}

            if not isinstance(data, pd.DataFrame):
                return False, "输入数据必须是DataFrame格式", {}

            # 获取配置参数
            target_column = self.get_config_value("target_column")
            mapping_type = self.get_config_value("mapping_type", "value_to_label")
            mapping_dict_str = self.get_config_value("mapping_dict", "{}")
            output_column = self.get_config_value(
                "output_column", f"{target_column}_transformed"
            )

            if not target_column:
                return False, "缺少目标列配置", {}

            if target_column not in data.columns:
                return False, f"目标列 '{target_column}' 不存在于数据中", {}

            # 解析映射字典
            try:
                mapping_dict = json.loads(mapping_dict_str)
            except json.JSONDecodeError as e:
                return False, f"映射字典格式错误: {str(e)}", {}

            if not isinstance(mapping_dict, dict):
                return False, "映射字典必须是字典格式", {}

            self.log(f"开始字段转换，目标列: {target_column}，映射类型: {mapping_type}")

            # 创建结果DataFrame
            result_df = data.copy()

            # 执行转换
            if mapping_type == "value_to_label":
                # 值到标签的转换
                result_df[output_column] = result_df[target_column].map(mapping_dict)
            elif mapping_type == "label_to_value":
                # 标签到值的转换（反向映射）
                reverse_mapping = {v: k for k, v in mapping_dict.items()}
                result_df[output_column] = result_df[target_column].map(reverse_mapping)
            else:
                return False, f"不支持的映射类型: {mapping_type}", {}

            # 检查转换结果
            null_count = result_df[output_column].isnull().sum()
            total_count = len(result_df)
            success_rate = (total_count - null_count) / total_count * 100

            # 准备输出数据
            output_data = {
                "data": result_df,
                "transform_info": {
                    "target_column": target_column,
                    "output_column": output_column,
                    "mapping_type": mapping_type,
                    "mapping_dict": mapping_dict,
                    "total_records": total_count,
                    "successful_transforms": total_count - null_count,
                    "failed_transforms": null_count,
                    "success_rate": success_rate,
                    "transform_time": datetime.now().isoformat(),
                },
            }

            # 如果有转换失败的记录，记录详细信息
            if null_count > 0:
                failed_values = result_df[result_df[output_column].isnull()][
                    target_column
                ].unique()
                output_data["transform_info"]["failed_values"] = failed_values.tolist()
                self.log(
                    f"字段转换警告: {null_count}个记录转换失败，失败值: {failed_values.tolist()}",
                    "warning",
                )

            self.log(f"字段转换完成，成功率: {success_rate:.2f}%")

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"字段转换成功，成功率: {success_rate:.2f}%", saved_output

        except Exception as e:
            error_msg = f"字段转换失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
