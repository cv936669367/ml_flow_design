from flask import Blueprint, request, jsonify, current_app
import os
import uuid
import logging
from datetime import datetime

# 导入模型服务
from services.model_service import ModelService

model_bp = Blueprint('models', __name__)
logger = logging.getLogger(__name__)

@model_bp.route('/pca/train', methods=['POST'])
def train_pca():
    """训练PCA模型"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        n_components = data.get('n_components')
        feature_columns = data.get('feature_columns', [])
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        # 训练PCA模型
        model_service = ModelService()
        result = model_service.train_pca(
            data_id=data_id,
            n_components=n_components,
            feature_columns=feature_columns
        )
        
        logger.info(f"PCA模型训练完成: {result['model_id']}")
        
        return jsonify({
            'success': True,
            'model_id': result['model_id'],
            'explained_variance_ratio': result['explained_variance_ratio'],
            'n_components': result['n_components'],
            'feature_names': result['feature_names']
        })
        
    except Exception as e:
        logger.error(f"PCA训练失败: {str(e)}")
        return jsonify({'error': f'PCA训练失败: {str(e)}'}), 500

@model_bp.route('/pls/train', methods=['POST'])
def train_pls():
    """训练PLS模型"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        target_column = data.get('target_column')
        n_components = data.get('n_components', 2)
        feature_columns = data.get('feature_columns', [])
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not target_column:
            return jsonify({'error': '目标列不能为空'}), 400
        
        # 训练PLS模型
        model_service = ModelService()
        result = model_service.train_pls(
            data_id=data_id,
            target_column=target_column,
            n_components=n_components,
            feature_columns=feature_columns
        )
        
        logger.info(f"PLS模型训练完成: {result['model_id']}")
        
        return jsonify({
            'success': True,
            'model_id': result['model_id'],
            'n_components': result['n_components'],
            'feature_names': result['feature_names'],
            'target_column': target_column,
            'score': result.get('score')
        })
        
    except Exception as e:
        logger.error(f"PLS训练失败: {str(e)}")
        return jsonify({'error': f'PLS训练失败: {str(e)}'}), 500

@model_bp.route('/decision_tree/train', methods=['POST'])
def train_decision_tree():
    """训练决策树模型"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        target_column = data.get('target_column')
        feature_columns = data.get('feature_columns', [])
        max_depth = data.get('max_depth')
        min_samples_split = data.get('min_samples_split', 2)
        min_samples_leaf = data.get('min_samples_leaf', 1)
        criterion = data.get('criterion', 'gini')
        random_state = data.get('random_state', 42)
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not target_column:
            return jsonify({'error': '目标列不能为空'}), 400
        
        # 训练决策树模型
        model_service = ModelService()
        result = model_service.train_decision_tree(
            data_id=data_id,
            target_column=target_column,
            feature_columns=feature_columns,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            min_samples_leaf=min_samples_leaf,
            criterion=criterion,
            random_state=random_state
        )
        
        logger.info(f"决策树模型训练完成: {result['model_id']}")
        
        return jsonify({
            'success': True,
            'model_id': result['model_id'],
            'accuracy': result['accuracy'],
            'feature_importance': result['feature_importance'],
            'feature_names': result['feature_names'],
            'target_column': target_column,
            'model_params': result['model_params']
        })
        
    except Exception as e:
        logger.error(f"决策树训练失败: {str(e)}")
        return jsonify({'error': f'决策树训练失败: {str(e)}'}), 500

@model_bp.route('/random_forest/train', methods=['POST'])
def train_random_forest():
    """训练随机森林模型"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        target_column = data.get('target_column')
        feature_columns = data.get('feature_columns', [])
        n_estimators = data.get('n_estimators', 100)
        max_depth = data.get('max_depth')
        min_samples_split = data.get('min_samples_split', 2)
        min_samples_leaf = data.get('min_samples_leaf', 1)
        criterion = data.get('criterion', 'gini')
        random_state = data.get('random_state', 42)
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not target_column:
            return jsonify({'error': '目标列不能为空'}), 400
        
        # 训练随机森林模型
        model_service = ModelService()
        result = model_service.train_random_forest(
            data_id=data_id,
            target_column=target_column,
            feature_columns=feature_columns,
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            min_samples_leaf=min_samples_leaf,
            criterion=criterion,
            random_state=random_state
        )
        
        logger.info(f"随机森林模型训练完成: {result['model_id']}")
        
        return jsonify({
            'success': True,
            'model_id': result['model_id'],
            'accuracy': result['accuracy'],
            'feature_importance': result['feature_importance'],
            'feature_names': result['feature_names'],
            'target_column': target_column,
            'model_params': result['model_params']
        })
        
    except Exception as e:
        logger.error(f"随机森林训练失败: {str(e)}")
        return jsonify({'error': f'随机森林训练失败: {str(e)}'}), 500

