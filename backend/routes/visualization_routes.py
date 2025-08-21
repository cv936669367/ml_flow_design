from flask import Blueprint, request, jsonify
import logging
from datetime import datetime

# 导入可视化服务
from services.visualization_service import VisualizationService

visualization_bp = Blueprint('visualization', __name__)
logger = logging.getLogger(__name__)

@visualization_bp.route('/table', methods=['POST'])
def create_table_view():
    """创建表格视图"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        columns = data.get('columns', [])  # 指定显示的列
        page_size = data.get('page_size', 20)
        page_number = data.get('page_number', 1)
        sort_column = data.get('sort_column')
        sort_order = data.get('sort_order', 'asc')  # asc, desc
        filters = data.get('filters', {})  # 过滤条件
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        # 创建表格视图
        viz_service = VisualizationService()
        result = viz_service.create_table_view(
            data_id=data_id,
            columns=columns,
            page_size=page_size,
            page_number=page_number,
            sort_column=sort_column,
            sort_order=sort_order,
            filters=filters
        )
        
        logger.info(f"表格视图创建完成: 数据ID {data_id}")
        
        return jsonify({
            'success': True,
            'view_id': result['view_id'],
            'table_data': result['table_data'],
            'columns': result['columns'],
            'total_rows': result['total_rows'],
            'page_info': result['page_info'],
            'statistics': result.get('statistics', {})
        })
        
    except Exception as e:
        logger.error(f"创建表格视图失败: {str(e)}")
        return jsonify({'error': f'创建表格视图失败: {str(e)}'}), 500

@visualization_bp.route('/chart/line', methods=['POST'])
def create_line_chart():
    """创建折线图"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        x_column = data.get('x_column')
        y_columns = data.get('y_columns', [])
        title = data.get('title', '折线图')
        x_label = data.get('x_label', '')
        y_label = data.get('y_label', '')
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not x_column:
            return jsonify({'error': 'X轴列不能为空'}), 400
        
        if not y_columns:
            return jsonify({'error': 'Y轴列不能为空'}), 400
        
        # 创建折线图
        viz_service = VisualizationService()
        result = viz_service.create_line_chart(
            data_id=data_id,
            x_column=x_column,
            y_columns=y_columns,
            title=title,
            x_label=x_label,
            y_label=y_label
        )
        
        logger.info(f"折线图创建完成: 数据ID {data_id}")
        
        return jsonify({
            'success': True,
            'chart_id': result['chart_id'],
            'chart_data': result['chart_data'],
            'chart_config': result['chart_config'],
            'chart_type': 'line'
        })
        
    except Exception as e:
        logger.error(f"创建折线图失败: {str(e)}")
        return jsonify({'error': f'创建折线图失败: {str(e)}'}), 500

@visualization_bp.route('/chart/bar', methods=['POST'])
def create_bar_chart():
    """创建柱状图"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        x_column = data.get('x_column')
        y_column = data.get('y_column')
        title = data.get('title', '柱状图')
        x_label = data.get('x_label', '')
        y_label = data.get('y_label', '')
        orientation = data.get('orientation', 'vertical')  # vertical, horizontal
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not x_column:
            return jsonify({'error': 'X轴列不能为空'}), 400
        
        if not y_column:
            return jsonify({'error': 'Y轴列不能为空'}), 400
        
        # 创建柱状图
        viz_service = VisualizationService()
        result = viz_service.create_bar_chart(
            data_id=data_id,
            x_column=x_column,
            y_column=y_column,
            title=title,
            x_label=x_label,
            y_label=y_label,
            orientation=orientation
        )
        
        logger.info(f"柱状图创建完成: 数据ID {data_id}")
        
        return jsonify({
            'success': True,
            'chart_id': result['chart_id'],
            'chart_data': result['chart_data'],
            'chart_config': result['chart_config'],
            'chart_type': 'bar'
        })
        
    except Exception as e:
        logger.error(f"创建柱状图失败: {str(e)}")
        return jsonify({'error': f'创建柱状图失败: {str(e)}'}), 500

@visualization_bp.route('/chart/scatter', methods=['POST'])
def create_scatter_plot():
    """创建散点图"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        x_column = data.get('x_column')
        y_column = data.get('y_column')
        color_column = data.get('color_column')  # 可选，用于分组着色
        size_column = data.get('size_column')    # 可选，用于控制点大小
        title = data.get('title', '散点图')
        x_label = data.get('x_label', '')
        y_label = data.get('y_label', '')
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not x_column:
            return jsonify({'error': 'X轴列不能为空'}), 400
        
        if not y_column:
            return jsonify({'error': 'Y轴列不能为空'}), 400
        
        # 创建散点图
        viz_service = VisualizationService()
        result = viz_service.create_scatter_plot(
            data_id=data_id,
            x_column=x_column,
            y_column=y_column,
            color_column=color_column,
            size_column=size_column,
            title=title,
            x_label=x_label,
            y_label=y_label
        )
        
        logger.info(f"散点图创建完成: 数据ID {data_id}")
        
        return jsonify({
            'success': True,
            'chart_id': result['chart_id'],
            'chart_data': result['chart_data'],
            'chart_config': result['chart_config'],
            'chart_type': 'scatter'
        })
        
    except Exception as e:
        logger.error(f"创建散点图失败: {str(e)}")
        return jsonify({'error': f'创建散点图失败: {str(e)}'}), 500

