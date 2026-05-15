#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
节点执行引擎 - 入口文件

负责路由到具体的执行器，实现执行器工厂模式。
"""

import logging
from typing import Dict, Any, Tuple
from datetime import datetime
import traceback

# 导入各种执行器
from .executors.data_import_executor import DataImportExecutor
from .executors.data_processing_executor import DataProcessingExecutor
from .executors.machine_learning_executor import MachineLearningExecutor
from .executors.model_evaluation_executor import ModelEvaluationExecutor
from .executors.visualization_executor import VisualizationExecutor
from .executors.prediction_executor import PredictionExecutor
from .executors.deep_learning_executor import DeepLearningExecutor
from .executors.optimization_executor import OptimizationExecutor
from .executors.saving_executor import SavingExecutor

logger = logging.getLogger(__name__)


class NodeExecutionEngine:
    """
    节点执行引擎 - 入口类

    负责根据节点类型路由到相应的执行器
    """

    def __init__(self):
        self.logger = logger

        # 节点类型到执行器的映射
        self.executor_mapping = {
            # 数据导入类型
            "excel_import": DataImportExecutor,
            "csv_import": DataImportExecutor,
            "api_import": DataImportExecutor,
            "db_import": DataImportExecutor,
            # 数据处理类型
            "data_completion": DataProcessingExecutor,
            "time_series_engineering": DataProcessingExecutor,
            "data_cleaning": DataProcessingExecutor,
            "feature_engineering": DataProcessingExecutor,
            "data_normalization": DataProcessingExecutor,
            "apply_scaler": DataProcessingExecutor,
            "train_test_split": DataProcessingExecutor,
            "xy_split": DataProcessingExecutor,
            "data_sampling": DataProcessingExecutor,
            "data_cut": DataProcessingExecutor,
            "data_row_cut": DataProcessingExecutor,
            "add_derive_columns": DataProcessingExecutor,
            # 机器学习类型
            "random_forest": MachineLearningExecutor,
            "decision_tree": MachineLearningExecutor,
            "pca": MachineLearningExecutor,
            "pls": MachineLearningExecutor,
            "sarima": MachineLearningExecutor,
            "xgboost": MachineLearningExecutor,
            "lightgbm": MachineLearningExecutor,
            # 深度学习类型
            "bp_neural_network": DeepLearningExecutor,
            "lstm_neural_network": DeepLearningExecutor,
            # 模型评估类型
            "model_evaluation": ModelEvaluationExecutor,
            "confusion_matrix": ModelEvaluationExecutor,
            "classification_report": ModelEvaluationExecutor,
            "cross_validation": ModelEvaluationExecutor,
            # 可视化类型
            "bar_chart": VisualizationExecutor,
            "line_chart": VisualizationExecutor,
            "scatter_plot": VisualizationExecutor,
            "histogram": VisualizationExecutor,
            "box_plot": VisualizationExecutor,
            "heatmap": VisualizationExecutor,
            "pie_chart": VisualizationExecutor,
            "correlation_matrix": VisualizationExecutor,
            "distribution_plot": VisualizationExecutor,
            "pair_plot": VisualizationExecutor,
            "table_view": VisualizationExecutor,  # 表格展示
            "feature_importance": VisualizationExecutor,  # 特征重要性
            "factor_trend_line": VisualizationExecutor,  # 因子趋势线
            "factor_distribution": VisualizationExecutor,  # 因子分布直方图
            "data_visualization": VisualizationExecutor,  # 兼容旧版本
            "relationship_heatmap": VisualizationExecutor,  # 关系热力图
            "prediction_line_comparison": VisualizationExecutor,  # 预测折线对比图
            "prediction_scatter_cross": VisualizationExecutor,  # 预测散点交叉图
            "loss_curve": VisualizationExecutor,  # 损失曲线图
            "roc_curve": VisualizationExecutor,  # ROC曲线
            "explained_variance_ratio": VisualizationExecutor,  # 主成分方差解释率
            # 预测类型
            "predict_data": PredictionExecutor,
            "field_transform": PredictionExecutor,
            # 保存类型
            "save_model": SavingExecutor,
            "save_scaler": SavingExecutor,
            # 优化算法
            "differential_evolution": OptimizationExecutor,
            "slsqp": OptimizationExecutor,
            "pso": OptimizationExecutor,
            "gwo": OptimizationExecutor,
            "woa": OptimizationExecutor,
            "hho": OptimizationExecutor,
        }

    def execute_node(
        self,
        node_id: str,
        node_type: str,
        node_label: str,
        input_data: Dict[str, Any],
        config: Dict[str, Any],
        execution_id: str = None,
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行节点

        Args:
            node_id: 节点ID
            node_type: 节点类型
            node_label: 节点标签
            input_data: 输入数据
            config: 节点配置参数
            execution_id: 执行ID

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            self.logger.info(f"开始执行节点: {node_label} ({node_type})")
            self.logger.debug(f"节点配置参数: config={config}")

            # 获取对应的执行器类
            executor_class = self.executor_mapping.get(node_type)

            if executor_class is None:
                return False, f"不支持的节点类型: {node_type}", {}

            # 创建执行器实例
            executor = executor_class(
                node_id=node_id,
                node_type=node_type,
                node_label=node_label,
                config=config,
                execution_id=execution_id,  # 传递真正的execution_id
            )

            # 执行节点
            success, message, output_data = executor.execute(input_data)

            if success:
                self.logger.info(f"节点执行成功: {node_label} - {message}")
            else:
                self.logger.error(f"节点执行失败: {node_label} - {message}")

            return success, message, output_data

        except Exception as e:
            error_msg = f"节点执行失败: {str(e)}"
            self.logger.error(f"{error_msg}\n{traceback.format_exc()}")
            return False, error_msg, {}

    def get_supported_node_types(self) -> Dict[str, str]:
        """
        获取支持的节点类型列表

        Returns:
            节点类型到执行器类名的映射
        """
        return {
            node_type: executor_class.__name__
            for node_type, executor_class in self.executor_mapping.items()
        }

    def is_node_type_supported(self, node_type: str) -> bool:
        """
        检查节点类型是否支持

        Args:
            node_type: 节点类型

        Returns:
            是否支持
        """
        return node_type in self.executor_mapping

    def get_executor_for_node_type(self, node_type: str) -> str:
        """
        获取节点类型对应的执行器类名

        Args:
            node_type: 节点类型

        Returns:
            执行器类名，如果不支持则返回None
        """
        executor_class = self.executor_mapping.get(node_type)
        return executor_class.__name__ if executor_class else None


# 全局实例
_node_execution_engine = None


def get_node_execution_engine() -> NodeExecutionEngine:
    """
    获取节点执行引擎实例

    Returns:
        NodeExecutionEngine实例
    """
    global _node_execution_engine
    if _node_execution_engine is None:
        _node_execution_engine = NodeExecutionEngine()
    return _node_execution_engine
