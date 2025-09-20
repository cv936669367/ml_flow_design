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
            elif self.node_type == "roc_curve":
                return self._execute_roc_curve(prepared_input)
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

            # 计算指标
            metrics_results = {}
            if task_type == "regression":
                # 回归指标
                if "mse" in metrics_to_compute:
                    metrics_results["mse"] = float(mean_squared_error(y_true, y_pred))
                if "rmse" in metrics_to_compute:
                    metrics_results["rmse"] = float(
                        np.sqrt(mean_squared_error(y_true, y_pred))
                    )
                if "mae" in metrics_to_compute:
                    metrics_results["mae"] = float(mean_absolute_error(y_true, y_pred))
                if "r2" in metrics_to_compute:
                    metrics_results["r2"] = float(r2_score(y_true, y_pred))

            elif task_type in ["binary_classification", "multiclass_classification"]:
                # 分类指标
                if "accuracy" in metrics_to_compute:
                    metrics_results["accuracy"] = float(accuracy_score(y_true, y_pred))
                if "precision" in metrics_to_compute:
                    avg_method = (
                        "binary" if task_type == "binary_classification" else "macro"
                    )
                    metrics_results["precision"] = float(
                        precision_score(
                            y_true, y_pred, average=avg_method, zero_division=0
                        )
                    )
                if "recall" in metrics_to_compute:
                    avg_method = (
                        "binary" if task_type == "binary_classification" else "macro"
                    )
                    metrics_results["recall"] = float(
                        recall_score(
                            y_true, y_pred, average=avg_method, zero_division=0
                        )
                    )
                if "f1" in metrics_to_compute:
                    avg_method = (
                        "binary" if task_type == "binary_classification" else "macro"
                    )
                    metrics_results["f1"] = float(
                        f1_score(y_true, y_pred, average=avg_method, zero_division=0)
                    )
                if (
                    "auc_roc" in metrics_to_compute
                    and task_type == "binary_classification"
                ):
                    try:
                        # 对于二分类，尝试计算AUC
                        unique_labels = np.unique(y_true)
                        if len(unique_labels) == 2:
                            metrics_results["auc_roc"] = float(
                                roc_auc_score(y_true, y_pred)
                            )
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

    def _execute_roc_curve(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行ROC曲线数据生成

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            # 准备数据
            y_true_data = input_data.get("y_true")
            y_score_data = input_data.get("y_score")

            if y_true_data is None:
                return False, "缺少真实值数据 (y_true)", {}
            if y_score_data is None:
                return False, "缺少预测概率数据 (y_score)", {}

            # 转换数据
            if isinstance(y_true_data, dict):
                y_true_df = pd.DataFrame(y_true_data)
            else:
                y_true_df = y_true_data

            if isinstance(y_score_data, dict):
                y_score_df = pd.DataFrame(y_score_data)
            else:
                y_score_df = y_score_data

            # 提取数值
            if isinstance(y_true_df, pd.DataFrame):
                y_true = (
                    y_true_df.iloc[:, 0].values
                    if len(y_true_df.columns) == 1
                    else y_true_df.values.flatten()
                )
            else:
                y_true = np.array(y_true_df).flatten()

            if isinstance(y_score_df, pd.DataFrame):
                y_score = (
                    y_score_df.iloc[:, 0].values
                    if len(y_score_df.columns) == 1
                    else y_score_df.values.flatten()
                )
            else:
                y_score = np.array(y_score_df).flatten()

            # 获取配置
            pos_label = self.get_config_value("pos_label", None)
            drop_intermediate = self.get_config_value("drop_intermediate", True)

            # 计算ROC曲线
            fpr, tpr, thresholds = roc_curve(
                y_true,
                y_score,
                pos_label=pos_label,
                drop_intermediate=drop_intermediate,
            )

            # 计算AUC
            auc_score = roc_auc_score(y_true, y_score)

            # 创建ROC数据DataFrame
            roc_data = pd.DataFrame({"fpr": fpr, "tpr": tpr, "thresholds": thresholds})

            # 保存输出数据
            output_data = {"roc_data": roc_data, "auc_score": float(auc_score)}
            saved_output = self.save_outputs(output_data)

            self.log(f"ROC曲线生成完成，AUC: {auc_score:.4f}")
            return True, f"ROC曲线生成完成，AUC: {auc_score:.4f}", saved_output

        except Exception as e:
            error_msg = f"ROC曲线生成失败: {str(e)}"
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
