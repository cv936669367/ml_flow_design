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
            if self.node_type == "bar_chart":
                return self._create_bar_chart(prepared_input)
            elif self.node_type == "line_chart":
                return self._create_line_chart(prepared_input)
            elif self.node_type == "scatter_plot":
                return self._create_scatter_plot(prepared_input)
            elif self.node_type == "histogram":
                return self._create_histogram(prepared_input)
            elif self.node_type == "box_plot":
                return self._create_box_plot(prepared_input)
            elif self.node_type == "heatmap":
                return self._create_heatmap(prepared_input)
            elif self.node_type == "pie_chart":
                return self._create_pie_chart(prepared_input)
            elif self.node_type == "correlation_matrix":
                return self._create_correlation_matrix(prepared_input)
            elif self.node_type == "relationship_heatmap":
                return self._create_correlation_matrix(prepared_input)
            elif self.node_type == "distribution_plot":
                return self._create_distribution_plot(prepared_input)
            elif self.node_type == "pair_plot":
                return self._create_pair_plot(prepared_input)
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

    def _save_matplotlib_figure(self, fig, filename_prefix: str) -> str:
        """
        保存matplotlib图形为base64字符串
        """
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=300, bbox_inches="tight")
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close(fig)
        return f"data:image/png;base64,{image_base64}"

    def _save_plotly_figure(self, fig, filename_prefix: str) -> str:
        """
        保存plotly图形为HTML字符串
        """
        html_str = fig.to_html(include_plotlyjs="cdn")
        return html_str

    def _create_bar_chart(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建柱状图
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            x_column = self.get_config_value("x_column", "")
            y_column = self.get_config_value("y_column", "")
            title = self.get_config_value("title", "柱状图")
            color_column = self.get_config_value("color_column", "")
            chart_library = self.get_config_value("chart_library", "plotly")

            if not x_column or x_column not in df.columns:
                return False, "必须指定有效的X轴列", {}

            if not y_column or y_column not in df.columns:
                return False, "必须指定有效的Y轴列", {}

            self.log(f"创建柱状图: {x_column} vs {y_column}")

            # 创建图表
            if chart_library == "plotly":
                fig = px.bar(
                    df,
                    x=x_column,
                    y=y_column,
                    color=(
                        color_column
                        if color_column and color_column in df.columns
                        else None
                    ),
                    title=title,
                )
                chart_html = self._save_plotly_figure(fig, "bar_chart")
                chart_type = "html"
            else:
                # matplotlib
                fig, ax = plt.subplots(figsize=(10, 6))
                if color_column and color_column in df.columns:
                    # 分组柱状图
                    df_grouped = (
                        df.groupby([x_column, color_column])[y_column].sum().unstack()
                    )
                    df_grouped.plot(kind="bar", ax=ax)
                else:
                    df.plot(x=x_column, y=y_column, kind="bar", ax=ax)

                ax.set_title(title)
                ax.set_xlabel(x_column)
                ax.set_ylabel(y_column)
                plt.xticks(rotation=45)
                plt.tight_layout()

                chart_html = self._save_matplotlib_figure(fig, "bar_chart")
                chart_type = "base64"

            # 准备输出数据
            output_data = {
                "chart": chart_html,
                "chart_type": chart_type,
                "chart_info": {
                    "type": "bar_chart",
                    "title": title,
                    "x_column": x_column,
                    "y_column": y_column,
                    "color_column": color_column,
                    "library": chart_library,
                    "data_points": len(df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"柱状图创建成功: {x_column} vs {y_column}", saved_output

        except Exception as e:
            error_msg = f"柱状图创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_line_chart(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建折线图
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            x_column = self.get_config_value("x_column", "")
            y_columns_config = self.get_config_value("y_columns", "")
            title = self.get_config_value("title", "折线图")
            chart_library = self.get_config_value("chart_library", "plotly")

            if not x_column or x_column not in df.columns:
                return False, "必须指定有效的X轴列", {}

            # 解析Y轴列 - 处理字符串和列表两种情况
            if y_columns_config:
                if isinstance(y_columns_config, list):
                    y_columns = [str(col).strip() for col in y_columns_config]
                elif isinstance(y_columns_config, str):
                    y_columns = [col.strip() for col in y_columns_config.split(",")]
                else:
                    y_columns = [
                        str(col).strip() for col in str(y_columns_config).split(",")
                    ]
                y_columns = [col for col in y_columns if col and col in df.columns]
            else:
                # 使用除X轴外的所有数值列
                y_columns = df.select_dtypes(include=[np.number]).columns.tolist()
                if x_column in y_columns:
                    y_columns.remove(x_column)

            if not y_columns:
                return False, "没有找到有效的Y轴列", {}

            self.log(f"创建折线图: {x_column} vs {y_columns}")

            # 创建图表
            if chart_library == "plotly":
                fig = go.Figure()

                for y_col in y_columns:
                    fig.add_trace(
                        go.Scatter(
                            x=df[x_column],
                            y=df[y_col],
                            mode="lines+markers",
                            name=y_col,
                        )
                    )

                fig.update_layout(title=title, xaxis_title=x_column, yaxis_title="值")

                chart_html = self._save_plotly_figure(fig, "line_chart")
                chart_type = "html"
            else:
                # matplotlib
                fig, ax = plt.subplots(figsize=(10, 6))

                for y_col in y_columns:
                    ax.plot(df[x_column], df[y_col], marker="o", label=y_col)

                ax.set_title(title)
                ax.set_xlabel(x_column)
                ax.set_ylabel("值")
                ax.legend()
                plt.xticks(rotation=45)
                plt.tight_layout()

                chart_html = self._save_matplotlib_figure(fig, "line_chart")
                chart_type = "base64"

            # 准备输出数据
            output_data = {
                "chart": chart_html,
                "chart_type": chart_type,
                "chart_info": {
                    "type": "line_chart",
                    "title": title,
                    "x_column": x_column,
                    "y_columns": y_columns,
                    "library": chart_library,
                    "data_points": len(df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"折线图创建成功: {len(y_columns)}条线", saved_output

        except Exception as e:
            error_msg = f"折线图创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_scatter_plot(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建散点图
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            x_column = self.get_config_value("x_column", "")
            y_column = self.get_config_value("y_column", "")
            size_column = self.get_config_value("size_column", "")
            color_column = self.get_config_value("color_column", "")
            title = self.get_config_value("title", "散点图")
            chart_library = self.get_config_value("chart_library", "plotly")

            if not x_column or x_column not in df.columns:
                return False, "必须指定有效的X轴列", {}

            if not y_column or y_column not in df.columns:
                return False, "必须指定有效的Y轴列", {}

            self.log(f"创建散点图: {x_column} vs {y_column}")

            # 创建图表
            if chart_library == "plotly":
                fig = px.scatter(
                    df,
                    x=x_column,
                    y=y_column,
                    size=(
                        size_column
                        if size_column and size_column in df.columns
                        else None
                    ),
                    color=(
                        color_column
                        if color_column and color_column in df.columns
                        else None
                    ),
                    title=title,
                )

                chart_html = self._save_plotly_figure(fig, "scatter_plot")
                chart_type = "html"
            else:
                # matplotlib
                fig, ax = plt.subplots(figsize=(10, 6))

                scatter_kwargs = {"alpha": 0.6}

                if size_column and size_column in df.columns:
                    scatter_kwargs["s"] = df[size_column] * 10

                if color_column and color_column in df.columns:
                    scatter = ax.scatter(
                        df[x_column], df[y_column], c=df[color_column], **scatter_kwargs
                    )
                    plt.colorbar(scatter)
                else:
                    ax.scatter(df[x_column], df[y_column], **scatter_kwargs)

                ax.set_title(title)
                ax.set_xlabel(x_column)
                ax.set_ylabel(y_column)
                plt.tight_layout()

                chart_html = self._save_matplotlib_figure(fig, "scatter_plot")
                chart_type = "base64"

            # 准备输出数据
            output_data = {
                "chart": chart_html,
                "chart_type": chart_type,
                "chart_info": {
                    "type": "scatter_plot",
                    "title": title,
                    "x_column": x_column,
                    "y_column": y_column,
                    "size_column": size_column,
                    "color_column": color_column,
                    "library": chart_library,
                    "data_points": len(df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"散点图创建成功: {len(df)}个数据点", saved_output

        except Exception as e:
            error_msg = f"散点图创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_histogram(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建直方图
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            column = self.get_config_value("column", "")
            bins = int(self.get_config_value("bins", 30))
            title = self.get_config_value("title", "直方图")
            chart_library = self.get_config_value("chart_library", "plotly")

            if not column or column not in df.columns:
                return False, "必须指定有效的列", {}

            if not pd.api.types.is_numeric_dtype(df[column]):
                return False, "指定的列必须是数值类型", {}

            self.log(f"创建直方图: {column}")

            # 创建图表
            if chart_library == "plotly":
                fig = px.histogram(df, x=column, nbins=bins, title=title)

                chart_html = self._save_plotly_figure(fig, "histogram")
                chart_type = "html"
            else:
                # matplotlib
                fig, ax = plt.subplots(figsize=(10, 6))

                ax.hist(df[column].dropna(), bins=bins, alpha=0.7, edgecolor="black")
                ax.set_title(title)
                ax.set_xlabel(column)
                ax.set_ylabel("频数")
                plt.tight_layout()

                chart_html = self._save_matplotlib_figure(fig, "histogram")
                chart_type = "base64"

            # 计算统计信息
            stats = {
                "mean": float(df[column].mean()),
                "median": float(df[column].median()),
                "std": float(df[column].std()),
                "min": float(df[column].min()),
                "max": float(df[column].max()),
                "count": int(df[column].count()),
            }

            # 准备输出数据
            output_data = {
                "chart": chart_html,
                "chart_type": chart_type,
                "statistics": stats,
                "chart_info": {
                    "type": "histogram",
                    "title": title,
                    "column": column,
                    "bins": bins,
                    "library": chart_library,
                    "data_points": len(df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"直方图创建成功: {column}", saved_output

        except Exception as e:
            error_msg = f"直方图创建失败: {str(e)}"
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

    def _create_box_plot(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建箱线图
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            y_column = self.get_config_value("y_column", "")
            x_column = self.get_config_value("x_column", "")
            title = self.get_config_value("title", "箱线图")
            chart_library = self.get_config_value("chart_library", "plotly")

            if not y_column or y_column not in df.columns:
                return False, "必须指定有效的Y轴列", {}

            if not pd.api.types.is_numeric_dtype(df[y_column]):
                return False, "Y轴列必须是数值类型", {}

            self.log(f"创建箱线图: {y_column}")

            # 创建图表
            if chart_library == "plotly":
                if x_column and x_column in df.columns:
                    fig = px.box(df, x=x_column, y=y_column, title=title)
                else:
                    fig = px.box(df, y=y_column, title=title)

                chart_html = self._save_plotly_figure(fig, "box_plot")
                chart_type = "html"
            else:
                # matplotlib + seaborn
                fig, ax = plt.subplots(figsize=(10, 6))

                if x_column and x_column in df.columns:
                    sns.boxplot(data=df, x=x_column, y=y_column, ax=ax)
                    plt.xticks(rotation=45)
                else:
                    sns.boxplot(data=df, y=y_column, ax=ax)

                ax.set_title(title)
                plt.tight_layout()

                chart_html = self._save_matplotlib_figure(fig, "box_plot")
                chart_type = "base64"

            # 计算统计信息
            stats = df[y_column].describe().to_dict()

            # 准备输出数据
            output_data = {
                "chart": chart_html,
                "chart_type": chart_type,
                "statistics": stats,
                "chart_info": {
                    "type": "box_plot",
                    "title": title,
                    "y_column": y_column,
                    "x_column": x_column,
                    "library": chart_library,
                    "data_points": len(df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"箱线图创建成功: {y_column}", saved_output

        except Exception as e:
            error_msg = f"箱线图创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_pie_chart(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建饼图
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            values_column = self.get_config_value("values_column", "")
            names_column = self.get_config_value("names_column", "")
            title = self.get_config_value("title", "饼图")
            chart_library = self.get_config_value("chart_library", "plotly")

            if not values_column or values_column not in df.columns:
                return False, "必须指定有效的数值列", {}

            if not names_column or names_column not in df.columns:
                return False, "必须指定有效的标签列", {}

            self.log(f"创建饼图: {names_column} - {values_column}")

            # 聚合数据（如果有重复的标签）
            pie_data = df.groupby(names_column)[values_column].sum().reset_index()

            # 创建图表
            if chart_library == "plotly":
                fig = px.pie(
                    pie_data, values=values_column, names=names_column, title=title
                )

                chart_html = self._save_plotly_figure(fig, "pie_chart")
                chart_type = "html"
            else:
                # matplotlib
                fig, ax = plt.subplots(figsize=(10, 8))

                ax.pie(
                    pie_data[values_column],
                    labels=pie_data[names_column],
                    autopct="%1.1f%%",
                    startangle=90,
                )

                ax.set_title(title)
                plt.tight_layout()

                chart_html = self._save_matplotlib_figure(fig, "pie_chart")
                chart_type = "base64"

            # 准备输出数据
            output_data = {
                "chart": chart_html,
                "chart_type": chart_type,
                "pie_data": pie_data.to_dict("records"),
                "chart_info": {
                    "type": "pie_chart",
                    "title": title,
                    "values_column": values_column,
                    "names_column": names_column,
                    "library": chart_library,
                    "categories": len(pie_data),
                    "total_value": float(pie_data[values_column].sum()),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"饼图创建成功: {len(pie_data)}个类别", saved_output

        except Exception as e:
            error_msg = f"饼图创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_heatmap(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建热力图
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            x_column = self.get_config_value("x_column", "")
            y_column = self.get_config_value("y_column", "")
            values_column = self.get_config_value("values_column", "")
            title = self.get_config_value("title", "热力图")
            chart_library = self.get_config_value("chart_library", "plotly")

            # 如果没有指定列，使用数值列创建热力图
            if not x_column or not y_column or not values_column:
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                if len(numeric_cols) < 2:
                    return False, "需要至少2个数值列来创建热力图", {}

                # 使用数值列的相关性矩阵
                heatmap_data = df[numeric_cols].corr()
                x_labels = y_labels = numeric_cols
            else:
                # 使用指定的列创建透视表
                if not all(
                    col in df.columns for col in [x_column, y_column, values_column]
                ):
                    return False, "指定的列不存在", {}

                heatmap_data = df.pivot_table(
                    index=y_column,
                    columns=x_column,
                    values=values_column,
                    aggfunc="mean",
                )
                x_labels = heatmap_data.columns.tolist()
                y_labels = heatmap_data.index.tolist()

            self.log(f"创建热力图: {heatmap_data.shape[0]}x{heatmap_data.shape[1]}")

            # 创建图表
            if chart_library == "plotly":
                fig = px.imshow(
                    heatmap_data, text_auto=True, aspect="auto", title=title
                )

                chart_html = self._save_plotly_figure(fig, "heatmap")
                chart_type = "html"
            else:
                # matplotlib + seaborn
                fig, ax = plt.subplots(figsize=(12, 8))

                sns.heatmap(heatmap_data, annot=True, cmap="viridis", ax=ax)

                ax.set_title(title)
                plt.tight_layout()

                chart_html = self._save_matplotlib_figure(fig, "heatmap")
                chart_type = "base64"

            # 准备输出数据
            output_data = {
                "chart": chart_html,
                "chart_type": chart_type,
                "heatmap_data": heatmap_data.to_dict(),
                "chart_info": {
                    "type": "heatmap",
                    "title": title,
                    "x_column": x_column,
                    "y_column": y_column,
                    "values_column": values_column,
                    "library": chart_library,
                    "matrix_size": f"{heatmap_data.shape[0]}x{heatmap_data.shape[1]}",
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"热力图创建成功: {heatmap_data.shape[0]}x{heatmap_data.shape[1]}",
                saved_output,
            )

        except Exception as e:
            error_msg = f"热力图创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_distribution_plot(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建分布图
        """
        try:
            # 获取输入数据
            df = input_data.get("data")
            if df is None:
                return False, "缺少输入数据", {}

            if not isinstance(df, pd.DataFrame):
                return False, "输入数据必须是DataFrame", {}

            # 获取配置参数
            column = self.get_config_value("column", "")
            plot_type = self.get_config_value("plot_type", "histogram")
            title = self.get_config_value("title", "分布图")
            chart_library = self.get_config_value("chart_library", "plotly")

            if not column or column not in df.columns:
                return False, "必须指定有效的列", {}

            if not pd.api.types.is_numeric_dtype(df[column]):
                return False, "指定的列必须是数值类型", {}

            self.log(f"创建分布图: {column} ({plot_type})")

            # 创建图表
            if chart_library == "plotly":
                if plot_type == "histogram":
                    fig = px.histogram(df, x=column, title=title, marginal="box")
                elif plot_type == "box":
                    fig = px.box(df, y=column, title=title)
                elif plot_type == "violin":
                    fig = px.violin(df, y=column, title=title, box=True)
                else:
                    fig = px.histogram(df, x=column, title=title)

                chart_html = self._save_plotly_figure(fig, "distribution_plot")
                chart_type = "html"
            else:
                # matplotlib + seaborn
                fig, ax = plt.subplots(figsize=(10, 6))

                if plot_type == "histogram":
                    sns.histplot(data=df, x=column, kde=True, ax=ax)
                elif plot_type == "box":
                    sns.boxplot(data=df, y=column, ax=ax)
                elif plot_type == "violin":
                    sns.violinplot(data=df, y=column, ax=ax)
                else:
                    sns.histplot(data=df, x=column, ax=ax)

                ax.set_title(title)
                plt.tight_layout()

                chart_html = self._save_matplotlib_figure(fig, "distribution_plot")
                chart_type = "base64"

            # 计算统计信息
            stats = df[column].describe().to_dict()

            # 准备输出数据
            output_data = {
                "chart": chart_html,
                "chart_type": chart_type,
                "statistics": stats,
                "chart_info": {
                    "type": "distribution_plot",
                    "title": title,
                    "column": column,
                    "plot_type": plot_type,
                    "library": chart_library,
                    "data_points": len(df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"分布图创建成功: {column} ({plot_type})", saved_output

        except Exception as e:
            error_msg = f"分布图创建失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _create_pair_plot(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        创建配对图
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
            hue_column = self.get_config_value("hue_column", "")
            title = self.get_config_value("title", "配对图")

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
                return False, "至少需要2个数值列来创建配对图", {}

            # 限制列数以避免图表过大
            if len(columns) > 5:
                columns = columns[:5]
                self.log(f"列数过多，仅使用前5列: {columns}")

            self.log(f"创建配对图: {len(columns)}个变量")

            # 使用seaborn创建配对图（matplotlib后端）
            try:
                if hue_column and hue_column in df.columns:
                    pair_plot = sns.pairplot(df[columns + [hue_column]], hue=hue_column)
                else:
                    pair_plot = sns.pairplot(df[columns])

                pair_plot.fig.suptitle(title, y=1.02)

                chart_html = self._save_matplotlib_figure(pair_plot.fig, "pair_plot")
                chart_type = "base64"

            except Exception as e:
                return False, f"配对图创建失败: {str(e)}", {}

            # 准备输出数据
            output_data = {
                "chart": chart_html,
                "chart_type": chart_type,
                "chart_info": {
                    "type": "pair_plot",
                    "title": title,
                    "columns": columns,
                    "hue_column": hue_column,
                    "library": "seaborn",
                    "data_points": len(df),
                    "create_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"配对图创建成功: {len(columns)}个变量", saved_output

        except Exception as e:
            error_msg = f"配对图创建失败: {str(e)}"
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
            if model is None:
                return False, "缺少输入模型", {}

            title = self.get_config_value("title", "主成分方差解释率")
            show_cumulative = self.get_config_value("show_cumulative", True)
            max_components = self.get_config_value("max_components", 10)
            color_scheme = self.get_config_value("color_scheme", "default")
            show_values = self.get_config_value("show_values", True)

            explained_variance_ratio = None
            model_type = None
            explained_variance_ratio_y = None

            if isinstance(model, PCA):
                explained_variance_ratio = getattr(
                    model, "explained_variance_ratio_", None
                )
                model_type = "PCA"
                self.log(
                    f"PCA 模型解释率长度: {0 if explained_variance_ratio is None else len(explained_variance_ratio)}"
                )
            elif isinstance(model, PLSRegression):
                # 仅依赖载荷矩阵计算每个成分的解释贡献：||P_j||^2 / sum_j ||P_j||^2
                explained_variance_ratio_y = None
                if hasattr(model, "x_loadings_") and getattr(model, "x_loadings_", None) is not None:
                    x_loadings = np.asarray(model.x_loadings_)
                    if x_loadings.ndim == 2 and x_loadings.shape[1] > 0:
                        n_comp = x_loadings.shape[1]
                        contrib_x = np.sum(x_loadings ** 2, axis=0)
                        total_contrib_x = float(np.sum(contrib_x))
                        tol = 1e-10
                        if total_contrib_x > tol and np.isfinite(total_contrib_x):
                            explained_variance_ratio = contrib_x / total_contrib_x
                            sum_x = float(np.sum(explained_variance_ratio))
                            # 若求和与1存在偏差或非有限，则进行归一化修正
                            if (not np.isfinite(sum_x)) or abs(sum_x - 1.0) > tol:
                                if sum_x <= tol or (not np.isfinite(sum_x)):
                                    return False, "PLS 模型 X解释率求和非正或非有限，无法计算", {}
                                explained_variance_ratio = explained_variance_ratio / sum_x
                            # 限制到[0,1]范围避免数值异常
                            explained_variance_ratio = np.clip(explained_variance_ratio, 0.0, 1.0)
                            self.log(
                                "PLS X载荷贡献(平方和)与解释率: contrib_x="
                                + np.array2string(contrib_x, precision=6)
                                + f", total_contrib_x={total_contrib_x:.6f}, sum_x={sum_x:.6f}"
                            )
                        else:
                            return False, "PLS 模型 x_loadings_ 载荷平方和为0或非有限，无法计算解释率", {}

                        # 计算Y的解释率：||Q_j||^2 / sum_j ||Q_j||^2（如有）
                        if hasattr(model, "y_loadings_") and getattr(model, "y_loadings_", None) is not None:
                            y_loadings = np.asarray(model.y_loadings_)
                            if y_loadings.ndim == 2 and y_loadings.shape[1] == n_comp:
                                contrib_y = np.sum(y_loadings ** 2, axis=0)
                                total_contrib_y = float(np.sum(contrib_y))
                                if total_contrib_y > tol and np.isfinite(total_contrib_y):
                                    explained_variance_ratio_y = contrib_y / total_contrib_y
                                    sum_y = float(np.sum(explained_variance_ratio_y))
                                    if (not np.isfinite(sum_y)) or abs(sum_y - 1.0) > tol:
                                        if sum_y <= tol or (not np.isfinite(sum_y)):
                                            return False, "PLS 模型 Y解释率求和非正或非有限，无法计算", {}
                                        explained_variance_ratio_y = explained_variance_ratio_y / sum_y
                                    explained_variance_ratio_y = np.clip(explained_variance_ratio_y, 0.0, 1.0)
                                    self.log(
                                        "PLS Y载荷贡献(平方和)与解释率: contrib_y="
                                        + np.array2string(contrib_y, precision=6)
                                        + f", total_contrib_y={total_contrib_y:.6f}, sum_y={sum_y:.6f}"
                                    )
                                else:
                                    return False, "PLS 模型 y_loadings_ 载荷平方和为0或非有限，无法计算Y解释率", {}

                        model_type = "PLS"
                        self.log(f"PLS 模型组件数: {n_comp}，使用载荷平方和估算X/Y解释率")
                else:
                    return False, "PLS 模型缺少 x_loadings_ 属性，无法计算解释率", {}
            elif isinstance(model, FactorAnalysis):
                # 使用因子载荷的平方和作为每个因子的解释量贡献
                if hasattr(model, "loadings_") and getattr(model, "loadings_", None) is not None:
                    loadings = np.asarray(model.loadings_)
                    if loadings.ndim == 2 and loadings.shape[1] > 0:
                        n_factors = loadings.shape[1]
                        contrib_f = np.sum(loadings ** 2, axis=0)
                        total_contrib_f = float(np.sum(contrib_f))
                        if total_contrib_f > 0:
                            explained_variance_ratio = contrib_f / total_contrib_f
                        else:
                            explained_variance_ratio = np.ones(n_factors) / max(n_factors, 1)
                        model_type = "FA"
                        self.log(f"FA 模型因子数: {n_factors}，使用载荷平方和估算解释率")
                    else:
                        return False, "因子分析模型 loadings_ 维度不合法", {}
                else:
                    return False, "因子分析模型缺少 loadings_ 属性", {}
            else:
                return False, f"不支持的模型类型: {type(model).__name__}", {}

            if explained_variance_ratio is None:
                return False, "模型未提供方差解释率信息", {}

            explained_variance_ratio = np.array(explained_variance_ratio, dtype=float)
            if len(explained_variance_ratio) > max_components:
                explained_variance_ratio = explained_variance_ratio[:max_components]

            cumulative_ratio = np.cumsum(explained_variance_ratio)
            components = [f"PC{i+1}" for i in range(len(explained_variance_ratio))]

            # 载荷/得分法计算R²贡献（无需重拟合）
            r2_contributions = None
            cumulative_r2 = None
            # 直接从模型对象读取R²（仅PLS适用）；不依赖外部X/y
            r2_score = None
            try:
                if model_type == "PLS":
                    # 优先读取常见属性名
                    for attr in ("r2_score", "r2", "score_", "best_score_", "train_r2"):
                        if hasattr(model, attr):
                            val = getattr(model, attr)
                            try:
                                r2_candidate = float(val)
                                # 简单校验范围
                                if 0.0 <= r2_candidate <= 1.0 or r2_candidate <= 0.0:
                                    r2_score = r2_candidate
                                    break
                            except Exception:
                                continue
            except Exception as __e_outer:
                self.log(f"从模型读取R²失败: {__e_outer}", level="warn")
            try:
                if model_type in ("PCA", "FA"):
                    # 无监督：以对X的解释率作为R²贡献近似
                    r2_contributions = explained_variance_ratio.copy()
                    cumulative_r2 = np.cumsum(r2_contributions)
                elif model_type == "PLS":
                    if hasattr(model, "x_scores_") and hasattr(model, "y_loadings_"):
                        T = np.asarray(getattr(model, "x_scores_"))
                        Q = np.asarray(getattr(model, "y_loadings_"))
                        if T.ndim == 2 and Q.ndim == 2 and T.shape[1] == Q.shape[1] and T.shape[1] == len(explained_variance_ratio):
                            var_t = np.var(T, axis=0)
                            norm_q_sq = np.sum(Q ** 2, axis=0)
                            contrib_r2 = var_t * norm_q_sq
                            total_r2_part = float(np.sum(contrib_r2))
                            tol2 = 1e-10
                            if total_r2_part > tol2 and np.isfinite(total_r2_part):
                                r2_contributions = contrib_r2 / total_r2_part
                                r2_contributions = np.clip(r2_contributions, 0.0, 1.0)
                                cumulative_r2 = np.cumsum(r2_contributions)
                                self.log(
                                    "PLS R²贡献(载荷/得分法): var_t="
                                    + np.array2string(var_t, precision=6)
                                    + ", ||q||^2="
                                    + np.array2string(norm_q_sq, precision=6)
                                    + f", total={total_r2_part:.6f}"
                                )
            except Exception as _e:
                self.log(f"R²贡献计算异常: {_e}", level="warn")

            colors = self._get_color_scheme(color_scheme)

            fig = go.Figure()
            fig.add_trace(
                go.Bar(
                    x=components,
                    y=explained_variance_ratio,
                    name="方差解释率",
                    marker_color=colors[0],
                    text=(
                        [f"{ratio:.3f}" for ratio in explained_variance_ratio]
                        if show_values
                        else None
                    ),
                    textposition="auto",
                )
            )

            if show_cumulative and len(cumulative_ratio) > 0:
                fig.add_trace(
                    go.Scatter(
                        x=components,
                        y=cumulative_ratio,
                        name="累积解释率",
                        mode="lines+markers",
                        line=dict(color=colors[1], width=3),
                        marker=dict(size=8),
                        yaxis="y2",
                    )
                )

            fig.update_layout(
                title={
                    "text": f"{title} ({model_type})",
                    "x": 0.5,
                    "xanchor": "center",
                    "font": {"size": 16},
                },
                xaxis=dict(title="主成分", tickangle=45),
                yaxis=dict(
                    title="方差解释率",
                    tickformat=".1%",
                    range=[
                        0,
                        (
                            max(explained_variance_ratio) * 1.1
                            if len(explained_variance_ratio)
                            else 1
                        ),
                    ],
                ),
                showlegend=True,
                legend=dict(x=0.85, y=0.95),
            )

            if show_cumulative:
                fig.update_layout(
                    yaxis2=dict(
                        title="累积解释率",
                        overlaying="y",
                        side="right",
                        tickformat=".1%",
                        range=[0, 1.05],
                    )
                )

            # 统计与推荐信息计算
            total_explained = (
                float(cumulative_ratio[-1]) if len(cumulative_ratio) else 0.0
            )
            avg_ratio = (
                float(np.mean(explained_variance_ratio))
                if len(explained_variance_ratio)
                else 0.0
            )
            max_ratio = (
                float(np.max(explained_variance_ratio))
                if len(explained_variance_ratio)
                else 0.0
            )
            min_ratio = (
                float(np.min(explained_variance_ratio))
                if len(explained_variance_ratio)
                else 0.0
            )
            thresholds = [0.8, 0.9, 0.95]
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

            # 计算 Y 的累计与统计（若存在）
            cumulative_ratio_y = None
            total_explained_y = None
            avg_ratio_y = None
            max_ratio_y = None
            min_ratio_y = None
            component_details_y = None
            if (
                "explained_variance_ratio_y" in locals()
                and explained_variance_ratio_y is not None
            ):
                explained_variance_ratio_y = np.array(
                    explained_variance_ratio_y, dtype=float
                )
                if len(explained_variance_ratio_y) > max_components:
                    explained_variance_ratio_y = explained_variance_ratio_y[
                        :max_components
                    ]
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

            chart_html = self._save_plotly_figure(fig, "explained_variance_ratio")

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
                        r2_contributions.tolist() if r2_contributions is not None else None
                    ),
                    "cumulative_r2": (
                        cumulative_r2.tolist() if (show_cumulative and cumulative_r2 is not None) else None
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
                "chart": chart_html,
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
