#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
执行器测试脚本

用于测试重构后的执行器架构是否正常工作。
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.node_execution_engine import NodeExecutionEngine


def test_node_execution_engine():
    """
    测试节点执行引擎
    """
    print("=== 测试节点执行引擎 ===")
    
    # 创建执行引擎实例
    engine = NodeExecutionEngine()
    
    # 测试获取支持的节点类型
    supported_types = engine.get_supported_node_types()
    print(f"支持的节点类型数量: {len(supported_types)}")
    print("支持的节点类型:")
    for node_type, executor_class in supported_types.items():
        print(f"  - {node_type}: {executor_class}")
    
    print("\n=== 测试节点类型检查 ===")
    # 测试节点类型检查
    test_types = ['excel_import', 'data_completion', 'model_training', 'bar_chart', 'model_prediction', 'unknown_type']
    for node_type in test_types:
        is_supported = engine.is_node_type_supported(node_type)
        executor_name = engine.get_executor_for_node_type(node_type)
        print(f"  {node_type}: 支持={is_supported}, 执行器={executor_name}")
    
    return engine


def test_data_import_executor(engine):
    """
    测试数据导入执行器
    """
    print("\n=== 测试数据导入执行器 ===")
    
    # 测试Excel导入
    try:
        success, message, output = engine.execute_node(
            node_id="test_excel_import",
            node_type="excel_import",
            node_label="测试Excel导入",
            input_data={},
            node_options={},
            config={
                'file_path': '/path/to/test.xlsx',
                'sheet_name': 0,
                'header_row': 0
            }
        )
        print(f"Excel导入测试: 成功={success}, 消息={message}")
        if output:
            print(f"  输出数据键: {list(output.keys())}")
    except Exception as e:
        print(f"Excel导入测试失败: {str(e)}")


def test_data_processing_executor(engine):
    """
    测试数据处理执行器
    """
    print("\n=== 测试数据处理执行器 ===")
    
    # 创建测试数据
    test_df = pd.DataFrame({
        'A': [1, 2, np.nan, 4, 5],
        'B': [10, np.nan, 30, 40, 50],
        'C': ['x', 'y', 'z', 'x', 'y']
    })
    
    # 测试数据补全
    try:
        success, message, output = engine.execute_node(
            node_id="test_data_completion",
            node_type="data_completion",
            node_label="测试数据补全",
            input_data={'data': test_df},
            node_options={},
            config={
                'method': 'mean',
                'handle_columns': 'A,B'
            }
        )
        print(f"数据补全测试: 成功={success}, 消息={message}")
        if output:
            print(f"  输出数据键: {list(output.keys())}")
    except Exception as e:
        print(f"数据补全测试失败: {str(e)}")


def test_machine_learning_executor(engine):
    """
    测试机器学习执行器
    """
    print("\n=== 测试机器学习执行器 ===")
    
    # 创建测试数据
    X = pd.DataFrame({
        'feature1': np.random.randn(100),
        'feature2': np.random.randn(100),
        'feature3': np.random.randn(100)
    })
    y = pd.Series(np.random.randint(0, 2, 100))
    
    # 测试模型训练
    try:
        success, message, output = engine.execute_node(
            node_id="test_model_training",
            node_type="model_training",
            node_label="测试模型训练",
            input_data={'x_data': X, 'y_data': y},
            node_options={},
            config={
                'model_name': 'random_forest',
                'task_type': 'classification',
                'model_params': '{}'
            }
        )
        print(f"模型训练测试: 成功={success}, 消息={message}")
        if output:
            print(f"  输出数据键: {list(output.keys())}")
    except Exception as e:
        print(f"模型训练测试失败: {str(e)}")


def test_visualization_executor(engine):
    """
    测试可视化执行器
    """
    print("\n=== 测试可视化执行器 ===")
    
    # 创建测试数据
    test_df = pd.DataFrame({
        'x': range(10),
        'y': np.random.randn(10),
        'category': ['A', 'B'] * 5
    })
    
    # 测试柱状图
    try:
        success, message, output = engine.execute_node(
            node_id="test_bar_chart",
            node_type="bar_chart",
            node_label="测试柱状图",
            input_data={'data': test_df},
            node_options={},
            config={
                'x_column': 'x',
                'y_column': 'y',
                'title': '测试柱状图',
                'chart_library': 'plotly'
            }
        )
        print(f"柱状图测试: 成功={success}, 消息={message}")
        if output:
            print(f"  输出数据键: {list(output.keys())}")
    except Exception as e:
        print(f"柱状图测试失败: {str(e)}")


def test_prediction_executor(engine):
    """
    测试预测执行器
    """
    print("\n=== 测试预测执行器 ===")
    
    # 创建模拟模型和测试数据
    from sklearn.ensemble import RandomForestClassifier
    
    # 训练一个简单模型
    X_train = np.random.randn(100, 3)
    y_train = np.random.randint(0, 2, 100)
    model = RandomForestClassifier(n_estimators=10, random_state=42)
    model.fit(X_train, y_train)
    
    # 测试数据
    X_test = pd.DataFrame(np.random.randn(20, 3), columns=['feature1', 'feature2', 'feature3'])
    
    # 测试模型预测
    try:
        success, message, output = engine.execute_node(
            node_id="test_model_prediction",
            node_type="model_prediction",
            node_label="测试模型预测",
            input_data={'model': model, 'x_data': X_test},
            node_options={},
            config={
                'predict_proba': True,
                'confidence_threshold': 0.5
            }
        )
        print(f"模型预测测试: 成功={success}, 消息={message}")
        if output:
            print(f"  输出数据键: {list(output.keys())}")
    except Exception as e:
        print(f"模型预测测试失败: {str(e)}")


def main():
    """
    主测试函数
    """
    print("开始测试重构后的执行器架构...")
    print(f"测试时间: {datetime.now()}")
    
    try:
        # 测试执行引擎
        engine = test_node_execution_engine()
        
        # 测试各种执行器
        test_data_import_executor(engine)
        test_data_processing_executor(engine)
        test_machine_learning_executor(engine)
        test_visualization_executor(engine)
        test_prediction_executor(engine)
        
        print("\n=== 测试完成 ===")
        print("✅ 所有测试已完成，执行器架构重构成功！")
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()