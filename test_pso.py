#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试PSO优化器的功能
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

import pandas as pd
import numpy as np
from backend.services.executors.optimization_executor import OptimizationExecutor

def test_pso_basic():
    """测试基本的PSO功能"""
    print("=== 测试基本PSO功能 ===")
    
    # 创建测试配置
    config = {
        "objective_function": "x0**2 + x1**2",  # 简单的二次函数
        "bounds": [
            {"column": "x0", "lower": -5.0, "upper": 5.0},
            {"column": "x1", "lower": -5.0, "upper": 5.0}
        ],
        "maxiter": 50,
        "swarm_size": 20,
        "seed": 42
    }
    
    # 创建执行器
    executor = OptimizationExecutor(
        node_id="test_pso",
        node_type="pso", 
        node_label="PSO测试",
        config=config
    )
    
    # 准备输入数据
    input_data = {}
    
    # 执行优化
    success, message, result = executor.execute(input_data)
    
    print(f"执行结果: {success}")
    print(f"消息: {message}")
    if success:
        print(f"结果数据: {result}")
    
    return success

def test_pso_with_init_pos():
    """测试带初始位置的PSO功能"""
    print("\n=== 测试带初始位置的PSO功能 ===")
    
    # 创建测试配置
    config = {
        "objective_function": "x0**2 + x1**2",  # 简单的二次函数
        "bounds": [
            {"column": "x0", "lower": -5.0, "upper": 5.0},
            {"column": "x1", "lower": -5.0, "upper": 5.0}
        ],
        "maxiter": 30,
        "swarm_size": 10,
        "seed": 42
    }
    
    # 创建执行器
    executor = OptimizationExecutor(
        node_id="test_pso_init",
        node_type="pso", 
        node_label="PSO初始位置测试",
        config=config
    )
    
    # 准备输入数据，包含多行多列的初始位置
    init_pos_df = pd.DataFrame({
        'x0': [1.0, -1.0, 2.0, -2.0, 0.5],
        'x1': [1.0, -1.0, -2.0, 2.0, -0.5]
    })
    
    input_data = {
        "init_pos": init_pos_df
    }
    
    # 执行优化
    success, message, result = executor.execute(input_data)
    
    print(f"执行结果: {success}")
    print(f"消息: {message}")
    if success:
        print(f"结果数据: {result}")
        print(f"初始位置形状: {init_pos_df.shape}")
    
    return success

def test_pso_with_constraints():
    """测试带约束的PSO功能"""
    print("\n=== 测试带约束的PSO功能 ===")
    
    # 创建测试配置
    config = {
        "objective_function": "x0**2 + x1**2",  # 简单的二次函数
        "bounds": [
            {"column": "x0", "lower": -5.0, "upper": 5.0},
            {"column": "x1", "lower": -5.0, "upper": 5.0}
        ],
        "constraints": [
            {"func": "x0 + x1", "lb": 0.0}  # x0 + x1 >= 0
        ],
        "maxiter": 30,
        "swarm_size": 15,
        "seed": 42
    }
    
    # 创建执行器
    executor = OptimizationExecutor(
        node_id="test_pso_constraints",
        node_type="pso", 
        node_label="PSO约束测试",
        config=config
    )
    
    # 准备输入数据
    input_data = {}
    
    # 执行优化
    success, message, result = executor.execute(input_data)
    
    print(f"执行结果: {success}")
    print(f"消息: {message}")
    if success:
        print(f"结果数据: {result}")
    
    return success

if __name__ == "__main__":
    try:
        # 运行测试
        test1 = test_pso_basic()
        test2 = test_pso_with_init_pos()
        test3 = test_pso_with_constraints()
        
        print(f"\n=== 测试总结 ===")
        print(f"基本PSO测试: {'通过' if test1 else '失败'}")
        print(f"初始位置测试: {'通过' if test2 else '失败'}")
        print(f"约束测试: {'通过' if test3 else '失败'}")
        
        if all([test1, test2, test3]):
            print("所有测试通过！PSO方法工作正常。")
        else:
            print("部分测试失败，需要检查实现。")
            
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()