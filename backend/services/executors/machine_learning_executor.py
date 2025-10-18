#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
机器学习节点执行器

处理各种机器学习节点，包括模型训练、模型评估、超参数调优等。
"""

import pandas as pd
import numpy as np
import joblib
import pickle
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.naive_bayes import GaussianNB
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.cross_decomposition import PLSRegression
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, cross_val_score
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    mean_squared_error,
    mean_absolute_error,
    r2_score,
    classification_report,
    confusion_matrix,
)
import logging
from typing import Dict, Any, Tuple, List
from datetime import datetime
import warnings

# XGBoost and LightGBM imports
try:
    import xgboost as xgb

    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

try:
    import lightgbm as lgb

    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False

warnings.filterwarnings("ignore")

from .base_executor import BaseNodeExecutor
from .data_manager import DataManager

logger = logging.getLogger(__name__)


class MachineLearningExecutor(BaseNodeExecutor):
    """
    机器学习节点执行器

    支持的节点类型：
    - model_training: 模型训练
    - model_prediction: 模型预测
    - model_evaluation: 模型评估
    - hyperparameter_tuning: 超参数调优
    - clustering: 聚类分析
    - cross_validation: 交叉验证
    """

    def _save_model_to_minio(self, model, model_name: str = "model"):
        """将模型保存到MinIO存储"""
        try:
            # 使用DataManager保存模型到MinIO
            minio_ref = self.data_manager.save_data(model, model_name)
            self.log(f"模型已保存到MinIO: {minio_ref['object_name']}")
            return minio_ref
        except Exception as e:
            self.log(f"模型保存到MinIO失败: {str(e)}", level="error")
            return {
                "error": str(e),
                "model_type": type(model).__name__,
                "save_method": "minio_failed",
            }

    def _validate_and_clean_data(self, X, y=None):
        """
        验证和清理输入数据

        Args:
            X: 特征数据
            y: 目标变量（可选）

        Returns:
            (cleaned_X, cleaned_y, error_message)
        """
        try:
            # 转换为numpy数组
            if not isinstance(X, np.ndarray):
                X = np.array(X)

            if y is not None and not isinstance(y, np.ndarray):
                y = np.array(y)

            # 检查数据类型和清理
            if X.dtype == "object":
                self.log("检测到对象类型数据，正在进行数据清理", level="info")
                # 尝试转换为数值类型
                X_cleaned = []
                for row in X:
                    row_cleaned = []
                    for val in row:
                        if isinstance(val, str):
                            # 处理特殊字符串值
                            if (
                                val.strip() == ""
                                or "No Good Data" in str(val)
                                or "[-11059]" in str(val)
                                or val.startswith("[-")
                            ):
                                row_cleaned.append(0.0)  # 用0替换无效数据
                            else:
                                try:
                                    row_cleaned.append(float(val))
                                except (ValueError, TypeError):
                                    row_cleaned.append(0.0)
                        else:
                            try:
                                row_cleaned.append(float(val))
                            except (ValueError, TypeError):
                                row_cleaned.append(0.0)
                    X_cleaned.append(row_cleaned)
                X = np.array(X_cleaned, dtype=np.float64)  # 明确指定为float64
            else:
                # 确保数据类型为float64
                X = X.astype(np.float64)

            # 处理目标变量
            if y is not None and y.dtype == "object":
                self.log("检测到目标变量为对象类型，正在进行数据清理", level="info")
                y_cleaned = []
                for val in y:
                    if isinstance(val, str):
                        if val.strip() == "":
                            y_cleaned.append(0.0)
                        else:
                            try:
                                y_cleaned.append(float(val))
                            except (ValueError, TypeError):
                                y_cleaned.append(0.0)
                    else:
                        try:
                            y_cleaned.append(float(val))
                        except (ValueError, TypeError):
                            y_cleaned.append(0.0)
                y = np.array(y_cleaned, dtype=np.float64)  # 明确指定为float64
            elif y is not None:
                # 确保数据类型为float64
                y = y.astype(np.float64)

            # 检查是否有无效值
            if np.isnan(X).any():
                self.log("检测到缺失值，将使用均值填充", level="warning")
                # 使用均值填充缺失值
                from sklearn.impute import SimpleImputer

                imputer = SimpleImputer(strategy="mean")
                X = imputer.fit_transform(X)

            if y is not None and np.isnan(y).any():
                self.log("目标变量中检测到缺失值，将移除对应样本", level="warning")
                # 移除目标变量为缺失值的样本
                valid_indices = ~np.isnan(y)
                X = X[valid_indices]
                y = y[valid_indices]

            # 检查数据维度
            if X.ndim != 2:
                return None, None, f"输入数据X必须是2维数组，当前维度: {X.ndim}"

            # if y is not None and y.ndim != 1:
            #     return None, None, f"目标变量y必须是1维数组，当前维度: {y.ndim}"

            if y is not None and len(X) != len(y):
                return None, None, f"X和y的样本数量不匹配: X={len(X)}, y={len(y)}"

            if X.shape[0] == 0:
                return None, None, "清理后没有有效数据"

            if y is not None and len(y) == 0:
                return None, None, "清理后没有有效目标变量"

            self.log(
                f"数据验证完成: X shape={X.shape}, y shape={y.shape if y is not None else None}",
                level="info",
            )

            return X, y, None

        except Exception as e:
            return None, None, f"数据验证和清理失败: {str(e)}"

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行机器学习节点

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            self.log(f"开始执行机器学习节点: {self.node_label} ({self.node_type})")

            # 准备输入数据（从MinIO加载大型对象）
            prepared_input = self.prepare_inputs(input_data)

            # 验证输入
            is_valid, errors = self.validate_inputs(prepared_input)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}

            # 根据节点类型执行相应的处理逻辑
            if self.node_type == "random_forest":
                return self._execute_random_forest(prepared_input)
            elif self.node_type == "decision_tree":
                return self._execute_decision_tree(prepared_input)
            elif self.node_type == "pca":
                return self._execute_pca(prepared_input)
            elif self.node_type == "pls":
                return self._execute_pls(prepared_input)
            elif self.node_type == "ridge_regression":
                return self._execute_ridge_regression(prepared_input)
            elif self.node_type == "sarima":
                return self._execute_sarima(prepared_input)
            elif self.node_type == "xgboost":
                return self._execute_xgboost(prepared_input)
            elif self.node_type == "lightgbm":
                return self._execute_lightgbm(prepared_input)
            elif self.node_type == "svm":
                return self._execute_svm(prepared_input)
            else:
                return False, f"不支持的机器学习类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"机器学习执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_random_forest(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行随机森林模型"""
        try:
            # 获取配置
            task_type = self.get_config_value("task_type")
            n_estimators = self.get_config_value("n_estimators", 100)
            max_depth = self.get_config_value("max_depth", None)
            random_state = self.get_config_value("random_state", 42)

            # 获取数据
            X = input_data.get("X")
            y = input_data.get("y")
            if X is None:
                return False, "缺少训练数据X", {}

            # 验证和清理数据
            X, y, error_msg = self._validate_and_clean_data(X, y)
            if error_msg:
                return False, error_msg, {}
            # 创建模型
            if task_type == "classification":
                model = RandomForestClassifier(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    random_state=random_state,
                )
            else:
                model = RandomForestRegressor(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    random_state=random_state,
                )

            # 训练模型
            if y is not None:
                model.fit(X, y)
                self.log(f"随机森林模型训练完成")

                # 特征重要性
                feature_importance = model.feature_importances_

                output_data = {
                    "model": self._save_model_to_minio(model, "random_forest_model"),
                    "feature_importance": feature_importance.tolist(),
                    "model_info": {
                        "model_type": "RandomForest",
                        "task_type": task_type,
                        "n_estimators": n_estimators,
                        "max_depth": max_depth,
                        "n_features": X.shape[1],
                        "n_samples": len(X),
                    },
                }

                # 保存输出数据
                saved_output = self.save_outputs(output_data)
                return True, "随机森林模型训练完成", saved_output
            else:
                return False, "缺少目标变量y", {}

        except Exception as e:
            self.log(f"随机森林执行失败: {str(e)}", level="error")
            return False, f"随机森林执行失败: {str(e)}", {}

    def _execute_decision_tree(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行决策树模型"""
        try:
            # 获取配置
            task_type = self.get_config_value("task_type")
            max_depth = self.get_config_value("max_depth", None)
            min_samples_split = self.get_config_value("min_samples_split", 2)
            random_state = self.get_config_value("random_state", 42)

            # 获取数据
            X = input_data.get("X")
            y = input_data.get("y")

            if X is None:
                return False, "缺少训练数据X", {}

            # 验证和清理数据
            X, y, error_msg = self._validate_and_clean_data(X, y)
            if error_msg:
                return False, error_msg, {}

            # 创建模型
            if task_type == "classification":
                model = DecisionTreeClassifier(
                    max_depth=max_depth,
                    min_samples_split=min_samples_split,
                    random_state=random_state,
                )
            else:
                model = DecisionTreeRegressor(
                    max_depth=max_depth,
                    min_samples_split=min_samples_split,
                    random_state=random_state,
                )

            # 训练模型
            if y is not None:
                model.fit(X, y)
                self.log(f"决策树模型训练完成")

                # 特征重要性
                feature_importance = model.feature_importances_

                output_data = {
                    "model": self._save_model_to_minio(model, "decision_tree_model"),
                    "feature_importance": feature_importance.tolist(),
                    "model_info": {
                        "model_type": "DecisionTree",
                        "task_type": task_type,
                        "max_depth": max_depth,
                        "min_samples_split": min_samples_split,
                        "n_features": X.shape[1],
                        "n_samples": len(X),
                    },
                }

                # 保存输出数据
                saved_output = self.save_outputs(output_data)
                return True, "决策树模型训练完成", saved_output
            else:
                return False, "缺少目标变量y", {}

        except Exception as e:
            self.log(f"决策树执行失败: {str(e)}", level="error")
            return False, f"决策树执行失败: {str(e)}", {}

    def _execute_pca(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行主成分分析"""
        try:
            # 获取配置
            n_components = self.get_config_value("n_components", None)

            # 获取数据
            X = input_data.get("X")

            if X is None:
                return False, "缺少输入数据X", {}

            # 验证和清理数据
            X, _, error_msg = self._validate_and_clean_data(X)
            if error_msg:
                return False, error_msg, {}
            # 创建PCA模型
            pca = PCA(n_components=n_components)

            # 拟合并转换数据
            X_transformed_array = pca.fit_transform(X)

            # 创建列名
            columns = [f"PC{i+1}" for i in range(X_transformed_array.shape[1])]

            # 转换为DataFrame
            X_transformed = pd.DataFrame(X_transformed_array, columns=columns)

            self.log(f"PCA降维完成，从{X.shape[1]}维降到{X_transformed.shape[1]}维")

            output_data = {
                "data": X_transformed,
                "columns": columns,
                "model": self._save_model_to_minio(pca, "pca_model"),
                "explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
                "cumulative_variance_ratio": np.cumsum(
                    pca.explained_variance_ratio_
                ).tolist(),
                "pca_info": {
                    "original_features": X.shape[1],
                    "n_components": X_transformed.shape[1],
                    "total_variance_explained": float(
                        np.sum(pca.explained_variance_ratio_)
                    ),
                    "n_samples": len(X),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            return True, "PCA降维完成", saved_output

        except Exception as e:
            self.log(f"PCA执行失败: {str(e)}", level="error")
            return False, f"PCA执行失败: {str(e)}", {}

    def _execute_pls(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行偏最小二乘回归"""
        try:
            # 获取配置
            n_components = self.get_config_value("n_components", 2)

            # 获取数据
            X = input_data.get("X")
            y = input_data.get("y")

            if X is None:
                return False, "缺少输入数据X", {}
            if y is None:
                return False, "缺少目标变量y", {}

            # 验证和清理数据
            X, y, error_msg = self._validate_and_clean_data(X, y)
            if error_msg:
                return False, error_msg, {}

            # 创建PLS模型
            pls = PLSRegression(n_components=n_components)
            # 拟合模型
            pls.fit(X, y)
            self.log(f"PLS回归完成，提取{n_components}个成分")
            output_data = {
                "model": self._save_model_to_minio(pls, "pls_model"),
                "pls_info": {
                    "n_components": n_components,
                    "original_features": X.shape[1],
                    "n_samples": len(X),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            return True, "PLS回归完成", saved_output

        except Exception as e:
            self.log(f"PLS执行失败: {str(e)}", level="error")
            return False, f"PLS执行失败: {str(e)}", {}

    def _execute_ridge_regression(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行岭回归模型"""
        try:
            alpha = self.get_config_value("alpha", 1.0)
            fit_intercept = self.get_config_value("fit_intercept", True)

            X = input_data.get("X")
            y = input_data.get("y")

            if X is None:
                return False, "缺少输入数据X", {}
            if y is None:
                return False, "缺少目标变量y", {}

            X, y, error_msg = self._validate_and_clean_data(X, y)
            if error_msg:
                return False, error_msg, {}

            model = Ridge(alpha=alpha, fit_intercept=fit_intercept)
            model.fit(X, y)
            self.log("岭回归模型训练完成")

            output_data = {
                "model": self._save_model_to_minio(model, "ridge_regression_model"),
                "coefficients": np.atleast_2d(model.coef_).tolist(),
                "intercept": (
                    model.intercept_.tolist()
                    if isinstance(model.intercept_, np.ndarray)
                    else float(model.intercept_)
                ),
                "model_info": {
                    "model_type": "RidgeRegression",
                    "alpha": alpha,
                    "fit_intercept": fit_intercept,
                    "n_features": X.shape[1],
                    "n_samples": len(X),
                },
            }

            saved_output = self.save_outputs(output_data)
            return True, "岭回归模型训练完成", saved_output

        except Exception as e:
            self.log(f"岭回归执行失败: {str(e)}", level="error")
            return False, f"岭回归执行失败: {str(e)}", {}

    def _execute_svm(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行SVM模型（分类/回归）"""
        try:
            # 获取配置
            task_type = self.get_config_value("task_type", "regression")
            kernel = self.get_config_value("kernel", "rbf")
            C = self.get_config_value("C", 1.0)
            gamma = self.get_config_value("gamma", "scale")
            degree = self.get_config_value("degree", 3)
            epsilon = self.get_config_value("epsilon", 0.1)
            probability = self.get_config_value("probability", False)

            # 获取数据
            X = input_data.get("X")
            y = input_data.get("y")
            if X is None:
                return False, "缺少输入数据X", {}
            if y is None:
                return False, "缺少目标变量y", {}

            X, y, error_msg = self._validate_and_clean_data(X, y)
            if error_msg:
                return False, error_msg, {}

            # 分类或回归
            if task_type == "classification":
                # 如果y是二维，取第一列
                if y.ndim > 1:
                    self.log("y为多列，分类任务将使用第一列", level="warning")
                    y_used = y[:, 0]
                else:
                    y_used = y
                model = SVC(kernel=kernel, C=C, gamma=gamma, degree=degree, probability=probability)
                model.fit(X, y_used)
                model_info = {
                    "model_type": "SVC",
                    "task_type": task_type,
                    "kernel": kernel,
                    "C": C,
                    "gamma": gamma,
                    "degree": degree,
                    "probability": probability,
                    "n_features": X.shape[1],
                    "n_samples": len(X),
                }
                extra = {"n_support": model.n_support_.tolist()} if hasattr(model, "n_support_") else {}
            else:
                # 回归支持多输出
                try:
                    base = SVR(kernel=kernel, C=C, gamma=gamma, degree=degree, epsilon=epsilon)
                    if y.ndim > 1:
                        model = MultiOutputRegressor(base)
                    else:
                        model = base
                    model.fit(X, y)
                except Exception as e:
                    return False, f"SVR训练失败: {str(e)}", {}
                model_info = {
                    "model_type": "SVR",
                    "task_type": task_type,
                    "kernel": kernel,
                    "C": C,
                    "gamma": gamma,
                    "degree": degree,
                    "epsilon": epsilon,
                    "n_features": X.shape[1],
                    "n_samples": len(X),
                }
                extra = {}

            self.log("SVM模型训练完成")

            output_data = {
                "model": self._save_model_to_minio(model, "svm_model"),
                "model_info": model_info,
            }
            output_data.update(extra)

            saved_output = self.save_outputs(output_data)
            return True, "SVM模型训练完成", saved_output

        except Exception as e:
            self.log(f"SVM执行失败: {str(e)}", level="error")
            return False, f"SVM执行失败: {str(e)}", {}

    def _execute_sarima(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行SARIMA时间序列分析"""
        try:
            # 获取配置
            order = self.get_config_value("order", (1, 1, 1))
            seasonal_order = self.get_config_value("seasonal_order", (1, 1, 1, 12))

            # 获取数据
            data = input_data.get("data")

            if data is None:
                return False, "缺少时间序列数据", {}

            # 这里需要安装statsmodels库来实现SARIMA
            # 由于可能没有安装，我们先返回一个基本的实现
            try:
                from statsmodels.tsa.statespace.sarimax import SARIMAX

                # 创建SARIMA模型
                model = SARIMAX(data, order=order, seasonal_order=seasonal_order)
                fitted_model = model.fit(disp=False)

                # 预测
                forecast_steps = config.get("forecast_steps", 10)
                forecast = fitted_model.forecast(steps=forecast_steps)

                self.log(f"SARIMA模型拟合完成，预测{forecast_steps}步")

                output_data = {
                    "model": self._save_model_to_minio(fitted_model, "sarima_model"),
                    "forecast": forecast.tolist(),
                    "aic": float(fitted_model.aic),
                    "bic": float(fitted_model.bic),
                    "sarima_info": {
                        "order": order,
                        "seasonal_order": seasonal_order,
                        "forecast_steps": forecast_steps,
                        "n_observations": len(data),
                    },
                }

                # 保存输出数据
                saved_output = self.save_outputs(output_data)
                return True, "SARIMA模型拟合完成", saved_output

            except ImportError:
                return False, "SARIMA需要安装statsmodels库", {}

        except Exception as e:
            self.log(f"SARIMA执行失败: {str(e)}", level="error")
            return False, f"SARIMA执行失败: {str(e)}", {}

    def _execute_xgboost(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行XGBoost模型"""
        try:
            if not XGBOOST_AVAILABLE:
                return False, "XGBoost库未安装，请安装xgboost", {}

            # 获取配置
            task_type = self.get_config_value("task_type", "regression")
            n_estimators = self.get_config_value("n_estimators", 100)
            max_depth = self.get_config_value("max_depth", 6)
            learning_rate = self.get_config_value("learning_rate", 0.3)
            subsample = self.get_config_value("subsample", 1.0)
            random_state = self.get_config_value("random_state", 42)

            # 获取数据
            X = input_data.get("X")
            y = input_data.get("y")

            if X is None:
                return False, "缺少训练数据X", {}

            # 验证和清理数据
            X, y, error_msg = self._validate_and_clean_data(X, y)
            if error_msg:
                return False, error_msg, {}

            # 创建模型
            if task_type == "classification":
                model = xgb.XGBClassifier(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    learning_rate=learning_rate,
                    subsample=subsample,
                    random_state=random_state,
                    eval_metric="logloss",
                )
            else:
                model = xgb.XGBRegressor(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    learning_rate=learning_rate,
                    subsample=subsample,
                    random_state=random_state,
                    eval_metric="rmse",
                )

            # 训练模型
            if y is not None:
                model.fit(X, y)
                self.log(f"XGBoost模型训练完成")

                # 特征重要性
                feature_importance = model.feature_importances_

                output_data = {
                    "model": self._save_model_to_minio(model, "xgboost_model"),
                    "feature_importance": feature_importance.tolist(),
                    "model_info": {
                        "model_type": "XGBoost",
                        "task_type": task_type,
                        "n_estimators": n_estimators,
                        "max_depth": max_depth,
                        "learning_rate": learning_rate,
                        "subsample": subsample,
                        "n_features": X.shape[1],
                        "n_samples": len(X),
                    },
                }

                # 保存输出数据
                saved_output = self.save_outputs(output_data)
                return True, "XGBoost模型训练完成", saved_output
            else:
                return False, "缺少目标变量y", {}

        except Exception as e:
            self.log(f"XGBoost执行失败: {str(e)}", level="error")
            return False, f"XGBoost执行失败: {str(e)}", {}

    def _execute_lightgbm(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行LightGBM模型"""
        try:
            if not LIGHTGBM_AVAILABLE:
                return False, "LightGBM库未安装，请安装lightgbm", {}

            # 获取配置
            task_type = self.get_config_value("task_type", "regression")
            n_estimators = self.get_config_value("n_estimators", 100)
            max_depth = self.get_config_value("max_depth", -1)
            learning_rate = self.get_config_value("learning_rate", 0.1)
            num_leaves = self.get_config_value("num_leaves", 31)
            subsample = self.get_config_value("subsample", 1.0)
            random_state = self.get_config_value("random_state", 42)

            # 获取数据
            X = input_data.get("X")
            y = input_data.get("y")

            if X is None:
                return False, "缺少训练数据X", {}

            # 验证和清理数据
            X, y, error_msg = self._validate_and_clean_data(X, y)
            if error_msg:
                return False, error_msg, {}
            # 创建模型
            if task_type == "classification":
                model = lgb.LGBMClassifier(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    learning_rate=learning_rate,
                    num_leaves=num_leaves,
                    subsample=subsample,
                    random_state=random_state,
                    verbose=-1,
                )
            else:
                model = lgb.LGBMRegressor(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    learning_rate=learning_rate,
                    num_leaves=num_leaves,
                    subsample=subsample,
                    random_state=random_state,
                    verbose=-1,
                )

            # 训练模型
            if y is not None:
                model.fit(X, y)
                self.log(f"LightGBM模型训练完成")

                # 特征重要性
                feature_importance = model.feature_importances_

                output_data = {
                    "model": self._save_model_to_minio(model, "lightgbm_model"),
                    "feature_importance": feature_importance.tolist(),
                    "model_info": {
                        "model_type": "LightGBM",
                        "task_type": task_type,
                        "n_estimators": n_estimators,
                        "max_depth": max_depth,
                        "learning_rate": learning_rate,
                        "num_leaves": num_leaves,
                        "subsample": subsample,
                        "n_features": X.shape[1],
                        "n_samples": len(X),
                    },
                }

                # 保存输出数据
                saved_output = self.save_outputs(output_data)
                return True, "LightGBM模型训练完成", saved_output
            else:
                return False, "缺少目标变量y", {}

        except Exception as e:
            self.log(f"LightGBM执行失败: {str(e)}", level="error")
            return False, f"LightGBM执行失败: {str(e)}", {}