@visualization_bp.route('/chart/histogram', methods=['POST'])
def create_histogram():
    """创建直方图"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        column = data.get('column')
        bins = data.get('bins', 30)
        title = data.get('title', '直方图')
        x_label = data.get('x_label', '')
        y_label = data.get('y_label', '频次')
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not column:
            return jsonify({'error': '列名不能为空'}), 400
        
        # 创建直方图
        viz_service = VisualizationService()
        result = viz_service.create_histogram(
            data_id=data_id,
            column=column,
            bins=bins,
            title=title,
            x_label=x_label,
            y_label=y_label
        )
        
        logger.info(f"直方图创建完成: 数据ID {data_id}")
        
        return jsonify({
            'success': True,
            'chart_id': result['chart_id'],
            'chart_data': result['chart_data'],
            'chart_config': result['chart_config'],
            'chart_type': 'histogram',
            'statistics': result.get('statistics', {})
        })
        
    except Exception as e:
        logger.error(f"创建直方图失败: {str(e)}")
        return jsonify({'error': f'创建直方图失败: {str(e)}'}), 500

@visualization_bp.route('/chart/pie', methods=['POST'])
def create_pie_chart():
    """创建饼图"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        label_column = data.get('label_column')
        value_column = data.get('value_column')
        title = data.get('title', '饼图')
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not label_column:
            return jsonify({'error': '标签列不能为空'}), 400
        
        if not value_column:
            return jsonify({'error': '数值列不能为空'}), 400
        
        # 创建饼图
        viz_service = VisualizationService()
        result = viz_service.create_pie_chart(
            data_id=data_id,
            label_column=label_column,
            value_column=value_column,
            title=title
        )
        
        logger.info(f"饼图创建完成: 数据ID {data_id}")
        
        return jsonify({
            'success': True,
            'chart_id': result['chart_id'],
            'chart_data': result['chart_data'],
            'chart_config': result['chart_config'],
            'chart_type': 'pie'
        })
        
    except Exception as e:
        logger.error(f"创建饼图失败: {str(e)}")
        return jsonify({'error': f'创建饼图失败: {str(e)}'}), 500

@visualization_bp.route('/chart/heatmap', methods=['POST'])
def create_heatmap():
    """创建热力图"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        columns = data.get('columns', [])  # 用于计算相关性的列
        title = data.get('title', '热力图')
        correlation_method = data.get('correlation_method', 'pearson')  # pearson, spearman
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        # 创建热力图
        viz_service = VisualizationService()
        result = viz_service.create_heatmap(
            data_id=data_id,
            columns=columns,
            title=title,
            correlation_method=correlation_method
        )
        
        logger.info(f"热力图创建完成: 数据ID {data_id}")
        
        return jsonify({
            'success': True,
            'chart_id': result['chart_id'],
            'chart_data': result['chart_data'],
            'chart_config': result['chart_config'],
            'chart_type': 'heatmap',
            'correlation_matrix': result.get('correlation_matrix', {})
        })
        
    except Exception as e:
        logger.error(f"创建热力图失败: {str(e)}")
        return jsonify({'error': f'创建热力图失败: {str(e)}'}), 500

@visualization_bp.route('/dashboard/create', methods=['POST'])
def create_dashboard():
    """创建仪表板"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        dashboard_name = data.get('dashboard_name')
        charts = data.get('charts', [])  # 图表ID列表
        layout = data.get('layout', {})  # 布局配置
        description = data.get('description', '')
        
        if not dashboard_name:
            return jsonify({'error': '仪表板名称不能为空'}), 400
        
        # 创建仪表板
        viz_service = VisualizationService()
        result = viz_service.create_dashboard(
            dashboard_name=dashboard_name,
            charts=charts,
            layout=layout,
            description=description
        )
        
        logger.info(f"仪表板创建完成: {dashboard_name}")
        
        return jsonify({
            'success': True,
            'dashboard_id': result['dashboard_id'],
            'dashboard_name': dashboard_name,
            'created_at': result['created_at']
        })
        
    except Exception as e:
        logger.error(f"创建仪表板失败: {str(e)}")
        return jsonify({'error': f'创建仪表板失败: {str(e)}'}), 500

