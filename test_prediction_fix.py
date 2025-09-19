#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试PredictionExecutor的数据清洗功能
"""

import sys
import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

# 添加backend路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.executors.prediction_executor import PredictionExecutor

def test_prediction_with_nan():
    """测试包含NaN值的数据预测"""
    print("=== 测试PredictionExecutor的NaN值处理 ===")
    
    # 创建测试数据
    np.random.seed(42)
    n_samples = 100
    n_features = 5
    
    # 生成正常数据
    X = np.random.randn(n_samples, n_features)
    y = np.sum(X, axis=1) + np.random.randn(n_samples) * 0.1
    
    # 训练一个简单的模型
    model = RandomForestRegressor(n_estimators=10, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    model.fit(X_train, y_train)
    
    # 创建包含NaN值的测试数据
    X_test_df = pd.DataFrame(X_test, columns=[f'feature_{i}' for i in range(n_features)])
    
    # 随机插入一些NaN值
    nan_indices = np.random.choice(X_test_df.size, size=int(X_test_df.size * 0.1), replace=False)
    X_test_flat = X_test_df.values.flatten()
    X_test_flat[nan_indices] = np.nan
    X_test_with_nan = pd.DataFrame(X_test_flat.reshape(X_test_df.shape), columns=X_test_df.columns)
    
    print(f"测试数据形状: {X_test_with_nan.shape}")
    print(f"NaN值数量: {X_test_with_nan.isnull().sum().sum()}")
    print(f"NaN值比例: {X_test_with_nan.isnull().sum().sum() / X_test_with_nan.size * 100:.2f}%")
    
    # 创建PredictionExecutor实例
    executor = PredictionExecutor(
        node_id="test_prediction",
        node_type="predict_data",
        node_label="测试预测节点",
        config={"output_column": "prediction"}
    )
    
    # 准备输入数据
    input_data = {
        "model": model,  # 直接传入模型对象
        "X": X_test_with_nan
    }
    
    # 执行预测
    print("\n开始执行预测...")
    success, message, output_data = executor.execute(input_data)
    
    if success:
        print("✅ 预测成功!")
        predictions_df = output_data.get("predictions")
        if predictions_df is not None:
            # 检查predictions_df的类型
            if hasattr(predictions_df, 'shape'):
                print(f"预测结果形状: {predictions_df.shape}")
                print(f"预测结果中的NaN值: {predictions_df.isnull().sum().sum()}")
                print("\n预测结果前5行:")
                print(predictions_df.head())
            else:
                print(f"预测结果类型: {type(predictions_df)}")
                print(f"预测结果内容: {predictions_df}")
            
            prediction_info = output_data.get('prediction_info', {})
            print(f"预测列: {prediction_info.get('output_column', 'N/A')}")
            print(f"样本数量: {prediction_info.get('n_samples', 'N/A')}")
            print(f"特征数量: {prediction_info.get('n_features', 'N/A')}")
        else:
            print("❌ 预测结果为空")
    else:
        print(f"❌ 预测失败: {message}")
    
    return success

def test_prediction_with_infinity():
    """测试包含无穷大值的数据预测"""
    print("\n=== 测试PredictionExecutor的无穷大值处理 ===")
    
    # 创建测试数据
    np.random.seed(42)
    n_samples = 50
    n_features = 3
    
    X = np.random.randn(n_samples, n_features)
    y = np.sum(X, axis=1)
    
    # 训练模型
    model = RandomForestRegressor(n_estimators=5, random_state=42)
    model.fit(X, y)
    
    # 创建包含无穷大值的测试数据
    X_test_df = pd.DataFrame(X[:20], columns=[f'feature_{i}' for i in range(n_features)])
    
    # 插入无穷大值
    X_test_df.iloc[0, 0] = np.inf
    X_test_df.iloc[1, 1] = -np.inf
    X_test_df.iloc[2, 2] = np.nan
    
    print(f"测试数据形状: {X_test_df.shape}")
    print(f"无穷大值数量: {np.isinf(X_test_df.select_dtypes(include=[np.number])).sum().sum()}")
    print(f"NaN值数量: {X_test_df.isnull().sum().sum()}")
    
    # 创建PredictionExecutor实例
    executor = PredictionExecutor(
        node_id="test_infinity",
        node_type="predict_data",
        node_label="测试无穷大值处理",
        config={"output_column": "prediction"}
    )
    
    # 准备输入数据
    input_data = {
        "model": model,
        "X": X_test_df
    }
    
    # 执行预测
    print("\n开始执行预测...")
    success, message, output_data = executor.execute(input_data)
    
    if success:
        print("✅ 预测成功!")
        predictions_df = output_data.get("predictions")
        if predictions_df is not None:
            # 检查predictions_df的类型
            if hasattr(predictions_df, 'shape'):
                print(f"预测结果形状: {predictions_df.shape}")
                print(f"预测结果中的NaN值: {predictions_df.isnull().sum().sum()}")
                print(f"预测结果中的无穷大值: {np.isinf(predictions_df.select_dtypes(include=[np.number])).sum().sum()}")
                print("\n预测结果前5行:")
                print(predictions_df.head())
            else:
                print(f"预测结果类型: {type(predictions_df)}")
                print(f"预测结果内容: {predictions_df}")
        else:
            print("❌ 预测结果为空")
    else:
        print(f"❌ 预测失败: {message}")
    
    return success

if __name__ == "__main__":
    print("开始测试PredictionExecutor的数据清洗功能...\n")
    
    # 测试NaN值处理
    test1_success = test_prediction_with_nan()
    
    # 测试无穷大值处理
    test2_success = test_prediction_with_infinity()
    
    print(f"\n=== 测试总结 ===")
    print(f"NaN值处理测试: {'✅ 通过' if test1_success else '❌ 失败'}")
    print(f"无穷大值处理测试: {'✅ 通过' if test2_success else '❌ 失败'}")
    
    if test1_success and test2_success:
        print("🎉 所有测试通过！PredictionExecutor的数据清洗功能工作正常。")
    else:
        print("⚠️  部分测试失败，请检查代码。")