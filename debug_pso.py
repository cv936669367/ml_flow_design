#!/usr/bin/env python3
"""
调试PSO初始位置测试失败的原因
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

import pandas as pd
import numpy as np
from backend.services.executors.optimization_executor import OptimizationExecutor

def debug_pso_init_pos():
    """调试带初始位置的PSO功能"""
    print("=== 调试带初始位置的PSO功能 ===")
    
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
        node_id="debug_pso_init",
        node_type="pso", 
        node_label="PSO初始位置调试",
        config=config
    )
    
    # 准备输入数据，包含多行多列的初始位置
    init_pos_df = pd.DataFrame({
        'x0': [1.0, -1.0, 2.0, -2.0, 0.5],
        'x1': [1.0, -1.0, -2.0, 2.0, -0.5]
    })
    
    print(f"初始位置DataFrame:")
    print(init_pos_df)
    print(f"形状: {init_pos_df.shape}")
    print(f"类型: {type(init_pos_df)}")
    
    input_data = {
        "init_pos": init_pos_df
    }
    
    try:
        # 执行优化
        success, message, result = executor.execute(input_data)
        
        print(f"\n执行结果: {success}")
        print(f"消息: {message}")
        if success:
            print(f"结果数据键: {list(result.keys())}")
            if 'execution_log' in result:
                print(f"执行日志: {result['execution_log']}")
        else:
            print(f"失败原因: {message}")
            
        return success
        
    except Exception as e:
        print(f"执行过程中出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    debug_pso_init_pos()