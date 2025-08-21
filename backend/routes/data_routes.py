from flask import Blueprint, request, jsonify, current_app
import pandas as pd
import numpy as np
import os
import uuid
from werkzeug.utils import secure_filename
import logging
from datetime import datetime

# 导入数据处理服务
from services.data_service import DataService

data_bp = Blueprint('data', __name__)
logger = logging.getLogger(__name__)

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls', 'json'}

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@data_bp.route('/import/csv', methods=['POST'])
def import_csv():
    """导入CSV文件"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': '没有文件被上传'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': '不支持的文件格式'}), 400
        
        # 保存文件
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # 获取参数
        encoding = request.form.get('encoding', 'utf-8')
        separator = request.form.get('separator', ',')
        header_row = int(request.form.get('header_row', 0))
        
        # 读取CSV文件
        data_service = DataService()
        result = data_service.import_csv(
            filepath=filepath,
            encoding=encoding,
            separator=separator,
            header_row=header_row
        )
        
        logger.info(f"成功导入CSV文件: {filename}, 数据形状: {result['shape']}")
        
        return jsonify({
            'success': True,
            'data_id': result['data_id'],
            'shape': result['shape'],
            'columns': result['columns'],
            'preview': result['preview'],
            'filename': filename
        })
        
    except Exception as e:
        logger.error(f"CSV导入失败: {str(e)}")
        return jsonify({'error': f'CSV导入失败: {str(e)}'}), 500

@data_bp.route('/import/excel', methods=['POST'])
def import_excel():
    """导入Excel文件"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': '没有文件被上传'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': '不支持的文件格式'}), 400
        
        # 保存文件
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # 获取参数
        sheet_name = request.form.get('sheet_name', 0)
        header_row = int(request.form.get('header_row', 0))
        
        # 读取Excel文件
        data_service = DataService()
        result = data_service.import_excel(
            filepath=filepath,
            sheet_name=sheet_name,
            header_row=header_row
        )
        
        logger.info(f"成功导入Excel文件: {filename}, 数据形状: {result['shape']}")
        
        return jsonify({
            'success': True,
            'data_id': result['data_id'],
            'shape': result['shape'],
            'columns': result['columns'],
            'preview': result['preview'],
            'filename': filename,
            'sheet_names': result.get('sheet_names', [])
        })
        
    except Exception as e:
        logger.error(f"Excel导入失败: {str(e)}")
        return jsonify({'error': f'Excel导入失败: {str(e)}'}), 500

@data_bp.route('/import/api', methods=['POST'])
def import_api():
    """从API导入数据"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        url = data.get('url')
        method = data.get('method', 'GET')
        headers = data.get('headers', {})
        params = data.get('params', {})
        
        if not url:
            return jsonify({'error': 'URL不能为空'}), 400
        
        # 从API导入数据
        data_service = DataService()
        result = data_service.import_from_api(
            url=url,
            method=method,
            headers=headers,
            params=params
        )
        
        logger.info(f"成功从API导入数据: {url}, 数据形状: {result['shape']}")
        
        return jsonify({
            'success': True,
            'data_id': result['data_id'],
            'shape': result['shape'],
            'columns': result['columns'],
            'preview': result['preview']
        })
        
    except Exception as e:
        logger.error(f"API导入失败: {str(e)}")
        return jsonify({'error': f'API导入失败: {str(e)}'}), 500

@data_bp.route('/process/completion', methods=['POST'])
def data_completion():
    """数据补全"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        method = data.get('method', 'mean')  # mean, median, mode, forward_fill, backward_fill
        columns = data.get('columns', [])  # 指定列，空则处理所有列
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        # 执行数据补全
        data_service = DataService()
        result = data_service.data_completion(
            data_id=data_id,
            method=method,
            columns=columns
        )
        
        logger.info(f"数据补全完成: {data_id}, 方法: {method}")
        
        return jsonify({
            'success': True,
            'data_id': result['data_id'],
            'shape': result['shape'],
            'missing_before': result['missing_before'],
            'missing_after': result['missing_after'],
            'preview': result['preview']
        })
        
    except Exception as e:
        logger.error(f"数据补全失败: {str(e)}")
        return jsonify({'error': f'数据补全失败: {str(e)}'}), 500

