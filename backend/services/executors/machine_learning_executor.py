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
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.naive_bayes import GaussianNB
from sklearn.cluster import KMeans, DBSCAN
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

warnings.filterwarnings("ignore")

from .base_executor import BaseNodeExecutor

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
            if self.node_type == "model_training":
                return self._execute_model_training(prepared_input)
            elif self.node_type == "model_prediction":
                return self._execute_model_prediction(prepared_input)
            elif self.node_type == "model_evaluation":
                return self._execute_model_evaluation(prepared_input)
            elif self.node_type == "hyperparameter_tuning":
                return self._execute_hyperparameter_tuning(prepared_input)
            elif self.node_type == "clustering":
                return self._execute_clustering(prepared_input)
            elif self.node_type == "cross_validation":
                return self._execute_cross_validation(prepared_input)
            else:
                return False, f"不支持的机器学习类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"机器学习执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _get_model_by_name(
        self, model_name: str, task_type: str = "classification", **kwargs
    ):
        """
        根据模型名称获取模型实例
        """
        models = {
            "classification": {
                "random_forest": RandomForestClassifier,
                "logistic_regression": LogisticRegression,
                "svm": SVC,
                "decision_tree": DecisionTreeClassifier,
                "knn": KNeighborsClassifier,
                "naive_bayes": GaussianNB,
            },
            "regression": {
                "random_forest": RandomForestRegressor,
                "linear_regression": LinearRegression,
                "svm": SVR,
                "decision_tree": DecisionTreeRegressor,
                "knn": KNeighborsRegressor,
            },
            "clustering": {"kmeans": KMeans, "dbscan": DBSCAN},
        }

        if task_type not in models:
            raise ValueError(f"不支持的任务类型: {task_type}")

        if model_name not in models[task_type]:
            raise ValueError(f"不支持的模型: {model_name} for {task_type}")

        model_class = models[task_type][model_name]

        # 设置默认参数
        default_params = {}
        if model_name == "random_forest":
            default_params = {"n_estimators": 100, "random_state": 42}
        elif model_name == "logistic_regression":
            default_params = {"random_state": 42, "max_iter": 1000}
        elif model_name == "svm":
            default_params = {"random_state": 42}
        elif model_name == "decision_tree":
            default_params = {"random_state": 42}
        elif model_name == "knn":
            default_params = {"n_neighbors": 5}
        elif model_name == "kmeans":
            default_params = {"n_clusters": 3, "random_state": 42}

        # 合并用户参数
        params = {**default_params, **kwargs}

        return model_class(**params)

    def _execute_model_training(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行模型训练
        """
        try:
            # 获取输入数据
            X = input_data.get("x_data")
            y = input_data.get("y_data")

            if X is None or y is None:
                return False, "缺少训练数据(x_data, y_data)", {}

            if not isinstance(X, pd.DataFrame) or not isinstance(
                y, (pd.DataFrame, pd.Series)
            ):
                return False, "输入数据格式错误", {}

            # 获取配置参数
            model_name = self.get_config_value("model_name", "random_forest")
            task_type = self.get_config_value("task_type", "classification")
            model_params_str = self.get_config_value("model_params", "{}")

            # 解析模型参数
            try:
                import json

                model_params = json.loads(model_params_str) if model_params_str else {}
            except:
                model_params = {}

            self.log(f"开始模型训练: {model_name} ({task_type})")

            # 处理目标变量
            if isinstance(y, pd.DataFrame):
                if y.shape[1] == 1:
                    y = y.iloc[:, 0]
                else:
                    return False, "多目标变量暂不支持", {}

            # 创建模型
            model = self._get_model_by_name(model_name, task_type, **model_params)

            # 训练模型
            self.log(f"开始训练，数据形状: X{X.shape}, y{y.shape}")
            model.fit(X, y)

            # 计算训练分数
            train_score = model.score(X, y)

            self.log(f"模型训练完成，训练分数: {train_score:.4f}")

            # 准备输出数据
            output_data = {
                "model": model,
                "model_info": {
                    "model_name": model_name,
                    "task_type": task_type,
                    "model_params": model_params,
                    "train_score": float(train_score),
                    "feature_names": list(X.columns),
                    "n_features": X.shape[1],
                    "n_samples": X.shape[0],
                    "target_name": y.name if hasattr(y, "name") else "target",
                    "model_type": type(model).__name__,
                    "train_time": datetime.now().isoformat(),
                },
            }

            # 添加特征重要性（如果模型支持）
            if hasattr(model, "feature_importances_"):
                feature_importance = dict(zip(X.columns, model.feature_importances_))
                output_data["feature_importance"] = feature_importance
                output_data["model_info"]["has_feature_importance"] = True
            else:
                output_data["model_info"]["has_feature_importance"] = False

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"模型训练成功: {model_name}, 训练分数: {train_score:.4f}",
                saved_output,
            )

        except Exception as e:
            error_msg = f"模型训练失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_model_prediction(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行模型预测
        """
        try:
            # 获取输入数据
            model = input_data.get("model")
            X = input_data.get("x_data")

            if model is None:
                return False, "缺少训练好的模型", {}

            if X is None:
                return False, "缺少预测数据(x_data)", {}

            if not isinstance(X, pd.DataFrame):
                return False, "预测数据必须是DataFrame", {}

            # 获取配置参数
            predict_proba = self.get_config_value("predict_proba", False)

            self.log(f"开始模型预测，数据形状: {X.shape}")

            # 执行预测
            predictions = model.predict(X)

            # 准备输出数据
            output_data = {
                "predictions": predictions,
                "prediction_info": {
                    "n_samples": X.shape[0],
                    "n_features": X.shape[1],
                    "model_type": type(model).__name__,
                    "prediction_time": datetime.now().isoformat(),
                },
            }

            # 如果是分类模型且需要概率预测
            if predict_proba and hasattr(model, "predict_proba"):
                try:
                    probabilities = model.predict_proba(X)
                    output_data["probabilities"] = probabilities
                    output_data["prediction_info"]["has_probabilities"] = True

                    # 获取类别标签
                    if hasattr(model, "classes_"):
                        output_data["class_labels"] = model.classes_.tolist()
                except:
                    output_data["prediction_info"]["has_probabilities"] = False
            else:
                output_data["prediction_info"]["has_probabilities"] = False

            # 创建预测结果DataFrame
            result_df = X.copy()
            result_df["prediction"] = predictions

            if "probabilities" in output_data:
                prob_df = pd.DataFrame(
                    output_data["probabilities"],
                    columns=[
                        f"prob_class_{i}"
                        for i in range(output_data["probabilities"].shape[1])
                    ],
                )
                result_df = pd.concat([result_df, prob_df], axis=1)

            output_data["result_data"] = result_df

            self.log(f"模型预测完成，预测样本数: {len(predictions)}")

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"模型预测成功，预测样本数: {len(predictions)}", saved_output

        except Exception as e:
            error_msg = f"模型预测失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_model_evaluation(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行模型评估
        """
        try:
            # 获取输入数据
            model = input_data.get("model")
            X = input_data.get("x_data")
            y_true = input_data.get("y_data")
            y_pred = input_data.get("predictions")

            if model is None and y_pred is None:
                return False, "缺少模型或预测结果", {}

            if X is None or y_true is None:
                return False, "缺少评估数据(x_data, y_data)", {}

            # 获取配置参数
            task_type = self.get_config_value("task_type", "classification")

            self.log(f"开始模型评估: {task_type}")

            # 如果没有预测结果，使用模型进行预测
            if y_pred is None:
                y_pred = model.predict(X)

            # 处理目标变量
            if isinstance(y_true, pd.DataFrame):
                if y_true.shape[1] == 1:
                    y_true = y_true.iloc[:, 0]
                else:
                    return False, "多目标变量暂不支持", {}

            # 计算评估指标
            metrics = {}

            if task_type == "classification":
                # 分类指标
                metrics["accuracy"] = float(accuracy_score(y_true, y_pred))

                # 多分类平均指标
                avg_method = "weighted" if len(np.unique(y_true)) > 2 else "binary"
                metrics["precision"] = float(
                    precision_score(y_true, y_pred, average=avg_method, zero_division=0)
                )
                metrics["recall"] = float(
                    recall_score(y_true, y_pred, average=avg_method, zero_division=0)
                )
                metrics["f1_score"] = float(
                    f1_score(y_true, y_pred, average=avg_method, zero_division=0)
                )

                # ROC AUC（二分类或多分类概率预测）
                if hasattr(model, "predict_proba"):
                    try:
                        y_proba = model.predict_proba(X)
                        if len(np.unique(y_true)) == 2:
                            metrics["roc_auc"] = float(
                                roc_auc_score(y_true, y_proba[:, 1])
                            )
                        else:
                            metrics["roc_auc"] = float(
                                roc_auc_score(y_true, y_proba, multi_class="ovr")
                            )
                    except:
                        metrics["roc_auc"] = None

                # 分类报告
                try:
                    class_report = classification_report(
                        y_true, y_pred, output_dict=True
                    )
                    metrics["classification_report"] = class_report
                except:
                    pass

                # 混淆矩阵
                try:
                    conf_matrix = confusion_matrix(y_true, y_pred)
                    metrics["confusion_matrix"] = conf_matrix.tolist()
                except:
                    pass

            elif task_type == "regression":
                # 回归指标
                metrics["mse"] = float(mean_squared_error(y_true, y_pred))
                metrics["rmse"] = float(np.sqrt(metrics["mse"]))
                metrics["mae"] = float(mean_absolute_error(y_true, y_pred))
                metrics["r2_score"] = float(r2_score(y_true, y_pred))

                # 平均绝对百分比误差
                try:
                    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
                    metrics["mape"] = float(mape)
                except:
                    metrics["mape"] = None

            self.log(f"模型评估完成，主要指标: {list(metrics.keys())[:3]}")

            # 准备输出数据
            output_data = {
                "metrics": metrics,
                "evaluation_info": {
                    "task_type": task_type,
                    "n_samples": len(y_true),
                    "model_type": type(model).__name__ if model else "Unknown",
                    "evaluation_time": datetime.now().isoformat(),
                },
                "predictions": y_pred,
                "true_values": y_true,
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            # 构建结果消息
            if task_type == "classification":
                main_metric = f"准确率: {metrics.get('accuracy', 0):.4f}"
            else:
                main_metric = f"R²: {metrics.get('r2_score', 0):.4f}"

            return True, f"模型评估成功, {main_metric}", saved_output

        except Exception as e:
            error_msg = f"模型评估失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_hyperparameter_tuning(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行超参数调优
        """
        try:
            # 获取输入数据
            X = input_data.get("x_data")
            y = input_data.get("y_data")

            if X is None or y is None:
                return False, "缺少训练数据(x_data, y_data)", {}

            # 获取配置参数
            model_name = self.get_config_value("model_name", "random_forest")
            task_type = self.get_config_value("task_type", "classification")
            search_method = self.get_config_value("search_method", "grid")
            cv_folds = int(self.get_config_value("cv_folds", 5))
            param_grid_str = self.get_config_value("param_grid", "{}")

            # 解析参数网格
            try:
                import json

                param_grid = json.loads(param_grid_str) if param_grid_str else {}
            except:
                param_grid = {}

            # 设置默认参数网格
            if not param_grid:
                if model_name == "random_forest":
                    param_grid = {
                        "n_estimators": [50, 100, 200],
                        "max_depth": [None, 10, 20],
                        "min_samples_split": [2, 5, 10],
                    }
                elif model_name == "svm":
                    param_grid = {"C": [0.1, 1, 10], "kernel": ["rbf", "linear"]}
                elif model_name == "knn":
                    param_grid = {
                        "n_neighbors": [3, 5, 7, 9],
                        "weights": ["uniform", "distance"],
                    }

            self.log(f"开始超参数调优: {model_name} ({search_method})")

            # 处理目标变量
            if isinstance(y, pd.DataFrame):
                if y.shape[1] == 1:
                    y = y.iloc[:, 0]
                else:
                    return False, "多目标变量暂不支持", {}

            # 创建基础模型
            base_model = self._get_model_by_name(model_name, task_type)

            # 选择搜索方法
            if search_method == "grid":
                search = GridSearchCV(
                    base_model,
                    param_grid,
                    cv=cv_folds,
                    scoring="accuracy" if task_type == "classification" else "r2",
                    n_jobs=-1,
                )
            elif search_method == "random":
                n_iter = int(self.get_config_value("n_iter", 10))
                search = RandomizedSearchCV(
                    base_model,
                    param_grid,
                    n_iter=n_iter,
                    cv=cv_folds,
                    scoring="accuracy" if task_type == "classification" else "r2",
                    n_jobs=-1,
                    random_state=42,
                )
            else:
                return False, f"不支持的搜索方法: {search_method}", {}

            # 执行搜索
            self.log(f"开始搜索，参数组合数: {len(param_grid)}")
            search.fit(X, y)

            # 获取最佳模型
            best_model = search.best_estimator_
            best_score = search.best_score_
            best_params = search.best_params_

            self.log(f"超参数调优完成，最佳分数: {best_score:.4f}")

            # 准备输出数据
            output_data = {
                "model": best_model,
                "best_params": best_params,
                "best_score": float(best_score),
                "cv_results": {
                    "mean_test_score": search.cv_results_["mean_test_score"].tolist(),
                    "std_test_score": search.cv_results_["std_test_score"].tolist(),
                    "params": search.cv_results_["params"],
                },
                "tuning_info": {
                    "model_name": model_name,
                    "task_type": task_type,
                    "search_method": search_method,
                    "cv_folds": cv_folds,
                    "param_grid": param_grid,
                    "n_candidates": len(search.cv_results_["params"]),
                    "tuning_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"超参数调优成功，最佳分数: {best_score:.4f}", saved_output

        except Exception as e:
            error_msg = f"超参数调优失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_clustering(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行聚类分析
        """
        try:
            # 获取输入数据
            X = input_data.get("x_data") or input_data.get("data")

            if X is None:
                return False, "缺少聚类数据", {}

            if not isinstance(X, pd.DataFrame):
                return False, "聚类数据必须是DataFrame", {}

            # 获取配置参数
            algorithm = self.get_config_value("algorithm", "kmeans")
            n_clusters = int(self.get_config_value("n_clusters", 3))

            self.log(f"开始聚类分析: {algorithm}")

            # 创建聚类模型
            if algorithm == "kmeans":
                model = KMeans(n_clusters=n_clusters, random_state=42)
            elif algorithm == "dbscan":
                eps = float(self.get_config_value("eps", 0.5))
                min_samples = int(self.get_config_value("min_samples", 5))
                model = DBSCAN(eps=eps, min_samples=min_samples)
            else:
                return False, f"不支持的聚类算法: {algorithm}", {}

            # 执行聚类
            cluster_labels = model.fit_predict(X)

            # 创建结果DataFrame
            result_df = X.copy()
            result_df["cluster"] = cluster_labels

            # 计算聚类统计信息
            n_clusters_found = len(np.unique(cluster_labels))
            if -1 in cluster_labels:  # DBSCAN噪声点
                n_clusters_found -= 1
                n_noise = np.sum(cluster_labels == -1)
            else:
                n_noise = 0

            cluster_counts = pd.Series(cluster_labels).value_counts().sort_index()

            self.log(f"聚类完成，发现{n_clusters_found}个簇")

            # 准备输出数据
            output_data = {
                "data": result_df,
                "cluster_labels": cluster_labels,
                "model": model,
                "clustering_info": {
                    "algorithm": algorithm,
                    "n_clusters_found": n_clusters_found,
                    "n_noise_points": n_noise,
                    "cluster_counts": cluster_counts.to_dict(),
                    "n_samples": len(X),
                    "n_features": X.shape[1],
                    "clustering_time": datetime.now().isoformat(),
                },
            }

            # 添加聚类中心（如果算法支持）
            if hasattr(model, "cluster_centers_"):
                centers_df = pd.DataFrame(model.cluster_centers_, columns=X.columns)
                output_data["cluster_centers"] = centers_df
                output_data["clustering_info"]["has_centers"] = True
            else:
                output_data["clustering_info"]["has_centers"] = False

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"聚类分析成功，发现{n_clusters_found}个簇", saved_output

        except Exception as e:
            error_msg = f"聚类分析失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_cross_validation(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行交叉验证
        """
        try:
            # 获取输入数据
            X = input_data.get("x_data")
            y = input_data.get("y_data")
            model = input_data.get("model")

            if X is None or y is None:
                return False, "缺少验证数据(x_data, y_data)", {}

            # 获取配置参数
            cv_folds = int(self.get_config_value("cv_folds", 5))
            scoring = self.get_config_value("scoring", "accuracy")

            # 如果没有提供模型，创建默认模型
            if model is None:
                model_name = self.get_config_value("model_name", "random_forest")
                task_type = self.get_config_value("task_type", "classification")
                model = self._get_model_by_name(model_name, task_type)

            self.log(f"开始交叉验证: {cv_folds}折")

            # 处理目标变量
            if isinstance(y, pd.DataFrame):
                if y.shape[1] == 1:
                    y = y.iloc[:, 0]
                else:
                    return False, "多目标变量暂不支持", {}

            # 执行交叉验证
            cv_scores = cross_val_score(model, X, y, cv=cv_folds, scoring=scoring)

            # 计算统计信息
            mean_score = np.mean(cv_scores)
            std_score = np.std(cv_scores)

            self.log(f"交叉验证完成，平均分数: {mean_score:.4f} (±{std_score:.4f})")

            # 准备输出数据
            output_data = {
                "cv_scores": cv_scores.tolist(),
                "mean_score": float(mean_score),
                "std_score": float(std_score),
                "cv_info": {
                    "cv_folds": cv_folds,
                    "scoring": scoring,
                    "model_type": type(model).__name__,
                    "n_samples": len(X),
                    "n_features": X.shape[1],
                    "cv_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"交叉验证成功，平均分数: {mean_score:.4f} (±{std_score:.4f})",
                saved_output,
            )

        except Exception as e:
            error_msg = f"交叉验证失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
