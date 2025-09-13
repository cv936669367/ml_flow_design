#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Node execution engine for executing individual nodes with dependency management.
"""

import json
import logging
import importlib
import requests
import time
from typing import Dict, List, Optional, Any, Tuple, Type
from datetime import datetime
from abc import ABC, abstractmethod

from models import NodeType, NodeExecution
from utils.redis_manager import get_redis_manager

logger = logging.getLogger(__name__)


class BaseNodeExecutor(ABC):
    """
    节点执行器基类
    
    所有具体的节点执行器都应该继承此类
    """
    
    def __init__(self, node: Dict[str, Any], execution_id: str):
        """
        初始化执行器
        
        Args:
            node: 节点数据字典（来自flow_data）
            execution_id: 执行ID
        """
        self.node = node
        self.execution_id = execution_id
        self.redis_manager = get_redis_manager()
        self.logger = logging.getLogger(f"{self.__class__.__name__}")
    
    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行节点
        
        Args:
            input_data: 输入数据
            
        Returns:
            (是否成功, 消息, 输出数据)
        """
        pass
    
    def validate_inputs(self, input_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        验证输入数据
        
        Args:
            input_data: 输入数据
            
        Returns:
            (是否有效, 错误列表)
        """
        errors = []
        
        # 从节点数据中获取输入模式
        node_data = self.node.get('data', {})
        input_schema = node_data.get('input_schema')
        
        if not input_schema:
            return True, errors
        
        for port, config in input_schema.items():
            if config.get('required', False) and port not in input_data:
                errors.append(f"缺少必需输入: {port}")
            
            if port in input_data:
                # 验证数据类型
                expected_type = config.get('type')
                if expected_type:
                    value = input_data[port]
                    if not self._validate_data_type(value, expected_type):
                        errors.append(f"输入 {port} 的数据类型不匹配，期望: {expected_type}")
        
        return len(errors) == 0, errors
    
    def _validate_data_type(self, value: Any, expected_type: str) -> bool:
        """
        验证数据类型
        
        Args:
            value: 值
            expected_type: 期望类型
            
        Returns:
            是否匹配
        """
        type_mapping = {
            'string': str,
            'integer': int,
            'number': (int, float),
            'boolean': bool,
            'array': list,
            'object': dict,
            'dataframe': dict,  # 简化处理，实际项目中可能需要更复杂的验证
            'any': object
        }
        
        expected_python_type = type_mapping.get(expected_type, object)
        return isinstance(value, expected_python_type)
    
    def log(self, message: str, level: str = "info"):
        """
        记录日志
        
        Args:
            message: 日志消息
            level: 日志级别
        """
        self.logger.log(getattr(logging, level.upper()), message)
        self.redis_manager.add_node_log(self.node['id'], self.execution_id, message, level)


class DataImportExecutor(BaseNodeExecutor):
    """
    数据导入节点执行器
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据导入
        """
        try:
            node_data = self.node.get('data', {})
            node_label = self.node.get('text', node_data.get('type', 'unknown'))
            self.log(f"开始执行数据导入节点: {node_label}")
            
            # 获取参数
            params = node_data.get('config', {})
            file_path = params.get('file_path')
            
            if not file_path:
                return False, "缺少文件路径参数", {}
            
            # 模拟数据导入
            import pandas as pd
            
            node_type = node_data.get('type')
            if node_type == 'csv_import':
                encoding = params.get('encoding', 'utf-8')
                separator = params.get('separator', ',')
                
                # 实际项目中这里会读取真实文件
                # df = pd.read_csv(file_path, encoding=encoding, sep=separator)
                
                # 模拟数据
                data = {
                    'data_id': f"csv_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'rows': 100,
                    'columns': ['col1', 'col2', 'col3'],
                    'file_path': file_path,
                    'type': 'dataframe'
                }
                
            elif node_type == 'excel_import':
                sheet_name = params.get('sheet_name', 0)
                
                # 模拟数据
                data = {
                    'data_id': f"excel_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'rows': 150,
                    'columns': ['name', 'age', 'city'],
                    'file_path': file_path,
                    'sheet_name': sheet_name,
                    'type': 'dataframe'
                }
                
            elif node_type == 'api_import':
                return self._execute_api_import(params)
            
            else:
                return False, f"不支持的数据导入类型: {node_type}", {}
            
            self.log(f"数据导入成功: {data['rows']} 行, {len(data['columns'])} 列")
            
            return True, "导入成功", {'data': data}
            
        except Exception as e:
            self.log(f"数据导入失败: {str(e)}", "error")
            return False, f"导入失败: {str(e)}", {}


class DataProcessingExecutor(BaseNodeExecutor):
    """
    数据处理节点执行器
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据处理
        """
        try:
            node_data = self.node.get('data', {})
            node_label = self.node.get('text', node_data.get('type', 'unknown'))
            self.log(f"开始执行数据处理节点: {node_label}")
            
            # 获取输入数据
            data = input_data.get('data')
            if not data:
                return False, "缺少输入数据", {}
            
            # 获取参数
            params = node_data.get('config', {})
            
            node_type = node_data.get('type')
            if node_type == 'data_cleaning':
                remove_duplicates = params.get('remove_duplicates', True)
                handle_missing = params.get('handle_missing', 'drop')
                
                # 模拟数据清洗
                processed_data = data.copy()
                processed_data['data_id'] = f"cleaned_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                processed_data['rows'] = int(data['rows'] * 0.95)  # 模拟清洗后行数减少
                
                self.log(f"数据清洗完成: {processed_data['rows']} 行")
                
            elif node_type == 'train_test_split':
                test_size = params.get('test_size', 0.2)
                random_state = params.get('random_state', 42)
                
                # 模拟训练测试集分割
                total_rows = data['rows']
                train_rows = int(total_rows * (1 - test_size))
                
            elif self.node.node_type == 'xy_split':
                target_columns = params.get('target_columns', [])
                feature_columns = params.get('feature_columns', [])
                drop_na = params.get('drop_na', False)
                
                if not target_columns:
                    return False, "必须指定目标列(Y)", {}
                
                # 模拟X-Y分离
                total_rows = data.get('rows', 100)
                total_columns = data.get('columns', 10)
                
                # 如果没有指定特征列，则使用除目标列外的所有列
                if not feature_columns:
                    # 假设总列数减去目标列数
                    feature_count = total_columns - len(target_columns)
                else:
                    feature_count = len(feature_columns)
                
                # 如果启用删除缺失值，模拟行数减少
                final_rows = int(total_rows * 0.95) if drop_na else total_rows
                
                x_data = {
                    'data_id': f"x_features_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'rows': final_rows,
                    'columns': feature_count,
                    'type': 'dataframe',
                    'source': f"X特征数据来自{data.get('data_id', 'unknown')}",
                    'feature_columns': feature_columns if feature_columns else f"自动选择{feature_count}个特征列"
                }
                
                y_data = {
                    'data_id': f"y_target_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'rows': final_rows,
                    'columns': len(target_columns),
                    'type': 'dataframe',
                    'source': f"Y目标数据来自{data.get('data_id', 'unknown')}",
                    'target_columns': target_columns
                }
                
                self.log(f"X-Y分离完成: X特征数据 {x_data['rows']}行×{x_data['columns']}列, Y目标数据 {y_data['rows']}行×{y_data['columns']}列")
                
                return True, "X-Y分离执行成功", {
                    'x_data': x_data,
                    'y_data': y_data
                }
                
            elif self.node.node_type == 'data_normalization':
                method = params.get('method', 'zscore')
                columns = params.get('columns', [])
                feature_range = params.get('feature_range', '0,1')
                with_mean = params.get('with_mean', True)
                with_std = params.get('with_std', True)
                
                # 解析特征范围
                try:
                    min_val, max_val = map(float, feature_range.split(','))
                except:
                    min_val, max_val = 0.0, 1.0
                
                # 创建标准化器对象
                scaler = {
                    'scaler_id': f"scaler_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'type': 'scaler',
                    'method': method,
                    'columns': columns if columns else data['columns'],
                    'feature_range': [min_val, max_val] if method == 'minmax' else None,
                    'with_mean': with_mean,
                    'with_std': with_std,
                    'fitted': False,  # 标记是否已拟合
                    'source_data_id': data.get('data_id', 'unknown'),
                    'created_at': datetime.now().isoformat()
                }
                
                self.log(f"标准化器创建完成: 方法={method}, 处理列数={len(scaler['columns'])}")
                
                return True, "标准化器创建成功", {
                     'scaler': scaler
                 }
            
            elif self.node.node_type == 'apply_scaler':
                scaler = input_data.get('scaler')
                if not scaler:
                    return False, "缺少标准化器", {}
                
                fit_transform = params.get('fit_transform', True)
                transform_only = params.get('transform_only', False)
                
                # 模拟应用标准化器
                transformed_data = {
                    'data_id': f"transformed_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'rows': data['rows'],
                    'columns': data['columns'],
                    'type': 'dataframe',
                    'scaler_id': scaler.get('scaler_id'),
                    'normalization_method': scaler.get('method'),
                    'source': f"标准化数据来自{data.get('data_id', 'unknown')}",
                    'fitted': fit_transform or scaler.get('fitted', False)
                }
                
                # 更新标准化器状态
                if fit_transform:
                    scaler['fitted'] = True
                
                operation = "拟合并转换" if fit_transform else "转换"
                self.log(f"标准化器应用完成: {operation}, 方法={scaler.get('method')}")
                
                return True, "标准化器应用成功", {
                    'data': transformed_data
                }
                
            else:
                return False, f"不支持的数据处理类型: {self.node.node_type}", {}
            
        except Exception as e:
            error_msg = f"数据处理执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}


class MachineLearningExecutor(BaseNodeExecutor):
    """
    机器学习节点执行器
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行机器学习
        """
        try:
            self.log(f"开始执行机器学习节点: {self.node.label}")
            
            # 获取输入数据
            train_data = input_data.get('train_data') or input_data.get('data')
            if not train_data:
                return False, "缺少训练数据", {}
            
            # 获取参数
            params = self.node.parameters or {}
            
            if self.node.node_type == 'decision_tree':
                max_depth = params.get('max_depth')
                min_samples_split = params.get('min_samples_split', 2)
                
                # 模拟决策树训练
                model = {
                    'model_id': f"dt_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'type': 'decision_tree',
                    'max_depth': max_depth,
                    'min_samples_split': min_samples_split,
                    'accuracy': 0.85,  # 模拟准确率
                    'feature_importance': {'col1': 0.4, 'col2': 0.35, 'col3': 0.25}
                }
                
                predictions = {
                    'prediction_id': f"pred_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'model_id': model['model_id'],
                    'predictions': [0, 1, 0, 1, 1] * 20,  # 模拟预测结果
                    'confidence': [0.8, 0.9, 0.7, 0.85, 0.92] * 20
                }
                
                self.log(f"决策树训练完成: 准确率 {model['accuracy']}")
                
            elif self.node.node_type == 'random_forest':
                n_estimators = params.get('n_estimators', 100)
                max_depth = params.get('max_depth')
                
                # 模拟随机森林训练
                model = {
                    'model_id': f"rf_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'type': 'random_forest',
                    'n_estimators': n_estimators,
                    'max_depth': max_depth,
                    'accuracy': 0.92,  # 模拟准确率
                    'feature_importance': {'col1': 0.45, 'col2': 0.30, 'col3': 0.25}
                }
                
                predictions = {
                    'prediction_id': f"pred_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'model_id': model['model_id'],
                    'predictions': [1, 0, 1, 1, 0] * 20,  # 模拟预测结果
                    'confidence': [0.85, 0.88, 0.82, 0.90, 0.87] * 20
                }
                
                self.log(f"随机森林训练完成: 准确率 {model['accuracy']}")
            
            else:
                return False, f"不支持的模型类型: {self.node.node_type}", {}
            
            return True, "训练成功", {
                'model': model,
                'predictions': predictions
            }
            
        except Exception as e:
            self.log(f"机器学习执行失败: {str(e)}", "error")
            return False, f"执行失败: {str(e)}", {}


class VisualizationExecutor(BaseNodeExecutor):
    """
    可视化节点执行器
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行可视化
        """
        try:
            self.log(f"开始执行可视化节点: {self.node.label}")
            
            # 获取输入数据
            data = input_data.get('data')
            if not data:
                return False, "缺少输入数据", {}
            
            # 获取参数
            params = self.node.parameters or {}
            title = params.get('title', f'{self.node.node_type}图表')
            
            # 模拟图表生成
            chart = {
                'chart_id': f"chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'type': self.node.node_type,
                'title': title,
                'data_source': data.get('data_id'),
                'config': params,
                'url': f"/charts/{self.node.node_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            }
            
            self.log(f"图表生成完成: {chart['type']} - {title}")
            
            return True, "可视化成功", {'chart': chart}
            
        except Exception as e:
            self.log(f"可视化执行失败: {str(e)}", "error")
            return False, f"执行失败: {str(e)}", {}


class PredictionExecutor(BaseNodeExecutor):
    """
    预测节点执行器
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行预测节点
        
        Args:
            input_data: 输入数据
            
        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            node_type = self.node.node_type
            config = self.node.parameters or {}
            
            if node_type == 'predict_data':
                # 预测数据节点
                model = input_data.get('model', {})
                dataframe = input_data.get('dataframe', {})
                
                output_column = config.get('output_column', 'prediction')
                include_probability = config.get('include_probability', False)
                
                # 模拟预测结果
                prediction_data = {
                    'columns': dataframe.get('columns', []) + [output_column],
                    'data': [],
                    'shape': [0, 0],
                    'dtypes': {},
                    'prediction_info': {
                        'model_type': model.get('model_type', 'unknown'),
                        'output_column': output_column,
                        'include_probability': include_probability
                    }
                }
                
                # 如果包含概率，添加概率列
                if include_probability:
                    prediction_data['columns'].append(f'{output_column}_probability')
                
                return True, "数据预测完成", {
                    'dataframe': prediction_data
                }
                
            elif node_type == 'field_transformation':
                # 字段转换节点
                dataframe = input_data.get('dataframe', {})
                
                target_column = config.get('target_column', '')
                mapping_type = config.get('mapping_type', 'value_to_label')
                mapping_dict = config.get('mapping_dict', '{}')
                output_column = config.get('output_column', f'{target_column}_transformed')
                
                try:
                    mapping = json.loads(mapping_dict) if isinstance(mapping_dict, str) else mapping_dict
                except:
                    mapping = {}
                
                # 模拟字段转换结果
                transformed_data = {
                    'columns': dataframe.get('columns', []) + [output_column],
                    'data': [],
                    'shape': [0, 0],
                    'dtypes': {},
                    'transformation_info': {
                        'target_column': target_column,
                        'mapping_type': mapping_type,
                        'mapping_dict': mapping,
                        'output_column': output_column
                    }
                }
                
                return True, "字段转换完成", {
                    'dataframe': transformed_data
                }
            
            return False, f"不支持的预测节点类型: {node_type}", {}
            
        except Exception as e:
            error_msg = f"预测执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}


class LoadingExecutor(BaseNodeExecutor):
    """
    加载节点执行器
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行加载节点
        
        Args:
            input_data: 输入数据
            
        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            node_type = self.node.node_type
            config = self.node.parameters or {}
            
            if node_type == 'load_model':
                # 加载模型节点
                model_path = config.get('model_path', '')
                model_type = config.get('model_type', 'sklearn')
                model_name = config.get('model_name', 'loaded_model')
                preprocessing_info = config.get('preprocessing_info', '{}')
                
                try:
                    preprocessing = json.loads(preprocessing_info) if isinstance(preprocessing_info, str) else preprocessing_info
                except:
                    preprocessing = {}
                
                # 模拟模型加载
                model_data = {
                    'model_type': model_type,
                    'model_name': model_name,
                    'model_path': model_path,
                    'preprocessing_info': preprocessing,
                    'loaded_at': datetime.now().isoformat(),
                    'status': 'loaded'
                }
                
                return True, f"模型 {model_name} 加载成功", {
                    'model': model_data
                }
            
            return False, f"不支持的加载节点类型: {node_type}", {}
            
        except Exception as e:
            error_msg = f"模型加载失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}


class EvaluationExecutor(BaseNodeExecutor):
    """
    评估节点执行器
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行评估节点
        
        Args:
            input_data: 输入数据
            
        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            node_type = self.node.node_type
            config = self.node.parameters or {}
            
            if node_type == 'model_evaluation':
                # 模型评估节点
                y_true = input_data.get('y_true', {})
                y_pred = input_data.get('y_pred', {})
                
                task_type = config.get('task_type', 'regression')
                metrics = config.get('metrics', [])
                
                # 模拟评估指标计算
                metrics_result = {}
                if task_type == 'regression':
                    if 'mse' in metrics:
                        metrics_result['mse'] = 0.25
                    if 'rmse' in metrics:
                        metrics_result['rmse'] = 0.5
                    if 'mae' in metrics:
                        metrics_result['mae'] = 0.4
                    if 'r2' in metrics:
                        metrics_result['r2'] = 0.85
                else:  # classification
                    if 'accuracy' in metrics:
                        metrics_result['accuracy'] = 0.92
                    if 'precision' in metrics:
                        metrics_result['precision'] = 0.89
                    if 'recall' in metrics:
                        metrics_result['recall'] = 0.94
                    if 'f1' in metrics:
                        metrics_result['f1'] = 0.91
                    if 'auc_roc' in metrics:
                        metrics_result['auc_roc'] = 0.96
                
                return True, "模型评估完成", {
                    'metrics': metrics_result
                }
                
            elif node_type == 'confusion_matrix':
                # 混淆矩阵节点
                y_true = input_data.get('y_true', {})
                y_pred = input_data.get('y_pred', {})
                
                normalize = config.get('normalize', 'none')
                class_labels = config.get('class_labels', [])
                
                # 模拟混淆矩阵
                matrix_data = {
                    'columns': class_labels or ['Class_0', 'Class_1'],
                    'data': [[85, 5], [10, 90]],
                    'shape': [2, 2],
                    'normalize': normalize
                }
                
                visualization_data = {
                    'type': 'confusion_matrix',
                    'matrix': matrix_data,
                    'labels': class_labels
                }
                
                return True, "混淆矩阵生成完成", {
                    'matrix': matrix_data,
                    'visualization': visualization_data
                }
                
            elif node_type == 'classification_report':
                # 分类报告节点
                y_true = input_data.get('y_true', {})
                y_pred = input_data.get('y_pred', {})
                
                target_names = config.get('target_names', [])
                digits = config.get('digits', 2)
                
                # 模拟分类报告
                report_data = {
                    'columns': ['precision', 'recall', 'f1-score', 'support'],
                    'data': [
                        [0.89, 0.94, 0.91, 90],
                        [0.92, 0.87, 0.89, 95],
                        [0.90, 0.90, 0.90, 185]  # macro avg
                    ],
                    'index': target_names or ['Class_0', 'Class_1', 'macro avg'],
                    'shape': [3, 4],
                    'digits': digits
                }
                
                return True, "分类报告生成完成", {
                    'report': report_data
                }
                
            elif node_type == 'roc_curve':
                # ROC曲线节点
                y_true = input_data.get('y_true', {})
                y_score = input_data.get('y_score', {})
                
                pos_label = config.get('pos_label', 1)
                drop_intermediate = config.get('drop_intermediate', True)
                
                # 模拟ROC曲线数据
                roc_data = {
                    'columns': ['fpr', 'tpr', 'thresholds'],
                    'data': [
                        [0.0, 0.0, 1.0],
                        [0.1, 0.8, 0.8],
                        [0.2, 0.9, 0.6],
                        [1.0, 1.0, 0.0]
                    ],
                    'shape': [4, 3]
                }
                
                auc_score = 0.96
                
                return True, "ROC曲线生成完成", {
                    'roc_data': roc_data,
                    'auc_score': auc_score
                }
            
            return False, f"不支持的评估节点类型: {node_type}", {}
            
        except Exception as e:
            error_msg = f"评估执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}


class NodeExecutionEngine:
    """
    节点执行引擎
    
    负责管理和执行不同类型的节点
    """
    
    def __init__(self):
        """
        初始化执行引擎
        """
        self.redis_manager = get_redis_manager()
        
        # 注册节点执行器
        self.executors = {
            # 数据导入
            'csv_import': DataImportExecutor,
            'excel_import': DataImportExecutor,
            'api_import': DataImportExecutor,
            'database_import': DataImportExecutor,
            
            # 数据处理
            'data_cleaning': DataProcessingExecutor,
            'data_completion': DataProcessingExecutor,
            'train_test_split': DataProcessingExecutor,
            'table_merge': DataProcessingExecutor,
            'data_normalization': DataProcessingExecutor,
            'apply_scaler': DataProcessingExecutor,
            'xy_split': DataProcessingExecutor,
            
            # 机器学习
            'pca': MachineLearningExecutor,
            'pls': MachineLearningExecutor,
            'decision_tree': MachineLearningExecutor,
            'random_forest': MachineLearningExecutor,
            'sarima': MachineLearningExecutor,
            
            # 可视化
            'table_chart': VisualizationExecutor,
            'line_chart': VisualizationExecutor,
            'bar_chart': VisualizationExecutor,
            'scatter_chart': VisualizationExecutor,
            'histogram': VisualizationExecutor,
            'pie_chart': VisualizationExecutor,
            'heatmap': VisualizationExecutor,
            
            # 预测
            'predict_data': PredictionExecutor,
            'field_transformation': PredictionExecutor,
            
            # 加载
            'load_model': LoadingExecutor,
            
            # 评估
            'model_evaluation': EvaluationExecutor,
            'confusion_matrix': EvaluationExecutor,
            'classification_report': EvaluationExecutor,
            'roc_curve': EvaluationExecutor,
        }
    
    def execute_node(self, node: Dict[str, Any], execution_id: str, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行节点
        
        Args:
            node: 节点数据字典（来自flow_data）
            execution_id: 执行ID
            input_data: 输入数据
            
        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            # 获取节点类型
            node_type = node.get('data', {}).get('type')
            if not node_type:
                return False, "节点类型未定义", {}
            
            # 获取执行器类
            executor_class = self.executors.get(node_type)
            if not executor_class:
                return False, f"不支持的节点类型: {node_type}", {}
            
            # 创建执行器实例
            executor = executor_class(node, execution_id)
            
            # 验证输入
            is_valid, errors = executor.validate_inputs(input_data)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}
            
            # 执行节点
            success, message, output_data = executor.execute(input_data)
            
            if success:
                logger.info(f"节点执行成功: {node['id']} ({node_type})")
            else:
                logger.error(f"节点执行失败: {node['id']} ({node_type}) - {message}")
            
            return success, message, output_data
            
        except Exception as e:
            logger.error(f"节点执行异常: {node.get('id', 'unknown')} - {str(e)}")
            return False, f"执行异常: {str(e)}", {}
    
    def validate_node_inputs(self, node: Dict[str, Any], input_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        验证节点输入
        
        Args:
            node: 节点数据字典（来自flow_data）
            input_data: 输入数据
            
        Returns:
            (是否有效, 错误列表)
        """
        try:
            node_type = node.get('data', {}).get('type')
            if not node_type:
                return False, ["节点类型未定义"]
            
            executor_class = self.executors.get(node_type)
            if not executor_class:
                return False, [f"不支持的节点类型: {node_type}"]
            
            # 创建临时执行器实例
            executor = executor_class(node, "validation")
            return executor.validate_inputs(input_data)
            
        except Exception as e:
            logger.error(f"验证节点输入失败: {str(e)}")
            return False, [f"验证失败: {str(e)}"]
    
    def get_node_dependencies(self, node_id: str, instance_id: str) -> List[str]:
        """
        获取节点的依赖节点列表
        
        Args:
            node_id: 节点ID
            instance_id: 流程实例ID
            
        Returns:
            依赖节点ID列表
        """
        try:
            from models.flow_instances import FlowInstance
            
            # 从FlowInstance的flow_data中获取边信息
            instance = FlowInstance.query.get(instance_id)
            if not instance or not instance.flow_data:
                return []
            
            # 筛选目标节点的输入连线
            edges = instance.flow_data.get('edges', [])
            incoming_edges = [edge for edge in edges if edge.get('to') == node_id]
            
            return [edge.get('from') for edge in incoming_edges if edge.get('from')]
            
        except Exception as e:
            logger.error(f"获取节点依赖失败: {str(e)}")
            return []
    
    def check_node_ready(self, node_id: str, execution_id: str) -> bool:
        """
        检查节点是否可以执行（所有依赖已完成）
        
        Args:
            node_id: 节点ID
            execution_id: 执行ID
            
        Returns:
            是否可以执行
        """
        try:
            from models import FlowExecution
            
            # 获取执行记录
            execution = FlowExecution.query.get(execution_id)
            if not execution:
                return False
            
            # 获取依赖节点
            dependencies = self.get_node_dependencies(node_id, execution.instance_id)
            
            # 检查所有依赖节点是否已完成
            for dep_node_id in dependencies:
                dep_status = self.redis_manager.get_node_status(dep_node_id, execution_id)
                if not dep_status or dep_status.get('status') != 'success':
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"检查节点就绪状态失败: {str(e)}")
            return False
    
    def get_node_output(self, node_id: str, execution_id: str) -> Optional[Dict[str, Any]]:
        """
        获取节点输出数据
        
        Args:
            node_id: 节点ID
            execution_id: 执行ID
            
        Returns:
            输出数据或None
        """
        try:
            return self.redis_manager.get_node_variables(execution_id, node_id)
        except Exception as e:
            logger.error(f"获取节点输出失败: {str(e)}")
            return None
    
    def register_executor(self, node_type: str, executor_class: Type[BaseNodeExecutor]):
        """
        注册自定义节点执行器
        
        Args:
            node_type: 节点类型
            executor_class: 执行器类
        """
        if not issubclass(executor_class, BaseNodeExecutor):
            raise ValueError("执行器类必须继承BaseNodeExecutor")
        
        self.executors[node_type] = executor_class
        logger.info(f"注册节点执行器: {node_type} -> {executor_class.__name__}")
    
    def get_supported_node_types(self) -> List[str]:
        """
        获取支持的节点类型列表
        
        Returns:
            节点类型列表
        """
        return list(self.executors.keys())


# 全局节点执行引擎实例
node_execution_engine = NodeExecutionEngine()


def get_node_execution_engine() -> NodeExecutionEngine:
    """
    获取节点执行引擎实例（单例模式）
    
    Returns:
        节点执行引擎实例
    """
    return node_execution_engine