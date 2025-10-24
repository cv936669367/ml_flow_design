#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模型评估节点执行器

处理各种模型评估节点，包括模型评估指标计算、混淆矩阵、分类报告、ROC曲线等。
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Any, Tuple, List, Union
from datetime import datetime
import warnings
import ast
import re

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    roc_curve,
    mean_squared_error,
    mean_absolute_error,
    r2_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import (
    KFold,
    TimeSeriesSplit,
    GridSearchCV,
    cross_val_score,
)

warnings.filterwarnings("ignore")

from .base_executor import BaseNodeExecutor

logger = logging.getLogger(__name__)


class ModelEvaluationExecutor(BaseNodeExecutor):
    """
    模型评估节点执行器

    支持的节点类型：
    - model_evaluation: 模型评估指标计算
    - confusion_matrix: 混淆矩阵生成
    - classification_report: 分类报告生成
    - roc_curve: ROC曲线数据生成
    - cross_validation: 交叉验证
    """

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行模型评估节点

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            self.log(f"开始执行模型评估节点: {self.node_label} ({self.node_type})")

            # 准备输入数据（从MinIO加载大型对象）
            prepared_input = self.prepare_inputs(input_data)

            # 验证输入
            is_valid, errors = self.validate_inputs(prepared_input)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}

            # 根据节点类型执行相应的处理逻辑
            if self.node_type == "model_evaluation":
                return self._execute_model_evaluation(prepared_input)
            elif self.node_type == "confusion_matrix":
                return self._execute_confusion_matrix(prepared_input)
            elif self.node_type == "classification_report":
                return self._execute_classification_report(prepared_input)
            elif self.node_type == "cross_validation":
                return self._execute_cross_validation(prepared_input)
            else:
                return False, f"不支持的模型评估类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"模型评估执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_model_evaluation(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行模型评估指标计算

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:

            y_true = input_data.get("y_true")
            y_pred = input_data.get("y_pred")

            # # 保存y_true和y_pred到根目录
            # self._save_evaluation_data_to_root(y_true, y_pred)
            # 获取配置
            task_type = self.get_config_value("task_type", "regression")
            metrics_to_compute = self.get_config_value(
                "metrics", ["mse", "rmse", "mae", "r2"]
            )

            self.log(f"计算评估指标，任务类型: {task_type}, 指标: {metrics_to_compute}")

            # 对齐 y_true 和 y_pred 的长度与列数（处理时序滑窗导致的长度不一致）
            alignment_mode = self.get_config_value("alignment_mode", "tail")  # 可配置 head/tail，默认tail
            
            def _to_ndarray(obj):
                if isinstance(obj, pd.DataFrame) or isinstance(obj, pd.Series):
                    return obj.values
                return np.asarray(obj)
            
            y_true_arr = _to_ndarray(y_true)
            y_pred_arr = _to_ndarray(y_pred)
            
            # 清理非有限值，确保数值稳定
            y_true_arr = np.nan_to_num(y_true_arr, nan=0.0, posinf=0.0, neginf=0.0)
            y_pred_arr = np.nan_to_num(y_pred_arr, nan=0.0, posinf=0.0, neginf=0.0)
            
            # 统一为二维便于对齐列
            if y_true_arr.ndim == 1:
                y_true_arr = y_true_arr.reshape(-1, 1)
            if y_pred_arr.ndim == 1:
                y_pred_arr = y_pred_arr.reshape(-1, 1)
            
            n_true, d_true = y_true_arr.shape
            n_pred, d_pred = y_pred_arr.shape
            n = min(n_true, n_pred)
            d = min(d_true, d_pred)
            
            if n_true != n_pred or d_true != d_pred:
                self.log(
                    f"对齐y_true/y_pred: len({n_true}->{n}), cols({d_true}->{d}), mode={alignment_mode}"
                )
            
            # 先按列裁剪到一致的输出维度
            y_true_arr = y_true_arr[:, :d]
            y_pred_arr = y_pred_arr[:, :d]
            
            # 再按行进行 head/tail 对齐
            if alignment_mode == "head":
                y_true_aligned = y_true_arr[:n]
                y_pred_aligned = y_pred_arr[:n]
            else:  # 默认 tail 对齐
                y_true_aligned = y_true_arr[-n:]
                y_pred_aligned = y_pred_arr[-n:]
            
            # 单列时转为一维，便于 sklearn 指标计算；多列保留二维
            y_true_eval = y_true_aligned.reshape(-1) if d == 1 else y_true_aligned
            y_pred_eval = y_pred_aligned.reshape(-1) if d == 1 else y_pred_aligned
            
            # 计算指标（使用对齐后的 y_true_eval / y_pred_eval）
            metrics_results = {}
            if task_type == "regression":
                if "mse" in metrics_to_compute:
                    metrics_results["mse"] = float(mean_squared_error(y_true_eval, y_pred_eval))
                if "rmse" in metrics_to_compute:
                    metrics_results["rmse"] = float(np.sqrt(mean_squared_error(y_true_eval, y_pred_eval)))
                if "mae" in metrics_to_compute:
                    metrics_results["mae"] = float(mean_absolute_error(y_true_eval, y_pred_eval))
                if "r2" in metrics_to_compute:
                    metrics_results["r2"] = float(r2_score(y_true_eval, y_pred_eval))
            elif task_type in ["binary_classification", "multiclass_classification"]:
                if "accuracy" in metrics_to_compute:
                    metrics_results["accuracy"] = float(accuracy_score(y_true_eval, y_pred_eval))
                if "precision" in metrics_to_compute:
                    avg_method = "binary" if task_type == "binary_classification" else "macro"
                    metrics_results["precision"] = float(precision_score(y_true_eval, y_pred_eval, average=avg_method, zero_division=0))
                if "recall" in metrics_to_compute:
                    avg_method = "binary" if task_type == "binary_classification" else "macro"
                    metrics_results["recall"] = float(recall_score(y_true_eval, y_pred_eval, average=avg_method, zero_division=0))
                if "f1" in metrics_to_compute:
                    avg_method = "binary" if task_type == "binary_classification" else "macro"
                    metrics_results["f1"] = float(f1_score(y_true_eval, y_pred_eval, average=avg_method, zero_division=0))
                if "auc_roc" in metrics_to_compute and task_type == "binary_classification":
                    try:
                        unique_labels = np.unique(y_true_eval)
                        if len(unique_labels) == 2:
                            metrics_results["auc_roc"] = float(roc_auc_score(y_true_eval, y_pred_eval))
                        else:
                            self.log("AUC-ROC需要二分类数据", "warning")
                    except Exception as e:
                        self.log(f"AUC-ROC计算失败: {str(e)}", "warning")
            
            # 创建结果DataFrame
            metrics_df = pd.DataFrame([metrics_results])
            
            # 保存输出数据
            output_data = {"metrics": metrics_df}
            saved_output = self.save_outputs(output_data)
            
            self.log(f"模型评估完成，计算了 {len(metrics_results)} 个指标")
            return (
                True,
                f"模型评估完成，计算了 {len(metrics_results)} 个指标",
                saved_output,
            )

        except Exception as e:
            error_msg = f"模型评估失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_confusion_matrix(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行混淆矩阵生成

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            # 准备数据
            y_true = input_data.get("y_true")
            y_pred = input_data.get("y_pred")

            # 获取配置
            normalize = self.get_config_value("normalize", "none")
            class_labels_str = self.get_config_value("class_labels", "")

            # 处理类别标签
            labels = None
            if class_labels_str:
                labels = [label.strip() for label in class_labels_str.split(",")]

            # 计算混淆矩阵
            normalize_param = None if normalize == "none" else normalize
            cm = confusion_matrix(
                y_true, y_pred, labels=labels, normalize=normalize_param
            )

            # 获取类别标签
            if labels is None:
                unique_labels = sorted(np.unique(np.concatenate([y_true, y_pred])))
                labels = [str(label) for label in unique_labels]

            # 创建DataFrame
            cm_df = pd.DataFrame(cm, index=labels, columns=labels)

            # 保存输出数据
            output_data = {"matrix": cm_df}
            saved_output = self.save_outputs(output_data)

            self.log(f"混淆矩阵生成完成，矩阵大小: {cm.shape}")
            return True, f"混淆矩阵生成完成，矩阵大小: {cm.shape}", saved_output

        except Exception as e:
            error_msg = f"混淆矩阵生成失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_classification_report(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行分类报告生成

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            # 准备数据
            y_true = input_data.get("y_true")
            y_pred = input_data.get("y_pred")

            # 获取配置
            target_names_str = self.get_config_value("target_names", "")
            digits = self.get_config_value("digits", 2)

            # 处理目标类别名称
            target_names = None
            if target_names_str:
                target_names = [name.strip() for name in target_names_str.split(",")]

            # 生成分类报告
            report_dict = classification_report(
                y_true,
                y_pred,
                target_names=target_names,
                digits=digits,
                output_dict=True,
                zero_division=0,
            )

            # 转换为DataFrame
            report_df = pd.DataFrame(report_dict).transpose()

            # 保存输出数据
            output_data = {"report": report_df}
            saved_output = self.save_outputs(output_data)

            self.log(f"分类报告生成完成，包含 {len(report_df)} 行数据")
            return True, f"分类报告生成完成，包含 {len(report_df)} 行数据", saved_output

        except Exception as e:
            error_msg = f"分类报告生成失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_cross_validation(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行交叉验证

        Inputs (依据前端配置):
        - X_train: 训练特征矩阵 (dataframe)
        - y_train: 训练目标向量 (dataframe)
        - model: 模型 (model)

        Config:
        - is_time_series: 是否时间序列 (bool, 默认 False)
        - cv: 折数 (int, 默认 5)
        - scoring: 指标 (字符串，默认 'r2')

        Outputs:
        - cv_scores: 各折评分的DataFrame
        - best_params: 最佳参数 (若存在参数网格)
        - best_model: 最佳模型 (若进行了参数搜索，否则为在全量数据上拟合的原模型)
        """
        try:
            # 读取输入
            X_train = input_data.get("X_train")
            y_train = input_data.get("y_train")
            model = input_data.get("model")

            if X_train is None:
                return False, "缺少训练特征矩阵 X_train", {}
            if y_train is None:
                return False, "缺少训练目标向量 y_train", {}
            if model is None:
                return False, "缺少模型对象 model", {}

            # 转换y为恰当形状
            if isinstance(y_train, pd.DataFrame):
                if y_train.shape[1] == 1:
                    # 单列目标 -> 一维向量
                    y = y_train.iloc[:, 0].values
                else:
                    # 多输出目标 -> 保留二维形状 (n_samples, n_outputs)
                    y = y_train.values
            elif isinstance(y_train, pd.Series):
                y = y_train.values
            else:
                # 数组或其他类型 -> 尝试保持原始形状
                y = np.array(y_train)

            # X转为numpy或保持DataFrame，sklearn可直接接受DataFrame
            X = X_train

            # 配置参数
            is_time_series = self.get_config_value("is_time_series", False)
            cv_folds = int(self.get_config_value("cv", 5))
            metric = self.get_config_value("scoring", "r2")

            # 选择CV拆分器
            if is_time_series:
                if cv_folds < 2:
                    cv_folds = 2
                cv_splitter = TimeSeriesSplit(n_splits=cv_folds)
            else:
                cv_splitter = KFold(n_splits=cv_folds, shuffle=True, random_state=42)

            # 为分类评分选择合适的一维y（多列时只用第一列）
            classification_metrics = {
                "accuracy",
                "precision",
                "recall",
                "f1",
                "auc_roc",
            }
            metric_lower = (metric or "").lower()
            y_for_metric = y
            if metric_lower in classification_metrics and np.ndim(y) != 1:
                try:
                    y_for_metric = y[:, 0]
                    self.log("y为多列，分类类评分仅使用第一列进行评分", "warning")
                except Exception:
                    y_for_metric = np.array(y).reshape(-1)
                    self.log("y为多列且无法索引，退化为展平处理进行评分", "warning")

            # 映射scoring到sklearn可识别的字符串
            def _map_scoring(metric_name: str, y_vec: np.ndarray) -> str:
                m = (metric_name or "").lower()
                if m == "mse":
                    return "neg_mean_squared_error"
                if m == "rmse":
                    # 使用MSE评分，后续再sqrt转换成RMSE
                    return "neg_mean_squared_error"
                if m == "mae":
                    return "neg_mean_absolute_error"
                if m == "r2":
                    return "r2"
                if m == "accuracy":
                    return "accuracy"
                if m == "precision":
                    return "precision_macro"
                if m == "recall":
                    return "recall_macro"
                if m == "f1":
                    return "f1_macro"
                if m == "auc_roc":
                    # 二分类使用roc_auc，多分类用ovr
                    try:
                        n_classes = len(np.unique(y_vec))
                    except Exception:
                        n_classes = 2
                    return "roc_auc" if n_classes <= 2 else "roc_auc_ovr"
                # 默认回归的r2
                return "r2"

            scoring_str = _map_scoring(metric, y_for_metric)

            # 运行交叉验证
            # 针对不同评分选择适当的y（分类/ROC使用一维，回归保留多输出）
            y_for_scoring = (
                y if metric_lower in ["mse", "rmse", "mae", "r2"] else y_for_metric
            )

            try:
                scores_raw = cross_val_score(
                    model, X, y_for_scoring, cv=cv_splitter, scoring=scoring_str
                )
            except Exception as e:
                # 针对AUC在多分类的兼容回退到ovo
                if metric.lower() == "auc_roc" and "roc_auc" in scoring_str:
                    self.log(f"roc_auc评分失败，尝试使用ovo方案: {str(e)}", "warning")
                    scoring_str = "roc_auc_ovo"
                    scores_raw = cross_val_score(
                        model, X, y_for_scoring, cv=cv_splitter, scoring=scoring_str
                    )
                else:
                    raise

            # 将负向指标转换为正向表示，并处理RMSE
            if metric_lower in ["mse", "mae", "rmse"]:
                scores_pos = -scores_raw
                if metric_lower == "rmse":
                    scores_pos = np.sqrt(scores_pos)
            else:
                scores_pos = scores_raw

            # 构建结果DataFrame
            cv_scores_df = pd.DataFrame(
                {
                    "fold": np.arange(1, len(scores_pos) + 1),
                    "score": scores_pos,
                    "scoring": [metric] * len(scores_pos),
                }
            )

            # 计算汇总
            mean_score = float(np.mean(scores_pos))
            std_score = float(np.std(scores_pos))

            # 可选的参数搜索
            best_params = None
            best_model = None
            param_grid = self.get_config_value("param_grid", None)
            # 解析字符串型的param_grid（支持带#注释的Python字面量）
            param_grid_obj = None
            try:
                if isinstance(param_grid, str):
                    lines = []
                    for line in param_grid.splitlines():
                        # 去除行内注释
                        if "#" in line:
                            line = line.split("#", 1)[0]
                        lines.append(line)
                    cleaned = "\n".join(lines).strip()
                    if cleaned:
                        param_grid_obj = ast.literal_eval(cleaned)
                        self.log(
                            f"param_grid字符串解析成功: 类型={type(param_grid_obj)}"
                        )
                elif isinstance(param_grid, (dict, list)):
                    param_grid_obj = param_grid
            except Exception as pe:
                self.log(
                    f"param_grid字符串解析失败，将跳过参数搜索: {str(pe)}", "warning"
                )
                param_grid_obj = None
            try:
                print(
                    param_grid,
                    isinstance(param_grid, (dict, list)),
                    len(param_grid) > 0,
                    "xxxxxxxxxx",
                )
                if isinstance(param_grid_obj, (dict, list)) and len(param_grid_obj) > 0:
                    grid = GridSearchCV(
                        estimator=model,
                        param_grid=param_grid_obj,
                        cv=cv_splitter,
                        scoring=scoring_str,
                        n_jobs=-1,
                    )
                    # 对于分类评分，使用一维y；回归评分保留原始y
                    grid.fit(X, y_for_scoring)
                    best_model = grid.best_estimator_
                    best_params = grid.best_params_
                    self.log(f"参数搜索完成: 最佳参数={best_params}")
                else:
                    # 不进行参数搜索，直接在全量数据上拟合原模型
                    try:
                        model.fit(X, y)
                        best_model = model
                        best_params = {}
                        self.log("未提供参数网格，返回全量拟合的原模型作为best_model")
                    except Exception as fe:
                        self.log(f"模型拟合失败: {str(fe)}", "warning")
                        best_model = model
                        best_params = {"fit_status": f"fit_failed: {str(fe)}"}
            except Exception as e:
                # 参数搜索失败，回退
                self.log(f"参数搜索失败，回退到原模型: {str(e)}", "warning")
                try:
                    model.fit(X, y)
                except Exception as fe:
                    self.log(f"原模型拟合失败: {str(fe)}", "warning")
                best_model = model
                best_params = {"grid_error": str(e)}

            # 输出数据
            output_data = {
                "cv_scores": cv_scores_df,
                "best_params": best_params if best_params is not None else {},
                "best_model": best_model,
                "summary": {
                    "scoring": metric,
                    "mean_score": mean_score,
                    "std_score": std_score,
                    "cv": cv_folds,
                    "is_time_series": bool(is_time_series),
                },
            }

            saved_output = self.save_outputs(output_data)
            msg = f"交叉验证完成: scoring={metric}, mean={mean_score:.4f}, std={std_score:.4f}, folds={cv_folds}"
            self.log(msg)
            return True, msg, saved_output

        except Exception as e:
            error_msg = f"交叉验证失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _save_evaluation_data_to_root(self, y_true: np.ndarray, y_pred: np.ndarray):
        """
        保存y_true和y_pred到根目录

        Args:
            y_true: 真实值
            y_pred: 预测值
        """
        try:
            import os

            # 获取项目根目录
            root_dir = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            )

            # 创建保存文件的路径
            y_true_path = os.path.join(root_dir, "y_true.npy")
            y_pred_path = os.path.join(root_dir, "y_pred.npy")

            # 保存数据
            np.save(y_true_path, y_true)
            np.save(y_pred_path, y_pred)

            self.log(f"评估数据已保存到根目录: y_true.npy, y_pred.npy")
            self.log(f"y_true shape: {y_true.shape}, y_pred shape: {y_pred.shape}")

        except Exception as e:
            self.log(f"保存评估数据失败: {str(e)}", "error")
