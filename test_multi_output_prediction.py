#!/usr/bin/env python3
"""
测试多输出预测功能修复
"""

import sys
import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
import joblib
import pickle
import base64

# 添加backend路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.executors.prediction_executor import PredictionExecutor

def test_multi_output_prediction():
    """测试多输出预测功能"""
    print("=== 测试多输出预测功能 ===")
    
    # 创建测试数据
    np.random.seed(42)
    X = pd.DataFrame({
        'feature1': np.random.randn(100),
        'feature2': np.random.randn(100),
        'feature3': np.random.randn(100)
    })
    
    # 创建多输出目标
    y = pd.DataFrame({
        'target1': X['feature1'] * 2 + np.random.randn(100) * 0.1,
        'target2': X['feature2'] * 3 + np.random.randn(100) * 0.1
    })
    
    # 训练多输出模型
    model = MultiOutputRegressor(RandomForestRegressor(n_estimators=10, random_state=42))
    model.fit(X, y)
    
    # 序列化模型
    model_bytes = pickle.dumps(model)
    model_b64 = base64.b64encode(model_bytes).decode('utf-8')
    model_data = {
        "serialization_method": "pickle_base64",
        "model_data": model_b64,
        "model_type": type(model).__name__
    }
    
    # 创建预测执行器
    executor = PredictionExecutor(
        node_id="test_multi_output",
        node_type="prediction",
        node_label="测试多输出预测",
        config={
            "output_column": "prediction",
            "include_probability": False
        }
    )
    
    # 准备输入数据
    input_data = {
        "model": model_data,
        "X": X
    }
    
    # 执行预测
    success, message, output_data = executor._execute_predict_data(input_data)
    
    print(f"预测成功: {success}")
    print(f"消息: {message}")
    
    if success:
        predictions_df = output_data.get("predictions")
        prediction_info = output_data.get("prediction_info", {})
        
        if isinstance(predictions_df, pd.DataFrame):
            print(f"预测结果形状: {predictions_df.shape}")
            print(f"输出列: {prediction_info.get('output_columns', [])}")
            print(f"模型类型: {prediction_info.get('model_type')}")
            
            # 检查预测列
            prediction_columns = [col for col in predictions_df.columns if col.startswith('prediction')]
            print(f"预测列: {prediction_columns}")
            
            if len(prediction_columns) == 2:
                print("✅ 多输出预测成功！检测到2个输出列")
                print(f"预测结果前5行:")
                print(predictions_df[prediction_columns].head())
            else:
                print(f"❌ 预期2个输出列，实际得到 {len(prediction_columns)} 个")
        else:
            print(f"预测结果类型: {type(predictions_df)}")
            print(f"预测结果内容: {predictions_df}")
    else:
        print(f"❌ 预测失败: {message}")

def test_single_output_prediction():
    """测试单输出预测功能（确保向后兼容）"""
    print("\n=== 测试单输出预测功能 ===")
    
    # 创建测试数据
    np.random.seed(42)
    X = pd.DataFrame({
        'feature1': np.random.randn(50),
        'feature2': np.random.randn(50)
    })
    
    # 创建单输出目标
    y = X['feature1'] * 2 + X['feature2'] * 3 + np.random.randn(50) * 0.1
    
    # 训练单输出模型
    model = RandomForestRegressor(n_estimators=10, random_state=42)
    model.fit(X, y)
    
    # 序列化模型
    model_bytes = pickle.dumps(model)
    model_b64 = base64.b64encode(model_bytes).decode('utf-8')
    model_data = {
        "serialization_method": "pickle_base64",
        "model_data": model_b64,
        "model_type": type(model).__name__
    }
    
    # 创建预测执行器
    executor = PredictionExecutor(
        node_id="test_single_output",
        node_type="prediction",
        node_label="测试单输出预测",
        config={
            "output_column": "prediction",
            "include_probability": False
        }
    )
    
    # 准备输入数据
    input_data = {
        "model": model_data,
        "X": X
    }
    
    # 执行预测
    success, message, output_data = executor._execute_predict_data(input_data)
    
    print(f"预测成功: {success}")
    print(f"消息: {message}")
    
    if success:
        predictions_df = output_data.get("predictions")
        prediction_info = output_data.get("prediction_info", {})
        
        if isinstance(predictions_df, pd.DataFrame):
            print(f"预测结果形状: {predictions_df.shape}")
            print(f"输出列: {prediction_info.get('output_columns', [])}")
            
            # 检查预测列
            prediction_columns = [col for col in predictions_df.columns if col.startswith('prediction')]
            print(f"预测列: {prediction_columns}")
            
            if len(prediction_columns) == 1 and 'prediction' in prediction_columns:
                print("✅ 单输出预测成功！")
                print(f"预测结果前5行:")
                print(predictions_df[prediction_columns].head())
            else:
                print(f"❌ 预期1个输出列，实际得到 {len(prediction_columns)} 个")
        else:
            print(f"预测结果类型: {type(predictions_df)}")
            print(f"预测结果内容: {predictions_df}")
    else:
        print(f"❌ 预测失败: {message}")

if __name__ == "__main__":
    test_multi_output_prediction()
    test_single_output_prediction()
    print("\n=== 测试完成 ===")