@visualization_bp.route('/dashboard/<dashboard_id>', methods=['GET'])
def get_dashboard(dashboard_id):
    """获取仪表板"""
    try:
        viz_service = VisualizationService()
        result = viz_service.get_dashboard(dashboard_id)
        
        if not result:
            return jsonify({'error': '仪表板不存在'}), 404
        
        return jsonify({
            'success': True,
            'dashboard_id': dashboard_id,
            'dashboard_name': result['dashboard_name'],
            'charts': result['charts'],
            'layout': result['layout'],
            'description': result['description'],
            'created_at': result['created_at'],
            'updated_at': result['updated_at']
        })
        
    except Exception as e:
        logger.error(f"获取仪表板失败: {str(e)}")
        return jsonify({'error': f'获取仪表板失败: {str(e)}'}), 500

@visualization_bp.route('/chart/<chart_id>', methods=['GET'])
def get_chart(chart_id):
    """获取图表"""
    try:
        viz_service = VisualizationService()
        result = viz_service.get_chart(chart_id)
        
        if not result:
            return jsonify({'error': '图表不存在'}), 404
        
        return jsonify({
            'success': True,
            'chart_id': chart_id,
            'chart_type': result['chart_type'],
            'chart_data': result['chart_data'],
            'chart_config': result['chart_config'],
            'created_at': result['created_at']
        })
        
    except Exception as e:
        logger.error(f"获取图表失败: {str(e)}")
        return jsonify({'error': f'获取图表失败: {str(e)}'}), 500

@visualization_bp.route('/export/chart/<chart_id>', methods=['GET'])
def export_chart(chart_id):
    """导出图表"""
    try:
        format_type = request.args.get('format', 'png')  # png, svg, pdf, html
        width = int(request.args.get('width', 800))
        height = int(request.args.get('height', 600))
        
        viz_service = VisualizationService()
        result = viz_service.export_chart(
            chart_id=chart_id,
            format_type=format_type,
            width=width,
            height=height
        )
        
        if not result:
            return jsonify({'error': '图表不存在'}), 404
        
        return jsonify({
            'success': True,
            'export_path': result['export_path'],
            'format': format_type,
            'file_size': result['file_size']
        })
        
    except Exception as e:
        logger.error(f"导出图表失败: {str(e)}")
        return jsonify({'error': f'导出图表失败: {str(e)}'}), 500

@visualization_bp.route('/list/charts', methods=['GET'])
def list_charts():
    """列出所有图表"""
    try:
        chart_type = request.args.get('chart_type')
        data_id = request.args.get('data_id')
        
        viz_service = VisualizationService()
        charts = viz_service.list_charts(
            chart_type=chart_type,
            data_id=data_id
        )
        
        return jsonify({
            'success': True,
            'charts': charts
        })
        
    except Exception as e:
        logger.error(f"列出图表失败: {str(e)}")
        return jsonify({'error': f'列出图表失败: {str(e)}'}), 500

@visualization_bp.route('/list/dashboards', methods=['GET'])
def list_dashboards():
    """列出所有仪表板"""
    try:
        viz_service = VisualizationService()
        dashboards = viz_service.list_dashboards()
        
        return jsonify({
            'success': True,
            'dashboards': dashboards
        })
        
    except Exception as e:
        logger.error(f"列出仪表板失败: {str(e)}")
        return jsonify({'error': f'列出仪表板失败: {str(e)}'}), 500

@visualization_bp.route('/delete/chart/<chart_id>', methods=['DELETE'])
def delete_chart(chart_id):
    """删除图表"""
    try:
        viz_service = VisualizationService()
        success = viz_service.delete_chart(chart_id)
        
        if not success:
            return jsonify({'error': '图表不存在'}), 404
        
        logger.info(f"图表已删除: {chart_id}")
        
        return jsonify({
            'success': True,
            'message': '图表已删除'
        })
        
    except Exception as e:
        logger.error(f"删除图表失败: {str(e)}")
        return jsonify({'error': f'删除图表失败: {str(e)}'}), 500

@visualization_bp.route('/delete/dashboard/<dashboard_id>', methods=['DELETE'])
def delete_dashboard(dashboard_id):
    """删除仪表板"""
    try:
        viz_service = VisualizationService()
        success = viz_service.delete_dashboard(dashboard_id)
        
        if not success:
            return jsonify({'error': '仪表板不存在'}), 404
        
        logger.info(f"仪表板已删除: {dashboard_id}")
        
        return jsonify({
            'success': True,
            'message': '仪表板已删除'
        })
        
    except Exception as e:
        logger.error(f"删除仪表板失败: {str(e)}")
        return jsonify({'error': f'删除仪表板失败: {str(e)}'}), 500