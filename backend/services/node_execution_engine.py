#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Node execution engine for executing individual nodes with dependency management.
"""

import json
import logging
import importlib
from typing import Dict, List, Optional, Any, Tuple, Type
from datetime import datetime
from abc import ABC, abstractmethod

from models import FlowNode, NodeType, NodeExecution
from utils.redis_manager import get_redis_manager

logger = logging.getLogger(__name__)


class BaseNodeExecutor(ABC):
    """
    节点执行器基类
    
    所有具体的节点执行器都应该继承此类
    """
    
    def __init__(self, node: FlowNode, execution_id: str):
        """
        初始化执行器
        
        Args:
            node: 节点对象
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
        
        if not self.node.input_schema:
            return True, errors
        
        for port, config in self.node.input_schema.items():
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
        self.redis_manager.add_node_log(self.node.id, self.execution_id, message, level)


class DataImportExecutor(BaseNodeExecutor):
    """
    数据导入节点执行器
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据导入
        """
        try:
            self.log(f"开始执行数据导入节点: {self.node.label}")
            
            # 获取参数
            params = self.node.parameters or {}
            file_path = params.get('file_path')
            
            if not file_path:
                return False, "缺少文件路径参数", {}
            
            # 模拟数据导入
            import pandas as pd
            
            if self.node.node_type == 'csv_import':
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
                
            elif self.node.node_type == 'excel_import':
                sheet_name = params.get('sheet_name', 0)
                
                # 模拟数据
                data = {
                    'data_id': f"excel_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'rows': 200,
                    'columns': ['A', 'B', 'C', 'D'],
                    'file_path': file_path,
                    'sheet_name': sheet_name,
                    'type': 'dataframe'
                }
            
            else:
                return False, f"不支持的导入类型: {self.node.node_type}", {}
            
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
            self.log(f"开始执行数据处理节点: {self.node.label}")
            
            # 获取输入数据
            data = input_data.get('data')
            if not data:
                return False, "缺少输入数据", {}
            
            # 获取参数
            params = self.node.parameters or {}
            
            if self.node.node_type == 'data_cleaning':
                remove_duplicates = params.get('remove_duplicates', True)
                handle_missing = params.get('handle_missing', 'drop')
                
                # 模拟数据清洗
                processed_data = data.copy()
                processed_data['data_id'] = f"cleaned_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                processed_data['rows'] = int(data['rows'] * 0.95)  # 模拟清洗后行数减少
                
                self.log(f"数据清洗完成: {processed_data['rows']} 行")
                
            elif self.node.node_type == 'train_test_split':
                test_size = params.get('test_size', 0.2)
                random_state = params.get('random_state', 42)
                
                # 模拟训练测试集分割
                total_rows = data['rows']
                train_rows = int(total_rows * (1 - test_size))
                test_rows = total_rows - train_rows
                
                train_data = data.copy()
                train_data['data_id'] = f"train_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                train_data['rows'] = train_rows
                
                test_data = data.copy()
                test_data['data_id'] = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                test_data['rows'] = test_rows
                
                self.log(f"数据分割完成: 训练集 {train_rows} 行, 测试集 {test_rows} 行")
                
                return True, "分割成功", {
                    'train_data': train_data,
                    'test_data': test_data
                }
            
            elif self.node.node_type == 'table_merge':
                # 处理表格合并（多输入节点）
                data1 = input_data.get('data1')
                data2 = input_data.get('data2')
                
                if not data1 or not data2:
                    return False, "缺少合并数据", {}
                
                on_column = params.get('on')
                how = params.get('how', 'inner')
                
                if not on_column:
                    return False, "缺少合并列参数", {}
                
                # 模拟表格合并
                merged_data = {
                    'data_id': f"merged_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'rows': min(data1['rows'], data2['rows']),  # 简化处理
                    'columns': list(set(data1['columns'] + data2['columns'])),
                    'merge_on': on_column,
                    'merge_how': how,
                    'type': 'dataframe'
                }
                
                self.log(f"表格合并完成: {merged_data['rows']} 行, {len(merged_data['columns'])} 列")
                
                return True, "合并成功", {'merged_data': merged_data}
            
            else:
                return False, f"不支持的处理类型: {self.node.node_type}", {}
            
            return True, "处理成功", {'data': processed_data}
            
        except Exception as e:
            self.log(f"数据处理失败: {str(e)}", "error")
            return False, f"处理失败: {str(e)}", {}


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
        }
    
    def execute_node(self, node: FlowNode, execution_id: str, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行节点
        
        Args:
            node: 节点对象
            execution_id: 执行ID
            input_data: 输入数据
            
        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            # 获取执行器类
            executor_class = self.executors.get(node.node_type)
            if not executor_class:
                return False, f"不支持的节点类型: {node.node_type}", {}
            
            # 创建执行器实例
            executor = executor_class(node, execution_id)
            
            # 验证输入
            is_valid, errors = executor.validate_inputs(input_data)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}
            
            # 执行节点
            success, message, output_data = executor.execute(input_data)
            
            if success:
                logger.info(f"节点执行成功: {node.id} ({node.node_type})")
            else:
                logger.error(f"节点执行失败: {node.id} ({node.node_type}) - {message}")
            
            return success, message, output_data
            
        except Exception as e:
            logger.error(f"节点执行异常: {node.id} - {str(e)}")
            return False, f"执行异常: {str(e)}", {}
    
    def validate_node_inputs(self, node: FlowNode, input_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        验证节点输入
        
        Args:
            node: 节点对象
            input_data: 输入数据
            
        Returns:
            (是否有效, 错误列表)
        """
        try:
            executor_class = self.executors.get(node.node_type)
            if not executor_class:
                return False, [f"不支持的节点类型: {node.node_type}"]
            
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
            from models import FlowEdge
            
            # 获取输入连线
            incoming_edges = FlowEdge.query.filter_by(
                target_node_id=node_id, instance_id=instance_id, status=1
            ).all()
            
            return [edge.source_node_id for edge in incoming_edges]
            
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
            from models import FlowEdge, FlowExecution
            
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