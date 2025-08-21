import pandas as pd
import numpy as np
import os
import json
import uuid
from datetime import datetime
import logging
from typing import Dict, List, Any, Optional

# 可视化库
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.io as pio

# 设置matplotlib中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 设置seaborn样式
sns.set_style("whitegrid")

logger = logging.getLogger(__name__)

class VisualizationService:
    def __init__(self, viz_dir='visualizations', data_service=None):
        self.viz_dir = viz_dir
        self.data_service = data_service
        self.charts = {}  # 内存中的图表缓存
        self.dashboards = {}  # 内存中的仪表板缓存
        self.chart_metadata = {}  # 图表元数据
        self.dashboard_metadata = {}  # 仪表板元数据
        
        # 确保可视化目录存在
        os.makedirs(viz_dir, exist_ok=True)
        os.makedirs(os.path.join(viz_dir, 'charts'), exist_ok=True)
        os.makedirs(os.path.join(viz_dir, 'dashboards'), exist_ok=True)
        
        # 加载已存在的图表和仪表板
        self._load_existing_visualizations()
    
    def _load_existing_visualizations(self):
        """加载已存在的可视化内容"""
        try:
            # 加载图表元数据
            chart_metadata_file = os.path.join(self.viz_dir, 'chart_metadata.json')
            if os.path.exists(chart_metadata_file):
                with open(chart_metadata_file, 'r', encoding='utf-8') as f:
                    self.chart_metadata = json.load(f)
            
            # 加载仪表板元数据
            dashboard_metadata_file = os.path.join(self.viz_dir, 'dashboard_metadata.json')
            if os.path.exists(dashboard_metadata_file):
                with open(dashboard_metadata_file, 'r', encoding='utf-8') as f:
                    self.dashboard_metadata = json.load(f)
                    
            logger.info(f"已加载 {len(self.chart_metadata)} 个图表和 {len(self.dashboard_metadata)} 个仪表板")
            
        except Exception as e:
            logger.error(f"加载可视化内容失败: {str(e)}")
    
    def _save_chart_metadata(self):
        """保存图表元数据"""
        try:
            metadata_file = os.path.join(self.viz_dir, 'chart_metadata.json')
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.chart_metadata, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存图表元数据失败: {str(e)}")
    
    def _save_dashboard_metadata(self):
        """保存仪表板元数据"""
        try:
            metadata_file = os.path.join(self.viz_dir, 'dashboard_metadata.json')
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.dashboard_metadata, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存仪表板元数据失败: {str(e)}")
    
    def create_table_chart(self, data_id, title="数据表格", columns=None, 
                          max_rows=100, sort_column=None, sort_order='asc'):
        """创建表格图表"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            # 选择列
            if columns:
                df = df[columns]
            
            # 排序
            if sort_column and sort_column in df.columns:
                ascending = sort_order == 'asc'
                df = df.sort_values(by=sort_column, ascending=ascending)
            
            # 限制行数
            if max_rows and len(df) > max_rows:
                df = df.head(max_rows)
            
            # 生成图表ID
            chart_id = str(uuid.uuid4())
            
            # 创建Plotly表格
            fig = go.Figure(data=[go.Table(
                header=dict(
                    values=list(df.columns),
                    fill_color='lightblue',
                    align='left',
                    font=dict(size=12, color='black')
                ),
                cells=dict(
                    values=[df[col].tolist() for col in df.columns],
                    fill_color='white',
                    align='left',
                    font=dict(size=11, color='black')
                )
            )])
            
            fig.update_layout(
                title=title,
                font=dict(family="Arial, sans-serif", size=12),
                margin=dict(l=20, r=20, t=40, b=20)
            )
            
            # 保存图表
            chart_path = os.path.join(self.viz_dir, 'charts', f'{chart_id}.html')
            fig.write_html(chart_path)
            
            # 缓存图表
            chart_data = {
                'type': 'table',
                'title': title,
                'data_id': data_id,
                'config': {
                    'columns': columns,
                    'max_rows': max_rows,
                    'sort_column': sort_column,
                    'sort_order': sort_order
                },
                'figure': fig.to_dict(),
                'data_shape': df.shape,
                'created_at': datetime.now().isoformat()
            }
            
            self.charts[chart_id] = chart_data
            
            # 更新元数据
            self.chart_metadata[chart_id] = {
                'title': title,
                'type': 'table',
                'data_id': data_id,
                'chart_path': chart_path,
                'created_at': datetime.now().isoformat(),
                'data_shape': df.shape
            }
            
            self._save_chart_metadata()
            
            logger.info(f"表格图表已创建: {chart_id}")
            
            return {
                'chart_id': chart_id,
                'type': 'table',
                'title': title,
                'data_shape': df.shape,
                'chart_path': chart_path
            }
            
        except Exception as e:
            logger.error(f"创建表格图表失败: {str(e)}")
            raise Exception(f"创建表格图表失败: {str(e)}")
    
    def create_line_chart(self, data_id, x_column, y_columns, title="折线图", 
                         color_column=None, width=800, height=600):
        """创建折线图"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if x_column not in df.columns:
                raise Exception(f"X轴列不存在: {x_column}")
            
            # 确保y_columns是列表
            if isinstance(y_columns, str):
                y_columns = [y_columns]
            
            for col in y_columns:
                if col not in df.columns:
                    raise Exception(f"Y轴列不存在: {col}")
            
            # 生成图表ID
            chart_id = str(uuid.uuid4())
            
            # 创建Plotly折线图
            fig = go.Figure()
            
            if color_column and color_column in df.columns:
                # 按颜色分组
                for group_name, group_df in df.groupby(color_column):
                    for y_col in y_columns:
                        fig.add_trace(go.Scatter(
                            x=group_df[x_column],
                            y=group_df[y_col],
                            mode='lines+markers',
                            name=f'{y_col} - {group_name}',
                            line=dict(width=2),
                            marker=dict(size=6)
                        ))
            else:
                # 不分组
                for y_col in y_columns:
                    fig.add_trace(go.Scatter(
                        x=df[x_column],
                        y=df[y_col],
                        mode='lines+markers',
                        name=y_col,
                        line=dict(width=2),
                        marker=dict(size=6)
                    ))
            
            fig.update_layout(
                title=title,
                xaxis_title=x_column,
                yaxis_title=', '.join(y_columns),
                width=width,
                height=height,
                hovermode='x unified',
                font=dict(family="Arial, sans-serif", size=12)
            )
            
            # 保存图表
            chart_path = os.path.join(self.viz_dir, 'charts', f'{chart_id}.html')
            fig.write_html(chart_path)
            
            # 缓存图表
            chart_data = {
                'type': 'line',
                'title': title,
                'data_id': data_id,
                'config': {
                    'x_column': x_column,
                    'y_columns': y_columns,
                    'color_column': color_column,
                    'width': width,
                    'height': height
                },
                'figure': fig.to_dict(),
                'created_at': datetime.now().isoformat()
            }
            
            self.charts[chart_id] = chart_data
            
            # 更新元数据
            self.chart_metadata[chart_id] = {
                'title': title,
                'type': 'line',
                'data_id': data_id,
                'chart_path': chart_path,
                'created_at': datetime.now().isoformat(),
                'x_column': x_column,
                'y_columns': y_columns
            }
            
            self._save_chart_metadata()
            
            logger.info(f"折线图已创建: {chart_id}")
            
            return {
                'chart_id': chart_id,
                'type': 'line',
                'title': title,
                'chart_path': chart_path
            }
            
        except Exception as e:
            logger.error(f"创建折线图失败: {str(e)}")
            raise Exception(f"创建折线图失败: {str(e)}")
    
    def create_bar_chart(self, data_id, x_column, y_column, title="柱状图", 
                        color_column=None, orientation='vertical', width=800, height=600):
        """创建柱状图"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if x_column not in df.columns:
                raise Exception(f"X轴列不存在: {x_column}")
            
            if y_column not in df.columns:
                raise Exception(f"Y轴列不存在: {y_column}")
            
            # 生成图表ID
            chart_id = str(uuid.uuid4())
            
            # 创建Plotly柱状图
            if color_column and color_column in df.columns:
                fig = px.bar(
                    df, 
                    x=x_column if orientation == 'vertical' else y_column,
                    y=y_column if orientation == 'vertical' else x_column,
                    color=color_column,
                    title=title,
                    orientation='v' if orientation == 'vertical' else 'h'
                )
            else:
                fig = px.bar(
                    df,
                    x=x_column if orientation == 'vertical' else y_column,
                    y=y_column if orientation == 'vertical' else x_column,
                    title=title,
                    orientation='v' if orientation == 'vertical' else 'h'
                )
            
            fig.update_layout(
                width=width,
                height=height,
                font=dict(family="Arial, sans-serif", size=12)
            )
            
            # 保存图表
            chart_path = os.path.join(self.viz_dir, 'charts', f'{chart_id}.html')
            fig.write_html(chart_path)
            
            # 缓存图表
            chart_data = {
                'type': 'bar',
                'title': title,
                'data_id': data_id,
                'config': {
                    'x_column': x_column,
                    'y_column': y_column,
                    'color_column': color_column,
                    'orientation': orientation,
                    'width': width,
                    'height': height
                },
                'figure': fig.to_dict(),
                'created_at': datetime.now().isoformat()
            }
            
            self.charts[chart_id] = chart_data
            
            # 更新元数据
            self.chart_metadata[chart_id] = {
                'title': title,
                'type': 'bar',
                'data_id': data_id,
                'chart_path': chart_path,
                'created_at': datetime.now().isoformat(),
                'x_column': x_column,
                'y_column': y_column
            }
            
            self._save_chart_metadata()
            
            logger.info(f"柱状图已创建: {chart_id}")
            
            return {
                'chart_id': chart_id,
                'type': 'bar',
                'title': title,
                'chart_path': chart_path
            }
            
        except Exception as e:
            logger.error(f"创建柱状图失败: {str(e)}")
            raise Exception(f"创建柱状图失败: {str(e)}")
    
    def create_scatter_chart(self, data_id, x_column, y_column, title="散点图", 
                           color_column=None, size_column=None, width=800, height=600):
        """创建散点图"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if x_column not in df.columns:
                raise Exception(f"X轴列不存在: {x_column}")
            
            if y_column not in df.columns:
                raise Exception(f"Y轴列不存在: {y_column}")
            
            # 生成图表ID
            chart_id = str(uuid.uuid4())
            
            # 创建Plotly散点图
            fig = px.scatter(
                df,
                x=x_column,
                y=y_column,
                color=color_column if color_column and color_column in df.columns else None,
                size=size_column if size_column and size_column in df.columns else None,
                title=title,
                hover_data=df.columns.tolist()
            )
            
            fig.update_layout(
                width=width,
                height=height,
                font=dict(family="Arial, sans-serif", size=12)
            )
            
            # 保存图表
            chart_path = os.path.join(self.viz_dir, 'charts', f'{chart_id}.html')
            fig.write_html(chart_path)
            
            # 缓存图表
            chart_data = {
                'type': 'scatter',
                'title': title,
                'data_id': data_id,
                'config': {
                    'x_column': x_column,
                    'y_column': y_column,
                    'color_column': color_column,
                    'size_column': size_column,
                    'width': width,
                    'height': height
                },
                'figure': fig.to_dict(),
                'created_at': datetime.now().isoformat()
            }
            
            self.charts[chart_id] = chart_data
            
            # 更新元数据
            self.chart_metadata[chart_id] = {
                'title': title,
                'type': 'scatter',
                'data_id': data_id,
                'chart_path': chart_path,
                'created_at': datetime.now().isoformat(),
                'x_column': x_column,
                'y_column': y_column
            }
            
            self._save_chart_metadata()
            
            logger.info(f"散点图已创建: {chart_id}")
            
            return {
                'chart_id': chart_id,
                'type': 'scatter',
                'title': title,
                'chart_path': chart_path
            }
            
        except Exception as e:
            logger.error(f"创建散点图失败: {str(e)}")
            raise Exception(f"创建散点图失败: {str(e)}")
    
    def create_histogram(self, data_id, column, title="直方图", bins=30, 
                        color_column=None, width=800, height=600):
        """创建直方图"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if column not in df.columns:
                raise Exception(f"列不存在: {column}")
            
            # 生成图表ID
            chart_id = str(uuid.uuid4())
            
            # 创建Plotly直方图
            fig = px.histogram(
                df,
                x=column,
                color=color_column if color_column and color_column in df.columns else None,
                nbins=bins,
                title=title
            )
            
            fig.update_layout(
                width=width,
                height=height,
                font=dict(family="Arial, sans-serif", size=12)
            )
            
            # 保存图表
            chart_path = os.path.join(self.viz_dir, 'charts', f'{chart_id}.html')
            fig.write_html(chart_path)
            
            # 缓存图表
            chart_data = {
                'type': 'histogram',
                'title': title,
                'data_id': data_id,
                'config': {
                    'column': column,
                    'bins': bins,
                    'color_column': color_column,
                    'width': width,
                    'height': height
                },
                'figure': fig.to_dict(),
                'created_at': datetime.now().isoformat()
            }
            
            self.charts[chart_id] = chart_data
            
            # 更新元数据
            self.chart_metadata[chart_id] = {
                'title': title,
                'type': 'histogram',
                'data_id': data_id,
                'chart_path': chart_path,
                'created_at': datetime.now().isoformat(),
                'column': column
            }
            
            self._save_chart_metadata()
            
            logger.info(f"直方图已创建: {chart_id}")
            
            return {
                'chart_id': chart_id,
                'type': 'histogram',
                'title': title,
                'chart_path': chart_path
            }
            
        except Exception as e:
            logger.error(f"创建直方图失败: {str(e)}")
            raise Exception(f"创建直方图失败: {str(e)}")
    
    def create_pie_chart(self, data_id, column, title="饼图", width=800, height=600):
        """创建饼图"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if column not in df.columns:
                raise Exception(f"列不存在: {column}")
            
            # 生成图表ID
            chart_id = str(uuid.uuid4())
            
            # 计算值计数
            value_counts = df[column].value_counts()
            
            # 创建Plotly饼图
            fig = go.Figure(data=[go.Pie(
                labels=value_counts.index.tolist(),
                values=value_counts.values.tolist(),
                hole=0.3  # 甜甜圈样式
            )])
            
            fig.update_layout(
                title=title,
                width=width,
                height=height,
                font=dict(family="Arial, sans-serif", size=12)
            )
            
            # 保存图表
            chart_path = os.path.join(self.viz_dir, 'charts', f'{chart_id}.html')
            fig.write_html(chart_path)
            
            # 缓存图表
            chart_data = {
                'type': 'pie',
                'title': title,
                'data_id': data_id,
                'config': {
                    'column': column,
                    'width': width,
                    'height': height
                },
                'figure': fig.to_dict(),
                'value_counts': value_counts.to_dict(),
                'created_at': datetime.now().isoformat()
            }
            
            self.charts[chart_id] = chart_data
            
            # 更新元数据
            self.chart_metadata[chart_id] = {
                'title': title,
                'type': 'pie',
                'data_id': data_id,
                'chart_path': chart_path,
                'created_at': datetime.now().isoformat(),
                'column': column
            }
            
            self._save_chart_metadata()
            
            logger.info(f"饼图已创建: {chart_id}")
            
            return {
                'chart_id': chart_id,
                'type': 'pie',
                'title': title,
                'chart_path': chart_path,
                'value_counts': value_counts.to_dict()
            }
            
        except Exception as e:
            logger.error(f"创建饼图失败: {str(e)}")
            raise Exception(f"创建饼图失败: {str(e)}")
    
    def create_heatmap(self, data_id, title="热力图", columns=None, width=800, height=600):
        """创建热力图"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            # 选择数值列
            numeric_df = df.select_dtypes(include=[np.number])
            if columns:
                numeric_df = numeric_df[columns]
            
            if numeric_df.empty:
                raise Exception("没有数值列可用于创建热力图")
            
            # 生成图表ID
            chart_id = str(uuid.uuid4())
            
            # 计算相关性矩阵
            corr_matrix = numeric_df.corr()
            
            # 创建Plotly热力图
            fig = go.Figure(data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns.tolist(),
                y=corr_matrix.columns.tolist(),
                colorscale='RdBu',
                zmid=0,
                text=np.round(corr_matrix.values, 2),
                texttemplate="%{text}",
                textfont={"size": 10},
                hoverongaps=False
            ))
            
            fig.update_layout(
                title=title,
                width=width,
                height=height,
                font=dict(family="Arial, sans-serif", size=12)
            )
            
            # 保存图表
            chart_path = os.path.join(self.viz_dir, 'charts', f'{chart_id}.html')
            fig.write_html(chart_path)
            
            # 缓存图表
            chart_data = {
                'type': 'heatmap',
                'title': title,
                'data_id': data_id,
                'config': {
                    'columns': columns,
                    'width': width,
                    'height': height
                },
                'figure': fig.to_dict(),
                'correlation_matrix': corr_matrix.to_dict(),
                'created_at': datetime.now().isoformat()
            }
            
            self.charts[chart_id] = chart_data
            
            # 更新元数据
            self.chart_metadata[chart_id] = {
                'title': title,
                'type': 'heatmap',
                'data_id': data_id,
                'chart_path': chart_path,
                'created_at': datetime.now().isoformat(),
                'columns': list(corr_matrix.columns)
            }
            
            self._save_chart_metadata()
            
            logger.info(f"热力图已创建: {chart_id}")
            
            return {
                'chart_id': chart_id,
                'type': 'heatmap',
                'title': title,
                'chart_path': chart_path,
                'correlation_matrix': corr_matrix.to_dict()
            }
            
        except Exception as e:
            logger.error(f"创建热力图失败: {str(e)}")
            raise Exception(f"创建热力图失败: {str(e)}")
    
    def create_dashboard(self, title, chart_ids, layout='grid', width=1200, height=800):
        """创建仪表板"""
        try:
            # 验证图表存在
            valid_chart_ids = []
            for chart_id in chart_ids:
                if chart_id in self.charts:
                    valid_chart_ids.append(chart_id)
                else:
                    logger.warning(f"图表不存在，跳过: {chart_id}")
            
            if not valid_chart_ids:
                raise Exception("没有有效的图表可用于创建仪表板")
            
            # 生成仪表板ID
            dashboard_id = str(uuid.uuid4())
            
            # 计算子图布局
            n_charts = len(valid_chart_ids)
            if layout == 'grid':
                cols = int(np.ceil(np.sqrt(n_charts)))
                rows = int(np.ceil(n_charts / cols))
            elif layout == 'vertical':
                cols = 1
                rows = n_charts
            elif layout == 'horizontal':
                cols = n_charts
                rows = 1
            else:
                cols = 2
                rows = int(np.ceil(n_charts / 2))
            
            # 创建子图
            subplot_titles = [self.charts[chart_id]['title'] for chart_id in valid_chart_ids]
            fig = make_subplots(
                rows=rows, cols=cols,
                subplot_titles=subplot_titles,
                specs=[[{"secondary_y": False} for _ in range(cols)] for _ in range(rows)]
            )
            
            # 添加图表到子图
            for i, chart_id in enumerate(valid_chart_ids):
                row = (i // cols) + 1
                col = (i % cols) + 1
                
                chart_fig = go.Figure(self.charts[chart_id]['figure'])
                
                # 添加traces到子图
                for trace in chart_fig.data:
                    fig.add_trace(trace, row=row, col=col)
            
            fig.update_layout(
                title=title,
                width=width,
                height=height,
                showlegend=True,
                font=dict(family="Arial, sans-serif", size=10)
            )
            
            # 保存仪表板
            dashboard_path = os.path.join(self.viz_dir, 'dashboards', f'{dashboard_id}.html')
            fig.write_html(dashboard_path)
            
            # 缓存仪表板
            dashboard_data = {
                'title': title,
                'chart_ids': valid_chart_ids,
                'layout': layout,
                'config': {
                    'width': width,
                    'height': height,
                    'rows': rows,
                    'cols': cols
                },
                'figure': fig.to_dict(),
                'created_at': datetime.now().isoformat()
            }
            
            self.dashboards[dashboard_id] = dashboard_data
            
            # 更新元数据
            self.dashboard_metadata[dashboard_id] = {
                'title': title,
                'chart_ids': valid_chart_ids,
                'layout': layout,
                'dashboard_path': dashboard_path,
                'created_at': datetime.now().isoformat(),
                'chart_count': len(valid_chart_ids)
            }
            
            self._save_dashboard_metadata()
            
            logger.info(f"仪表板已创建: {dashboard_id}")
            
            return {
                'dashboard_id': dashboard_id,
                'title': title,
                'chart_count': len(valid_chart_ids),
                'dashboard_path': dashboard_path
            }
            
        except Exception as e:
            logger.error(f"创建仪表板失败: {str(e)}")
            raise Exception(f"创建仪表板失败: {str(e)}")
    
    def get_chart(self, chart_id):
        """获取图表"""
        try:
            if chart_id not in self.charts:
                raise Exception(f"图表不存在: {chart_id}")
            
            return self.charts[chart_id]
            
        except Exception as e:
            logger.error(f"获取图表失败: {str(e)}")
            raise Exception(f"获取图表失败: {str(e)}")
    
    def get_dashboard(self, dashboard_id):
        """获取仪表板"""
        try:
            if dashboard_id not in self.dashboards:
                raise Exception(f"仪表板不存在: {dashboard_id}")
            
            return self.dashboards[dashboard_id]
            
        except Exception as e:
            logger.error(f"获取仪表板失败: {str(e)}")
            raise Exception(f"获取仪表板失败: {str(e)}")
    
    def list_charts(self, chart_type=None):
        """列出所有图表"""
        try:
            charts_info = []
            
            for chart_id, meta in self.chart_metadata.items():
                if chart_type is None or meta.get('type') == chart_type:
                    charts_info.append({
                        'chart_id': chart_id,
                        'title': meta.get('title', 'Unknown'),
                        'type': meta.get('type', 'Unknown'),
                        'data_id': meta.get('data_id'),
                        'created_at': meta.get('created_at'),
                        'chart_path': meta.get('chart_path')
                    })
            
            return charts_info
            
        except Exception as e:
            logger.error(f"列出图表失败: {str(e)}")
            raise Exception(f"列出图表失败: {str(e)}")
    
    def list_dashboards(self):
        """列出所有仪表板"""
        try:
            dashboards_info = []
            
            for dashboard_id, meta in self.dashboard_metadata.items():
                dashboards_info.append({
                    'dashboard_id': dashboard_id,
                    'title': meta.get('title', 'Unknown'),
                    'chart_count': meta.get('chart_count', 0),
                    'layout': meta.get('layout', 'Unknown'),
                    'created_at': meta.get('created_at'),
                    'dashboard_path': meta.get('dashboard_path')
                })
            
            return dashboards_info
            
        except Exception as e:
            logger.error(f"列出仪表板失败: {str(e)}")
            raise Exception(f"列出仪表板失败: {str(e)}")
    
    def delete_chart(self, chart_id):
        """删除图表"""
        try:
            if chart_id not in self.charts:
                return False
            
            # 从内存中删除
            del self.charts[chart_id]
            
            # 删除文件
            meta = self.chart_metadata.get(chart_id, {})
            chart_path = meta.get('chart_path')
            if chart_path and os.path.exists(chart_path):
                os.remove(chart_path)
            
            # 删除元数据
            if chart_id in self.chart_metadata:
                del self.chart_metadata[chart_id]
            
            self._save_chart_metadata()
            
            logger.info(f"图表已删除: {chart_id}")
            return True
            
        except Exception as e:
            logger.error(f"删除图表失败: {str(e)}")
            raise Exception(f"删除图表失败: {str(e)}")
    
    def delete_dashboard(self, dashboard_id):
        """删除仪表板"""
        try:
            if dashboard_id not in self.dashboards:
                return False
            
            # 从内存中删除
            del self.dashboards[dashboard_id]
            
            # 删除文件
            meta = self.dashboard_metadata.get(dashboard_id, {})
            dashboard_path = meta.get('dashboard_path')
            if dashboard_path and os.path.exists(dashboard_path):
                os.remove(dashboard_path)
            
            # 删除元数据
            if dashboard_id in self.dashboard_metadata:
                del self.dashboard_metadata[dashboard_id]
            
            self._save_dashboard_metadata()
            
            logger.info(f"仪表板已删除: {dashboard_id}")
            return True
            
        except Exception as e:
            logger.error(f"删除仪表板失败: {str(e)}")
            raise Exception(f"删除仪表板失败: {str(e)}")
    
    def export_chart(self, chart_id, format_type='html'):
        """导出图表"""
        try:
            if chart_id not in self.charts:
                raise Exception(f"图表不存在: {chart_id}")
            
            chart = self.charts[chart_id]
            fig = go.Figure(chart['figure'])
            
            # 生成导出文件路径
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format_type == 'html':
                export_path = os.path.join(self.viz_dir, f'export_{chart_id}_{timestamp}.html')
                fig.write_html(export_path)
            elif format_type == 'png':
                export_path = os.path.join(self.viz_dir, f'export_{chart_id}_{timestamp}.png')
                fig.write_image(export_path)
            elif format_type == 'pdf':
                export_path = os.path.join(self.viz_dir, f'export_{chart_id}_{timestamp}.pdf')
                fig.write_image(export_path)
            else:
                raise Exception(f"不支持的导出格式: {format_type}")
            
            logger.info(f"图表已导出: {export_path}")
            
            return {
                'export_path': export_path,
                'format': format_type,
                'file_size': os.path.getsize(export_path)
            }
            
        except Exception as e:
            logger.error(f"导出图表失败: {str(e)}")
            raise Exception(f"导出图表失败: {str(e)}")
    
    def export_dashboard(self, dashboard_id, format_type='html'):
        """导出仪表板"""
        try:
            if dashboard_id not in self.dashboards:
                raise Exception(f"仪表板不存在: {dashboard_id}")
            
            dashboard = self.dashboards[dashboard_id]
            fig = go.Figure(dashboard['figure'])
            
            # 生成导出文件路径
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format_type == 'html':
                export_path = os.path.join(self.viz_dir, f'dashboard_export_{dashboard_id}_{timestamp}.html')
                fig.write_html(export_path)
            elif format_type == 'png':
                export_path = os.path.join(self.viz_dir, f'dashboard_export_{dashboard_id}_{timestamp}.png')
                fig.write_image(export_path)
            elif format_type == 'pdf':
                export_path = os.path.join(self.viz_dir, f'dashboard_export_{dashboard_id}_{timestamp}.pdf')
                fig.write_image(export_path)
            else:
                raise Exception(f"不支持的导出格式: {format_type}")
            
            logger.info(f"仪表板已导出: {export_path}")
            
            return {
                'export_path': export_path,
                'format': format_type,
                'file_size': os.path.getsize(export_path)
            }
            
        except Exception as e:
            logger.error(f"导出仪表板失败: {str(e)}")
            raise Exception(f"导出仪表板失败: {str(e)}")