@model_bp.route('/sarima/train', methods=['POST'])
def train_sarima():
    """训练SARIMA时间序列模型"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        data_id = data.get('data_id')
        target_column = data.get('target_column')
        date_column = data.get('date_column')
        order = data.get('order', [1, 1, 1])  # (p, d, q)
        seasonal_order = data.get('seasonal_order', [1, 1, 1, 12])  # (P, D, Q, s)
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not target_column:
            return jsonify({'error': '目标列不能为空'}), 400
        
        # 训练SARIMA模型
        model_service = ModelService()
        result = model_service.train_sarima(
            data_id=data_id,
            target_column=target_column,
            date_column=date_column,
            order=order,
            seasonal_order=seasonal_order
        )
        
        logger.info(f"SARIMA模型训练完成: {result['model_id']}")
        
        return jsonify({
            'success': True,
            'model_id': result['model_id'],
            'aic': result['aic'],
            'bic': result['bic'],
            'order': order,
            'seasonal_order': seasonal_order,
            'target_column': target_column,
            'forecast_summary': result.get('forecast_summary')
        })
        
    except Exception as e:
        logger.error(f"SARIMA训练失败: {str(e)}")
        return jsonify({'error': f'SARIMA训练失败: {str(e)}'}), 500

@model_bp.route('/predict', methods=['POST'])
def predict():
    """使用模型进行预测"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        model_id = data.get('model_id')
        data_id = data.get('data_id')
        
        if not model_id:
            return jsonify({'error': '模型ID不能为空'}), 400
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        # 执行预测
        model_service = ModelService()
        result = model_service.predict(
            model_id=model_id,
            data_id=data_id
        )
        
        logger.info(f"预测完成: 模型 {model_id}, 数据 {data_id}")
        
        return jsonify({
            'success': True,
            'predictions': result['predictions'],
            'prediction_data_id': result.get('prediction_data_id'),
            'model_type': result['model_type'],
            'prediction_shape': result.get('prediction_shape')
        })
        
    except Exception as e:
        logger.error(f"预测失败: {str(e)}")
        return jsonify({'error': f'预测失败: {str(e)}'}), 500

@model_bp.route('/evaluate', methods=['POST'])
def evaluate_model():
    """评估模型性能"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        model_id = data.get('model_id')
        test_data_id = data.get('test_data_id')
        target_column = data.get('target_column')
        
        if not model_id:
            return jsonify({'error': '模型ID不能为空'}), 400
        
        if not test_data_id:
            return jsonify({'error': '测试数据ID不能为空'}), 400
        
        # 评估模型
        model_service = ModelService()
        result = model_service.evaluate_model(
            model_id=model_id,
            test_data_id=test_data_id,
            target_column=target_column
        )
        
        logger.info(f"模型评估完成: {model_id}")
        
        return jsonify({
            'success': True,
            'model_id': model_id,
            'metrics': result['metrics'],
            'model_type': result['model_type'],
            'confusion_matrix': result.get('confusion_matrix'),
            'classification_report': result.get('classification_report')
        })
        
    except Exception as e:
        logger.error(f"模型评估失败: {str(e)}")
        return jsonify({'error': f'模型评估失败: {str(e)}'}), 500

@model_bp.route('/save', methods=['POST'])
def save_model():
    """保存模型到文件"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        model_id = data.get('model_id')
        model_name = data.get('model_name')
        description = data.get('description', '')
        
        if not model_id:
            return jsonify({'error': '模型ID不能为空'}), 400
        
        if not model_name:
            return jsonify({'error': '模型名称不能为空'}), 400
        
        # 保存模型
        model_service = ModelService()
        result = model_service.save_model(
            model_id=model_id,
            model_name=model_name,
            description=description
        )
        
        logger.info(f"模型已保存: {model_name}")
        
        return jsonify({
            'success': True,
            'model_path': result['model_path'],
            'model_name': model_name,
            'saved_at': result['saved_at']
        })
        
    except Exception as e:
        logger.error(f"模型保存失败: {str(e)}")
        return jsonify({'error': f'模型保存失败: {str(e)}'}), 500

@model_bp.route('/load', methods=['POST'])
def load_model():
    """从文件加载模型"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        model_path = data.get('model_path')
        
        if not model_path:
            return jsonify({'error': '模型路径不能为空'}), 400
        
        # 加载模型
        model_service = ModelService()
        result = model_service.load_model(model_path)
        
        logger.info(f"模型已加载: {model_path}")
        
        return jsonify({
            'success': True,
            'model_id': result['model_id'],
            'model_type': result['model_type'],
            'model_info': result['model_info'],
            'loaded_at': result['loaded_at']
        })
        
    except Exception as e:
        logger.error(f"模型加载失败: {str(e)}")
        return jsonify({'error': f'模型加载失败: {str(e)}'}), 500

@model_bp.route('/info/<model_id>', methods=['GET'])
def get_model_info(model_id):
    """获取模型信息"""
    try:
        model_service = ModelService()
        result = model_service.get_model_info(model_id)
        
        if not result:
            return jsonify({'error': '模型不存在'}), 404
        
        return jsonify({
            'success': True,
            'model_id': model_id,
            'model_type': result['model_type'],
            'model_params': result['model_params'],
            'training_info': result['training_info'],
            'created_at': result['created_at']
        })
        
    except Exception as e:
        logger.error(f"获取模型信息失败: {str(e)}")
        return jsonify({'error': f'获取模型信息失败: {str(e)}'}), 500

@model_bp.route('/list', methods=['GET'])
def list_models():
    """列出所有模型"""
    try:
        model_service = ModelService()
        models = model_service.list_models()
        
        return jsonify({
            'success': True,
            'models': models
        })
        
    except Exception as e:
        logger.error(f"列出模型失败: {str(e)}")
        return jsonify({'error': f'列出模型失败: {str(e)}'}), 500

@model_bp.route('/delete/<model_id>', methods=['DELETE'])
def delete_model(model_id):
    """删除模型"""
    try:
        model_service = ModelService()
        success = model_service.delete_model(model_id)
        
        if not success:
            return jsonify({'error': '模型不存在'}), 404
        
        logger.info(f"模型已删除: {model_id}")
        
        return jsonify({
            'success': True,
            'message': '模型已删除'
        })
        
    except Exception as e:
        logger.error(f"删除模型失败: {str(e)}")
        return jsonify({'error': f'删除模型失败: {str(e)}'}), 500