@data_bp.route('/process/cleaning', methods=['POST'])
def data_cleaning():
    """数据清洗"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        operations = data.get('operations', [])
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        # 执行数据清洗
        data_service = DataService()
        result = data_service.data_cleaning(
            data_id=data_id,
            operations=operations
        )
        
        logger.info(f"数据清洗完成: {data_id}, 操作数: {len(operations)}")
        
        return jsonify({
            'success': True,
            'data_id': result['data_id'],
            'shape': result['shape'],
            'operations_applied': result['operations_applied'],
            'preview': result['preview']
        })
        
    except Exception as e:
        logger.error(f"数据清洗失败: {str(e)}")
        return jsonify({'error': f'数据清洗失败: {str(e)}'}), 500

@data_bp.route('/process/split', methods=['POST'])
def train_test_split():
    """训练测试集分割"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        target_column = data.get('target_column')
        test_size = float(data.get('test_size', 0.2))
        random_state = data.get('random_state', 42)
        stratify = data.get('stratify', False)
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not target_column:
            return jsonify({'error': '目标列不能为空'}), 400
        
        # 执行训练测试集分割
        data_service = DataService()
        result = data_service.train_test_split(
            data_id=data_id,
            target_column=target_column,
            test_size=test_size,
            random_state=random_state,
            stratify=stratify
        )
        
        logger.info(f"训练测试集分割完成: {data_id}, 测试集比例: {test_size}")
        
        return jsonify({
            'success': True,
            'train_data_id': result['train_data_id'],
            'test_data_id': result['test_data_id'],
            'train_shape': result['train_shape'],
            'test_shape': result['test_shape'],
            'target_column': target_column
        })
        
    except Exception as e:
        logger.error(f"训练测试集分割失败: {str(e)}")
        return jsonify({'error': f'训练测试集分割失败: {str(e)}'}), 500

@data_bp.route('/info/<data_id>', methods=['GET'])
def get_data_info(data_id):
    """获取数据信息"""
    try:
        data_service = DataService()
        result = data_service.get_data_info(data_id)
        
        if not result:
            return jsonify({'error': '数据不存在'}), 404
        
        return jsonify({
            'success': True,
            'data_id': data_id,
            'shape': result['shape'],
            'columns': result['columns'],
            'dtypes': result['dtypes'],
            'missing_values': result['missing_values'],
            'preview': result['preview'],
            'statistics': result['statistics']
        })
        
    except Exception as e:
        logger.error(f"获取数据信息失败: {str(e)}")
        return jsonify({'error': f'获取数据信息失败: {str(e)}'}), 500

@data_bp.route('/preview/<data_id>', methods=['GET'])
def get_data_preview(data_id):
    """获取数据预览"""
    try:
        rows = int(request.args.get('rows', 10))
        
        data_service = DataService()
        result = data_service.get_data_preview(data_id, rows)
        
        if not result:
            return jsonify({'error': '数据不存在'}), 404
        
        return jsonify({
            'success': True,
            'data_id': data_id,
            'preview': result['preview'],
            'total_rows': result['total_rows']
        })
        
    except Exception as e:
        logger.error(f"获取数据预览失败: {str(e)}")
        return jsonify({'error': f'获取数据预览失败: {str(e)}'}), 500

@data_bp.route('/list', methods=['GET'])
def list_datasets():
    """列出所有数据集"""
    try:
        data_service = DataService()
        datasets = data_service.list_datasets()
        
        return jsonify({
            'success': True,
            'datasets': datasets
        })
        
    except Exception as e:
        logger.error(f"列出数据集失败: {str(e)}")
        return jsonify({'error': f'列出数据集失败: {str(e)}'}), 500

@data_bp.route('/delete/<data_id>', methods=['DELETE'])
def delete_dataset(data_id):
    """删除数据集"""
    try:
        data_service = DataService()
        success = data_service.delete_dataset(data_id)
        
        if not success:
            return jsonify({'error': '数据集不存在'}), 404
        
        logger.info(f"数据集已删除: {data_id}")
        
        return jsonify({
            'success': True,
            'message': '数据集已删除'
        })
        
    except Exception as e:
        logger.error(f"删除数据集失败: {str(e)}")
        return jsonify({'error': f'删除数据集失败: {str(e)}'}), 500