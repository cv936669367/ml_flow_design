#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化节点执行器

处理各种数据可视化节点，包括图表生成、统计图表等。
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import base64
import io
import json
import logging
from typing import Dict, Any, Tuple, List
from datetime import datetime
from sklearn.metrics import roc_curve, auc
from sklearn.preprocessing import label_binarize
from sklearn.multiclass import OneVsRestClassifier
from sklearn.decomposition import PCA, FactorAnalysis
from sklearn.cross_decomposition import PLSRegression
from sklearn.metrics import r2_score as skl_r2_score

from .base_executor import BaseNodeExecutor


def ensure_json_serializable(obj):
    """
    确保对象可以JSON序列化
    """
    if isinstance(obj, dict):
        return {k: ensure_json_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [ensure_json_serializable(item) for item in obj]
    elif isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        if np.isnan(obj) or np.isinf(obj):
            return None
        return float(obj)
    elif isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    elif isinstance(obj, (pd.Timestamp, datetime)):
        return obj.isoformat()
    elif pd.isna(obj):
        return None
    else:
        return obj


logger = logging.getLogger(__name__)

# 设置matplotlib中文字体
plt.rcParams["font.sans-serif"] = ["SimHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# 设置seaborn样式
sns.set_style("whitegrid")


class VisualizationExecutor(BaseNodeExecutor):
    """
    可视化节点执行器

    支持的节点类型：
    - bar_chart: 柱状图
    - line_chart: 折线图
    - scatter_plot: 散点图
    - histogram: 直方图
    - box_plot: 箱线图
    - heatmap: 热力图
    - pie_chart: 饼图
    - correlation_matrix: 相关性矩阵
    - relationship_heatmap: 关系热力图
    - distribution_plot: 分布图
    - pair_plot: 配对图
    """

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行可视化节点

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            self.log(f"开始执行可视化节点: {self.node_label} ({self.node_type})")

            # 准备输入数据（从MinIO加载大型对象）
            prepared_input = self.prepare_inputs(input_data)

            # 验证输入
            is_valid, errors = self.validate_inputs(prepared_input)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}

            # 根据节点类型执行相应的可视化逻辑
            if self.node_type == "correlation_matrix":
                return self._create_correlation_matrix(prepared_input)
            elif self.node_type == "relationship_heatmap":
                return self._create_correlation_matrix(prepared_input)
            elif self.node_type == "table_view":
                return self._create_table_view(prepared_input)
            elif self.node_type == "feature_importance":
                return self._create_feature_importance(prepared_input)
            elif self.node_type == "factor_trend_line":
                return self._create_factor_trend_line(prepared_input)
            elif self.node_type == "factor_distribution":
                return self._create_factor_distribution(prepared_input)
            elif self.node_type == "prediction_line_comparison":
                return self._create_prediction_line_comparison(prepared_input)
            elif self.node_type == "prediction_scatter_cross":
                return self._create_prediction_scatter_cross(prepared_input)
            elif self.node_type == "loss_curve":
                return self._create_loss_curve(prepared_input)
            elif self.node_type == "roc_curve":
                return self._create_roc_curve(prepared_input)
            elif self.node_type == "explained_variance_ratio":
                return self._create_explained_variance_ratio(prepared_input)
            else:
                return False, f"不支持的可视化类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"可视化执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_correlation_matrix(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建相关性矩阵热力图数据，返回给前端用ECharts显示
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            columns_config = self.get_config_value("columns", "")
            method = self.get_config_value("correlation_method", "pearson")
            color_scheme = self.get_config_value("color_scheme", "RdBu_r")

            # 选择数值列 - 处理字符串和列表两种情况
            if columns_config:
                if isinstance(columns_config, list):
                    columns = [str(col).strip() for col in columns_config]
                elif isinstance(columns_config, str):
                    columns = [col.strip() for col in columns_config.split(",")]
                else:
                    columns = [
                        str(col).strip() for col in str(columns_config).split(",")
                    ]
                columns = [
                    col
                    for col in columns
                    if col
                    and col in df.columns
                    and pd.api.types.is_numeric_dtype(df[col])
                ]
            else:
                columns = df.select_dtypes(include=[np.number]).columns.tolist()

            if len(columns) < 2:
                return False, "至少需要2个数值列来计算相关性", {}

            self.log(f"创建相关性矩阵: {len(columns)}个变量")

            # 计算相关性矩阵
            corr_matrix = df[columns].corr(method=method)

            # 准备ECharts热力图数据
            # 构建数据数组，格式为 [x_index, y_index, correlation_value]
            heatmap_data = []
            for i, row_name in enumerate(corr_matrix.index):
                for j, col_name in enumerate(corr_matrix.columns):
                    value = corr_matrix.iloc[i, j]
                    # 处理NaN值
                    if pd.isna(value):
                        value = 0
                    heatmap_data.append([j, i, round(float(value), 4)])

            # 获取最大最小值用于颜色映射
            values = [item[2] for item in heatmap_data]
            min_value = min(values)
            max_value = max(values)

            # 根据color_scheme设置颜色
            color_maps = {
                "RdBu_r": [
                    "#d73027",
                    "#f46d43",
                    "#fdae61",
                    "#fee08b",
                    "#e6f598",
                    "#abdda4",
                    "#66c2a5",
                    "#3288bd",
                ],
                "coolwarm": [
                    "#3b4cc0",
                    "#6788ee",
                    "#9bb8ff",
                    "#c9d7f0",
                    "#f0c9c9",
                    "#ff9b9b",
                    "#ee6788",
                    "#b40426",
                ],
                "viridis": [
                    "#440154",
                    "#482777",
                    "#3f4a8a",
                    "#31678e",
                    "#26838f",
                    "#1f9d8a",
                    "#6cce5a",
                    "#b6de2b",
                ],
                "plasma": [
                    "#0c0786",
                    "#5c01a6",
                    "#900da4",
                    "#bf3984",
                    "#e16462",
                    "#fca636",
                    "#f0f921",
                ],
            }

            colors = color_maps.get(color_scheme, color_maps["RdBu_r"])

            # 准备输出数据
            output_data = {
                "chart_type": "heatmap",
                "chart_data": {
                    "data": heatmap_data,
                    "x_axis": list(corr_matrix.columns),
                    "y_axis": list(corr_matrix.index),
                    "min_value": min_value,
                    "max_value": max_value,
                    "colors": colors,
                },
                "correlation_matrix": corr_matrix.to_dict(),
                "chart_config": {
                    "title": "关系热力图",
                    "method": method,
                    "color_scheme": color_scheme,
                },
                "view_info": {
                    "type": "relationship_heatmap",
                    "title": "关系热力图",
                    "columns": columns,
                    "method": method,
                    "color_scheme": color_scheme,
                    "matrix_size": f"{len(columns)}x{len(columns)}",
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"关系热力图数据创建成功: {len(columns)}个变量", saved_output

        except Exception as e:
            error_msg = f"关系热力图创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_table_view(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建表格展示
        将DataFrame转换为前端可读的格式
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            start_row = int(self.get_config_value("start_row", 1))
            end_row = int(self.get_config_value("end_row", 50))
            show_index = bool(self.get_config_value("show_index", True))
            max_columns = int(self.get_config_value("max_columns", 20))

            # 调整行索引（从1开始转换为从0开始）
            start_idx = max(0, start_row - 1)
            end_idx = min(len(df), end_row)

            # 截取数据
            df_subset = df.iloc[start_idx:end_idx]

            # 限制列数以避免前端性能问题
            if len(df.columns) > max_columns:
                df_subset = df_subset.iloc[:, :max_columns]
                column_truncated = True
            else:
                column_truncated = False

            self.log(f"创建表格展示: {len(df_subset)}行 x {len(df_subset.columns)}列")

            # 处理数据类型，确保JSON序列化兼容
            def convert_value(val):
                """转换值为JSON兼容格式"""
                if pd.isna(val):
                    return None
                elif isinstance(val, (np.integer, int)):
                    return int(val)
                elif isinstance(val, (np.floating, float)):
                    if np.isnan(val) or np.isinf(val):
                        return None
                    return float(val)
                elif isinstance(val, (np.bool_, bool)):
                    return bool(val)
                elif isinstance(val, (pd.Timestamp, datetime)):
                    return val.isoformat()
                else:
                    return str(val)

            # 转换为前端可读格式
            table_data = {
                "columns": [
                    {
                        "key": col,
                        "title": str(col),
                        "dataType": str(df[col].dtype),
                        "nullable": bool(df[col].isnull().any()),
                    }
                    for col in df_subset.columns
                ],
                "rows": [],
            }

            # 添加索引列（如果需要）
            if show_index:
                table_data["columns"].insert(
                    0,
                    {
                        "key": "__index__",
                        "title": "Index",
                        "dataType": "index",
                        "nullable": False,
                    },
                )

            # 转换行数据
            for idx, (row_idx, row) in enumerate(df_subset.iterrows()):
                row_data = {}

                # 添加索引
                if show_index:
                    row_data["__index__"] = convert_value(row_idx)

                # 添加列数据
                for col in df_subset.columns:
                    row_data[col] = convert_value(row[col])

                table_data["rows"].append(row_data)

            # 计算统计信息
            stats = {
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "displayed_rows": len(df_subset),
                "displayed_columns": len(df_subset.columns),
                "start_row": start_row,
                "end_row": min(end_row, len(df)),
                "column_truncated": column_truncated,
                "data_types": {col: str(dtype) for col, dtype in df.dtypes.items()},
                "null_counts": {col: int(df[col].isnull().sum()) for col in df.columns},
                "memory_usage": int(df.memory_usage(deep=True).sum()),
            }

            # 准备输出数据
            output_data = {
                "table_data": table_data,
                "statistics": stats,
                "view_info": {
                    "type": "table_view",
                    "total_rows": len(df),
                    "total_columns": len(df.columns),
                    "displayed_rows": len(df_subset),
                    "displayed_columns": len(df_subset.columns),
                    "show_index": show_index,
                    "column_truncated": column_truncated,
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 确保所有数据都可以JSON序列化
            output_data = ensure_json_serializable(output_data)

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"表格展示创建成功: {len(df_subset)}行 x {len(df_subset.columns)}列",
                saved_output,
            )

        except Exception as e:
            error_msg = f"表格展示创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_feature_importance(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建特征重要性图表数据，返回给前端用ECharts显示
        """
        try:
            # 获取输入数据
            model = input_data.get("model")
            X = input_data.get("X")

            if model is None:
                return False, "缺少训练模型", {}

            if X is None:
                return False, "缺少特征数据", {}

            if not isinstance(X, pd.DataFrame):
                return False, "特征数据必须是DataFrame", {}

            # 获取配置参数
            method = self.get_config_value("method", "builtin")
            top_k = int(self.get_config_value("top_k", 10))
            normalize = self.get_config_value("normalize", True)
            title = self.get_config_value("title", "特征重要性")

            self.log(f"创建特征重要性图表: 方法={method}, top_k={top_k}")

            # 计算特征重要性
            feature_names = X.columns.tolist()
            importance_scores = None

            if method == "builtin":
                # 使用模型内置的特征重要性
                if hasattr(model, "feature_importances_"):
                    importance_scores = model.feature_importances_
                elif hasattr(model, "coef_"):
                    # 对于线性模型，使用系数的绝对值
                    coef = model.coef_
                    if len(coef.shape) > 1:
                        # 多分类情况，取平均
                        importance_scores = np.mean(np.abs(coef), axis=0)
                    else:
                        importance_scores = np.abs(coef)
                else:
                    return False, "模型不支持内置特征重要性", {}

            elif method == "permutation":
                # 排列重要性
                try:
                    from sklearn.inspection import permutation_importance

                    # 需要有目标变量来计算排列重要性
                    # 这里我们假设模型已经训练好，使用X作为测试集
                    if hasattr(model, "predict"):
                        # 生成预测作为伪目标
                        y_pred = model.predict(X)
                        perm_importance = permutation_importance(
                            model, X, y_pred, n_repeats=10, random_state=42
                        )
                        importance_scores = perm_importance.importances_mean
                    else:
                        return False, "模型不支持predict方法，无法计算排列重要性", {}
                except ImportError:
                    return False, "需要安装scikit-learn来计算排列重要性", {}

            elif method == "shap":
                # SHAP值
                try:
                    import shap

                    # 创建SHAP解释器
                    if hasattr(model, "predict_proba"):
                        # 分类模型
                        explainer = shap.Explainer(
                            model.predict_proba, X.sample(min(100, len(X)))
                        )
                    else:
                        # 回归模型
                        explainer = shap.Explainer(
                            model.predict, X.sample(min(100, len(X)))
                        )

                    # 计算SHAP值
                    shap_values = explainer(X.sample(min(500, len(X))))

                    # 取SHAP值的平均绝对值作为重要性
                    if len(shap_values.values.shape) > 2:
                        # 多分类情况
                        importance_scores = np.mean(
                            np.abs(shap_values.values), axis=(0, 2)
                        )
                    else:
                        importance_scores = np.mean(np.abs(shap_values.values), axis=0)

                except ImportError:
                    return False, "需要安装shap库来计算SHAP值", {}
                except Exception as e:
                    return False, f"SHAP计算失败: {str(e)}", {}
            else:
                return False, f"不支持的计算方法: {method}", {}

            if importance_scores is None:
                return False, "无法计算特征重要性", {}

            # 确保重要性分数和特征名称长度一致
            if len(importance_scores) != len(feature_names):
                return (
                    False,
                    f"特征重要性分数数量({len(importance_scores)})与特征数量({len(feature_names)})不匹配",
                    {},
                )

            # 标准化重要性分数
            if normalize:
                importance_scores = importance_scores / np.max(importance_scores)

            # 创建特征重要性DataFrame
            importance_df = pd.DataFrame(
                {"feature": feature_names, "importance": importance_scores}
            )

            # 按重要性排序并取前top_k个
            importance_df = importance_df.sort_values(
                "importance", ascending=False
            ).head(top_k)

            # 准备ECharts柱状图数据
            chart_data = {
                "features": importance_df["feature"].tolist(),
                "importance": importance_df["importance"].tolist(),
                "max_value": float(importance_df["importance"].max()),
                "min_value": float(importance_df["importance"].min()),
            }

            # 准备统计信息
            stats = {
                "total_features": len(feature_names),
                "displayed_features": len(importance_df),
                "max_importance": float(importance_df["importance"].max()),
                "min_importance": float(importance_df["importance"].min()),
                "mean_importance": float(importance_df["importance"].mean()),
                "method": method,
                "normalized": normalize,
            }

            # 准备输出数据，参考correlation_matrix的格式
            output_data = {
                "chart_type": "feature_importance",
                "chart_data": chart_data,
                "feature_importance": importance_df.to_dict("records"),
                "statistics": stats,
                "chart_config": {
                    "title": title,
                    "method": method,
                    "top_k": top_k,
                    "normalize": normalize,
                },
                "view_info": {
                    "type": "feature_importance",
                    "title": title,
                    "method": method,
                    "top_k": top_k,
                    "normalize": normalize,
                    "total_features": len(feature_names),
                    "displayed_features": len(importance_df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 确保所有数据都可以JSON序列化
            output_data = ensure_json_serializable(output_data)

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"特征重要性数据创建成功: 显示前{len(importance_df)}个特征",
                saved_output,
            )

        except Exception as e:
            error_msg = f"特征重要性数据创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_factor_trend_line(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建因子趋势折线图数据，返回给前端用ECharts显示
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            columns_config = self.get_config_value("columns", "")
            chart_type = self.get_config_value("chart_type", "line")
            show_points = self.get_config_value("show_points", True)
            smooth_curve = self.get_config_value("smooth_curve", False)
            color_scheme = self.get_config_value("color_scheme", "default")
            start_row = self.get_config_value("start_row", 1)
            end_row = self.get_config_value("end_row", 50)

            # 选择因子列 - 处理字符串和列表两种情况
            if columns_config:
                if isinstance(columns_config, list):
                    factor_columns = [str(col).strip() for col in columns_config]
                elif isinstance(columns_config, str):
                    factor_columns = [col.strip() for col in columns_config.split(",")]
                else:
                    factor_columns = [
                        str(col).strip() for col in str(columns_config).split(",")
                    ]
                factor_columns = [
                    col for col in factor_columns if col and col in df.columns
                ]
            else:
                # 使用所有数值列
                factor_columns = df.select_dtypes(include=[np.number]).columns.tolist()

            if not factor_columns:
                return False, "没有找到有效的因子列", {}

            # 验证和调整行范围参数
            start_row = max(1, int(start_row))  # 确保起始行至少为1
            end_row = max(start_row, int(end_row))  # 确保结束行不小于起始行

            # 限制最大行数为300行
            if end_row - start_row + 1 > 300:
                end_row = start_row + 299
                self.log(f"行范围超过300行限制，自动调整为: {start_row}-{end_row}")

            self.log(
                f"创建因子趋势折线图: 因子列={factor_columns}, 行范围={start_row}-{end_row}, 使用数据索引作为时间轴"
            )

            # 数据预处理
            df_clean = df[factor_columns].copy()

            # 应用行范围选择（转换为0-based索引）
            start_idx = start_row - 1  # 转换为0-based索引
            end_idx = min(end_row, len(df_clean))  # 确保不超过数据长度

            if start_idx >= len(df_clean):
                return (
                    False,
                    f"起始行 {start_row} 超出数据范围（共 {len(df_clean)} 行）",
                    {},
                )

            df_clean = df_clean.iloc[start_idx:end_idx].copy()

            self.log(
                f"应用行范围选择: 从第{start_row}行到第{end_idx}行，共{len(df_clean)}行数据"
            )

            # 删除缺失值
            df_clean = df_clean.dropna()

            if len(df_clean) == 0:
                return False, "处理后没有有效数据", {}

            # 准备时间轴数据 - 使用数据索引
            time_data = list(range(len(df_clean)))
            time_data = [f"{i+1}" for i in time_data]

            # 准备因子数据
            series_data = []
            for col in factor_columns:
                values = df_clean[col].tolist()
                # 确保数值可以JSON序列化
                values = [
                    float(v) if pd.notna(v) and not np.isinf(v) else None
                    for v in values
                ]

                series_data.append(
                    {
                        "name": col,
                        "data": values,
                        "type": chart_type,
                        "smooth": smooth_curve,
                        "showSymbol": show_points,
                    }
                )

            # 计算统计信息
            stats = {}
            for col in factor_columns:
                col_data = df_clean[col]
                stats[col] = {
                    "count": int(col_data.count()),
                    "mean": float(col_data.mean()) if col_data.count() > 0 else None,
                    "std": float(col_data.std()) if col_data.count() > 0 else None,
                    "min": float(col_data.min()) if col_data.count() > 0 else None,
                    "max": float(col_data.max()) if col_data.count() > 0 else None,
                }

            # 准备图表数据
            chart_data = {
                "time_axis": time_data,
                "series": series_data,
                "config": {
                    "chart_type": chart_type,
                    "show_points": show_points,
                    "smooth_curve": smooth_curve,
                    "color_scheme": color_scheme,
                },
            }

            # 准备输出数据
            output_data = {
                "chart_type": "factor_trend_line",
                "chart_data": chart_data,
                "statistics": stats,
                "chart_config": {
                    "factor_columns": factor_columns,
                    "chart_type": chart_type,
                    "show_points": show_points,
                    "smooth_curve": smooth_curve,
                    "color_scheme": color_scheme,
                    "use_index_as_time": True,
                    "start_row": start_row,
                    "end_row": end_idx,
                    "selected_rows": len(df_clean),
                },
                "view_info": {
                    "type": "factor_trend_line",
                    "factor_columns": factor_columns,
                    "data_points": len(df_clean),
                    "time_axis_type": "index",
                    "start_row": start_row,
                    "end_row": end_idx,
                    "total_original_rows": len(df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 确保所有数据都可以JSON序列化
            output_data = ensure_json_serializable(output_data)

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"因子趋势折线图数据创建成功: {len(factor_columns)}个因子, {len(df_clean)}个时间点 (第{start_row}-{end_idx}行)",
                saved_output,
            )

        except Exception as e:
            error_msg = f"因子趋势折线图数据创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_factor_distribution(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建因子分布直方图数据，返回给前端用ECharts显示
        """
        try:
            # 导入scipy.stats用于正态分布计算
            from scipy import stats

            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数 - 优先从 input_data 获取，然后从 config 获取
            columns_config = input_data.get("factor_columns") or self.get_config_value(
                "columns", ""
            )
            bins = input_data.get("bins") or self.get_config_value("bins", 30)
            show_statistics = input_data.get(
                "show_statistics", self.get_config_value("show_statistics", True)
            )
            color_scheme = input_data.get("color_scheme") or self.get_config_value(
                "color_scheme", "default"
            )

            # 选择因子列 - 处理字符串和列表两种情况
            if columns_config:
                if isinstance(columns_config, list):
                    factor_columns = [str(col).strip() for col in columns_config]
                elif isinstance(columns_config, str):
                    factor_columns = [col.strip() for col in columns_config.split(",")]
                else:
                    factor_columns = [
                        str(col).strip() for col in str(columns_config).split(",")
                    ]
                factor_columns = [
                    col for col in factor_columns if col and col in df.columns
                ]
            else:
                # 使用所有数值列
                factor_columns = df.select_dtypes(include=[np.number]).columns.tolist()

            if not factor_columns:
                return False, "没有找到有效的因子列", {}

            # 验证bins参数
            bins = max(5, min(100, int(bins)))  # 限制在5-100之间

            self.log(f"创建因子分布直方图: 因子列={factor_columns}, 分箱数={bins}")

            # 数据预处理
            df_clean = df[factor_columns].copy()

            # 删除缺失值
            df_clean = df_clean.dropna()

            if len(df_clean) == 0:
                return False, "处理后没有有效数据", {}

            # 准备分布数据
            distribution_data = []
            statistics_data = {}

            for col in factor_columns:
                col_data = df_clean[col]

                # 计算直方图数据
                hist_counts, bin_edges = np.histogram(col_data, bins=bins)

                # 计算bin中心点
                bin_centers = [
                    (bin_edges[i] + bin_edges[i + 1]) / 2
                    for i in range(len(bin_edges) - 1)
                ]

                # 准备直方图数据
                histogram_data = []
                for i, count in enumerate(hist_counts):
                    histogram_data.append(
                        {
                            "value": [bin_centers[i], int(count)],
                            "bin_start": float(bin_edges[i]),
                            "bin_end": float(bin_edges[i + 1]),
                            "count": int(count),
                        }
                    )

                # 计算统计信息
                if show_statistics:
                    statistics_data[col] = {
                        "count": int(col_data.count()),
                        "mean": float(col_data.mean()),
                        "std": float(col_data.std()),
                        "min": float(col_data.min()),
                        "max": float(col_data.max()),
                        "median": float(col_data.median()),
                        "q25": float(col_data.quantile(0.25)),
                        "q75": float(col_data.quantile(0.75)),
                        "skewness": float(col_data.skew()),
                        "kurtosis": float(col_data.kurtosis()),
                    }

                # 组装该因子的分布数据
                factor_distribution = {
                    "name": col,
                    "data": histogram_data,
                    "bin_edges": [float(edge) for edge in bin_edges],
                    "bin_width": float(bin_edges[1] - bin_edges[0]),
                }

                distribution_data.append(factor_distribution)

            # 准备图表数据
            chart_data = {
                "factors": distribution_data,
                "config": {
                    "bins": bins,
                    "show_statistics": show_statistics,
                    "color_scheme": color_scheme,
                },
            }

            # 准备输出数据
            output_data = {
                "chart_type": "factor_distribution",
                "chart_data": chart_data,
                "statistics": statistics_data,
                "chart_config": {
                    "factor_columns": factor_columns,
                    "bins": bins,
                    "show_statistics": show_statistics,
                    "color_scheme": color_scheme,
                },
                "view_info": {
                    "type": "factor_distribution",
                    "factor_columns": factor_columns,
                    "data_points": len(df_clean),
                    "bins": bins,
                    "total_original_rows": len(df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 确保所有数据都可以JSON序列化
            output_data = ensure_json_serializable(output_data)

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"因子分布直方图数据创建成功: {len(factor_columns)}个因子, {len(df_clean)}个数据点, {bins}个分箱",
                saved_output,
            )

        except Exception as e:
            error_msg = f"因子分布直方图数据创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_prediction_line_comparison(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建预测折线对比图数据，返回给前端用ECharts显示
        """
        try:
            # 获取输入数据
            y_true = input_data.get("y_true")
            y_pred = input_data.get("y_pred")

            if y_true is None or y_pred is None:
                return False, "缺少真实值或预测值数据", {}

            if not isinstance(y_true, pd.DataFrame) or not isinstance(
                y_pred, pd.DataFrame
            ):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            y_true_target_column = self.get_config_value("y_true_target_column", "")
            y_pred_target_column = self.get_config_value("y_pred_target_column", "")
            title = self.get_config_value("title", "预测值与真实值对比")

            # 处理目标列配置
            if y_true_target_column:
                if isinstance(y_true_target_column, str):
                    y_true_target_column = [
                        col.strip() for col in y_true_target_column.split(",")
                    ]
                elif not isinstance(y_true_target_column, list):
                    y_true_target_column = [str(y_true_target_column)]
            else:
                # 使用第一个数值列（通常真实值应该是单列）
                numeric_columns = y_true.select_dtypes(
                    include=[np.number]
                ).columns.tolist()
                y_true_target_column = [numeric_columns[0]] if numeric_columns else []

            if y_pred_target_column:
                if isinstance(y_pred_target_column, str):
                    y_pred_target_column = [
                        col.strip() for col in y_pred_target_column.split(",")
                    ]
                elif not isinstance(y_pred_target_column, list):
                    y_pred_target_column = [str(y_pred_target_column)]
            else:
                # 使用第一个数值列（通常预测结果应该是单列）
                numeric_columns = y_pred.select_dtypes(
                    include=[np.number]
                ).columns.tolist()
                y_pred_target_column = [numeric_columns[0]] if numeric_columns else []

            self.log(f"y_pred数据列: {list(y_pred.columns)}")
            self.log(f"选择的y_true目标列: {y_true_target_column}")
            self.log(f"选择的y_pred目标列: {y_pred_target_column}")

            # 验证列是否存在
            valid_true_columns = [
                col for col in y_true_target_column if col in y_true.columns
            ]
            valid_pred_columns = [
                col for col in y_pred_target_column if col in y_pred.columns
            ]

            if not valid_true_columns:
                return False, "没有找到有效的真实值列", {}

            if not valid_pred_columns:
                return False, "没有找到有效的预测值列", {}

            self.log(
                f"创建预测折线对比图: 真实值列{valid_true_columns}, 预测值列{valid_pred_columns}"
            )

            # 准备图表数据
            chart_data = {
                "title": title,
                "series": [],
                "x_axis": list(range(len(y_true))),  # 使用索引作为X轴
                "legend": [],
            }

            # 添加真实值系列
            for col in valid_true_columns:
                series_data = {
                    "name": f"真实值-{col}",
                    "type": "line",
                    "data": y_true[col].fillna(0).tolist(),
                    "smooth": True,
                    "symbol": "circle",
                    "symbolSize": 4,
                    "lineStyle": {"width": 2, "type": "solid"},
                    "itemStyle": {"color": "#1890ff"},
                }
                chart_data["series"].append(series_data)
                chart_data["legend"].append(f"真实值-{col}")

            # 添加预测值系列
            for col in valid_pred_columns:
                series_data = {
                    "name": f"预测值-{col}",
                    "type": "line",
                    "data": y_pred[col].fillna(0).tolist(),
                    "smooth": True,
                    "symbol": "diamond",
                    "symbolSize": 4,
                    "lineStyle": {"width": 2, "type": "dashed"},
                    "itemStyle": {"color": "#52c41a"},
                }
                chart_data["series"].append(series_data)
                chart_data["legend"].append(f"预测值-{col}")

            # 计算评估指标
            metrics = {}
            for i, true_col in enumerate(valid_true_columns):
                if i < len(valid_pred_columns):
                    pred_col = valid_pred_columns[i]

                    # 获取有效数据（去除NaN）
                    true_values = y_true[true_col].dropna()
                    pred_values = y_pred[pred_col].dropna()

                    # 确保两个序列长度一致
                    min_len = min(len(true_values), len(pred_values))
                    if min_len > 0:
                        true_values = true_values.iloc[:min_len]
                        pred_values = pred_values.iloc[:min_len]

                        # 计算评估指标
                        mae = np.mean(np.abs(true_values - pred_values))
                        mse = np.mean((true_values - pred_values) ** 2)
                        rmse = np.sqrt(mse)

                        # 计算R²
                        ss_res = np.sum((true_values - pred_values) ** 2)
                        ss_tot = np.sum((true_values - np.mean(true_values)) ** 2)
                        r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

                        metrics[f"{true_col}_vs_{pred_col}"] = {
                            "mae": float(mae),
                            "mse": float(mse),
                            "rmse": float(rmse),
                            "r2": float(r2),
                            "data_points": int(min_len),
                        }

            # 准备输出数据
            output_data = {
                "chart_type": "prediction_line_comparison",
                "chart_data": chart_data,
                "metrics": metrics,
                "chart_info": {
                    "type": "prediction_line_comparison",
                    "title": title,
                    "y_true_columns": valid_true_columns,
                    "y_pred_columns": valid_pred_columns,
                    "true_data_points": len(y_true),
                    "pred_data_points": len(y_pred),
                    "create_time": datetime.now().isoformat(),
                },
                "view_info": {
                    "type": "prediction_line_comparison",
                    "title": title,
                    "true_columns": valid_true_columns,
                    "pred_columns": valid_pred_columns,
                    "total_series": len(valid_true_columns) + len(valid_pred_columns),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 确保所有数据都可以JSON序列化
            output_data = ensure_json_serializable(output_data)

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"预测折线对比图数据创建成功: {len(valid_true_columns)}个真实值列, {len(valid_pred_columns)}个预测值列",
                saved_output,
            )

        except Exception as e:
            error_msg = f"预测折线对比图数据创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_prediction_scatter_cross(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建预测散点交叉图数据
        """
        try:
            # 获取输入数据
            y_true = input_data.get("y_true")
            y_pred = input_data.get("y_pred")

            if y_true is None or y_pred is None:
                return False, "缺少必要的输入数据: y_true 或 y_pred", {}

            # 转换为DataFrame
            if not isinstance(y_true, pd.DataFrame):
                y_true = pd.DataFrame(y_true)
            if not isinstance(y_pred, pd.DataFrame):
                y_pred = pd.DataFrame(y_pred)

            # 获取配置参数
            y_true_target_column = self.get_config_value("y_true_target_column", "")
            y_pred_target_column = self.get_config_value("y_pred_target_column", "")
            title = self.get_config_value("title", "预测散点交叉图")
            show_diagonal = self.get_config_value("show_diagonal", True)
            point_size = self.get_config_value("point_size", 6)

            # 验证目标列
            if not y_true_target_column:
                y_true_target_column = y_true.select_dtypes(
                    include=[np.number]
                ).columns.tolist()
            if not y_pred_target_column:
                y_pred_target_column = y_pred.select_dtypes(
                    include=[np.number]
                ).columns.tolist()

            # 验证列是否存在
            valid_true_columns = [
                col for col in y_true.columns if col in y_true_target_column
            ]
            valid_pred_columns = [
                col for col in y_pred.columns if col in y_pred_target_column
            ]
            print(
                y_true,
                y_pred,
                valid_true_columns,
                valid_pred_columns,
                "12313123131321321312312",
            )

            if not valid_true_columns:
                return False, "没有找到有效的真实值列", {}

            if not valid_pred_columns:
                return False, "没有找到有效的预测值列", {}

            self.log(
                f"创建预测散点交叉图: 真实值列{valid_true_columns}, 预测值列{valid_pred_columns}"
            )

            # 准备图表数据
            chart_data = {
                "title": title,
                "xAxis": {"name": "真实值", "type": "value"},
                "yAxis": {"name": "预测值", "type": "value"},
                "series": [],
                "legend": [],
                "tooltip": {"trigger": "item", "formatter": "{a}<br/>{b}: ({c})"},
                "grid": {"left": "10%", "right": "10%", "bottom": "10%", "top": "15%"},
                "toolbox": {
                    "feature": {
                        "dataZoom": {"yAxisIndex": "none"},
                        "restore": {},
                        "saveAsImage": {},
                    }
                },
            }

            # 计算数据范围用于对角线
            all_true_values = []
            all_pred_values = []

            # 为每对真实值-预测值列创建散点系列
            for i, true_col in enumerate(valid_true_columns):
                if i < len(valid_pred_columns):
                    pred_col = valid_pred_columns[i]

                    # 获取有效数据（去除NaN）
                    true_values = y_true[true_col].dropna()
                    pred_values = y_pred[pred_col].dropna()

                    # 确保两个序列长度一致
                    min_len = min(len(true_values), len(pred_values))
                    if min_len > 0:
                        true_values = true_values.iloc[:min_len]
                        pred_values = pred_values.iloc[:min_len]

                        # 准备散点数据
                        scatter_data = []
                        for j in range(len(true_values)):
                            scatter_data.append(
                                [float(true_values.iloc[j]), float(pred_values.iloc[j])]
                            )

                        # 添加散点系列
                        series_data = {
                            "name": f"{true_col} vs {pred_col}",
                            "type": "scatter",
                            "data": scatter_data,
                            "symbolSize": point_size,
                            "itemStyle": {
                                "color": f"rgba({50 + i * 50}, {100 + i * 30}, {200 - i * 20}, 0.7)"
                            },
                            "emphasis": {
                                "itemStyle": {"borderColor": "#333", "borderWidth": 2}
                            },
                        }
                        chart_data["series"].append(series_data)
                        chart_data["legend"].append(f"{true_col} vs {pred_col}")

                        # 收集所有值用于计算范围
                        all_true_values.extend(true_values.tolist())
                        all_pred_values.extend(pred_values.tolist())

            # 添加对角线（理想预测线）
            if show_diagonal and all_true_values and all_pred_values:
                min_val = min(min(all_true_values), min(all_pred_values))
                max_val = max(max(all_true_values), max(all_pred_values))

                diagonal_series = {
                    "name": "理想预测线",
                    "type": "line",
                    "data": [[min_val, min_val], [max_val, max_val]],
                    "lineStyle": {"color": "#ff4d4f", "type": "dashed", "width": 2},
                    "symbol": "none",
                    "silent": True,
                }
                chart_data["series"].append(diagonal_series)
                chart_data["legend"].append("理想预测线")

            # 计算评估指标
            metrics = {}
            for i, true_col in enumerate(valid_true_columns):
                if i < len(valid_pred_columns):
                    pred_col = valid_pred_columns[i]

                    # 获取有效数据（去除NaN）
                    true_values = y_true[true_col].dropna()
                    pred_values = y_pred[pred_col].dropna()

                    # 确保两个序列长度一致
                    min_len = min(len(true_values), len(pred_values))
                    if min_len > 0:
                        true_values = true_values.iloc[:min_len]
                        pred_values = pred_values.iloc[:min_len]

                        # 计算评估指标
                        mae = np.mean(np.abs(true_values - pred_values))
                        mse = np.mean((true_values - pred_values) ** 2)
                        rmse = np.sqrt(mse)

                        # 计算R²
                        ss_res = np.sum((true_values - pred_values) ** 2)
                        ss_tot = np.sum((true_values - np.mean(true_values)) ** 2)
                        r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

                        # 计算相关系数
                        correlation = (
                            np.corrcoef(true_values, pred_values)[0, 1]
                            if len(true_values) > 1
                            else 0
                        )

                        metrics[f"{true_col}_vs_{pred_col}"] = {
                            "mae": float(mae),
                            "mse": float(mse),
                            "rmse": float(rmse),
                            "r2": float(r2),
                            "correlation": float(correlation),
                            "data_points": int(min_len),
                        }

            # 准备输出数据
            output_data = {
                "chart_type": "prediction_scatter_cross",
                "chart_data": chart_data,
                "metrics": metrics,
                "chart_info": {
                    "type": "prediction_scatter_cross",
                    "title": title,
                    "y_true_columns": valid_true_columns,
                    "y_pred_columns": valid_pred_columns,
                    "show_diagonal": show_diagonal,
                    "point_size": point_size,
                    "true_data_points": len(y_true),
                    "pred_data_points": len(y_pred),
                    "create_time": datetime.now().isoformat(),
                },
                "view_info": {
                    "type": "prediction_scatter_cross",
                    "title": title,
                    "true_columns": valid_true_columns,
                    "pred_columns": valid_pred_columns,
                    "total_series": len(valid_true_columns),
                    "show_diagonal": show_diagonal,
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 确保所有数据都可以JSON序列化
            output_data = ensure_json_serializable(output_data)

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"预测散点交叉图数据创建成功: {len(valid_true_columns)}个真实值列, {len(valid_pred_columns)}个预测值列",
                saved_output,
            )

        except Exception as e:
            error_msg = f"预测散点交叉图数据创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_loss_curve(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建损失曲线图
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少损失曲线数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "损失曲线数据必须是DataFrame", {}

            # 验证数据格式
            if len(df.columns) < 2:
                return False, "损失曲线数据必须至少包含两列（epoch和loss）", {}

            # 获取列名
            epoch_column = df.columns[0]  # 第一列作为epoch
            loss_column = df.columns[1]  # 第二列作为loss

            # 验证数据类型
            if not pd.api.types.is_numeric_dtype(df[epoch_column]):
                return False, f"epoch列 '{epoch_column}' 必须是数值类型", {}

            if not pd.api.types.is_numeric_dtype(df[loss_column]):
                return False, f"loss列 '{loss_column}' 必须是数值类型", {}

            # 获取配置参数
            title = self.get_config_value("title", "训练损失曲线")

            self.log(f"创建损失曲线图: {epoch_column} vs {loss_column}")

            # 准备图表数据
            chart_data = {
                "epochs": df[epoch_column].tolist(),
                "losses": df[loss_column].tolist(),
                "epoch_column": epoch_column,
                "loss_column": loss_column,
                "title": title,
                "total_epochs": len(df),
                "min_loss": float(df[loss_column].min()),
                "max_loss": float(df[loss_column].max()),
                "final_loss": float(df[loss_column].iloc[-1]) if len(df) > 0 else None,
            }

            # 准备输出数据
            output_data = {
                "chart_type": "loss_curve",
                "chart_data": chart_data,
                "view_info": {
                    "type": "loss_curve",
                    "title": title,
                    "epoch_column": epoch_column,
                    "loss_column": loss_column,
                    "total_epochs": len(df),
                    "min_loss": float(df[loss_column].min()),
                    "max_loss": float(df[loss_column].max()),
                    "final_loss": (
                        float(df[loss_column].iloc[-1]) if len(df) > 0 else None
                    ),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 确保所有数据都可以JSON序列化
            output_data = ensure_json_serializable(output_data)

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"损失曲线图数据创建成功: {len(df)}个epoch",
                saved_output,
            )

        except Exception as e:
            error_msg = f"损失曲线图数据创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_roc_curve(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建ROC曲线图，自动适配二分类和多分类
        """
        try:
            # 获取输入数据
            y_true_df = input_data.get("y_true")
            y_pred_df = input_data.get("y_pred")

            if y_true_df is None or y_pred_df is None:
                return False, "缺少必要的输入数据: y_true 和 y_pred", {}

            # 获取配置参数
            title = self.get_config_value("title", "ROC曲线")
            show_auc = self.get_config_value("show_auc", True)
            show_diagonal = self.get_config_value("show_diagonal", True)
            line_width = self.get_config_value("line_width", 2)

            # 转换为numpy数组
            if isinstance(y_true_df, pd.DataFrame):
                y_true = y_true_df.iloc[:, 0].values
            else:
                y_true = np.array(y_true_df)

            if isinstance(y_pred_df, pd.DataFrame):
                y_pred = y_pred_df.values
            else:
                y_pred = np.array(y_pred_df)

            # 确保y_pred是二维数组
            if y_pred.ndim == 1:
                y_pred = y_pred.reshape(-1, 1)

            # 获取唯一类别
            classes = np.unique(y_true)
            n_classes = len(classes)

            # 创建图表数据
            chart_data = []

            if n_classes == 2:
                # 二分类情况
                # 如果y_pred只有一列，假设是正类的概率
                if y_pred.shape[1] == 1:
                    y_score = y_pred[:, 0]
                else:
                    # 如果有两列，取第二列作为正类概率
                    y_score = y_pred[:, 1] if y_pred.shape[1] > 1 else y_pred[:, 0]

                # 计算ROC曲线
                fpr, tpr, _ = roc_curve(y_true, y_score)
                roc_auc = auc(fpr, tpr)

                # 添加到图表数据
                chart_data.append(
                    {
                        "name": (
                            f"ROC曲线 (AUC = {roc_auc:.3f})" if show_auc else "ROC曲线"
                        ),
                        "x": fpr.tolist(),
                        "y": tpr.tolist(),
                        "type": "scatter",
                        "mode": "lines",
                        "line": {"width": line_width, "color": "#1f77b4"},
                        "auc": float(roc_auc),
                    }
                )

            else:
                # 多分类情况
                # 二值化标签
                y_true_bin = label_binarize(y_true, classes=classes)

                # 如果y_pred的列数与类别数不匹配，尝试调整
                if y_pred.shape[1] != n_classes:
                    if y_pred.shape[1] == 1:
                        # 如果只有一列，检查是否为类别标签
                        pred_values = y_pred[:, 0]
                        unique_pred_values = np.unique(pred_values)

                        # 如果预测值都是整数且在类别范围内，可能是类别标签
                        if np.all(np.equal(np.mod(pred_values, 1), 0)) and np.all(
                            np.isin(unique_pred_values, classes)
                        ):
                            # 将类别标签转换为one-hot编码概率
                            y_pred_proba = np.zeros((len(pred_values), n_classes))
                            for i, class_val in enumerate(classes):
                                y_pred_proba[pred_values == class_val, i] = 1.0
                            y_pred = y_pred_proba
                        else:
                            # 如果不是类别标签，返回更详细的错误信息
                            return (
                                False,
                                f"多分类ROC曲线需要每个类别的预测概率。当前输入只有1列，且不是有效的类别标签。"
                                f"请提供{n_classes}列的预测概率，或确保输入是有效的类别标签（{classes}）",
                                {},
                            )
                    else:
                        # 截取或填充到匹配的列数
                        if y_pred.shape[1] > n_classes:
                            y_pred = y_pred[:, :n_classes]
                        else:
                            # 如果列数不足，返回错误
                            return (
                                False,
                                f"预测概率列数({y_pred.shape[1]})与类别数({n_classes})不匹配，需要{n_classes}列",
                                {},
                            )

                # 计算每个类别的ROC曲线
                colors = [
                    "#1f77b4",
                    "#ff7f0e",
                    "#2ca02c",
                    "#d62728",
                    "#9467bd",
                    "#8c564b",
                    "#e377c2",
                    "#7f7f7f",
                    "#bcbd22",
                    "#17becf",
                ]

                for i in range(n_classes):
                    fpr, tpr, _ = roc_curve(y_true_bin[:, i], y_pred[:, i])
                    roc_auc = auc(fpr, tpr)

                    color = colors[i % len(colors)]
                    class_name = f"类别 {classes[i]}"

                    chart_data.append(
                        {
                            "name": (
                                f"{class_name} (AUC = {roc_auc:.3f})"
                                if show_auc
                                else class_name
                            ),
                            "x": fpr.tolist(),
                            "y": tpr.tolist(),
                            "type": "scatter",
                            "mode": "lines",
                            "line": {"width": line_width, "color": color},
                            "auc": float(roc_auc),
                            "class": int(classes[i]),
                        }
                    )

                # 计算宏平均ROC
                all_fpr = np.unique(
                    np.concatenate(
                        [
                            roc_curve(y_true_bin[:, i], y_pred[:, i])[0]
                            for i in range(n_classes)
                        ]
                    )
                )
                mean_tpr = np.zeros_like(all_fpr)

                for i in range(n_classes):
                    fpr, tpr, _ = roc_curve(y_true_bin[:, i], y_pred[:, i])
                    mean_tpr += np.interp(all_fpr, fpr, tpr)

                mean_tpr /= n_classes
                mean_auc = auc(all_fpr, mean_tpr)

                chart_data.append(
                    {
                        "name": (
                            f"宏平均 (AUC = {mean_auc:.3f})" if show_auc else "宏平均"
                        ),
                        "x": all_fpr.tolist(),
                        "y": mean_tpr.tolist(),
                        "type": "scatter",
                        "mode": "lines",
                        "line": {
                            "width": line_width + 1,
                            "color": "#000000",
                            "dash": "dash",
                        },
                        "auc": float(mean_auc),
                        "is_macro_avg": True,
                    }
                )

            # 添加对角线（随机分类器）
            if show_diagonal:
                chart_data.append(
                    {
                        "name": "随机分类器",
                        "x": [0, 1],
                        "y": [0, 1],
                        "type": "scatter",
                        "mode": "lines",
                        "line": {"width": 1, "color": "#999999", "dash": "dot"},
                        "showlegend": True,
                    }
                )

            # 创建前端期望的数据格式
            chart_data_formatted = {
                "title": title,
                "is_multiclass": n_classes > 2,
                "show_diagonal": show_diagonal,
            }

            if n_classes == 2:
                # 二分类数据格式
                binary_data = chart_data[0]  # 第一个是ROC曲线数据
                chart_data_formatted.update(
                    {
                        "fpr": binary_data["x"],
                        "tpr": binary_data["y"],
                        "auc": binary_data["auc"],
                    }
                )
            else:
                # 多分类数据格式
                class_fprs = {}
                class_tprs = {}
                class_aucs = {}
                class_names = []

                for data in chart_data:
                    if "class" in data:  # 排除宏平均和对角线
                        class_name = f"类别 {data['class']}"
                        class_names.append(class_name)
                        class_fprs[class_name] = data["x"]
                        class_tprs[class_name] = data["y"]
                        class_aucs[class_name] = data["auc"]

                # 找到宏平均数据
                macro_avg_data = next(
                    (d for d in chart_data if d.get("is_macro_avg")), None
                )
                if macro_avg_data:
                    chart_data_formatted.update(
                        {
                            "fpr": macro_avg_data["x"],
                            "tpr": macro_avg_data["y"],
                            "auc": macro_avg_data["auc"],
                        }
                    )

                chart_data_formatted.update(
                    {
                        "class_names": class_names,
                        "class_fprs": class_fprs,
                        "class_tprs": class_tprs,
                        "class_aucs": class_aucs,
                    }
                )

            # 创建输出数据
            output_data = {
                "chart_type": "roc_curve",
                "chart_data": chart_data_formatted,
                "view_info": {
                    "type": "roc_curve",
                    "title": title,
                    "n_classes": int(n_classes),
                    "classification_type": "binary" if n_classes == 2 else "multiclass",
                    "classes": classes.tolist(),
                    "show_auc": show_auc,
                    "show_diagonal": show_diagonal,
                    "line_width": line_width,
                    "sample_count": len(y_true),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 确保所有数据都可以JSON序列化
            output_data = ensure_json_serializable(output_data)

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            classification_type = (
                "二分类" if n_classes == 2 else f"多分类({n_classes}类)"
            )
            return (
                True,
                f"ROC曲线创建成功: {classification_type}, {len(y_true)}个样本",
                saved_output,
            )

        except Exception as e:
            error_msg = f"ROC曲线创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_explained_variance_ratio(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建主成分方差解释率图（柱状图），支持 PCA、PLS、FA 模型。
        PLS 为有监督，其它为无监督，采用 isinstance 进行模型类型判断。
        """
        try:
            model = input_data.get("model")
            X_data = input_data.get("X_data")
            y_data = input_data.get("y_data")

            if model is None:
                return False, "缺少输入模型", {}
            if X_data is None:
                return False, "缺少输入数据", {}
            if isinstance(model, PLSRegression):
                if y_data is None:
                    return False, "PLS 需要目标数据Y用于计算R²", {}

            title = self.get_config_value("title", "主成分方差解释率")
            show_cumulative = self.get_config_value("show_cumulative", True)
            color_scheme = self.get_config_value("color_scheme", "default")

            explained_variance_ratio = None
            model_type = None
            explained_variance_ratio_y = None
            max_components = getattr(model, "n_components_", None) or getattr(model, "n_components", None)  # 兼容不同模型

            # 计算各模型的 r² 与累积 r²（不标准化、不重新拟合）
            if isinstance(model, PCA):
                explained_variance_ratio = np.array(
                    getattr(model, "explained_variance_ratio_", []), dtype=float
                )
                model_type = "PCA"
            elif isinstance(model, FactorAnalysis):
                if (
                    hasattr(model, "loadings_")
                    and getattr(model, "loadings_", None) is not None
                ):
                    loadings = np.asarray(model.loadings_)
                    contrib = np.sum(loadings**2, axis=0)
                    total = float(np.sum(contrib))
                    if total > 0 and np.isfinite(total):
                        explained_variance_ratio = contrib / total
                    else:
                        explained_variance_ratio = np.ones(loadings.shape[1]) / max(
                            loadings.shape[1], 1
                        )
                    model_type = "FA"
                else:
                    return False, "因子分析模型缺少 loadings_ 属性", {}
            elif isinstance(model, PLSRegression):
                model_type = "PLS"
                if y_data is None:
                    return False, "PLS 需要目标数据Y用于计算R²", {}
                X = np.asarray(X_data)
                Y = np.asarray(y_data)
                if Y.ndim == 1:
                    Y = Y.reshape(-1, 1)
                if not hasattr(model, "x_scores_") or not hasattr(model, "x_loadings_"):
                    return False, "PLS 模型缺少 x_scores_ 或 x_loadings_ 属性", {}
                T = np.asarray(model.x_scores_)
                # 如当前可视化数据与训练数据行数不一致，则使用transform(X)计算对应的scores
                if T.shape[0] != X.shape[0]:
                    try:
                        T = np.asarray(model.transform(X))
                    except Exception:
                        T = np.asarray(model.x_scores_)
                P = np.asarray(model.x_loadings_)
                Q = (
                    np.asarray(getattr(model, "y_loadings_", None))
                    if hasattr(model, "y_loadings_") and getattr(model, "y_loadings_", None) is not None
                    else None
                )
                # 反缩放所需的均值与标准差（PLSRegression(scale=True)会在fit时保存这些属性）
                x_mean = getattr(model, "x_mean_", None)
                x_std = getattr(model, "x_std_", None)
                y_mean = getattr(model, "y_mean_", None)
                y_std = getattr(model, "y_std_", None)
                n_total = T.shape[1]
                n_loop = min(max_components if isinstance(max_components, int) else n_total, n_total)
                cumulative_r2x = []
                marginal_r2x = []
                cumulative_r2y = []
                marginal_r2y = []
                for k in range(1, n_loop + 1):
                    # 重构 X（缩放空间）：X_hat_scaled_k = T_k P_k^T
                    X_hat_scaled_k = T[:, :k] @ P[:, :k].T
                    # 反缩放到原始尺度
                    X_hat_k = (
                        X_hat_scaled_k * x_std + x_mean
                        if x_mean is not None and x_std is not None
                        else X_hat_scaled_k
                    )
                    # 过滤NaN：仅在有效行上计算R²X
                    mask_x_true = np.all(np.isfinite(X), axis=1)
                    mask_x_pred = np.all(np.isfinite(X_hat_k), axis=1)
                    mask_x = mask_x_true & mask_x_pred
                    if np.sum(mask_x) >= 2:
                        r2x_k = float(skl_r2_score(X[mask_x], X_hat_k[mask_x], multioutput="variance_weighted"))
                        # 合理化范围，避免异常显示
                        r2x_k = max(-1.0, min(1.0, r2x_k))
                    else:
                        r2x_k = 0.0
                    cumulative_r2x.append(r2x_k)
                    marginal_r2x.append(
                        r2x_k if k == 1 else cumulative_r2x[-1] - cumulative_r2x[-2]
                    )
                    # 重构 Y（缩放空间）：Y_hat_scaled_k = T_k Q_k^T（若存在Q）
                    if Q is not None:
                        Y_hat_scaled_k = T[:, :k] @ Q[:, :k].T
                        Y_hat_k = (
                            Y_hat_scaled_k * y_std + y_mean
                            if y_mean is not None and y_std is not None
                            else Y_hat_scaled_k
                        )
                        # 过滤NaN：仅在有效行上计算R²Y
                        mask_y_true = np.all(np.isfinite(Y), axis=1)
                        mask_y_pred = np.all(np.isfinite(Y_hat_k), axis=1)
                        mask_y = mask_y_true & mask_y_pred
                        if np.sum(mask_y) >= 2:
                            r2y_k = float(skl_r2_score(Y[mask_y], Y_hat_k[mask_y], multioutput="variance_weighted"))
                            # 合理化范围，避免异常显示
                            r2y_k = max(-1.0, min(1.0, r2y_k))
                        else:
                            r2y_k = 0.0
                        cumulative_r2y.append(r2y_k)
                        marginal_r2y.append(
                            r2y_k if k == 1 else cumulative_r2y[-1] - cumulative_r2y[-2]
                        )
                explained_variance_ratio = np.array(marginal_r2x, dtype=float)
                explained_variance_ratio_y = (
                    np.array(marginal_r2y, dtype=float) if len(marginal_r2y) else None
                )
            else:
                return False, f"不支持的模型类型: {type(model).__name__}", {}

            explained_variance_ratio = np.array(explained_variance_ratio, dtype=float)
            max_components_effective = (
                max_components if isinstance(max_components, int) else len(explained_variance_ratio)
            )
            if len(explained_variance_ratio) > max_components_effective:
                explained_variance_ratio = explained_variance_ratio[:max_components_effective]
            cumulative_ratio = np.cumsum(explained_variance_ratio)
            components = [f"PC{i+1}" for i in range(len(explained_variance_ratio))]

            # 统计X侧信息与组件详情
            total_explained = float(cumulative_ratio[-1]) if len(cumulative_ratio) else 0.0
            avg_ratio = float(np.mean(explained_variance_ratio)) if len(explained_variance_ratio) else 0.0
            max_ratio = float(np.max(explained_variance_ratio)) if len(explained_variance_ratio) else 0.0
            min_ratio = float(np.min(explained_variance_ratio)) if len(explained_variance_ratio) else 0.0
            component_details = [
                {
                    "component": components[i],
                    "ratio": float(explained_variance_ratio[i]),
                    "cumulative": (
                        float(cumulative_ratio[i]) if show_cumulative else None
                    ),
                }
                for i in range(len(explained_variance_ratio))
            ]
            # 推荐阈值占位（与前端结构保持一致）
            thresholds = {
                "variance_thresholds": {
                    "0.80": next((i+1 for i, v in enumerate(cumulative_ratio) if v >= 0.80), None),
                    "0.90": next((i+1 for i, v in enumerate(cumulative_ratio) if v >= 0.90), None),
                }
            }

            # r²贡献与累计：PCA/FA使用解释率；PLS使用Y的边际/累计
            r2_contributions = None
            cumulative_r2 = None
            r2_score = None
            if model_type in ("PCA", "FA"):
                r2_contributions = explained_variance_ratio.copy()
                cumulative_r2 = np.cumsum(r2_contributions)
            elif model_type == "PLS" and explained_variance_ratio_y is not None:
                r2_contributions = np.array(explained_variance_ratio_y, dtype=float)
                cumulative_r2 = np.cumsum(r2_contributions)
                r2_score = float(cumulative_r2[-1]) if len(cumulative_r2) else None

            # 计算 Y 的累计与统计（若存在）
            cumulative_ratio_y = None
            total_explained_y = None
            avg_ratio_y = None
            max_ratio_y = None
            min_ratio_y = None
            component_details_y = None
            if explained_variance_ratio_y is not None:
                explained_variance_ratio_y = np.array(explained_variance_ratio_y, dtype=float)
                if len(explained_variance_ratio_y) > max_components:
                    explained_variance_ratio_y = explained_variance_ratio_y[:max_components]
                cumulative_ratio_y = np.cumsum(explained_variance_ratio_y)
                total_explained_y = (
                    float(cumulative_ratio_y[-1]) if len(cumulative_ratio_y) else 0.0
                )
                avg_ratio_y = (
                    float(np.mean(explained_variance_ratio_y))
                    if len(explained_variance_ratio_y)
                    else 0.0
                )
                max_ratio_y = (
                    float(np.max(explained_variance_ratio_y))
                    if len(explained_variance_ratio_y)
                    else 0.0
                )
                min_ratio_y = (
                    float(np.min(explained_variance_ratio_y))
                    if len(explained_variance_ratio_y)
                    else 0.0
                )
                component_details_y = [
                    {
                        "component": components[i],
                        "ratio": float(explained_variance_ratio_y[i]),
                        "cumulative": (
                            float(cumulative_ratio_y[i]) if show_cumulative else None
                        ),
                    }
                    for i in range(len(explained_variance_ratio_y))
                ]

            output_data = {
                "chart_type": "explained_variance_ratio",
                "chart_data": {
                    "components": components,
                    "explained_variance_ratio": explained_variance_ratio.tolist(),
                    "cumulative_ratio": (
                        cumulative_ratio.tolist() if show_cumulative else None
                    ),
                    "explained_variance_ratio_y": (
                        explained_variance_ratio_y.tolist()
                        if explained_variance_ratio_y is not None
                        else None
                    ),
                    "cumulative_ratio_y": (
                        cumulative_ratio_y.tolist()
                        if (show_cumulative and cumulative_ratio_y is not None)
                        else None
                    ),
                    "r2_contributions": (
                        r2_contributions.tolist()
                        if r2_contributions is not None
                        else None
                    ),
                    "cumulative_r2": (
                        cumulative_r2.tolist()
                        if (show_cumulative and cumulative_r2 is not None)
                        else None
                    ),
                    "r2_score": r2_score,
                    "model_type": model_type,
                    "total_variance_explained": total_explained,
                    "total_variance_explained_y": total_explained_y,
                    "n_components": len(explained_variance_ratio),
                    "statistics": {
                        "total_variance_explained": total_explained,
                        "avg_ratio": avg_ratio,
                        "max_ratio": max_ratio,
                        "min_ratio": min_ratio,
                        "r2_score": r2_score,
                    },
                    "statistics_y": (
                        {
                            "total_variance_explained": total_explained_y,
                            "avg_ratio": avg_ratio_y,
                            "max_ratio": max_ratio_y,
                            "min_ratio": min_ratio_y,
                        }
                        if explained_variance_ratio_y is not None
                        else None
                    ),
                    "component_details": component_details,
                    "component_details_y": component_details_y,
                },
                "view_info": {
                    "type": "explained_variance_ratio",
                    "title": title,
                    "model_type": model_type,
                    "n_components": len(explained_variance_ratio),
                    "show_cumulative": show_cumulative,
                    "color_scheme": color_scheme,
                    "create_time": datetime.now().isoformat(),
                    "recommendation_thresholds": thresholds,
                },
            }

            output_data = ensure_json_serializable(output_data)
            saved_output = self.save_outputs(output_data)

            msg = (
                f"主成分方差解释率图创建成功: {model_type}, {len(explained_variance_ratio)} 个成分, "
                f"总解释方差: {cumulative_ratio[-1]:.1%}"
                if len(cumulative_ratio)
                else "主成分方差解释率图创建成功"
            )
            return True, msg, saved_output

        except Exception as e:
            error_msg = f"主成分方差解释率图创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _get_color_scheme(self, scheme_name: str) -> List[str]:
        color_schemes = {
            "default": ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"],
            "blue": ["#1f77b4", "#87ceeb", "#4169e1", "#0000ff", "#6495ed"],
            "green": ["#2ca02c", "#90ee90", "#32cd32", "#228b22", "#00ff00"],
            "orange": ["#ff7f0e", "#ffa500", "#ff8c00", "#ff6347", "#ffd700"],
            "purple": ["#9467bd", "#dda0dd", "#9370db", "#8a2be2", "#da70d6"],
        }
        return color_schemes.get(scheme_name, color_schemes["default"])
