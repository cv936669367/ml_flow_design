#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据处理节点执行器

处理各种数据处理节点，包括数据清洗、数据补全、特征工程等。
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer, KNNImputer
import logging
from typing import Dict, Any, Tuple, List
from datetime import datetime
import time
from .base_executor import BaseNodeExecutor

logger = logging.getLogger(__name__)


class DataProcessingExecutor(BaseNodeExecutor):
    """
    数据处理节点执行器

    支持的节点类型：
    - data_completion: 数据补全
    - data_cleaning: 数据清洗
    - feature_engineering: 特征工程
    - data_normalization: 数据标准化
    - train_test_split: 训练测试集分割
    - xy_split: X-Y分离
    - data_sampling: 数据采样
    """

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据处理节点

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        # time.sleep(2)
        try:
            self.log(f"开始执行数据处理节点: {self.node_label} ({self.node_type})")

            # 准备输入数据（从MinIO加载大型对象）
            prepared_input = self.prepare_inputs(input_data)

            # 验证输入
            is_valid, errors = self.validate_inputs(prepared_input)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}

            # 根据节点类型执行相应的处理逻辑
            if self.node_type == "data_completion":
                return self._execute_data_completion(prepared_input)
            elif self.node_type == "data_cleaning":
                return self._execute_data_cleaning(prepared_input)
            elif self.node_type == "feature_engineering":
                return self._execute_feature_engineering(prepared_input)
            elif self.node_type == "data_normalization":
                return self._execute_data_normalization(prepared_input)
            elif self.node_type == "apply_scaler":
                return self._execute_apply_scaler(prepared_input)
            elif self.node_type == "train_test_split":
                return self._execute_train_test_split(prepared_input)
            elif self.node_type == "xy_split":
                return self._execute_xy_split(prepared_input)
            elif self.node_type == "data_sampling":
                return self._execute_data_sampling(prepared_input)
            elif self.node_type == "time_series_engineering":
                return self._execute_time_series_engineering(prepared_input)
            elif self.node_type == "data_cut":
                return self._execute_data_cut(prepared_input)
            elif self.node_type == "add_derive_columns":
                return self._execute_add_derive_columns(prepared_input)
            else:
                return False, f"不支持的数据处理类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"数据处理执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_data_completion(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据补全
        """
        try:
            # 添加详细的调试日志
            self.log(f"=== 数据补全节点开始执行 ===")
            self.log(
                f"节点ID: {self.node_id}, 节点类型: {self.node_type}, 节点标签: {self.node_label}"
            )
            self.log(f"原始输入数据类型: {type(input_data)}")
            self.log(
                f"原始输入数据键: {list(input_data.keys()) if isinstance(input_data, dict) else 'N/A'}"
            )

            # 详细检查每个输入键的数据类型
            if isinstance(input_data, dict):
                for key, value in input_data.items():
                    self.log(
                        f"输入键 '{key}': 类型={type(value)}, 是否DataFrame={isinstance(value, pd.DataFrame)}"
                    )
                    if (
                        isinstance(value, dict)
                        and "bucket" in value
                        and "object_name" in value
                    ):
                        self.log(f"输入键 '{key}': MinIO引用 -> {value['object_name']}")

            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                self.log(f"缺少'data'键，可用键: {list(input_data.keys())}")
                return False, "缺少输入数据", {}

            self.log(f"获取到的数据类型: {type(df)}")

            if not isinstance(df, pd.DataFrame):
                # 检查是否是MinIO引用
                if isinstance(df, dict) and "bucket" in df and "object_name" in df:
                    self.log(
                        f"检测到MinIO引用，但prepare_inputs应该已经加载了DataFrame"
                    )
                    self.log(f"MinIO引用内容: {df}")

                # 尝试从其他可能的键获取DataFrame
                for key, value in input_data.items():
                    if isinstance(value, pd.DataFrame):
                        self.log(f"在键'{key}'中找到DataFrame，使用该数据")
                        df = value
                        break
                else:
                    self.log(f"输入数据类型错误: {type(df)}, 期望: DataFrame")
                    self.log(f"详细错误信息: 所有输入键的数据类型都不是DataFrame")
                    return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            method = self.get_config_value("method", "mean")
            handle_columns_config = self.get_config_value("handle_columns", "")

            # 解析处理列 - 支持字符串和列表两种格式
            if handle_columns_config:
                if isinstance(handle_columns_config, list):
                    # 如果是列表，直接使用
                    handle_columns = handle_columns_config
                elif isinstance(handle_columns_config, str):
                    # 如果是字符串，按逗号分割
                    handle_columns = [
                        col.strip() for col in handle_columns_config.split(",")
                    ]
                else:
                    # 其他类型，转换为字符串再处理
                    handle_columns = [
                        col.strip() for col in str(handle_columns_config).split(",")
                    ]

                # 过滤存在的列
                handle_columns = [col for col in handle_columns if col in df.columns]
                self.log(
                    f"配置的处理列: {handle_columns_config}, 解析后: {handle_columns}"
                )
            else:
                # 如果没有指定列，处理所有数值列
                handle_columns = df.select_dtypes(include=[np.number]).columns.tolist()
                self.log(f"未指定处理列，自动选择数值列: {handle_columns}")

            if not handle_columns:
                return False, "没有找到需要处理的列", {}

            self.log(f"开始数据补全，方法: {method}，处理列: {handle_columns}")

            # 创建副本避免修改原数据
            result_df = df.copy()
            print(result_df.dtypes, "result_df")

            # 根据方法进行数据补全
            if method == "mean":
                imputer = SimpleImputer(strategy="mean")
            elif method == "median":
                imputer = SimpleImputer(strategy="median")
            elif method == "mode":
                imputer = SimpleImputer(strategy="most_frequent")
            elif method == "constant":
                fill_value = self.get_config_value("fill_value", 0)
                imputer = SimpleImputer(strategy="constant", fill_value=fill_value)
            elif method == "knn":
                n_neighbors = self.get_config_value("n_neighbors", 5)
                imputer = KNNImputer(n_neighbors=n_neighbors)
            else:
                return False, f"不支持的补全方法: {method}", {}

            # 执行补全
            result_df[handle_columns] = imputer.fit_transform(result_df[handle_columns])

            # 统计补全信息
            missing_before = df[handle_columns].isnull().sum().sum()
            missing_after = result_df[handle_columns].isnull().sum().sum()
            filled_count = missing_before - missing_after

            self.log(f"数据补全完成，填充了{filled_count}个缺失值")
            # 准备输出数据
            output_data = {
                "data": result_df,
                "columns": list(result_df.columns),
                "shape": list(result_df.shape),
                "dtypes": {col: str(dtype) for col, dtype in result_df.dtypes.items()},
                "completion_info": {
                    "method": method,
                    "handle_columns": handle_columns,
                    "missing_before": int(missing_before),
                    "missing_after": int(missing_after),
                    "filled_count": int(filled_count),
                    "process_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"数据补全成功，填充了{filled_count}个缺失值", saved_output

        except Exception as e:
            error_msg = f"数据补全失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_data_cleaning(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据清洗
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            remove_duplicates = self.get_config_value("remove_duplicates", True)
            handle_missing = self.get_config_value("handle_missing", "drop")
            remove_outliers = self.get_config_value("remove_outliers", False)
            outlier_method = self.get_config_value("outlier_method", "iqr")

            self.log(f"开始数据清洗，原始数据: {df.shape[0]}行 × {df.shape[1]}列")

            # 创建副本
            result_df = df.copy()
            original_rows = len(result_df)

            # 1. 处理重复值
            if remove_duplicates:
                before_dup = len(result_df)
                result_df = result_df.drop_duplicates()
                after_dup = len(result_df)
                self.log(f"删除重复行: {before_dup - after_dup}行")

            # 2. 处理缺失值
            if handle_missing == "drop":
                before_na = len(result_df)
                result_df = result_df.dropna()
                after_na = len(result_df)
                self.log(f"删除缺失值行: {before_na - after_na}行")
            elif handle_missing == "drop_columns":
                before_cols = len(result_df.columns)
                result_df = result_df.dropna(axis=1)
                after_cols = len(result_df.columns)
                self.log(f"删除缺失值列: {before_cols - after_cols}列")

            # 3. 处理异常值
            if remove_outliers:
                numeric_columns = result_df.select_dtypes(include=[np.number]).columns
                before_outlier = len(result_df)

                if outlier_method == "iqr":
                    # 使用IQR方法检测异常值
                    for col in numeric_columns:
                        Q1 = result_df[col].quantile(0.25)
                        Q3 = result_df[col].quantile(0.75)
                        IQR = Q3 - Q1
                        lower_bound = Q1 - 1.5 * IQR
                        upper_bound = Q3 + 1.5 * IQR
                        result_df = result_df[
                            (result_df[col] >= lower_bound)
                            & (result_df[col] <= upper_bound)
                        ]

                elif outlier_method == "zscore":
                    # 使用Z-score方法检测异常值
                    from scipy import stats

                    for col in numeric_columns:
                        z_scores = np.abs(stats.zscore(result_df[col]))
                        result_df = result_df[z_scores < 3]

                after_outlier = len(result_df)
                self.log(f"删除异常值行: {before_outlier - after_outlier}行")

            # 重置索引
            result_df = result_df.reset_index(drop=True)

            cleaned_rows = len(result_df)
            self.log(f"数据清洗完成: {original_rows}行 -> {cleaned_rows}行")

            # 准备输出数据
            output_data = {
                "data": result_df,
                "columns": list(result_df.columns),
                "shape": list(result_df.shape),
                "dtypes": {col: str(dtype) for col, dtype in result_df.dtypes.items()},
                "cleaning_info": {
                    "original_rows": original_rows,
                    "cleaned_rows": cleaned_rows,
                    "removed_rows": original_rows - cleaned_rows,
                    "remove_duplicates": remove_duplicates,
                    "handle_missing": handle_missing,
                    "remove_outliers": remove_outliers,
                    "outlier_method": outlier_method if remove_outliers else None,
                    "process_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"数据清洗成功，从{original_rows}行清洗为{cleaned_rows}行",
                saved_output,
            )

        except Exception as e:
            error_msg = f"数据清洗失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_data_normalization(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据标准化
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            method = self.get_config_value("method", "zscore")
            columns_config = self.get_config_value("columns", "")

            # 解析处理列 - 处理字符串和列表两种情况
            if columns_config:
                if isinstance(columns_config, list):
                    columns = [str(col).strip() for col in columns_config]
                elif isinstance(columns_config, str):
                    columns = [col.strip() for col in columns_config.split(",")]
                else:
                    columns = [
                        str(col).strip() for col in str(columns_config).split(",")
                    ]
                columns = [col for col in columns if col and col in df.columns]
            else:
                # 默认处理所有数值列
                columns = df.select_dtypes(include=[np.number]).columns.tolist()

            if not columns:
                return False, "没有找到需要标准化的数值列", {}

            self.log(f"开始数据标准化，方法: {method}，处理列: {columns}")

            # 创建副本
            result_df = df.copy()

            # 根据方法创建标准化器
            if method == "zscore":
                scaler = StandardScaler()
            elif method == "minmax":
                scaler = MinMaxScaler(feature_range=(0, 1))
            else:
                return False, f"不支持的标准化方法: {method}", {}

            # 执行标准化
            result_df[columns] = scaler.fit_transform(result_df[columns])

            self.log(f"数据标准化完成，处理了{len(columns)}列")

            # 创建标准化器字典并保存到MinIO
            scaler_dict = {"scaler": scaler, "target_col": columns, "method": method}
            scaler_ref = self.data_manager.save_data(scaler_dict, f"scaler_{method}")

            # 准备输出数据
            output_data = {
                "data": result_df,
                "scaler": scaler_ref,  # 保存标准化器的MinIO引用
                "shape": list(result_df.shape),
                "dtypes": {col: str(dtype) for col, dtype in result_df.dtypes.items()},
                "normalization_info": {
                    "method": method,
                    "normalized_columns": columns,
                    "scaler_type": type(scaler).__name__,
                    "process_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"数据标准化成功，处理了{len(columns)}列", saved_output

        except Exception as e:
            error_msg = f"数据标准化失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_apply_scaler(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        try:
            # 检查是否有scaler数据
            scaler_data = input_data.get("scaler")
            data = input_data.get("data")

            # 获取操作类型，默认为标准化
            operation_type = self.get_config_value("operation_type", "transform")

            if data is None:
                return False, "缺少输入数据", {}
            if not isinstance(data, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            if scaler_data is None:
                return False, "缺少标准化器数据", {}

            if not isinstance(scaler_data, dict):
                return (
                    False,
                    f"标准化器数据格式错误，期望dict，得到{type(scaler_data)}",
                    {},
                )

            # 检查是否是MinIO引用（包含bucket和object_name）还是已加载的scaler_dict
            if "bucket" in scaler_data and "object_name" in scaler_data:
                # 这是MinIO引用，需要加载
                self.log(f"从MinIO引用加载标准化器: {scaler_data}")
                scaler_dict = self.data_manager.load_data(scaler_data)

                if not isinstance(scaler_dict, dict):
                    return (
                        False,
                        f"加载的标准化器数据格式错误，期望dict，得到{type(scaler_dict)}",
                        {},
                    )
            else:
                # 这已经是加载后的scaler_dict（通过prepare_inputs自动加载）
                self.log("使用已加载的标准化器数据")
                scaler_dict = scaler_data

            # 从scaler_dict中提取必要信息
            scaler = scaler_dict.get("scaler")
            target_col = scaler_dict.get("target_col")
            method = scaler_dict.get("method")

            if scaler is None:
                return False, "标准化器对象缺失", {}
            if target_col is None:
                return False, "目标列信息缺失", {}

            if not all(col in data.columns for col in target_col):
                return False, f"目标列 {target_col} 不存在于输入数据中", {}

            # 创建数据副本
            result_df = data.copy()

            # 根据操作类型执行相应的变换
            if operation_type == "transform":
                # 执行标准化
                result_df[target_col] = scaler.transform(result_df[target_col])
                operation_name = "标准化"
                self.log(f"数据标准化完成，处理了{len(target_col)}列")
            elif operation_type == "inverse_transform":
                # 执行反标准化
                if not hasattr(scaler, "inverse_transform"):
                    return (
                        False,
                        f"标准化器 {type(scaler).__name__} 不支持反标准化操作",
                        {},
                    )

                result_df[target_col] = scaler.inverse_transform(result_df[target_col])
                operation_name = "反标准化"
                self.log(f"数据反标准化完成，处理了{len(target_col)}列")
            else:
                return False, f"不支持的操作类型: {operation_type}", {}

            # 准备输出数据
            output_data = {
                "data": result_df,
                "shape": list(result_df.shape),
                "dtypes": {col: str(dtype) for col, dtype in result_df.dtypes.items()},
                "normalization_info": {
                    "method": method,
                    "target_col": target_col,
                    "all_columns": result_df.columns.tolist(),
                    "scaler_type": type(scaler).__name__,
                    "operation_type": operation_type,
                    "operation_name": operation_name,
                    "process_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            return (
                True,
                f"数据{operation_name}成功，处理了{len(target_col)}列",
                saved_output,
            )

        except Exception as e:
            error_msg = f"应用标准化器失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_train_test_split(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行训练测试集分割
        """
        try:
            # 获取输入数据（已分离的X和y）
            X = input_data.get("X")
            y = input_data.get("y")

            if X is None or y is None:
                return False, "缺少输入数据X或y", {}

            if not isinstance(X, pd.DataFrame) or not isinstance(y, pd.DataFrame):
                return False, "输入数据X和y必须是DataFrame", {}

            # 获取配置参数
            test_size = float(self.get_config_value("test_size", 0.2))
            random_state = self.get_config_value("random_state", 42)
            shuffle = self.get_config_value("shuffle", True)
            stratify = self.get_config_value("stratify", False)

            self.log(f"开始训练测试集分割，测试集比例: {test_size}")
            self.log(f"X形状: {X.shape}, y形状: {y.shape}")

            # 执行训练测试集分割
            X_train, X_test, y_train, y_test = train_test_split(
                X,
                y,
                test_size=test_size,
                random_state=int(random_state) if random_state else None,
                shuffle=shuffle,
                stratify=y if stratify else None,
            )
            # 重置索引
            X_train = X_train.reset_index(drop=True)
            X_test = X_test.reset_index(drop=True)
            y_train = y_train.reset_index(drop=True)
            y_test = y_test.reset_index(drop=True)

            self.log(
                f"训练测试集分割完成: "
                f"X_train({X_train.shape[0]}×{X_train.shape[1]}), "
                f"X_test({X_test.shape[0]}×{X_test.shape[1]}), "
                f"y_train({y_train.shape[0]}×{y_train.shape[1]}), "
                f"y_test({y_test.shape[0]}×{y_test.shape[1]})"
            )

            # 准备输出数据
            output_data = {
                "X_train": X_train,
                "X_test": X_test,
                "y_train": y_train,
                "y_test": y_test,
                "split_info": {
                    "test_size": test_size,
                    "random_state": random_state,
                    "shuffle": shuffle,
                    "stratify": stratify,
                    "X_train_shape": list(X_train.shape),
                    "X_test_shape": list(X_test.shape),
                    "y_train_shape": list(y_train.shape),
                    "y_test_shape": list(y_test.shape),
                    "process_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"训练测试集分割成功: "
                f"X_train({X_train.shape[0]}×{X_train.shape[1]}), "
                f"X_test({X_test.shape[0]}×{X_test.shape[1]}), "
                f"y_train({y_train.shape[0]}×{y_train.shape[1]}), "
                f"y_test({y_test.shape[0]}×{y_test.shape[1]})",
                saved_output,
            )

        except Exception as e:
            error_msg = f"训练测试集分割失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_xy_split(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行X-Y分离
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            target_columns_config = self.get_config_value("target_columns", "")
            feature_columns_config = self.get_config_value("feature_columns", "")
            drop_na = self.get_config_value("drop_na", False)

            # 解析目标列 - 处理字符串和列表两种情况
            if not target_columns_config:
                return False, "必须指定目标列(target_columns)", {}

            if isinstance(target_columns_config, list):
                target_columns = [str(col).strip() for col in target_columns_config]
            elif isinstance(target_columns_config, str):
                target_columns = [
                    col.strip() for col in target_columns_config.split(",")
                ]
            else:
                return (
                    False,
                    f"target_columns配置格式错误，应为字符串或列表，实际为: {type(target_columns_config)}",
                    {},
                )

            target_columns = [
                col for col in target_columns if col and col in df.columns
            ]

            if not target_columns:
                return False, "指定的目标列不存在", {}

            # 解析特征列 - 处理字符串和列表两种情况
            if feature_columns_config:
                if isinstance(feature_columns_config, list):
                    feature_columns = [
                        str(col).strip() for col in feature_columns_config
                    ]
                elif isinstance(feature_columns_config, str):
                    feature_columns = [
                        col.strip() for col in feature_columns_config.split(",")
                    ]
                else:
                    return (
                        False,
                        f"feature_columns配置格式错误，应为字符串或列表，实际为: {type(feature_columns_config)}",
                        {},
                    )

                feature_columns = [
                    col for col in feature_columns if col and col in df.columns
                ]
            else:
                # 使用除目标列外的所有列作为特征列
                feature_columns = [
                    col for col in df.columns if col not in target_columns
                ]

            if not feature_columns:
                return False, "没有找到有效的特征列", {}

            self.log(
                f"开始X-Y分离，特征列: {len(feature_columns)}个，目标列: {len(target_columns)}个"
            )

            # 创建副本
            work_df = df.copy()

            # 处理缺失值
            if drop_na:
                before_rows = len(work_df)
                work_df = work_df.dropna(subset=feature_columns + target_columns)
                after_rows = len(work_df)
                self.log(f"删除缺失值: {before_rows - after_rows}行")

            # 分离X和Y
            X = work_df[feature_columns].copy()
            y = work_df[target_columns].copy()

            self.log(
                f"X-Y分离完成: X({X.shape[0]}行×{X.shape[1]}列), Y({y.shape[0]}行×{y.shape[1]}列)"
            )

            # 准备输出数据
            output_data = {
                "X_data": X,
                "y_data": y,
                "X_columns": feature_columns,
                "y_columns": target_columns,
                "split_info": {
                    "feature_columns": feature_columns,
                    "target_columns": target_columns,
                    "drop_na": drop_na,
                    "x_shape": list(X.shape),
                    "y_shape": list(y.shape),
                    "process_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"X-Y分离成功: X({X.shape[0]}×{X.shape[1]}), Y({y.shape[0]}×{y.shape[1]})",
                saved_output,
            )

        except Exception as e:
            error_msg = f"X-Y分离失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_feature_engineering(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行特征工程
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            operations = self.get_config_value("operations", [])

            if not operations:
                return False, "没有指定特征工程操作", {}

            self.log(f"开始特征工程，操作数量: {len(operations)}")

            # 创建副本
            result_df = df.copy()

            # 执行特征工程操作
            for operation in operations:
                op_type = operation.get("type")

                if op_type == "polynomial":
                    # 多项式特征
                    from sklearn.preprocessing import PolynomialFeatures

                    columns = operation.get("columns", [])
                    degree = operation.get("degree", 2)

                    if columns:
                        poly = PolynomialFeatures(degree=degree, include_bias=False)
                        poly_features = poly.fit_transform(result_df[columns])
                        poly_feature_names = poly.get_feature_names_out(columns)

                        # 添加多项式特征
                        for i, name in enumerate(poly_feature_names):
                            if name not in result_df.columns:
                                result_df[name] = poly_features[:, i]

                elif op_type == "interaction":
                    # 交互特征
                    col1 = operation.get("column1")
                    col2 = operation.get("column2")

                    if col1 in result_df.columns and col2 in result_df.columns:
                        new_col_name = f"{col1}_{col2}_interaction"
                        result_df[new_col_name] = result_df[col1] * result_df[col2]

                elif op_type == "binning":
                    # 分箱
                    column = operation.get("column")
                    bins = operation.get("bins", 5)

                    if column in result_df.columns:
                        new_col_name = f"{column}_binned"
                        result_df[new_col_name] = pd.cut(
                            result_df[column], bins=bins, labels=False
                        )

            self.log(
                f"特征工程完成，新特征数: {len(result_df.columns) - len(df.columns)}"
            )

            # 准备输出数据
            output_data = {
                "data": result_df,
                "columns": list(result_df.columns),
                "shape": list(result_df.shape),
                "dtypes": {col: str(dtype) for col, dtype in result_df.dtypes.items()},
                "feature_engineering_info": {
                    "operations": operations,
                    "original_features": len(df.columns),
                    "new_features": len(result_df.columns),
                    "added_features": len(result_df.columns) - len(df.columns),
                    "process_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"特征工程成功，新增{len(result_df.columns) - len(df.columns)}个特征",
                saved_output,
            )

        except Exception as e:
            error_msg = f"特征工程失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_time_series_engineering(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行时间序列特征工程
        根据配置从指定时间列提取年/月/日/时/分/秒等离散特征。
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置与输入列
            feature_column = self.get_config_value("feature_column")
            columns_input = input_data.get("columns")
            if not feature_column:
                if isinstance(columns_input, list) and len(columns_input) > 0:
                    feature_column = str(columns_input[0])
                elif isinstance(columns_input, str) and columns_input.strip():
                    feature_column = columns_input.strip()

            if not feature_column:
                return False, "缺少时间列配置，请选择时间列", {}

            if feature_column not in df.columns:
                return False, f"时间列 {feature_column} 不存在于输入数据中", {}

            # 解析为datetime
            self.log(f"开始时间特征工程，时间列: {feature_column}")
            print(df[feature_column], "adasdasdasds")
            parsed_dt = pd.to_datetime(
                df[feature_column], errors="coerce", infer_datetime_format=True
            )
            invalid_count = int(parsed_dt.isna().sum())
            if invalid_count == len(parsed_dt):
                return False, f"时间列 {feature_column} 无法解析为日期时间", {}

            # 创建副本，统一时间列类型
            result_df = df.copy()
            result_df[feature_column] = parsed_dt

            # 特征方法列表
            feature_methods = (
                self.get_config_value("feature_methods", ["year", "month", "day"]) or []
            )
            is_delete_feature_column = bool(
                self.get_config_value("is_delete_feature_column", True)
            )

            created_columns: List[str] = []
            for method in feature_methods:
                new_col = f"{feature_column}_{method}"
                if method == "year":
                    result_df[new_col] = result_df[feature_column].dt.year
                elif method == "month":
                    result_df[new_col] = result_df[feature_column].dt.month
                elif method == "weekday":
                    # 星期几：1=周一，2=周二，...，7=周日
                    result_df[new_col] = result_df[feature_column].dt.weekday + 1
                elif method == "week":
                    # ISO 周数：每年最多 53 周，每周从周一开始（国际标准）
                    result_df[new_col] = result_df[feature_column].dt.isocalendar().week
                elif method == "day":
                    result_df[new_col] = result_df[feature_column].dt.day
                elif method == "hour":
                    result_df[new_col] = result_df[feature_column].dt.hour
                elif method == "minute":
                    result_df[new_col] = result_df[feature_column].dt.minute
                elif method == "second":
                    result_df[new_col] = result_df[feature_column].dt.second
                else:
                    # 忽略未知方法但记录日志
                    self.log(f"忽略未知时间特征方法: {method}")
                    continue
                created_columns.append(new_col)

            self.log(f"时间特征工程完成，新建列: {created_columns}")

            # 是否删除原始时间列
            if is_delete_feature_column and feature_column in result_df.columns:
                result_df = result_df.drop(columns=[feature_column])

            # 准备输出
            output_data = {
                "data": result_df,
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "dtypes": {col: str(dtype) for col, dtype in result_df.dtypes.items()},
                "time_series_engineering_info": {
                    "feature_column": feature_column,
                    "feature_methods": feature_methods,
                    "created_columns": created_columns,
                    "invalid_datetime_rows": invalid_count,
                    "deleted_original_column": is_delete_feature_column,
                    "process_time": datetime.now().isoformat(),
                },
            }

            saved_output = self.save_outputs(output_data)
            return (
                True,
                f"时间序列特征工程成功，生成{len(created_columns)}个特征",
                saved_output,
            )

        except Exception as e:
            error_msg = f"时间序列特征工程失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_data_sampling(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据采样
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            method = self.get_config_value("method", "random")
            sample_size = self.get_config_value("sample_size", 1000)
            sample_ratio = self.get_config_value("sample_ratio", 0.1)
            random_state = self.get_config_value("random_state", 42)

            self.log(f"开始数据采样，方法: {method}")

            # 确定采样数量
            if isinstance(sample_size, str) and sample_size.endswith("%"):
                ratio = float(sample_size[:-1]) / 100
                n_samples = int(len(df) * ratio)
            elif sample_size:
                n_samples = min(int(sample_size), len(df))
            else:
                n_samples = int(len(df) * sample_ratio)

            # 执行采样
            if method == "random":
                result_df = df.sample(
                    n=n_samples,
                    random_state=int(random_state) if random_state else None,
                )
            elif method == "systematic":
                step = len(df) // n_samples
                indices = list(range(0, len(df), step))[:n_samples]
                result_df = df.iloc[indices]
            elif method == "stratified":
                stratify_column = self.get_config_value("stratify_column", "")
                if stratify_column and stratify_column in df.columns:
                    result_df = df.groupby(stratify_column, group_keys=False).apply(
                        lambda x: x.sample(
                            int(len(x) * n_samples / len(df)),
                            random_state=int(random_state) if random_state else None,
                        )
                    )
                else:
                    return False, "分层采样需要指定stratify_column", {}
            else:
                return False, f"不支持的采样方法: {method}", {}

            # 重置索引
            result_df = result_df.reset_index(drop=True)

            self.log(f"数据采样完成: {len(df)}行 -> {len(result_df)}行")

            # 准备输出数据
            output_data = {
                "data": result_df,
                "columns": list(result_df.columns),
                "shape": list(result_df.shape),
                "dtypes": {col: str(dtype) for col, dtype in result_df.dtypes.items()},
                "sampling_info": {
                    "method": method,
                    "original_rows": len(df),
                    "sampled_rows": len(result_df),
                    "sampling_ratio": len(result_df) / len(df),
                    "random_state": random_state,
                    "process_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"数据采样成功: {len(df)}行 -> {len(result_df)}行",
                saved_output,
            )

        except Exception as e:
            error_msg = f"数据采样失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_data_cut(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据切分
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            cut_columns = self.get_config_value("cut_columns", [])
            start_index = self.get_config_value("start_index", 0)
            end_index = self.get_config_value("end_index", len(df))

            # 第一步：切列（如果指定了列）
            if cut_columns:
                # 确保cut_columns是列表
                if isinstance(cut_columns, str):
                    cut_columns = [cut_columns]

                # 验证所有列是否存在
                missing_columns = [col for col in cut_columns if col not in df.columns]
                if missing_columns:
                    return (
                        False,
                        f"以下列不存在于数据中: {', '.join(missing_columns)}",
                        {},
                    )

                self.log(f"第一步：切列，保留列: {cut_columns}")
                result_df = df[cut_columns].copy()
                self.log(
                    f"列切分完成，从 {len(df.columns)} 列减少到 {len(result_df.columns)} 列"
                )
            else:
                # 如果没有指定列，保留所有列
                result_df = df.copy()
                cut_columns = list(df.columns)

            # 第二步：切行
            original_rows = len(result_df)

            # 验证行索引范围
            if start_index < 0:
                return False, "起始行索引不能小于0", {}

            if end_index > len(result_df):
                end_index = len(result_df)
                self.log(f"结束行索引超出数据范围，自动调整为 {end_index}")

            if start_index >= end_index:
                return False, "起始行索引必须小于结束行索引", {}

            self.log(f"第二步：切行，行范围: {start_index} - {end_index}")
            result_df = result_df.iloc[start_index:end_index].copy()
            self.log(f"行切分完成，从 {original_rows} 行减少到 {len(result_df)} 行")

            # 对指定列和行进行切分
            try:
                # 准备输出数据
                output_data = {
                    "data": result_df,
                    "columns": list(result_df.columns),
                    "shape": list(result_df.shape),
                    "dtypes": {
                        col: str(dtype) for col, dtype in result_df.dtypes.items()
                    },
                    "cut_info": {
                        "selected_columns": cut_columns,
                        "start_index": start_index,
                        "end_index": end_index,
                        "original_shape": list(df.shape),
                        "result_shape": list(result_df.shape),
                        "process_time": datetime.now().isoformat(),
                    },
                }

                # 保存输出数据
                saved_output = self.save_outputs(output_data)

                return (
                    True,
                    f"数据切分成功，保留 {len(cut_columns)} 列，{len(result_df)} 行（第 {start_index} 到第 {end_index-1} 行）",
                    saved_output,
                )

            except Exception as slice_error:
                return False, f"切分操作失败: {str(slice_error)}", {}

        except Exception as e:
            error_msg = f"数据切分失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_add_derive_columns(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行添加派生列
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            columns_config = self.get_config_value("columns_config", [])

            if not columns_config:
                return False, "请配置派生列", {}

            if not isinstance(columns_config, list):
                return False, "列配置必须是列表格式", {}

            self.log(f"开始添加派生列，配置数量: {len(columns_config)}")

            # 创建副本
            result_df = df.copy()
            added_columns = []

            # 处理每个派生列配置
            for i, column_config in enumerate(columns_config):
                try:
                    if not isinstance(column_config, dict):
                        self.log(f"跳过无效的列配置 {i}: 不是字典格式")
                        continue

                    column_name = column_config.get("name", "")
                    column_func = column_config.get("func", "")

                    if not column_name:
                        self.log(f"跳过配置 {i}: 缺少列名")
                        continue

                    if not column_func:
                        self.log(f"跳过配置 {i}: 缺少函数表达式")
                        continue

                    # 检查列名是否已存在
                    if column_name in result_df.columns:
                        return False, f"列名 '{column_name}' 已存在", {}

                    self.log(f"处理派生列: {column_name} = {column_func}")

                    # 准备执行环境，包含pandas和numpy以及数据框
                    exec_globals = {
                        "pd": pd,
                        "np": np,
                        "df": result_df,
                        "__builtins__": {
                            "abs": abs,
                            "max": max,
                            "min": min,
                            "sum": sum,
                            "len": len,
                            "round": round,
                            "int": int,
                            "float": float,
                            "str": str,
                        },
                    }

                    # 执行函数表达式
                    try:
                        # 使用eval执行表达式，限制可用的函数和变量
                        result_df[column_name] = eval(column_func, exec_globals)
                        added_columns.append(column_name)
                        self.log(f"成功添加派生列: {column_name}")
                    except Exception as eval_error:
                        return (
                            False,
                            f"执行表达式失败 '{column_func}': {str(eval_error)}",
                            {},
                        )

                except Exception as config_error:
                    return False, f"处理列配置 {i} 失败: {str(config_error)}", {}

            if not added_columns:
                return False, "没有成功添加任何派生列", {}

            self.log(f"派生列添加完成，新增列: {added_columns}")

            # 准备输出数据
            output_data = {
                "data": result_df,
                "columns": list(result_df.columns),
                "shape": list(result_df.shape),
                "dtypes": {col: str(dtype) for col, dtype in result_df.dtypes.items()},
                "derive_info": {
                    "added_columns": added_columns,
                    "columns_config": columns_config,
                    "original_columns": len(df.columns),
                    "result_columns": len(result_df.columns),
                    "process_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"成功添加 {len(added_columns)} 个派生列: {', '.join(added_columns)}",
                saved_output,
            )

        except Exception as e:
            error_msg = f"添加派生列失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
